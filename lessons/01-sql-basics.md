# Lesson 1: SQL basics on real-world service-desk data

**Goal:** by the end you can answer simple business questions with
`SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, `COUNT`, `GROUP BY` and `ROUND`.
These six things cover most of a junior analyst's SQL screening test.

**Time:** about 2 hours. Don't rush it. Type every query yourself; don't copy-paste.

---

## 0. Setup (5 minutes)

Open a terminal in the project folder (`C:\Users\Owner\git\it-incident-analytics`):

```powershell
python scripts/generate_data.py
python scripts/run_sql.py "SELECT * FROM incidents LIMIT 5"
```

You should see 5 tickets. If you do, you're ready.

## 1. Know your data first

A good analyst always looks at the data before answering anything.

| Table | One row is... | Key columns |
|---|---|---|
| `incidents` | one support ticket | `incident_id`, `opened_at`, `resolved_at`, `status`, `category`, `priority`, `channel`, `region`, `assigned_group`, `agent_id`, `escalated`, `reopened`, `csat_score` |
| `agents` | one support agent | `agent_id`, `agent_name`, `support_group`, `tier` |
| `sla_targets` | one priority level | `priority`, `target_hours` |

You know this world already from your RBC job. That's your interview edge:
you can explain *why* a number matters, not just how you got it.

## 2. The concepts

### SELECT and FROM: which columns, from which table
```sql
SELECT incident_id, category, priority
FROM incidents
LIMIT 10;
```

### WHERE: keep only the rows you want
```sql
SELECT incident_id, category, priority
FROM incidents
WHERE priority = 'P1'
  AND status = 'Resolved';
```
Text goes in **single quotes**. Other filters: `<>` (not equal), `IN ('P1','P2')`,
`LIKE 'VPN%'` (starts with VPN), `IS NULL` / `IS NOT NULL`.

> **Interview trap:** `csat_score = NULL` never matches anything.
> Always write `csat_score IS NULL`.

### ORDER BY and LIMIT: sort, then cut
```sql
SELECT incident_id, opened_at
FROM incidents
ORDER BY opened_at DESC   -- newest first
LIMIT 5;
```

### COUNT and GROUP BY: the most important pattern in analytics
"How many tickets per category?" means **group by category, count each group**:
```sql
SELECT category, COUNT(*) AS tickets
FROM incidents
GROUP BY category
ORDER BY tickets DESC;
```
Rule: every column in `SELECT` that is **not** inside `COUNT/SUM/AVG/MIN/MAX`
must be in `GROUP BY`.

Other aggregates: `AVG(csat_score)`, `SUM(reopened)`, `MIN(opened_at)`, `MAX(...)`.
`COUNT(csat_score)` counts only non-NULL values, while `COUNT(*)` counts all rows.

### ROUND: make numbers readable
```sql
SELECT ROUND(AVG(csat_score), 2) AS avg_csat FROM incidents;
```

### Working with dates in SQLite
- `DATE(opened_at)` gives `2026-03-14`
- `strftime('%Y-%m', opened_at)` gives `2026-03` (the month)
- Hours to resolve: `(julianday(resolved_at) - julianday(opened_at)) * 24`

---

## 3. Exercises: your manager's questions

Your Service Desk Manager sends you these questions. Write each answer as a
query in a new file `sql/lesson01.sql`, with a comment line above each one:

```sql
-- Q1
SELECT ... ;
```

Run the whole file with:
```powershell
python scripts/run_sql.py sql/lesson01.sql
```

**Warm-up**
1. How many tickets are in the data in total?
2. Show the 10 most recent tickets: id, opened time, category, priority.
3. List all P1 tickets in the **Banking Application** category.

**Counting and grouping**

4. How many tickets per `status`?
5. How many tickets per `category`, biggest first?
6. How many tickets came in through each `channel`? Which channel is busiest?
7. How many tickets per `region` were escalated (`escalated = 1`)?

**Averages and NULLs**

8. What is the average CSAT score overall, rounded to 2 decimals?
9. How many tickets have **no** CSAT response? (Hint: `IS NULL`.)
10. What is the average CSAT score per `category`? Which category do users like least?

**Dates**

11. How many tickets were opened in each month? Use `strftime('%Y-%m', opened_at)`.
    Which month is busiest?
12. For **resolved** tickets only: average hours to resolve, per category,
    rounded to 1 decimal, slowest first.

**Stretch (try it, it's fine to get stuck)**

13. What **percentage** of resolved tickets were reopened, per `assigned_group`?
    Hint: `100.0 * SUM(reopened) / COUNT(*)`. Why `100.0` and not `100`?

---

## 4. Write down what you found (this becomes your portfolio)

After the queries, write **3 short findings** in plain English at the bottom
of `sql/lesson01.sql` as comments, the way you'd tell your manager. For example:

```sql
-- FINDING: Password resets are ~23% of all tickets. A better self-service
-- reset flow could cut L1 volume significantly.
```

Hiring managers care more about these sentences than about the SQL.

## 5. When you're done

Send me your `sql/lesson01.sql` (or just say "check lesson 1"). I'll review it
like a senior analyst would: correctness, readability, and what you'd say in an
interview. Then we move on to **Lesson 2: JOINs and SLA breach analysis**.
