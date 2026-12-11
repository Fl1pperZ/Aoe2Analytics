SELECT elo_group, matches, mean_minutes, median_minutes
FROM duration_statistics
WHERE scope = 'elo'
