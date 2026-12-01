"""
Pulls team results for every completed NBA season from 1983-84 onwards via nba_api:
  - regular season record (wins, losses, win%, conference seed) from LeagueStandingsV3
  - playoff results (games won/lost, round reached, series won, champion) from LeagueGameFinder

1983-84 is the first season with today's 16-team playoff format, so every season in the range
has the same number of playoff rounds. The main analysis (notebooks 01-04) uses 1996-97 onward;
1983-84 to 1995-96 is the earlier era used to replicate it (notebook 05).

Output: data/team_season_results.csv - one row per team per season
(matches the team_season_results table in PROJECT_PLAN.md).
"""

import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests
from nba_api.stats.endpoints import leaguegamefinder, leaguestandingsv3

FIRST_SEASON_START_YEAR = 1983
OUTPUT_FILE = Path(__file__).parent / "data" / "team_season_results.csv"
SECONDS_BETWEEN_CALLS = 1.5  # be polite to stats.nba.com
MAX_ATTEMPTS = 3

# Note: don't pass custom headers - nba_api's built-in headers (with Referer: nba.com)
# are what stats.nba.com expects; overriding them makes requests hang until timeout.

ROUND_NAMES = {0: "Missed playoffs", 1: "First Round", 2: "Conf Semifinals", 3: "Conf Finals", 4: "NBA Finals"}


def completed_seasons(first_start_year: int, today: date | None = None) -> list[str]:
    """
    Returns every completed season from first_start_year onwards in 'YYYY-YY' format, oldest first.
    A season starts in October, so it only counts as completed once the next one has begun.
    """
    today = today or date.today()
    current_start = today.year if today.month >= 10 else today.year - 1
    return [f"{y}-{str(y + 1)[-2:]}" for y in range(first_start_year, current_start)]


def fetch(endpoint_cls, **params) -> pd.DataFrame:
    """Calls an nba_api endpoint and returns its first result set, retrying on timeouts."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return endpoint_cls(timeout=30, **params).get_data_frames()[0]
        except requests.exceptions.RequestException as e:
            if attempt == MAX_ATTEMPTS:
                raise
            wait = attempt * 5
            print(f"  {endpoint_cls.__name__} failed ({type(e).__name__}), retrying in {wait}s...")
            time.sleep(wait)


def save_csv(df: pd.DataFrame, path: Path) -> Path:
    """Saves df to path; if the file is locked (usually open in Excel), saves to a timestamped file next to it."""
    path.parent.mkdir(exist_ok=True)
    output = path
    try:
        df.to_csv(output, index=False)
    except PermissionError:
        output = path.with_name(f"{path.stem}_{time.strftime('%Y%m%d_%H%M%S')}.csv")
        df.to_csv(output, index=False)
        print(f"\n{path.name} is locked (open in Excel?) - saved to a new file instead.")
    print(f"\nSaved {len(df)} rows to {output}")
    return output


def get_regular_season(season: str) -> pd.DataFrame:
    standings = fetch(
        leaguestandingsv3.LeagueStandingsV3,
        season=season,
        season_type='Regular Season',
    )

    df = pd.DataFrame({
        'season': season,
        'team_id': standings['TeamID'],
        'team_name': standings['TeamCity'] + ' ' + standings['TeamName'],
        'conference': standings['Conference'],
        'conf_seed': standings['PlayoffRank'],
        'wins': standings['WINS'],
        'losses': standings['LOSSES'],
        'win_pct': standings['WinPCT'],
    })
    return df


def get_playoffs(season: str) -> pd.DataFrame:
    """
    One row per team that made the playoffs.

    Rounds are worked out from who played whom, not from GAME_ID: older seasons don't encode
    the round in the ID, and first-round series were best-of-5 until 2002-03.
    Each distinct opponent is one series (teams never meet twice in one playoffs),
    and whoever won more games in it won the series.
    """
    games = fetch(
        leaguegamefinder.LeagueGameFinder,
        player_or_team_abbreviation='T',
        season_nullable=season,
        season_type_nullable='Playoffs',
        league_id_nullable='00',
    )
    games = games[games['GAME_ID'].str.startswith('004')]

    rows_per_game = games.groupby('GAME_ID').size()
    if (rows_per_game != 2).any():
        print(f"  WARNING {season}: {(rows_per_game != 2).sum()} playoff games don't have exactly 2 teams")

    # Pair each team's row with its opponent's row from the same game
    opponents = games[['GAME_ID', 'TEAM_ID']].rename(columns={'TEAM_ID': 'OPP_TEAM_ID'})
    games = games.merge(opponents, on='GAME_ID')
    games = games[games['TEAM_ID'] != games['OPP_TEAM_ID']]
    games['won'] = (games['WL'] == 'W').astype(int)

    series = games.groupby(['TEAM_ID', 'OPP_TEAM_ID'])['won'].agg(wins='sum', games='count').reset_index()
    series['losses'] = series['games'] - series['wins']
    series['series_won'] = series['wins'] > series['losses']

    undecided = (series['wins'] == series['losses']).sum()
    if undecided:
        print(f"  WARNING {season}: {undecided // 2} series without a clear winner (missing games?)")

    df = series.groupby('TEAM_ID').agg(
        playoff_wins=('wins', 'sum'),
        playoff_losses=('losses', 'sum'),
        playoff_round_reached=('OPP_TEAM_ID', 'count'),
        playoff_rounds_won=('series_won', 'sum'),
    )
    df = df.reset_index().rename(columns={'TEAM_ID': 'team_id'})
    return df


def get_team_season_results(season: str) -> pd.DataFrame:
    regular = get_regular_season(season)
    time.sleep(SECONDS_BETWEEN_CALLS)
    playoffs = get_playoffs(season)

    df = regular.merge(playoffs, on='team_id', how='left')
    playoff_cols = ['playoff_wins', 'playoff_losses', 'playoff_round_reached', 'playoff_rounds_won']
    df[playoff_cols] = df[playoff_cols].fillna(0).astype(int)
    df['made_playoffs'] = df['playoff_round_reached'] > 0
    df['champion'] = df['playoff_rounds_won'] == 4
    df['playoff_result'] = df['playoff_round_reached'].map(ROUND_NAMES)
    df.loc[df['champion'], 'playoff_result'] = 'Champion'

    # Sanity checks - every season since 1984 has 16 playoff teams, 15 series and 1 champion
    n_playoff, n_series, n_champs = df['made_playoffs'].sum(), df['playoff_rounds_won'].sum(), df['champion'].sum()
    if (n_playoff, n_series, n_champs) != (16, 15, 1):
        print(f"  WARNING {season}: {n_playoff} playoff teams, {n_series} series won, {n_champs} champions")
    if len(playoffs) != n_playoff:
        print(f"  WARNING {season}: {len(playoffs) - n_playoff} playoff teams not found in the standings")

    return df


def main():
    seasons = completed_seasons(FIRST_SEASON_START_YEAR)
    print(f"Fetching team results for {len(seasons)} seasons: {seasons[0]} to {seasons[-1]}")

    results = []
    for season in seasons:
        df = get_team_season_results(season)
        champ = df.loc[df['champion'], 'team_name']
        print(f"{season}: {len(df)} teams, champion: {champ.iloc[0] if len(champ) else 'unknown'}")
        results.append(df)
        time.sleep(SECONDS_BETWEEN_CALLS)

    all_results = pd.concat(results, ignore_index=True).sort_values(
        ['season', 'win_pct'], ascending=[True, False]
    )
    save_csv(all_results, OUTPUT_FILE)


if __name__ == "__main__":
    main()
