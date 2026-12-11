SELECT
    elo_groups.group_id AS elo_group,
    outcomes.civilization,
    SUM(outcomes.won) AS wins,
    COUNT(*) AS matches,
    1.0 * SUM(outcomes.won) / COUNT(*) AS win_rate
FROM outcomes
JOIN elo_groups
    ON outcomes.elo >= elo_groups.lower_bound
    AND outcomes.elo < elo_groups.upper_bound
GROUP BY elo_groups.group_id, outcomes.civilization
ORDER BY elo_groups.group_id, outcomes.civilization;
