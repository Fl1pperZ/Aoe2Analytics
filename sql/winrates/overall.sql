SELECT
    civilization,
    SUM(won) AS wins,
    COUNT(*) AS matches,
    1.0 * SUM(won) / COUNT(*) AS win_rate
FROM outcomes
GROUP BY civilization
ORDER BY civilization;
