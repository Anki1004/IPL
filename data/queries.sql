-- ============================================================
-- IPL Analytics Dashboard — SQL Queries
-- Author: Ankit Gupta
-- Dataset: IPL ball-by-ball data, 2008–2026 (1,193 matches)
-- Notes: Run on the cleaned CSV. Works in any SQL engine
--        (PostgreSQL / MySQL / SQLite / DuckDB) and translates
--        directly to Power BI DAX where needed.
-- ============================================================


-- ============================================================
-- PAGE 1 — TOURNAMENT OVERVIEW
-- ============================================================

-- Q1. How has the league grown? Matches played per season.
SELECT  year,
        COUNT(DISTINCT match_id) AS matches_played
FROM    ipl
GROUP BY year
ORDER BY year;


-- Q2. Has T20 batting gotten more aggressive?
--     Avg first-innings total per season.
SELECT  year,
        ROUND(AVG(team_total), 1) AS avg_first_innings
FROM   (
    SELECT match_id, year, SUM(runs_total) AS team_total
    FROM   ipl
    WHERE  innings = 1
    GROUP BY match_id, year
) t
GROUP BY year
ORDER BY year;


-- Q3. Six-hitting trend — proves the "aggression" thesis.
SELECT  year,
        COUNT(*) AS total_sixes
FROM    ipl
WHERE   runs_batter = 6
GROUP BY year
ORDER BY year;


-- ============================================================
-- PAGE 2 — TEAM PERFORMANCE
-- ============================================================

-- Q4. All-time team win % (qualifies the contenders).
WITH played AS (
    SELECT batting_team AS team, COUNT(DISTINCT match_id) AS matches
    FROM   ipl
    GROUP BY batting_team
),
won AS (
    SELECT match_won_by AS team, COUNT(DISTINCT match_id) AS wins
    FROM   ipl
    GROUP BY match_won_by
)
SELECT  p.team,
        p.matches,
        COALESCE(w.wins, 0) AS wins,
        ROUND(COALESCE(w.wins, 0) * 100.0 / p.matches, 1) AS win_pct
FROM    played p
LEFT JOIN won w ON p.team = w.team
WHERE   p.matches >= 50
ORDER BY win_pct DESC;


-- Q5. Head-to-head matrix (use as a heatmap in Power BI).
SELECT  toss_winner   AS team_a,   -- proxy for one of the teams
        match_won_by  AS winner,
        COUNT(DISTINCT match_id) AS matches
FROM    ipl
GROUP BY toss_winner, match_won_by;


-- Q6. Season champions (final winner per season).
SELECT  season,
        match_won_by AS champion
FROM   (
    SELECT season, match_id, match_won_by, date,
           ROW_NUMBER() OVER (PARTITION BY season ORDER BY date DESC) AS rn
    FROM   ipl
    WHERE  stage = 'Final'   -- adjust if column values differ
       OR  UPPER(match_number) LIKE '%FINAL%'
    GROUP BY season, match_id, match_won_by, date
) t
WHERE  rn = 1
ORDER BY season;


-- ============================================================
-- PAGE 3 — PLAYER SPOTLIGHT
-- ============================================================

-- Q7. Top 10 run scorers (all time).
SELECT  batter,
        SUM(runs_batter)                        AS total_runs,
        COUNT(*)                                AS balls_faced,
        ROUND(SUM(runs_batter) * 100.0 / COUNT(*), 1) AS strike_rate
FROM    ipl
WHERE   valid_ball = 1
GROUP BY batter
ORDER BY total_runs DESC
LIMIT 10;


-- Q8. Top 10 wicket-takers (run-outs excluded — they're not bowler credit).
SELECT  bowler,
        COUNT(*) AS wickets
FROM    ipl
WHERE   wicket_kind IS NOT NULL
  AND   wicket_kind <> 'run out'
GROUP BY bowler
ORDER BY wickets DESC
LIMIT 10;


-- Q9. Best bowling economy (min 1000 balls bowled).
SELECT  bowler,
        SUM(runs_bowler) * 6.0 / NULLIF(SUM(valid_ball), 0) AS economy,
        SUM(valid_ball) / 6 AS overs_bowled
FROM    ipl
GROUP BY bowler
HAVING  SUM(valid_ball) >= 1000
ORDER BY economy ASC
LIMIT 10;


-- Q10. Most "Player of the Match" awards.
SELECT  player_of_match AS player,
        COUNT(DISTINCT match_id) AS awards
FROM    ipl
WHERE   player_of_match IS NOT NULL
GROUP BY player_of_match
ORDER BY awards DESC
LIMIT 10;


-- ============================================================
-- PAGE 4 — TOSS & VENUE ANALYSIS
-- ============================================================

-- Q11. The big myth-buster: does toss decide the match?
WITH match_lvl AS (
    SELECT DISTINCT match_id, toss_winner, match_won_by
    FROM ipl
)
SELECT  COUNT(*) AS total_matches,
        SUM(CASE WHEN toss_winner = match_won_by THEN 1 ELSE 0 END) AS toss_winner_won,
        ROUND(
            SUM(CASE WHEN toss_winner = match_won_by THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
            2
        ) AS toss_to_win_pct
FROM    match_lvl;


-- Q12. Bat-first vs field-first — what works better?
WITH match_lvl AS (
    SELECT DISTINCT match_id, toss_decision, toss_winner, match_won_by
    FROM ipl
)
SELECT  toss_decision,
        COUNT(*) AS matches,
        SUM(CASE WHEN toss_winner = match_won_by THEN 1 ELSE 0 END) AS toss_winner_won,
        ROUND(SUM(CASE WHEN toss_winner = match_won_by THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS win_pct
FROM    match_lvl
GROUP BY toss_decision;


-- Q13. Highest-scoring venues.
SELECT  venue,
        ROUND(AVG(team_total), 1) AS avg_innings_score,
        COUNT(DISTINCT match_id) AS matches_hosted
FROM   (
    SELECT match_id, venue, innings, SUM(runs_total) AS team_total
    FROM   ipl
    GROUP BY match_id, venue, innings
) t
GROUP BY venue
HAVING  COUNT(DISTINCT match_id) >= 20
ORDER BY avg_innings_score DESC
LIMIT 10;


-- Q14. Venues most loyal to "field first" choice — interesting overlay
--      vs a venue's actual chasing win-rate.
WITH match_lvl AS (
    SELECT DISTINCT match_id, venue, toss_decision
    FROM ipl
)
SELECT  venue,
        COUNT(*) AS matches,
        ROUND(SUM(CASE WHEN toss_decision = 'field' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS field_first_pct
FROM    match_lvl
GROUP BY venue
HAVING  COUNT(*) >= 20
ORDER BY field_first_pct DESC;


-- Q15. City-level hosting view (for the India map visual in Power BI).
SELECT  city,
        COUNT(DISTINCT match_id) AS matches_hosted
FROM    ipl
GROUP BY city
ORDER BY matches_hosted DESC;
