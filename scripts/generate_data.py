"""
Generate a realistic, SYNTHETIC IT service-desk dataset for a Canadian bank.

No real company data is used. The patterns (ticket mix, peak hours, SLA
targets, resolution times) are modelled on a typical enterprise service desk
so the analysis is realistic.

Outputs:
  data/incidents.csv   one row per ticket (~6,000 rows)
  data/agents.csv      one row per support agent
  data/sla_targets.csv resolution target (hours) per priority
  data/incidents.db    SQLite database with all three tables

Run from the project root:
  python scripts/generate_data.py
"""

import csv
import math
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

SEED = 42
random.seed(SEED)

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

START = datetime(2025, 7, 1)
END = datetime(2026, 11, 30)

# category -> (share of tickets, median hours to resolve, default group)
CATEGORIES = {
    "Password Reset":       (0.24, 0.4,  "Service Desk L1"),
    "Account Lockout":      (0.10, 0.5,  "Service Desk L1"),
    "VPN / Remote Access":  (0.12, 3.0,  "Network Support"),
    "Microsoft 365":        (0.14, 4.0,  "Service Desk L1"),
    "RSA SecurID":          (0.08, 1.5,  "Identity & Access"),
    "Access Request":       (0.10, 18.0, "Identity & Access"),
    "Hardware":             (0.09, 30.0, "Desktop Support L2"),
    "Printer":              (0.05, 10.0, "Desktop Support L2"),
    "Banking Application":  (0.08, 8.0,  "Application Support"),
}

PRIORITY_WEIGHTS = {"P1": 0.02, "P2": 0.10, "P3": 0.63, "P4": 0.25}
SLA_HOURS = {"P1": 4, "P2": 8, "P3": 24, "P4": 72}
# higher priority tickets get worked faster
PRIORITY_SPEED = {"P1": 0.35, "P2": 0.6, "P3": 1.0, "P4": 1.4}

CHANNELS = {"Phone": 0.45, "Chat": 0.25, "Email": 0.15, "Self-Service Portal": 0.15}
REGIONS = {
    "GTA - Toronto": 0.34, "GTA - Peel": 0.16, "GTA - York": 0.10,
    "Ottawa": 0.10, "Southwestern Ontario": 0.12, "Quebec": 0.08,
    "Western Canada": 0.10,
}

GROUPS = ["Service Desk L1", "Desktop Support L2", "Network Support",
          "Identity & Access", "Application Support"]
AGENTS_PER_GROUP = {"Service Desk L1": 14, "Desktop Support L2": 6,
                    "Network Support": 4, "Identity & Access": 5,
                    "Application Support": 5}

# relative ticket volume by hour of day (Toronto time)
HOUR_WEIGHTS = [0.1, 0.05, 0.05, 0.05, 0.1, 0.3, 0.8, 2.2, 4.0, 4.5, 3.8, 3.2,
                2.6, 3.0, 3.1, 2.8, 2.3, 1.4, 0.8, 0.5, 0.4, 0.3, 0.2, 0.15]
# Monday busiest, weekends quiet
DOW_WEIGHTS = [1.35, 1.1, 1.0, 1.0, 0.9, 0.2, 0.12]


def pick(weights: dict):
    keys = list(weights)
    return random.choices(keys, weights=[weights[k] for k in keys])[0]


def make_agents():
    first = ["Aisha", "Ben", "Chen", "Divya", "Ethan", "Fatima", "Gurpreet",
             "Hannah", "Ivan", "Jasmine", "Kevin", "Leila", "Marco", "Nadia",
             "Omar", "Priya", "Quinn", "Ravi", "Sofia", "Tariq", "Uma",
             "Victor", "Wei", "Yusuf", "Zara", "Arjun", "Bianca", "Carlos",
             "Deepa", "Elena", "Farhan", "Grace", "Harjit", "Isla"]
    random.shuffle(first)
    agents, i = [], 0
    for group, n in AGENTS_PER_GROUP.items():
        for _ in range(n):
            i += 1
            hire = START - timedelta(days=random.randint(60, 2500))
            agents.append({
                "agent_id": f"A{i:03d}",
                "agent_name": f"{first[(i - 1) % len(first)]} {chr(64 + (i % 26) + 1)}.",
                "support_group": group,
                "hire_date": hire.date().isoformat(),
                "tier": "L2" if "L2" in group or group != "Service Desk L1" else "L1",
            })
    return agents


def random_open_time():
    total_days = (END - START).days
    while True:
        day = START + timedelta(days=random.randint(0, total_days))
        if random.random() < DOW_WEIGHTS[day.weekday()] / max(DOW_WEIGHTS):
            hour = random.choices(range(24), weights=HOUR_WEIGHTS)[0]
            return day.replace(hour=hour, minute=random.randint(0, 59),
                               second=random.randint(0, 59))


def make_incidents(agents, n=6000):
    by_group = {}
    for a in agents:
        by_group.setdefault(a["support_group"], []).append(a)
    # a few agents are consistently slower / faster: gives the analysis a story
    speed = {a["agent_id"]: random.uniform(0.75, 1.45) for a in agents}

    cat_weights = {c: v[0] for c, v in CATEGORIES.items()}
    rows = []
    for i in range(1, n + 1):
        opened = random_open_time()
        category = pick(cat_weights)
        share, median_h, group = CATEGORIES[category]
        priority = pick(PRIORITY_WEIGHTS)
        if category == "Banking Application" and random.random() < 0.15:
            priority = "P1" if random.random() < 0.3 else "P2"
        channel = pick(CHANNELS)
        if category in ("Password Reset", "Account Lockout") and random.random() < 0.3:
            channel = "Self-Service Portal"

        # ~12% escalated from L1 to a specialist group
        escalated = 0
        if group == "Service Desk L1" and random.random() < 0.12:
            group = random.choice(["Desktop Support L2", "Network Support",
                                   "Identity & Access"])
            escalated = 1
        agent = random.choice(by_group[group])

        hours = random.lognormvariate(math.log(median_h), 0.9)
        hours *= PRIORITY_SPEED[priority] * speed[agent["agent_id"]]
        if escalated:
            hours *= random.uniform(1.8, 3.0)
        # Dec-Jan holiday staffing dip: slower resolution
        if opened.month in (12, 1):
            hours *= 1.25
        hours = max(hours, 0.05)
        resolved = opened + timedelta(hours=hours)

        status = "Resolved"
        if resolved > END:  # still open at data extract
            status, resolved = "Open", None
        elif random.random() < 0.04:
            status = "Cancelled"

        reopened = 1 if status == "Resolved" and random.random() < (0.09 if escalated else 0.04) else 0

        csat = None
        if status == "Resolved" and random.random() < 0.38:  # survey response rate
            base = 4.6 - min(hours / SLA_HOURS[priority], 3) * 0.7 - reopened * 1.2
            csat = int(min(5, max(1, round(random.gauss(base, 0.8)))))

        rows.append({
            "incident_id": f"INC{100000 + i}",
            "opened_at": opened.strftime("%Y-%m-%d %H:%M:%S"),
            "resolved_at": resolved.strftime("%Y-%m-%d %H:%M:%S") if resolved else None,
            "status": status,
            "category": category,
            "priority": priority,
            "channel": channel,
            "region": pick(REGIONS),
            "assigned_group": group,
            "agent_id": agent["agent_id"],
            "escalated": escalated,
            "reopened": reopened,
            "csat_score": csat,
        })
    rows.sort(key=lambda r: r["opened_at"])
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    agents = make_agents()
    incidents = make_incidents(agents)
    sla = [{"priority": p, "target_hours": h} for p, h in SLA_HOURS.items()]

    write_csv(DATA / "agents.csv", agents)
    write_csv(DATA / "incidents.csv", incidents)
    write_csv(DATA / "sla_targets.csv", sla)

    db = DATA / "incidents.db"
    db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    con.executescript((ROOT / "sql" / "schema.sql").read_text())
    con.executemany("INSERT INTO agents VALUES (:agent_id,:agent_name,:support_group,:hire_date,:tier)", agents)
    con.executemany("INSERT INTO sla_targets VALUES (:priority,:target_hours)", sla)
    con.executemany(
        "INSERT INTO incidents VALUES (:incident_id,:opened_at,:resolved_at,:status,:category,"
        ":priority,:channel,:region,:assigned_group,:agent_id,:escalated,:reopened,:csat_score)",
        incidents)
    con.commit()
    con.close()
    print(f"Wrote {len(incidents)} incidents, {len(agents)} agents -> {db}")


if __name__ == "__main__":
    main()
