"""
Pulls each team's regular-season defensive rating for every completed NBA season
from 1996-97 onwards via nba_api (LeagueDashTeamStats, Advanced - one call per season).

Defensive rating = points allowed per 100 possessions (lower = better defense).
It's used as a control variable: scoring features only measure offense, and several
champions (e.g. the Spurs) won mainly through defense.

Offensive and net rating are deliberately not pulled: offense largely *is* the scoring
being studied, and net rating is almost the outcome itself - controlling for either would
hide the effect the models are trying to measure.

Output: data/team_season_defense.csv - one row per team per season.
"""

import time
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import leaguedashteamstats

from fetch_team_results import FIRST_SEASON_START_YEAR, SECONDS_BETWEEN_CALLS, completed_seasons, fetch, save_csv

OUTPUT_FILE = Path(__file__).parent / "data" / "team_season_defense.csv"


def get_team_defense(season: str) -> pd.DataFrame:
    stats = fetch(
        leaguedashteamstats.LeagueDashTeamStats,
        season=season,
        season_type_all_star='Regular Season',
        measure_type_detailed_defense='Advanced',
    )
    df = pd.DataFrame({
        'season': season,
        'team_id': stats['TEAM_ID'],
        'def_rating': stats['DEF_RATING'],
    })
    best = stats.loc[stats['DEF_RATING'].idxmin()]
    print(f"{season}: {len(df)} teams, best defense: {best['TEAM_NAME']} ({best['DEF_RATING']})")
    return df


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
