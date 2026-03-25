#!/usr/bin/env python3
"""
Read the full text content of a brochure from the SQLite database.

Usage:
    python faq/tools/read_document.py --brochure-id "brochure-001"

Output (stdout):
    {"id": "brochure-001", "name": "...", "content": "...full text..."}

Exit codes:
    0 — success
    1 — brochure not found or error
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "enrollment.db"


def main():
    parser = argparse.ArgumentParser(description="Read a brochure's full content")
    parser.add_argument("--brochure-id", required=True, help="Brochure ID from search_brochures output")
    args = parser.parse_args()

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute(
            "SELECT brochure_id, name, content FROM brochures WHERE brochure_id = ?",
            (args.brochure_id,),
        )
        row = cur.fetchone()

        if not row:
            cur.execute("SELECT brochure_id FROM brochures")
            available = [r["brochure_id"] for r in cur.fetchall()]
            conn.close()
            print(json.dumps({
                "error": f"Brochure '{args.brochure_id}' not found.",
                "available_ids": available,
            }))
            sys.exit(1)

        conn.close()
        print(json.dumps({
            "id": row["brochure_id"],
            "name": row["name"],
            "content": row["content"],
        }, indent=2))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
