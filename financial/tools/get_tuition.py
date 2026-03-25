#!/usr/bin/env python3
"""
Fetch the tuition schedule for a program from the SQLite database.

Usage:
    python financial/tools/get_tuition.py --program "BS Computer Science"

Output (stdout):
    {"program": "...", "tuition_per_semester": 45000, "miscellaneous_fees": 3500, "total_per_semester": 48500}

Exit codes:
    0 — success
    1 — program not found or error
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "enrollment.db"


def main():
    parser = argparse.ArgumentParser(description="Get tuition for a program")
    parser.add_argument("--program", required=True)
    args = parser.parse_args()

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        query = args.program.strip().lower()

        # Exact match first
        cur.execute(
            "SELECT program, tuition_per_semester, miscellaneous_fees FROM tuition WHERE LOWER(program) = ?",
            (query,),
        )
        row = cur.fetchone()

        # Partial match fallback
        if not row:
            cur.execute(
                "SELECT program, tuition_per_semester, miscellaneous_fees FROM tuition WHERE LOWER(program) LIKE ?",
                (f"%{query}%",),
            )
            row = cur.fetchone()

        if not row:
            cur.execute("SELECT program FROM tuition")
            available = [r["program"] for r in cur.fetchall()]
            conn.close()
            print(json.dumps({
                "error": f"Program '{args.program}' not found in tuition schedule.",
                "available_programs": available,
            }))
            sys.exit(1)

        conn.close()
        total = row["tuition_per_semester"] + row["miscellaneous_fees"]
        print(json.dumps({
            "program": row["program"],
            "tuition_per_semester": row["tuition_per_semester"],
            "miscellaneous_fees": row["miscellaneous_fees"],
            "total_per_semester": total,
        }))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
