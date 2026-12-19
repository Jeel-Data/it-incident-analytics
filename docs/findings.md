# Findings: IT incident analytics (Lesson 1)

Data: 6,000 IT support tickets, Jul 2025 to Nov 2026 (synthetic). Queries are in [`sql/lesson01.sql`](../sql/lesson01.sql).

## 1. Hardware is the weakest category on both speed and satisfaction

- **Number:** Hardware tickets take **48.2 hours** to resolve vs **11.5 hours** overall (about 4x longer). Hardware CSAT is **3.48** vs **4.17** overall (from 197 survey responses).
- **What it means:** Hardware users wait the longest and rate the service the lowest.
- **Next step:** Find out whether one team drives the slow times by comparing average resolution hours per `assigned_group` for Hardware tickets.

## 2. December 2025 was the busiest month, driven by password resets

- **Number:** **421 tickets** in Dec 2025 vs 386 in the next busiest month (Sep 2025) and about 353 on average. Password resets were **110** in Dec vs 81 in Oct and 66 in Nov (about 85 a month on average).
- **What it means:** The spike came mostly from a quick, repeatable request type, not from harder incidents.
- **Next step:** Find out whether the resets cluster in certain weeks by comparing tickets per week in Dec 2025.

## 3. Toronto has the most escalations, but not the highest escalation rate

- **Number:** Toronto had **120** escalations, the most of any region, but its rate is **5.9%** (120 of 2,021). Rates range from **5.0%** (GTA - York) to **6.5%** (Western Canada).
- **What it means:** The escalation count follows ticket volume. No region stands out by rate.
- **Next step:** Look for differences by category or priority instead of region.

## How I checked

- Category counts in each average add up to the totals: 2,161 survey responses, 5,753 resolved tickets.
- Resolution time uses Resolved tickets only. Cancelled tickets have a close time but were never fixed.
- Escalation rates were worked out by hand first, then matched with a SQL query (CTE + JOIN).
