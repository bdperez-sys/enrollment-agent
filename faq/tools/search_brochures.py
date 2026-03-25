#!/usr/bin/env python3
"""
Search university brochures in the SQLite database by keyword.

Usage:
    python faq/tools/search_brochures.py --query "tuition engineering"

Output (stdout):
    [{"id": "...", "name": "...", "matched_on": "keyword"}]

Exit codes:
    0 — success (empty list is still success)
    1 — error
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "enrollment.db"


def main():
    parser = argparse.ArgumentParser(description="Search university brochures")
    parser.add_argument("--query", required=True, help="Search keywords")
    args = parser.parse_args()

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        query_words = args.query.lower().split()
        results = []
        seen_ids = set()

        for word in query_words:
            like = f"%{word}%"
            cur.execute(
                "SELECT brochure_id, name FROM brochures "
                "WHERE LOWER(keywords) LIKE ? OR LOWER(content) LIKE ? OR LOWER(name) LIKE ?",
                (like, like, like),
            )
            for row in cur.fetchall():
                if row["brochure_id"] not in seen_ids:
                    seen_ids.add(row["brochure_id"])
                    results.append({"id": row["brochure_id"], "name": row["name"]})

        if not results:
            cur.execute("SELECT brochure_id, name FROM brochures")
            results = [
                {"id": r["brochure_id"], "name": r["name"], "note": "no keyword match — listing all"}
                for r in cur.fetchall()
            ]

        conn.close()
        print(json.dumps(results, indent=2))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
