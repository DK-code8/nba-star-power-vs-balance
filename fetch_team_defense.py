"""
Pulls each team's regular-season defensive rating for every completed NBA season
from 1983-84 onwards via nba_api.

Defensive rating = points allowed per 100 possessions (lower = better defense).
It's used as a control variable: scoring features only measure offense, and several
champions (e.g. the Spurs) won mainly through defense.

Two versions:
  - official:  stats.nba.com's DEF_RATING (LeagueDashTeamStats, Advanced), possessions counted from
               play-by-play. Only exists from 1996-97.
  - estimate:  computed from the official team box scores (LeagueGameFinder), for every season:
               possessions = FGA - OREB + TOV + 0.44 * FTA, averaged over the team and its opponent.
               It tracks the official rating closely (correlation ~0.995, rank shifts of at most 2-4 places
               in 1999-00, 2010-11 and 2024-25) but runs ~1 point lower. The models use within-season
               z-scores, so only the ranking matters.
def_rating is the official value where it exists and the estimate before 1996-97; def_rating_source says which.

Offensive and net rating are deliberately not pulled: offense largely *is* the scoring
being studied, and net rating is almost the outcome itself - controlling for either would
hide the effect the models are trying to measure.

Output: data/team_season_defense.csv - one row per team per season.
"""

import time
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import leaguedashteamstats, leaguegamefinder

from fetch_team_results import FIRST_SEASON_START_YEAR, SECONDS_BETWEEN_CALLS, completed_seasons, fetch, save_csv

OUTPUT_FILE = Path(__file__).parent / "data" / "team_season_defense.csv"
BOX_SCORE_COLS = ['PTS', 'FGA', 'FTA', 'OREB', 'TOV']


def official_defense(season: str) -> pd.Series:
    """stats.nba.com's defensive rating per team; empty before 1996-97."""
    stats = fetch(
        leaguedashteamstats.LeagueDashTeamStats,
        season=season,
        season_type_all_star='Regular Season',
        measure_type_detailed_defense='Advanced',
    )
    if stats.empty:
        return pd.Series(dtype=float, name='def_rating_official')
    return stats.set_index('TEAM_ID')['DEF_RATING'].rename('def_rating_official')


def estimated_defense(season: str) -> pd.Series:
    """Points allowed per 100 possessions, from the season's team box scores."""
    games = fetch(
        leaguegamefinder.LeagueGameFinder,
        player_or_team_abbreviation='T',
        season_nullable=season,
        season_type_nullable='Regular Season',
        league_id_nullable='00',
    )
    games = games[games['GAME_ID'].str.startswith('002')]  # regular-season games only
    opponents = games[['GAME_ID', 'TEAM_ID'] + BOX_SCORE_COLS].add_prefix('OPP_')
    games = games.merge(opponents, left_on='GAME_ID', right_on='OPP_GAME_ID')
    games = games[games['TEAM_ID'] != games['OPP_TEAM_ID']]

    totals = games.groupby('TEAM_ID')[BOX_SCORE_COLS + [f'OPP_{c}' for c in BOX_SCORE_COLS]].sum()
    possessions = lambda p: totals[f'{p}FGA'] - totals[f'{p}OREB'] + totals[f'{p}TOV'] + 0.44 * totals[f'{p}FTA']
    team_possessions = (possessions('') + possessions('OPP_')) / 2
    return (100 * totals['OPP_PTS'] / team_possessions).round(1).rename('def_rating_estimate')


def get_team_defense(season: str) -> pd.DataFrame:
    estimate = estimated_defense(season)
    time.sleep(SECONDS_BETWEEN_CALLS)
    official = official_defense(season)

    df = pd.concat([estimate, official], axis=1).rename_axis('team_id').reset_index()
    has_official = df['def_rating_official'].notna()
    df['def_rating'] = df['def_rating_official'].where(has_official, df['def_rating_estimate'])
    df['def_rating_source'] = has_official.map({True: 'official', False: 'box score estimate'})
    df.insert(0, 'season', season)

    if has_official.any() and not has_official.all():
        print(f"  WARNING {season}: official rating missing for {(~has_official).sum()} teams")
    best = df.loc[df['def_rating'].idxmin()]
    print(f"{season}: {len(df)} teams, {df['def_rating_source'].iloc[0]}, best defense: team {best['team_id']} "
          f"({best['def_rating']})")
    return df[['season', 'team_id', 'def_rating', 'def_rating_source', 'def_rating_official', 'def_rating_estimate']]


def main():
    seasons = completed_seasons(FIRST_SEASON_START_YEAR)
    print(f"Fetching defensive ratings for {len(seasons)} seasons: {seasons[0]} to {seasons[-1]}")

    results = []
    for season in seasons:
        results.append(get_team_defense(season))
        time.sleep(SECONDS_BETWEEN_CALLS)

    save_csv(pd.concat(results, ignore_index=True), OUTPUT_FILE)


if __name__ == "__main__":
    main()
