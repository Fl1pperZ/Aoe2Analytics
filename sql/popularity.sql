WITH participations AS (
    SELECT p1_civ AS civilization
    FROM matches

    UNION ALL

    SELECT p2_civ AS civilization
    FROM matches
),
counts AS (
    SELECT
        civilization,
        COUNT(*) AS count
    FROM participations
    GROUP BY civilization
)
SELECT
    civilization,
    count,
    1.0 * count / SUM(count) OVER () AS share
FROM counts
ORDER BY count DESC, civilization;
