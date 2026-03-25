#!/usr/bin/env python3
"""
Fetch all scholarships from the SQLite database and check eligibility.

Usage:
    python financial/tools/get_scholarships.py [--gpa 1.85]

Output (stdout):
    [{"name": "...", "amount_per_semester": ..., "eligible": true/false/null, "reason": "..."}]

Exit codes:
    0 — success
    1 — error
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "enrollment.db"


def main():
    parser = argparse.ArgumentParser(description="Get scholarships and check eligibility")
    parser.add_argument("--gpa", type=float, default=None,
                        help="Student GPA (Philippine scale: 1.0 = highest, 5.0 = failing)")
    args = parser.parse_args()

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("SELECT name, amount_per_semester, min_gpa, description, requirements FROM scholarships")
        rows = cur.fetchall()
        conn.close()

        results = []
        for s in rows:
            min_gpa_raw = str(s["min_gpa"] or "-").strip()

            if min_gpa_raw == "-" or not min_gpa_raw:
                eligible = True
                reason = "No GPA requirement — open to all applicants"
            elif args.gpa is None:
                eligible = None
                reason = f"Eligibility unknown — GPA required (minimum: {min_gpa_raw})"
            else:
                min_gpa = float(min_gpa_raw)
                # Philippine scale: lower = better (1.0 is highest)
                eligible = args.gpa <= min_gpa
                if eligible:
                    reason = f"GPA {args.gpa:.2f} meets the minimum requirement of {min_gpa:.2f}"
                else:
                    reason = f"GPA {args.gpa:.2f} does not meet the minimum requirement of {min_gpa:.2f}"

            results.append({
                "name": s["name"],
                "amount_per_semester": s["amount_per_semester"],
                "min_gpa_required": min_gpa_raw if min_gpa_raw != "-" else "None",
                "eligible": eligible,
                "reason": reason,
                "description": s["description"] or "",
                "requirements": s["requirements"] or "",
            })

        print(json.dumps(results, indent=2))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
