-- Lesson 1 answers
-- Write ONE query under each question. End every query with a semicolon ;
-- Run all of them:  python scripts/run_sql.py sql/lesson01.sql

-- Q0 example (already done for you)
SELECT incident_id, category, priority
FROM incidents
LIMIT 5;

-- Q1 How many tickets in total?
Select Count(*) from incidents;

-- Q2 10 most recent tickets: id, opened time, category, priority
Select incident_id,opened_at,category,priority 
FROM incidents
Order by opened_at DESC
LIMIT 10;


-- Q3 P1 tickets in Banking Application
Select *
FROM incidents 
Where priority = 'P1' AND category ='Banking Application';


-- Q4 Tickets per status
Select status ,Count (*) as Number_of_tickets 
From incidents 
Group BY status;


-- Q5 Tickets per category, biggest first
Select Category ,Count (*) as Number_of_tickets 
From incidents 
Group BY category
ORDER BY Count (*)  DESC;

-- Q6 Tickets per channel
Select channel ,Count (*) as Number_of_tickets 
From incidents 
Group BY channel;


-- Q7 Escalated tickets per region
Select region ,Count (*) as Number_of_tickets 
From incidents 
Where escalated = 1
Group BY Region;


-- Q8 Average CSAT overall (2 decimals)

Select  Round(AVG(csat_score),2) as avg
From incidents;


-- Q9 Tickets with no CSAT response
SELECT COUNT(*) FROM incidents 
WHERE csat_score IS NULL;


-- Q10 Average CSAT per category


-- Q11 Tickets per month


-- Q12 Avg hours to resolve per category (resolved only), slowest first


-- Q13 (stretch) % reopened per assigned_group


-- FINDING 1:
-- FINDING 2:
-- FINDING 3:
