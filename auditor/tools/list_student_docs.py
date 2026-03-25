#!/usr/bin/env python3
"""
List documents uploaded by a specific student from the SQLite database.

Usage:
    python auditor/tools/list_student_docs.py --student-id "STU-2026-001"

Output (stdout):
    {"student_id": "...", "files": [{"id": "...", "name": "...", "type": "..."}]}

Exit codes:
    0 — success (empty files list is still success)
    1 — error
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "enrollment.db"


def main():
    parser = argparse.ArgumentParser(description="List student documents")
    parser.add_argument("--student-id", required=True)
    args = parser.parse_args()

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute(
            "SELECT doc_id, name, type FROM documents WHERE student_id = ?",
            (args.student_id,),
        )
        rows = cur.fetchall()
        conn.close()

        files = [{"id": r["doc_id"], "name": r["name"], "type": r["type"]} for r in rows]

        if not files:
            print(json.dumps({
                "student_id": args.student_id,
                "files": [],
                "note": f"No documents found for '{args.student_id}'. Student may not have uploaded anything yet.",
            }))
        else:
            print(json.dumps({"student_id": args.student_id, "files": files}, indent=2))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
