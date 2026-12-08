"""
Run SQL against data/incidents.db and print the result as a table.

  python scripts/run_sql.py "SELECT * FROM incidents LIMIT 5"
  python scripts/run_sql.py sql/lesson01.sql        # runs every query in the file

In a .sql file, separate queries with a semicolon. Lines starting with --
are comments; a comment line right before a query is printed as its title.
"""

import sqlite3
import sys
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "data" / "incidents.db"


def show(cur, max_rows=25):
    if cur.description is None:  # not a SELECT (e.g. CREATE VIEW)
        print("(done)\n")
        return
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    shown = rows[:max_rows]
    widths = [max(len(str(c)), *(len(str(r[i])) for r in shown)) if shown else len(str(c))
              for i, c in enumerate(cols)]
    line = " | ".join(str(c).ljust(w) for c, w in zip(cols, widths))
    print(line)
    print("-+-".join("-" * w for w in widths))
    for r in shown:
        print(" | ".join(str(v).ljust(w) for v, w in zip(r, widths)))
    extra = f" (showing first {max_rows})" if len(rows) > max_rows else ""
    print(f"({len(rows)} rows){extra}\n")


def split_queries(text):
    """Yield (title, query) pairs from a .sql file."""
    def has_sql(lines):
        return any(l.strip() and not l.strip().startswith("--") and l.strip() != ";"
                   for l in lines)

    title, buf = None, []
    for raw in text.splitlines():
        line = raw.strip()
        if not buf and (not line or line.startswith("--")):
            if line.startswith("--"):
                title = line.lstrip("- ").strip() or title
            continue
        buf.append(raw)
        if line.endswith(";"):
            if has_sql(buf):
                yield title, "\n".join(buf).strip()
            title, buf = None, []
    if has_sql(buf):
        yield title, "\n".join(buf).strip()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    arg = sys.argv[1]
    text = Path(arg).read_text(encoding="utf-8") if arg.endswith(".sql") else arg
    con = sqlite3.connect(DB)
    for title, q in split_queries(text):
        if title:
            print(f"== {title}")
        try:
            show(con.execute(q))
        except sqlite3.Error as e:
            print(f"ERROR: {e}\nQuery was:\n{q}\n")
    con.close()


if __name__ == "__main__":
    main()
