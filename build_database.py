"""
Builds the SQLite database data/nba.db from the CSVs made by the fetch scripts:
  1. creates the base tables (sql/schema.sql) and loads the CSVs into them
  2. builds the derived tables - scoring ranks and team features (sql/features.sql)
  3. builds the same features for the early-season snapshots (sql/snapshot_features.sql)
  4. builds the game-by-game star-absence table (sql/absence_features.sql)

Safe to re-run: every run rebuilds the database from scratch.
Run the fetch scripts first:  fetch_team_results.py, fetch_player_stats.py, fetch_team_defense.py,
fetch_snapshots.py, fetch_game_logs.py
"""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).parent
DATA_DIR = PROJECT_DIR / "data"
SQL_DIR = PROJECT_DIR / "sql"
DB_FILE = DATA_DIR / "nba.db"


def input_csv(name: str) -> Path:
    """
    data/<name>.csv. The fetch scripts save to data/<name>_<timestamp>.csv instead when the
    usual file is locked (open in Excel) - warn if one of those exists so it isn't silently ignored.
    """
    path = DATA_DIR / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found - run the fetch scripts first")
    fallbacks = sorted(DATA_DIR.glob(f"{name}_*.csv"))
    if fallbacks:
        print(f"WARNING: also found {fallbacks[-1].name} - if that's the latest download, "
              f"close Excel and rename it to {path.name}")
    return path


def latest_names(df: pd.DataFrame, id_col: str, name_col: str) -> pd.DataFrame:
    """One row per id with the name from its most recent season."""
    return df.sort_values('season').groupby(id_col, as_index=False)[name_col].last()


def main():
    team_file, player_file = input_csv("team_season_results"), input_csv("player_team_seasons")
    defense_file = input_csv("team_season_defense")
    snapshot_team_file, snapshot_player_file = input_csv("snapshot_team_stats"), input_csv("snapshot_player_team")
    print(f"Loading {team_file.name}, {player_file.name}, {defense_file.name}, "
          f"{snapshot_team_file.name} and {snapshot_player_file.name}")
    team_results = pd.read_csv(team_file)
    player_teams = pd.read_csv(player_file)
    team_defense = pd.read_csv(defense_file)
    snapshot_teams = pd.read_csv(snapshot_team_file)
    snapshot_players = pd.read_csv(snapshot_player_file)
    team_games_file, player_games_file = input_csv("team_games"), input_csv("player_games")
    print(f"Loading {team_games_file.name} and {player_games_file.name}")
    team_games = pd.read_csv(team_games_file, dtype={'game_id': str})
    player_games = pd.read_csv(player_games_file, dtype={'game_id': str})

    with closing(sqlite3.connect(DB_FILE)) as conn:
        conn.executescript((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))

        latest_names(team_results, 'team_id', 'team_name').to_sql('teams', conn, if_exists='append', index=False)
        latest_names(player_teams, 'player_id', 'player_name').to_sql('players', conn, if_exists='append', index=False)
        team_results.to_sql('team_season_results', conn, if_exists='append', index=False)
        team_defense.to_sql('team_season_defense', conn, if_exists='append', index=False)
        player_teams.drop(columns='player_name').to_sql('player_team_seasons', conn, if_exists='append', index=False)

        snapshot_teams.to_sql('snapshot_team_stats', conn, if_exists='append', index=False)
        snapshot_players.to_sql('snapshot_player_team', conn, if_exists='append', index=False)
        team_games.to_sql('team_games', conn, if_exists='append', index=False)
        player_games.to_sql('player_games', conn, if_exists='append', index=False)

        conn.executescript((SQL_DIR / "features.sql").read_text(encoding="utf-8"))
        conn.executescript((SQL_DIR / "snapshot_features.sql").read_text(encoding="utf-8"))
        conn.executescript((SQL_DIR / "absence_features.sql").read_text(encoding="utf-8"))
        conn.commit()

        print(f"\nBuilt {DB_FILE}")
        for table in ['teams', 'players', 'team_season_results', 'team_season_defense', 'player_team_seasons',
                      'season_lengths', 'player_season_stats', 'team_season_features',
                      'snapshot_team_stats', 'snapshot_player_team', 'snapshot_team_features',
                      'team_games', 'player_games', 'top_scorer_games']:
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"  {table:<22} {count:>7} rows")


if __name__ == "__main__":
    main()
