CREATE VIEW duration_statistics AS
WITH valid AS (
    SELECT
        matches.map,
        elo_groups.group_id AS elo_group,
        matches.duration / 60.0 AS minutes
    FROM matches
    JOIN elo_groups
        ON matches.elo >= elo_groups.lower_bound
        AND matches.elo < elo_groups.upper_bound
    WHERE matches.duration > 0
),
samples AS (
    SELECT 'overall' AS scope, NULL AS map, NULL AS elo_group, minutes
    FROM valid
    UNION ALL
    SELECT 'map', map, NULL, minutes FROM valid
    UNION ALL
    SELECT 'elo', NULL, elo_group, minutes FROM valid
    UNION ALL
    SELECT 'map_and_elo', map, elo_group, minutes FROM valid
),
ranked AS (
    SELECT
        scope,
        map,
        elo_group,
        minutes,
        ROW_NUMBER() OVER (
            PARTITION BY scope, map, elo_group ORDER BY minutes
        ) AS position,
        COUNT(*) OVER (PARTITION BY scope, map, elo_group) AS matches
    FROM samples
)
SELECT
    scope,
    map,
    elo_group,
    MAX(matches) AS matches,
    AVG(minutes) AS mean_minutes,
    AVG(
        CASE
            WHEN position IN ((matches + 1) / 2, (matches + 2) / 2)
                THEN minutes
        END
    ) AS median_minutes
FROM ranked
GROUP BY scope, map, elo_group
