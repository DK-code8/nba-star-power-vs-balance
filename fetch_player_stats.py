"""
Pulls regular-season scoring for every player, split by team, for every completed
NBA season from 1996-97 onwards via nba_api (PlayerGameLogs - one call per season).

A player traded mid-season gets one row per team, so the "played 50+ games for the team"
roster rule can be applied per team. League-wide scoring ranks (combined across teams)
are computed later in SQL - see sql/features.sql.

Output: data/player_team_seasons.csv - one row per player per team per season.
"""

import time
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import playergamelogs

from fetch_team_results import FIRST_SEASON_START_YEAR, SECONDS_BETWEEN_CALLS, completed_seasons, fetch, save_csv

OUTPUT_FILE = Path(__file__).parent / "data" / "player_team_seasons.csv"


def get_player_team_stats(season: str) -> pd.DataFrame:
    logs = fetch(
        playergamelogs.PlayerGameLogs,
        season_nullable=season,
        season_type_nullable='Regular Season',
    )
    logs = logs[logs['MIN'] > 0]  # a game only counts as played if the player was on the floor

    # Sanity check - every team plays every game against one other team
    n_teams, n_games = logs['TEAM_ID'].nunique(), logs['GAME_ID'].nunique()
    team_games = logs.groupby('TEAM_ID')['GAME_ID'].nunique()
    if team_games.sum() != 2 * n_games:
        print(f"  WARNING {season}: game counts don't add up ({team_games.sum()} team-games vs {n_games} games)")

    df = logs.groupby(['PLAYER_ID', 'TEAM_ID']).agg(
        player_name=('PLAYER_NAME', 'last'),
        team_abbreviation=('TEAM_ABBREVIATION', 'last'),
        games_played=('GAME_ID', 'nunique'),
        points=('PTS', 'sum'),
    ).reset_index()
    df['ppg'] = (df['points'] / df['games_played']).round(2)
    df.insert(0, 'season', season)
    df = df.rename(columns={'PLAYER_ID': 'player_id', 'TEAM_ID': 'team_id'})

    print(f"{season}: {df['player_id'].nunique()} players, {len(df)} player-team rows, "
          f"{n_teams} teams, {n_games} games")
    return df


def main():
    seasons = completed_seasons(FIRST_SEASON_START_YEAR)
    print(f"Fetching player stats for {len(seasons)} seasons: {seasons[0]} to {seasons[-1]}")

    results = []
    for season in seasons:
        results.append(get_player_team_stats(season))
        time.sleep(SECONDS_BETWEEN_CALLS)

    all_results = pd.concat(results, ignore_index=True).sort_values(
        ['season', 'team_id', 'ppg'], ascending=[True, True, False]
    )
    save_csv(all_results, OUTPUT_FILE)


if __name__ == "__main__":
    main()
