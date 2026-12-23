-- Lesson 2: JOIN + CASE (SLA breach report)
-- Write ONE query under each question. End every query with a semicolon ;
-- Run all of them:  python scripts/run_sql.py sql/lesson02.sql

-- Q0 example (already done for you): the SLA target table has 4 rows
SELECT priority, target_hours
FROM sla_targets;

-- Q1 JOIN: 10 resolved tickets with their SLA target
--    columns: incident_id, priority, target_hours
--    hint: FROM incidents i JOIN sla_targets s ON ...

Select  incident_id, s.priority, s.target_hours
FROM incidents i JOIN sla_targets s ON i.priority = s.priority
Where i.status ='Resolved'
LIMIT 10;


-- Q2 Add hours_to_resolve (1 decimal) next to target_hours, same 10 tickets
--    hint: Lesson 1 Q12 already has the julianday() formula
Select  incident_id, s.priority, s.target_hours, Round((julianday(resolved_at) -julianday(opened_at))*24,1) as hours_to_resolve
FROM incidents i JOIN sla_targets s ON i.priority = s.priority
Where i.status ='Resolved'
LIMIT 10;

-- Q3 CASE: add a column sla_status = 'Breached' or 'Met'
--    Breached = took MORE hours than the target
Select  incident_id, s.priority, s.target_hours, 
Round((julianday(resolved_at) -julianday(opened_at))*24,1) as hours_to_resolve,
CASE When (julianday(resolved_at) -julianday(opened_at))*24  > s.target_hours Then 'Breached' Else 'Met' END AS sla_status
FROM incidents i JOIN sla_targets s ON i.priority = s.priority
Where i.status ='Resolved';

-- Q4 Count tickets per sla_status (resolved tickets only)

with Count AS( 
Select  incident_id, s.priority, s.target_hours, 
Round((julianday(resolved_at) -julianday(opened_at))*24,1) as hours_to_resolve,
CASE When (julianday(resolved_at) -julianday(opened_at))*24  > s.target_hours Then 'Breached' Else 'Met' END AS sla_status
FROM incidents i JOIN sla_targets s ON i.priority = s.priority
Where i.status ='Resolved'
)
Select sla_status,Count(sla_status) AS num_of_tickets
FROM count
Group By sla_status;


-- Q5 Sanity check: write one query that proves the JOIN did not add or lose rows
--    (what number should the Q4 counts add up to?)
Select Count(*)
From incidents i JOIN sla_targets s ON i.priority = s.priority;
--comes up to 6000 tickets which is same number tickets in incidents table 
-- Q4 adds upto 10 tickets as well 
