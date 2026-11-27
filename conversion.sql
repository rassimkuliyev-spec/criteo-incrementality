SELECT treatment,
       COUNT(*) AS users,
       SUM(conversion) AS conversions,
       100.0 * SUM(conversion) / COUNT(*) AS conversion_pct
FROM criteo
GROUP BY treatment
ORDER BY treatment;
