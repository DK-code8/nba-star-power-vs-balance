"""
Pulls an early-season "snapshot" of every season from 1996-97 to the current one: what each team
and player looked like after the same share of the season that the current season has played so far.

Why: the current season is only ~20 games old. A model trained on full-season numbers would treat a
20-game record and 20-game scoring averages as if they were final. Training on what past teams looked
like at the same point instead lets the backtest show how much an early-season picture really says
about who wins the title.

The snapshot point is measured in games, not calendar days, so lockout seasons (1998-99, 2011-12,
2020-21) are cut at the same share of their schedule as normal ones:
  1. share = average team games played so far this season / CURRENT_SEASON_GAMES
  2. for each past season, k = round(share * that season's length)
  3. snapshot date = the date the median team played its k-th game; everything after it is dropped.
The current season's snapshot is simply every game played so far.

Calls per season: PlayerGameLogs (players' games and points, cut at the snapshot date) and
LeagueDashTeamStats Advanced with date_to (record and defensive rating up to the snapshot date).

Output:
  data/snapshot_player_team.csv - one row per player per team per season, as of the snapshot
  data/snapshot_team_stats.csv  - one row per team per season, as of the snapshot
"""

import time
from datetime import date
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import leaguedashteamstats, playergamelogs

from fetch_team_results import SECONDS_BETWEEN_CALLS, completed_seasons, fetch, save_csv

# Snapshots need defensive rating up to a date, which stats.nba.com only has from 1996-97.
FIRST_SEASON_START_YEAR = 1996
DATA_DIR = Path(__file__).parent / "data"
PLAYER_OUTPUT = DATA_DIR / "snapshot_player_team.csv"
TEAM_OUTPUT = DATA_DIR / "snapshot_team_stats.csv"
CURRENT_SEASON_GAMES = 82


def current_season(today: date | None = None) -> str:
    today = today or date.today()
    start = today.year if today.month >= 10 else today.year - 1
    return f"{start}-{str(start + 1)[-2:]}"


def get_game_logs(season: str) -> pd.DataFrame:
    logs = fetch(playergamelogs.PlayerGameLogs, season_nullable=season, season_type_nullable='Regular Season')
    logs['GAME_DATE'] = pd.to_datetime(logs['GAME_DATE'].str[:10])
    return logs


def team_games_played(logs: pd.DataFrame) -> pd.Series:
    return logs.groupby('TEAM_ID')['GAME_ID'].nunique()


def snapshot_date(logs: pd.DataFrame, k: int) -> pd.Timestamp:
    """The date the median team played its k-th game of the season."""
    team_games = logs[['TEAM_ID', 'GAME_ID', 'GAME_DATE']].drop_duplicates().sort_values('GAME_DATE')
    kth_game = team_games.groupby('TEAM_ID')['GAME_DATE'].apply(lambda d: d.iloc[min(k, len(d)) - 1])
    return kth_game.sort_values().iloc[len(kth_game) // 2]


def player_snapshot(season: str, logs: pd.DataFrame) -> pd.DataFrame:
    logs = logs[logs['MIN'] > 0]  # same rule as fetch_player_stats.py: on the floor = played
    df = logs.groupby(['PLAYER_ID', 'TEAM_ID']).agg(
        player_name=('PLAYER_NAME', 'last'),
        games_played=('GAME_ID', 'nunique'),
        points=('PTS', 'sum'),
    ).reset_index()
    df['ppg'] = (df['points'] / df['games_played']).round(2)
    df.insert(0, 'season', season)
    return df.rename(columns={'PLAYER_ID': 'player_id', 'TEAM_ID': 'team_id'})


def team_snapshot(season: str, cutoff: pd.Timestamp) -> pd.DataFrame:
    stats = fetch(
        leaguedashteamstats.LeagueDashTeamStats,
        season=season,
        season_type_all_star='Regular Season',
        measure_type_detailed_defense='Advanced',
        date_to_nullable=cutoff.strftime('%m/%d/%Y'),
    )
    return pd.DataFrame({
        'season': season,
        'snapshot_date': cutoff.date().isoformat(),
        'team_id': stats['TEAM_ID'],
        'team_name': stats['TEAM_NAME'],
        'games': stats['GP'],
        'wins': stats['W'],
        'losses': stats['L'],
        'win_pct': stats['W_PCT'],
        'def_rating': stats['DEF_RATING'],
    })


def main():
    season_lengths = (pd.read_csv(DATA_DIR / "team_season_results.csv")
                      .assign(games=lambda d: d['wins'] + d['losses'])
                      .groupby('season')['games'].max())

    now = current_season()
    current_logs = get_game_logs(now)
    if current_logs.empty:
        raise SystemExit(f"{now} hasn't started yet - nothing to snapshot")
    share = team_games_played(current_logs).mean() / CURRENT_SEASON_GAMES
    print(f"{now}: teams have played {share * CURRENT_SEASON_GAMES:.1f} games on average "
          f"({share:.1%} of the season) - every past season is cut at the same share\n")

    players, teams = [], []
    for season in completed_seasons(FIRST_SEASON_START_YEAR) + [now]:
        if season == now:
            logs, cutoff = current_logs, current_logs['GAME_DATE'].max()
        else:
            time.sleep(SECONDS_BETWEEN_CALLS)
            logs = get_game_logs(season)
            k = round(share * season_lengths[season])
            cutoff = snapshot_date(logs, k)
        logs = logs[logs['GAME_DATE'] <= cutoff]

        time.sleep(SECONDS_BETWEEN_CALLS)
        team = team_snapshot(season, cutoff)
        players.append(player_snapshot(season, logs))
        teams.append(team)

        games = team_games_played(logs)
        if (games.reindex(team['team_id']).to_numpy() != team['games'].to_numpy()).any():
            print(f"  WARNING {season}: player logs and team stats disagree on games played")
        print(f"{season}: cut at {cutoff.date()}, teams played {games.min()}-{games.max()} games")

    save_csv(pd.concat(players, ignore_index=True), PLAYER_OUTPUT)
    save_csv(pd.concat(teams, ignore_index=True), TEAM_OUTPUT)


if __name__ == "__main__":
    main()
