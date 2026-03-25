#!/usr/bin/env python3
"""
Fetch a student's milestone progress from the SQLite database.

Usage:
    python deadline/tools/get_student_progress.py --student-id "STU-2026-001"

Output (stdout):
    {
      "student_id": "...",
      "student_name": "...",
      "email": "...",
      "program": "...",
      "completed_milestones": [...],
      "pending_milestones": [...]
    }

Exit codes:
    0 — success
    1 — student not found or error
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "enrollment.db"


def main():
    parser = argparse.ArgumentParser(description="Get student milestone progress")
    parser.add_argument("--student-id", required=True)
    args = parser.parse_args()

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute(
            "SELECT student_id, student_name, email, program FROM students WHERE student_id = ?",
            (args.student_id,),
        )
        student = cur.fetchone()

        if not student:
            conn.close()
            print(json.dumps({
                "error": f"Student '{args.student_id}' not found.",
                "note": "The student may not be registered in the system yet.",
            }))
            sys.exit(1)

        cur.execute(
            "SELECT milestone_name, status FROM milestones WHERE student_id = ?",
            (args.student_id,),
        )
        milestones = cur.fetchall()
        conn.close()

        completed = [m["milestone_name"] for m in milestones if m["status"] == "completed"]
        pending = [m["milestone_name"] for m in milestones if m["status"] != "completed"]

        print(json.dumps({
            "student_id": student["student_id"],
            "student_name": student["student_name"],
            "email": student["email"],
            "program": student["program"],
            "completed_milestones": completed,
            "pending_milestones": pending,
        }, indent=2))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
