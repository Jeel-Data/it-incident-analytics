-- IT Incident Analytics: database schema (SQLite)

CREATE TABLE agents (
    agent_id      TEXT PRIMARY KEY,
    agent_name    TEXT NOT NULL,
    support_group TEXT NOT NULL,
    hire_date     TEXT NOT NULL,   -- YYYY-MM-DD
    tier          TEXT NOT NULL    -- L1 or L2
);

CREATE TABLE sla_targets (
    priority     TEXT PRIMARY KEY, -- P1..P4
    target_hours INTEGER NOT NULL  -- must be resolved within this many hours
);

CREATE TABLE incidents (
    incident_id    TEXT PRIMARY KEY,
    opened_at      TEXT NOT NULL,  -- YYYY-MM-DD HH:MM:SS
    resolved_at    TEXT,           -- NULL while the ticket is still open
    status         TEXT NOT NULL,  -- Resolved / Open / Cancelled
    category       TEXT NOT NULL,
    priority       TEXT NOT NULL REFERENCES sla_targets(priority),
    channel        TEXT NOT NULL,
    region         TEXT NOT NULL,
    assigned_group TEXT NOT NULL,
    agent_id       TEXT NOT NULL REFERENCES agents(agent_id),
    escalated      INTEGER NOT NULL, -- 1 = moved from L1 to a specialist group
    reopened       INTEGER NOT NULL, -- 1 = user said it was not fixed
    csat_score     INTEGER           -- 1-5 survey score, NULL = no response
);
