-- Derived tables for the analysis, built from the base tables in schema.sql.
--
-- Rules (see PROJECT_PLAN.md, sections 2-3):
--   * Games threshold = 60% of the season's games, rounded up: 50 in an 82-game season,
--     scaled down for the shortened seasons (1998-99, 2011-12, 2019-20, 2020-21).
--   * "Elite scorer": top 5 / 10 / 15 in league-wide PPG (combined across teams if traded),
--     among players who reached the games threshold for the season.
--   * Alternative star definitions (robustness): PPG z-score within the season among qualified
--     players; a "z2 star" scores 2+ standard deviations above that season's average (9-21 per season),
--     and top_scorer_league_z is the roster's best z-score (continuous, no cutoff).
--   * "On the roster": reached the games threshold for that team.
--   * Scoring balance: standard deviation (population) of team PPG among the team's
--     top 5 (and top 6) roster scorers - low = balanced, high = one player carrying the team.
--   * Total talent: combined team PPG of the top 5 roster scorers (control variable).
--   * Defense: defensive rating, points allowed per 100 possessions (control variable, lower = better).
--     Official from 1996-97, estimated from team box scores before that (see fetch_team_defense.py).
--   * Season Success Score = win% + 0.15 per series won in rounds 1-3 + 0.30 for winning the Finals.

DROP TABLE IF EXISTS team_season_features;
DROP TABLE IF EXISTS player_season_stats;
DROP TABLE IF EXISTS season_lengths;

-- Regular-season length and games threshold per season.
-- MAX because in 2019-20 teams played different numbers of games (64-75).
CREATE TABLE season_lengths AS
SELECT
    season,
    MAX(wins + losses)                          AS season_games,
    CAST(CEIL(0.6 * MAX(wins + losses)) AS INTEGER) AS min_games
FROM team_season_results
GROUP BY season;

-- League-wide scoring per player per season, combined across teams
CREATE TABLE player_season_stats AS
WITH totals AS (
    SELECT
        season,
        player_id,
        COUNT(*)            AS teams_played_for,
        SUM(games_played)   AS games_played,
        SUM(points)         AS points
    FROM player_team_seasons
    GROUP BY season, player_id
),
players AS (
    SELECT
        t.*,
        1.0 * t.points / t.games_played     AS ppg_exact,
        t.games_played >= s.min_games       AS qualified
    FROM totals t
    JOIN season_lengths s USING (season)
),
season_scoring AS (     -- mean and population std dev of PPG among qualified players
    SELECT
        season,
        AVG(ppg_exact)                                                  AS mean_ppg,
        SQRT(AVG(ppg_exact * ppg_exact) - AVG(ppg_exact) * AVG(ppg_exact)) AS sd_ppg
    FROM players
    WHERE qualified
    GROUP BY season
)
SELECT
    p.season,
    p.player_id,
    p.teams_played_for,
    p.games_played,
    p.points,
    ROUND(p.ppg_exact, 2)                       AS ppg,
    p.qualified,
    CASE WHEN p.qualified THEN
        RANK() OVER (PARTITION BY p.season, p.qualified ORDER BY p.ppg_exact DESC)
    END                                         AS league_rank_ppg,  -- NULL if not qualified
    CASE WHEN p.qualified THEN
        ROUND((p.ppg_exact - ss.mean_ppg) / ss.sd_ppg, 3)
    END                                         AS ppg_z             -- NULL if not qualified
FROM players p
JOIN season_scoring ss USING (season);

-- One row per team per season: the features + outcome used in the models
CREATE TABLE team_season_features AS
WITH roster AS (
    SELECT
        pts.season,
        pts.team_id,
        pts.player_id,
        pts.ppg                 AS team_ppg,
        ps.league_rank_ppg,
        ps.ppg_z,
        ROW_NUMBER() OVER (PARTITION BY pts.season, pts.team_id ORDER BY pts.ppg DESC) AS team_scoring_rank
    FROM player_team_seasons pts
    JOIN season_lengths s       USING (season)
    JOIN player_season_stats ps USING (season, player_id)
    WHERE pts.games_played >= s.min_games
),
roster_features AS (
    SELECT
        season,
        team_id,
        COUNT(*)                                        AS roster_size,
        COALESCE(SUM(league_rank_ppg <= 5), 0)          AS count_top5_scorers,
        COALESCE(SUM(league_rank_ppg <= 10), 0)         AS count_top10_scorers,
        COALESCE(SUM(league_rank_ppg <= 15), 0)         AS count_top15_scorers,
        COALESCE(SUM(ppg_z >= 2), 0)                    AS count_z2_stars,
        MAX(ppg_z)                                      AS top_scorer_league_z,
        MAX(team_ppg)                                   AS top_scorer_ppg,
        -- total scoring talent: the control that separates "how much scoring" from "how it's spread"
        ROUND(SUM(CASE WHEN team_scoring_rank <= 5 THEN team_ppg END), 2) AS top5_total_ppg,
        -- population std dev = sqrt(mean(x^2) - mean(x)^2); MAX(.., 0) guards tiny negative rounding errors
        ROUND(SQRT(MAX(
            AVG(CASE WHEN team_scoring_rank <= 5 THEN team_ppg * team_ppg END)
            - AVG(CASE WHEN team_scoring_rank <= 5 THEN team_ppg END)
            * AVG(CASE WHEN team_scoring_rank <= 5 THEN team_ppg END), 0)), 3) AS scoring_std_dev_top5,
        ROUND(SQRT(MAX(
            AVG(CASE WHEN team_scoring_rank <= 6 THEN team_ppg * team_ppg END)
            - AVG(CASE WHEN team_scoring_rank <= 6 THEN team_ppg END)
            * AVG(CASE WHEN team_scoring_rank <= 6 THEN team_ppg END), 0)), 3) AS scoring_std_dev_top6
    FROM roster
    GROUP BY season, team_id
)
SELECT
    r.season,
    r.team_id,
    r.team_name,
    r.conference,
    r.wins,
    r.losses,
    r.win_pct,
    r.playoff_result,
    r.playoff_rounds_won,
    r.champion,
    COALESCE(f.roster_size, 0)          AS roster_size,
    COALESCE(f.count_top5_scorers, 0)   AS count_top5_scorers,
    COALESCE(f.count_top10_scorers, 0)  AS count_top10_scorers,
    COALESCE(f.count_top15_scorers, 0)  AS count_top15_scorers,
    COALESCE(f.count_z2_stars, 0)       AS count_z2_stars,
    f.top_scorer_league_z,
    f.top_scorer_ppg,
    f.top5_total_ppg,
    f.scoring_std_dev_top5,
    f.scoring_std_dev_top6,
    d.def_rating,
    d.def_rating_source,
    d.def_rating_estimate,
    ROUND(
        r.win_pct
        + 0.15 * MIN(r.playoff_rounds_won, 3)
        + 0.30 * r.champion
    , 3)                                AS season_success_score
FROM team_season_results r
LEFT JOIN roster_features f USING (season, team_id)
LEFT JOIN team_season_defense d USING (season, team_id)
ORDER BY r.season, season_success_score DESC;
