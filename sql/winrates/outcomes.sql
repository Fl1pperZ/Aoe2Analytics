CREATE VIEW outcomes AS
SELECT
    match_id,
    map,
    elo,
    p1_civ AS civilization,
    CASE WHEN winner = 0 THEN 1 ELSE 0 END AS won
FROM matches
WHERE p1_civ <> p2_civ
    AND winner IN (0, 1)

UNION ALL

SELECT
    match_id,
    map,
    elo,
    p2_civ AS civilization,
    CASE WHEN winner = 1 THEN 1 ELSE 0 END AS won
FROM matches
WHERE p1_civ <> p2_civ
    AND winner IN (0, 1);
