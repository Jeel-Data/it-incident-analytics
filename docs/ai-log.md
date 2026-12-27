# AI log

I write my own query first, then ask AI for its version and compare the two.

## 1. Survey reply rate by channel (2026-12-27)

**Question:** What percentage of resolved tickets get a survey reply, for each channel?

**My query:** [`sql/ai_check.sql`](../sql/ai_check.sql)

| Channel | My version (resolved tickets) | AI, first prompt (all tickets) |
|---|---|---|
| Chat | 36.8% | 35.4% |
| Phone | 37.4% | 35.9% |
| Self-Service Portal | 37.7% | 35.9% |
| Email | 39.1% | 37.6% |

- **What was different:** My first prompt didn't say "resolved tickets", so the AI also counted open and cancelled tickets. Those never have a survey score, so they made every rate look lower.
- **What I changed:** I added "for resolved tickets" to the prompt. The AI's numbers then matched mine.
- **How I checked:** My resolved tickets add up to 5,753, the same total as in Lesson 2.
- **Lesson:** The AI's first query ran without errors but answered a different question. I need to say exactly which rows to count, and check the total.
