-- Early-season features: the same rules as features.sql, applied to the snapshot tables
-- (every season cut at the same share of its schedule the current season has played - see fetch_snapshots.py).
--
--   * Games threshold = 60% of the most games any team had played at the snapshot, rounded up.
--   * Elite scorer, z-scores, roster, spread and talent: as in features.sql.
--   * Final outcomes (champion, playoff series, success score) are joined from team_season_results,
--     so they're NULL for the current, unfinished season - those are what the models predict.

DROP TABLE IF EXISTS snapshot_team_features;
DROP TABLE IF EXISTS snapshot_player_stats;
DROP TABLE IF EXISTS snapshot_lengths;

CREATE TABLE snapshot_lengths AS
SELECT
    season,
    MIN(snapshot_date)                          AS snapshot_date,
    MAX(games)                                  AS snapshot_games,
    CAST(CEIL(0.6 * MAX(games)) AS INTEGER)     AS min_games
FROM snapshot_team_stats
GROUP BY season;

CREATE TABLE snapshot_player_stats AS
WITH totals AS (
    SELECT season, player_id, MAX(player_name) AS player_name,
           SUM(games_played) AS games_played, SUM(points) AS points
    FROM snapshot_player_team
    GROUP BY season, player_id
),
players AS (
    SELECT t.*, 1.0 * t.points / t.games_played AS ppg_exact, t.games_played >= s.min_games AS qualified
    FROM totals t
    JOIN snapshot_lengths s USING (season)
),
season_scoring AS (
    SELECT season,
           AVG(ppg_exact)                                                       AS mean_ppg,
           SQRT(AVG(ppg_exact * ppg_exact) - AVG(ppg_exact) * AVG(ppg_exact))   AS sd_ppg
    FROM players
    WHERE qualified
    GROUP BY season
)
SELECT
    p.season, p.player_id, p.player_name, p.games_played, p.points,
    ROUND(p.ppg_exact, 2)                       AS ppg,
    p.qualified,
    CASE WHEN p.qualified THEN
        RANK() OVER (PARTITION BY p.season, p.qualified ORDER BY p.ppg_exact DESC)
    END                                         AS league_rank_ppg,
    CASE WHEN p.qualified THEN
        ROUND((p.ppg_exact - ss.mean_ppg) / ss.sd_ppg, 3)
    END                                         AS ppg_z
FROM players p
JOIN season_scoring ss USING (season);

CREATE TABLE snapshot_team_features AS
WITH roster AS (
    SELECT
        spt.season, spt.team_id, spt.player_id, spt.player_name,
        spt.ppg                 AS team_ppg,
        ps.league_rank_ppg,
        ps.ppg_z,
        ROW_NUMBER() OVER (PARTITION BY spt.season, spt.team_id ORDER BY spt.ppg DESC) AS team_scoring_rank
    FROM snapshot_player_team spt
    JOIN snapshot_lengths s       USING (season)
    JOIN snapshot_player_stats ps USING (season, player_id)
    WHERE spt.games_played >= s.min_games
),
roster_features AS (
    SELECT
        season, team_id,
        COUNT(*)                                        AS roster_size,
        COALESCE(SUM(league_rank_ppg <= 10), 0)         AS count_top10_scorers,
        MAX(ppg_z)                                      AS top_scorer_league_z,
        MAX(team_ppg)                                   AS top_scorer_ppg,
        ROUND(SUM(CASE WHEN team_scoring_rank <= 5 THEN team_ppg END), 2) AS top5_total_ppg,
        ROUND(SQRT(MAX(
            AVG(CASE WHEN team_scoring_rank <= 5 THEN team_ppg * team_ppg END)
            - AVG(CASE WHEN team_scoring_rank <= 5 THEN team_ppg END)
            * AVG(CASE WHEN team_scoring_rank <= 5 THEN team_ppg END), 0)), 3) AS scoring_std_dev_top5
    FROM roster
    GROUP BY season, team_id
),
top_scorer AS (     -- the team's leading scorer, for display
    SELECT season, team_id, player_name AS top_scorer_name
    FROM roster
    WHERE team_scoring_rank = 1
)
SELECT
    t.season,
    t.snapshot_date,
    t.team_id,
    t.team_name,
    t.games,
    t.wins,
    t.losses,
    t.win_pct,
    t.def_rating,
    COALESCE(f.roster_size, 0)          AS roster_size,
    COALESCE(f.count_top10_scorers, 0)  AS count_top10_scorers,
    f.top_scorer_league_z,
    ts.top_scorer_name,
    f.top_scorer_ppg,
    f.top5_total_ppg,
    f.scoring_std_dev_top5,
    -- final outcomes (NULL for the current season)
    r.win_pct                           AS final_win_pct,
    r.playoff_rounds_won                AS final_playoff_rounds_won,
    r.champion                          AS final_champion,
    ROUND(r.win_pct + 0.15 * MIN(r.playoff_rounds_won, 3) + 0.30 * r.champion, 3) AS final_success_score
FROM snapshot_team_stats t
LEFT JOIN roster_features f        USING (season, team_id)
LEFT JOIN top_scorer ts            USING (season, team_id)
LEFT JOIN team_season_results r    USING (season, team_id)
ORDER BY t.season, t.win_pct DESC;
