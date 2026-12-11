WITH participations AS (
    SELECT
        elo,
        p1_civ AS civilization
    FROM matches

    UNION ALL

    SELECT
        elo,
        p2_civ AS civilization
    FROM matches
),
counts AS (
    SELECT
        elo_groups.group_id AS elo_group,
        participations.civilization,
        COUNT(*) AS count
    FROM participations
    LEFT JOIN elo_groups
        ON participations.elo >= elo_groups.lower_bound
        AND participations.elo < elo_groups.upper_bound
    GROUP BY
        elo_groups.group_id,
        participations.civilization
)
SELECT
    elo_group,
    civilization,
    count,
    1.0 * count / SUM(count) OVER (
        PARTITION BY elo_group
    ) AS share
FROM counts
ORDER BY elo_group, count DESC, civilization;
