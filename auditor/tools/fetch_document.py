#!/usr/bin/env python3
"""
Fetch the full content of a specific student document from the SQLite database.

Usage:
    python auditor/tools/fetch_document.py --doc-id "doc-001"

Output (stdout):
    {"id": "...", "name": "...", "type": "...", "content": "...full text of the document..."}

Exit codes:
    0 — success
    1 — document not found or error
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "enrollment.db"


def main():
    parser = argparse.ArgumentParser(description="Fetch a student document's content")
    parser.add_argument("--doc-id", required=True, help="Document ID from list_student_docs output")
    args = parser.parse_args()

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute(
            "SELECT doc_id, student_id, name, type, content FROM documents WHERE doc_id = ?",
            (args.doc_id,),
        )
        row = cur.fetchone()
        conn.close()

        if not row:
            print(json.dumps({"error": f"Document '{args.doc_id}' not found in database."}))
            sys.exit(1)

        print(json.dumps({
            "id": row["doc_id"],
            "student_id": row["student_id"],
            "name": row["name"],
            "type": row["type"],
            "content": row["content"],
        }, indent=2))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
