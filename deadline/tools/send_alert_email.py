#!/usr/bin/env python3
"""
Log a deadline alert email to the SQLite database (simulates sending).

Only call this after the student has confirmed they want the alert sent.

Usage:
    python deadline/tools/send_alert_email.py \
        --to "juan@email.com" \
        --student-name "Juan dela Cruz" \
        --deadline-name "Early Bird Payment Deadline" \
        --days-remaining 1

Output (stdout):
    {"success": true, "to": "...", "subject": "..."}

Exit codes:
    0 — success
    1 — error
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent.parent.parent / "data" / "enrollment.db"


def main():
    parser = argparse.ArgumentParser(description="Log a deadline alert email")
    parser.add_argument("--to", required=True)
    parser.add_argument("--student-name", required=True)
    parser.add_argument("--deadline-name", required=True)
    parser.add_argument("--days-remaining", required=True, type=int)
    args = parser.parse_args()

    urgency = "TODAY" if args.days_remaining == 0 else f"in {args.days_remaining} day(s)"
    subject = f"[Enrollment Reminder] {args.deadline_name} — Due {urgency}"
    body = (
        f"Dear {args.student_name},\n\n"
        f"This is a reminder that the following enrollment deadline is {urgency}:\n\n"
        f"  {args.deadline_name}\n\n"
        f"Please complete the required action before this deadline.\n\n"
        f"— University Enrollment System"
    )

    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.execute(
            "INSERT INTO email_log (to_email, student_name, subject, body, sent_at, simulated) VALUES (?, ?, ?, ?, ?, 1)",
            (args.to, args.student_name, subject, body, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()

        print(json.dumps({
            "success": True,
            "to": args.to,
            "subject": subject,
            "note": "Email simulated and logged to enrollment.db (no real email sent).",
        }, indent=2))

    except Exception as e:
        print(json.dumps({"success": False, "error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
