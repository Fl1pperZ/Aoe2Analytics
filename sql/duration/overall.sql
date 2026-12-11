SELECT 'all' AS sample, matches, mean_minutes, median_minutes
FROM duration_statistics
WHERE scope = 'overall'
