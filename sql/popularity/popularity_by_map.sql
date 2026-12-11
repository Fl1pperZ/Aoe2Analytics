WITH participations AS (
    SELECT
        map,
        p1_civ AS civilization
    FROM matches

    UNION ALL

    SELECT
        map,
        p2_civ AS civilization
    FROM matches
),
counts AS (
    SELECT
        map,
        civilization,
        COUNT(*) AS count
    FROM participations
    GROUP BY map, civilization
)
SELECT
    map,
    civilization,
    count,
    1.0 * count / SUM(count) OVER (
        PARTITION BY map
    ) AS share
FROM counts
ORDER BY map, count DESC, civilization;
