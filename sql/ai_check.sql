SELECT channel, 
Count(*) AS resolved_tickets,
Count(csat_score) AS replies,
ROUND(100.0 * COUNT(csat_score) / COUNT(*), 1) AS reply_pct
FROM incidents
Where status ='Resolved'
Group By channel
ORDER BY reply_pct;