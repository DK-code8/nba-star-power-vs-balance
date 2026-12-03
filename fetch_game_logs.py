"""
Pulls game-by-game data for every completed NBA season from 1983-84 onwards via nba_api,
for the star-absence analysis (notebook 06): how a team does in games its top scorer misses.

Two files, one row per team per game and one row per player per game played:
  data/team_games.csv    - result, home/away, opponent and point margin (LeagueGameFinder, team rows)
  data/player_games.csv  - who played (minutes > 0) and how many points they scored (PlayerGameLogs)

Regular season only. These files are large (~1M player rows), so they aren't committed to git;
run this script to recreate them (~5 min).
"""

import time
from pathlib import Path

import pandas as pd
from nba_api.stats.endpoints import leaguegamefinder, playergamelogs

from fetch_team_results import FIRST_SEASON_START_YEAR, SECONDS_BETWEEN_CALLS, completed_seasons, fetch, save_csv

DATA_DIR = Path(__file__).parent / "data"
TEAM_OUTPUT = DATA_DIR / "team_games.csv"
PLAYER_OUTPUT = DATA_DIR / "player_games.csv"


def get_team_games(season: str) -> pd.DataFrame:
    games = fetch(
        leaguegamefinder.LeagueGameFinder,
        player_or_team_abbreviation='T',
        season_nullable=season,
        season_type_nullable='Regular Season',
        league_id_nullable='00',
    )
    games = games[games['GAME_ID'].str.startswith('002')]  # regular-season games only
    opponents = games[['GAME_ID', 'TEAM_ID', 'PTS']].rename(columns={'TEAM_ID': 'opponent_id', 'PTS': 'opp_points'})
    games = games.merge(opponents, on='GAME_ID')
    games = games[games['TEAM_ID'] != games['opponent_id']]

    df = pd.DataFrame({
        'season': season,
        'game_id': games['GAME_ID'],
        'game_date': games['GAME_DATE'].str[:10],
        'team_id': games['TEAM_ID'],
        'opponent_id': games['opponent_id'],
        'home': games['MATCHUP'].str.contains('vs.').astype(int),  # 'BOS vs. LAL' = home, 'BOS @ LAL' = away
        'won': (games['WL'] == 'W').astype(int),
        'points': games['PTS'],
        'opp_points': games['opp_points'],
    })
    df['margin'] = df['points'] - df['opp_points']

    if (df.groupby('game_id').size() != 2).any() or (df['won'] != (df['margin'] > 0)).any():
        print(f"  WARNING {season}: games don't pair up cleanly or results don't match the scores")
    return df


def get_player_games(season: str) -> pd.DataFrame:
    logs = fetch(playergamelogs.PlayerGameLogs, season_nullable=season, season_type_nullable='Regular Season')
    logs = logs[logs['MIN'] > 0]  # same rule as fetch_player_stats.py: on the floor = played
    return pd.DataFrame({
        'season': season,
        'game_id': logs['GAME_ID'],
        'team_id': logs['TEAM_ID'],
        'player_id': logs['PLAYER_ID'],
        'minutes': logs['MIN'].round(1),
        'points': logs['PTS'],
    })


def main():
    seasons = completed_seasons(FIRST_SEASON_START_YEAR)
    print(f"Fetching game logs for {len(seasons)} seasons: {seasons[0]} to {seasons[-1]}")

    teams, players = [], []
    for season in seasons:
        team = get_team_games(season)
        time.sleep(SECONDS_BETWEEN_CALLS)
        player = get_player_games(season)
        time.sleep(SECONDS_BETWEEN_CALLS)

        missing = set(player['game_id']) ^ set(team['game_id'])
        if missing:
            print(f"  WARNING {season}: {len(missing)} games in only one of the two sources")
        print(f"{season}: {team['game_id'].nunique()} games, {len(player)} player-games")
        teams.append(team)
        players.append(player)

    save_csv(pd.concat(teams, ignore_index=True), TEAM_OUTPUT)
    save_csv(pd.concat(players, ignore_index=True), PLAYER_OUTPUT)


if __name__ == "__main__":
    main()
