-- Star-absence data (notebook 06): every regular-season game of every team-season, with whether the
-- team's top scorer played. Built from team_games and player_games (fetch_game_logs.py) plus the
-- roster rules in features.sql.
--
-- Rules:
--   * Top scorer = the roster player (60%+ of games for the team) with the highest PPG for the team.
--   * Players who played for more than one team that season are left out: their "missed" games
--     would include games before a trade or after it.
--   * Games before the top scorer's first appearance for the team are left out (a late signing
--     isn't an absence).
--   * Opponent strength = the opponent's average point margin over the whole season.
--   * games_from_end counts down to the team's last game (1 = last game), so the end of the season,
--     when teams rest stars and tank, can be left out in the analysis.

DROP TABLE IF EXISTS top_scorer_games;
DROP TABLE IF EXISTS team_season_margins;

CREATE TABLE team_season_margins AS
SELECT season, team_id, AVG(margin) AS avg_margin, COUNT(*) AS games
FROM team_games
GROUP BY season, team_id;

CREATE TABLE top_scorer_games AS
WITH roster AS (
    SELECT
        pts.season,
        pts.team_id,
        pts.player_id,
        pts.ppg,
        ps.league_rank_ppg,
        ps.ppg_z,
        ps.teams_played_for,
        ROW_NUMBER() OVER (PARTITION BY pts.season, pts.team_id ORDER BY pts.ppg DESC) AS team_scoring_rank
    FROM player_team_seasons pts
    JOIN season_lengths s       USING (season)
    JOIN player_season_stats ps USING (season, player_id)
    WHERE pts.games_played >= s.min_games
),
top_scorers AS (
    SELECT * FROM roster WHERE team_scoring_rank = 1 AND teams_played_for = 1
),
first_game AS (     -- the top scorer's first game for the team that season
    SELECT ts.season, ts.team_id, MIN(tg.game_date) AS first_game_date
    FROM top_scorers ts
    JOIN player_games pg ON pg.season = ts.season AND pg.player_id = ts.player_id AND pg.team_id = ts.team_id
    JOIN team_games tg   ON tg.season = pg.season AND tg.game_id = pg.game_id AND tg.team_id = pg.team_id
    GROUP BY ts.season, ts.team_id
)
SELECT
    g.season,
    g.game_id,
    g.game_date,
    g.team_id,
    g.opponent_id,
    g.home,
    g.won,
    g.margin,
    om.avg_margin                           AS opp_avg_margin,
    ts.player_id                            AS top_scorer_id,
    ts.ppg                                  AS top_scorer_ppg,
    ts.league_rank_ppg                      AS top_scorer_rank,
    ts.ppg_z                                AS top_scorer_ppg_z,
    pg.player_id IS NOT NULL                AS top_scorer_played,
    ROW_NUMBER() OVER (PARTITION BY g.season, g.team_id ORDER BY g.game_date DESC, g.game_id DESC) AS games_from_end
FROM team_games g
JOIN top_scorers ts          ON ts.season = g.season AND ts.team_id = g.team_id
JOIN first_game fg           ON fg.season = g.season AND fg.team_id = g.team_id
LEFT JOIN player_games pg    ON pg.season = g.season AND pg.game_id = g.game_id AND pg.player_id = ts.player_id
JOIN team_season_margins om  ON om.season = g.season AND om.team_id = g.opponent_id
WHERE g.game_date >= fg.first_game_date
ORDER BY g.season, g.team_id, g.game_date;
