SELECT channel, 
Count(*) AS resolved_tickets
FROM incidents
Where status ="resolved"
Group By category;