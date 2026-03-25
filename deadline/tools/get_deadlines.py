#!/usr/bin/env python3
"""
Fetch upcoming enrollment deadlines from the SQLite database.

Usage:
    python deadline/tools/get_deadlines.py [--days 60]

Output (stdout):
    {"deadlines": [{"id": "...", "name": "...", "date": "...", "days_remaining": N, "description": "..."}]}

Exit codes:
    0 — success
    1 — error
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path
from datetime import date, datetime

DB_PATH = Path(__file__).parent.parent.parent / "data" / "enrollment.db"


def main():
    parser = argparse.ArgumentParser(description="Get upcoming enrollment deadlines")
    parser.add_argument("--days", type=int, default=60, help="Look-ahead window in days (default: 60)")
    args = parser.parse_args()

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("SELECT deadline_id, name, date, description FROM deadlines")
        rows = cur.fetchall()
        conn.close()

        today = date.today()
        upcoming = []
        for row in rows:
            dl_date = datetime.strptime(row["date"], "%Y-%m-%d").date()
            days_remaining = (dl_date - today).days
            if 0 <= days_remaining <= args.days:
                upcoming.append({
                    "id": row["deadline_id"],
                    "name": row["name"],
                    "date": row["date"],
                    "days_remaining": days_remaining,
                    "description": row["description"] or "",
                })

        if not upcoming:
            print(json.dumps({
                "deadlines": [],
                "note": f"No deadlines in the next {args.days} days.",
            }))
        else:
            print(json.dumps({"deadlines": upcoming}, indent=2))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
