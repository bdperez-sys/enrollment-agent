#!/usr/bin/env python3
"""
Calculate total enrollment costs after financial aid.

Pure arithmetic — no API calls. Takes tuition and aid figures as arguments.

Usage:
    python financial/tools/calculate_costs.py \
        --tuition-per-semester 48500 \
        --aid-per-semester 20000 \
        --semesters 8

Output (stdout):
    {
      "tuition_per_semester": 48500.0,
      "aid_per_semester": 20000.0,
      "net_per_semester": 28500.0,
      "semesters": 8,
      "gross_total": 388000.0,
      "total_aid": 160000.0,
      "net_total": 228000.0,
      "savings": 160000.0
    }

Exit codes:
    0 — success
    1 — invalid input
"""

import sys
import json
import argparse


def main():
    parser = argparse.ArgumentParser(description="Calculate enrollment costs after aid")
    parser.add_argument("--tuition-per-semester", type=float, required=True,
                        help="Total tuition + fees per semester (PHP)")
    parser.add_argument("--aid-per-semester", type=float, default=0.0,
                        help="Total scholarship/aid per semester (PHP)")
    parser.add_argument("--semesters", type=int, default=8,
                        help="Number of semesters in the program (default: 8)")
    args = parser.parse_args()

    if args.tuition_per_semester < 0:
        print(json.dumps({"error": "Tuition cannot be negative."}))
        sys.exit(1)

    if args.aid_per_semester < 0:
        print(json.dumps({"error": "Aid amount cannot be negative."}))
        sys.exit(1)

    if args.aid_per_semester > args.tuition_per_semester:
        print(json.dumps({
            "error": "Aid per semester exceeds tuition per semester.",
            "note": "Please verify the scholarship amounts."
        }))
        sys.exit(1)

    net_per_semester = args.tuition_per_semester - args.aid_per_semester
    gross_total = args.tuition_per_semester * args.semesters
    total_aid = args.aid_per_semester * args.semesters
    net_total = net_per_semester * args.semesters

    print(json.dumps({
        "tuition_per_semester": args.tuition_per_semester,
        "aid_per_semester": args.aid_per_semester,
        "net_per_semester": net_per_semester,
        "semesters": args.semesters,
        "gross_total": gross_total,
        "total_aid": total_aid,
        "net_total": net_total,
        "savings": total_aid,
    }, indent=2))


if __name__ == "__main__":
    main()
