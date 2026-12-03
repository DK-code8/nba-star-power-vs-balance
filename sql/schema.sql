-- Base tables, loaded from the CSVs in data/ by build_database.py.
-- Derived tables (scoring ranks, team features) are built from these in features.sql.

DROP TABLE IF EXISTS top_scorer_games;
DROP TABLE IF EXISTS team_season_margins;
DROP TABLE IF EXISTS player_games;
DROP TABLE IF EXISTS team_games;
DROP TABLE IF EXISTS snapshot_team_features;
DROP TABLE IF EXISTS snapshot_player_stats;
DROP TABLE IF EXISTS snapshot_lengths;
DROP TABLE IF EXISTS snapshot_player_team;
DROP TABLE IF EXISTS snapshot_team_stats;
DROP TABLE IF EXISTS team_season_features;
DROP TABLE IF EXISTS player_season_stats;
DROP TABLE IF EXISTS season_lengths;
DROP TABLE IF EXISTS player_team_seasons;
DROP TABLE IF EXISTS team_season_defense;
DROP TABLE IF EXISTS team_season_results;
DROP TABLE IF EXISTS players;
DROP TABLE IF EXISTS teams;

-- One row per franchise; team_name is its most recent name (e.g. Seattle SuperSonics -> Oklahoma City Thunder)
CREATE TABLE teams (
    team_id     INTEGER PRIMARY KEY,
    team_name   TEXT NOT NULL
);

-- One row per player; player_name is the most recent name used
CREATE TABLE players (
    player_id   INTEGER PRIMARY KEY,
    player_name TEXT NOT NULL
);

-- One row per team per season (source: fetch_team_results.py)
CREATE TABLE team_season_results (
    season                  TEXT    NOT NULL,   -- 'YYYY-YY'
    team_id                 INTEGER NOT NULL REFERENCES teams (team_id),
    team_name               TEXT    NOT NULL,   -- name in that season
    conference              TEXT,
    conf_seed               INTEGER,
    wins                    INTEGER NOT NULL,
    losses                  INTEGER NOT NULL,
    win_pct                 REAL    NOT NULL,
    playoff_wins            INTEGER NOT NULL,
    playoff_losses          INTEGER NOT NULL,
    playoff_round_reached   INTEGER NOT NULL,   -- 0 = missed playoffs, 1-4 = First Round .. NBA Finals
    playoff_rounds_won      INTEGER NOT NULL,   -- series won, 4 = champion
    made_playoffs           INTEGER NOT NULL,   -- 0/1
    champion                INTEGER NOT NULL,   -- 0/1
    playoff_result          TEXT    NOT NULL,
    PRIMARY KEY (season, team_id)
);

-- One row per team per season (source: fetch_team_defense.py)
CREATE TABLE team_season_defense (
    season      TEXT    NOT NULL,
    team_id     INTEGER NOT NULL REFERENCES teams (team_id),
    def_rating  REAL    NOT NULL,   -- points allowed per 100 possessions, regular season (lower = better)
    def_rating_source   TEXT NOT NULL,  -- 'official' (1996-97 on) or 'box score estimate' (earlier)
    def_rating_official REAL,           -- stats.nba.com's rating; NULL before 1996-97
    def_rating_estimate REAL NOT NULL,  -- computed from team box scores, every season
    PRIMARY KEY (season, team_id)
);

-- One row per player per team per season - regular season only (source: fetch_player_stats.py).
-- A player traded mid-season has one row per team.
CREATE TABLE player_team_seasons (
    season              TEXT    NOT NULL,
    player_id           INTEGER NOT NULL REFERENCES players (player_id),
    team_id             INTEGER NOT NULL REFERENCES teams (team_id),
    team_abbreviation   TEXT,
    games_played        INTEGER NOT NULL,
    points              INTEGER NOT NULL,
    ppg                 REAL    NOT NULL,       -- points per game for this team
    PRIMARY KEY (season, player_id, team_id)
);

-- Early-season snapshots (source: fetch_snapshots.py): every season cut at the same share of its
-- schedule that the current season has played. Includes the current, unfinished season.
CREATE TABLE snapshot_team_stats (
    season          TEXT    NOT NULL,
    snapshot_date   TEXT    NOT NULL,   -- last game date included
    team_id         INTEGER NOT NULL REFERENCES teams (team_id),
    team_name       TEXT    NOT NULL,
    games           INTEGER NOT NULL,
    wins            INTEGER NOT NULL,
    losses          INTEGER NOT NULL,
    win_pct         REAL    NOT NULL,
    def_rating      REAL    NOT NULL,   -- up to the snapshot date
    PRIMARY KEY (season, team_id)
);

CREATE TABLE snapshot_player_team (
    season          TEXT    NOT NULL,
    player_id       INTEGER NOT NULL,   -- current-season rookies aren't in players, so no foreign key
    player_name     TEXT    NOT NULL,
    team_id         INTEGER NOT NULL REFERENCES teams (team_id),
    games_played    INTEGER NOT NULL,
    points          INTEGER NOT NULL,
    ppg             REAL    NOT NULL,
    PRIMARY KEY (season, player_id, team_id)
);

-- Game-by-game data for the star-absence analysis (source: fetch_game_logs.py). Regular season only.
CREATE TABLE team_games (
    season          TEXT    NOT NULL,
    game_id         TEXT    NOT NULL,
    game_date       TEXT    NOT NULL,
    team_id         INTEGER NOT NULL REFERENCES teams (team_id),
    opponent_id     INTEGER NOT NULL REFERENCES teams (team_id),
    home            INTEGER NOT NULL,   -- 1 = home game
    won             INTEGER NOT NULL,
    points          INTEGER NOT NULL,
    opp_points      INTEGER NOT NULL,
    margin          INTEGER NOT NULL,   -- points - opp_points
    PRIMARY KEY (season, game_id, team_id)
);

-- One row per player per game played (minutes > 0)
CREATE TABLE player_games (
    season          TEXT    NOT NULL,
    game_id         TEXT    NOT NULL,
    team_id         INTEGER NOT NULL REFERENCES teams (team_id),
    player_id       INTEGER NOT NULL,
    minutes         REAL    NOT NULL,
    points          INTEGER NOT NULL,
    PRIMARY KEY (season, game_id, player_id)
);
