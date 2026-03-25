#!/usr/bin/env python3
"""
Compare a student's uploaded documents against the required document list.

Usage:
    python auditor/tools/check_requirements.py --student-id "STU-2026-001"

Output (stdout):
    {
      "student_id": "...",
      "student_type": "freshman",
      "present": [{"id": "...", "name": "..."}],
      "missing": [{"id": "...", "name": "...", "description": "..."}],
    }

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
REQUIREMENTS_PATH = Path(__file__).parent.parent.parent / "data" / "requirements.json"


def main():
    parser = argparse.ArgumentParser(description="Check student documents vs requirements")
    parser.add_argument("--student-id", required=True)
    args = parser.parse_args()

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        # Get student type
        cur.execute(
            "SELECT student_type FROM students WHERE student_id = ?",
            (args.student_id,),
        )
        student_row = cur.fetchone()
        student_type = student_row["student_type"] if student_row else "freshman"

        # Get uploaded document types
        cur.execute(
            "SELECT type FROM documents WHERE student_id = ?",
            (args.student_id,),
        )
        uploaded_types = {r["type"] for r in cur.fetchall()}

        # Count total uploaded docs
        cur.execute(
            "SELECT COUNT(*) as cnt FROM documents WHERE student_id = ?",
            (args.student_id,),
        )
        uploaded_count = cur.fetchone()["cnt"]
        conn.close()

        # Load requirements
        reqs = json.loads(REQUIREMENTS_PATH.read_text(encoding="utf-8"))
        required = [
            doc for doc in reqs["required_documents"]
            if "all" in doc["required_for"] or student_type in doc["required_for"]
        ]

        present = [{"id": r["id"], "name": r["name"]} for r in required if r["id"] in uploaded_types]
        missing = [
            {"id": r["id"], "name": r["name"], "description": r["description"]}
            for r in required if r["id"] not in uploaded_types
        ]

        print(json.dumps({
            "student_id": args.student_id,
            "student_type": student_type,
            "uploaded_count": uploaded_count,
            "required_count": len(required),
            "present": present,
            "missing": missing,
        }, indent=2))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
