#!/usr/bin/env python3
"""Check a project's SLO rules, rule tests and Terraform against the configured gates.

Usage:
    validate-slo.py --root PATH [--no-tools]
    validate-slo.py --factors DAYS

Exits 0 when no gate reports a problem, 1 when one does, 2 on wrong usage. A gate that
could not run is printed as "skipped (not checked)"; that is not a pass.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from slo_as_code.config import load_config  # noqa: E402
from slo_as_code.factors import table  # noqa: E402
from slo_as_code.gates import run_all  # noqa: E402


def print_factors(days):
    print(f"Burn-rate factors for a {days}-day SLO period (factor = budget share x period / window)")
    print(f"{'severity':<9}{'budget spent':<14}{'long window':<13}{'short window':<14}factor")
    for row in table(days):
        print(
            f"{row['severity']:<9}{format(row['budget_share'], '.0%'):<14}"
            f"{str(row['long_window_hours']) + 'h':<13}{row['short_window']:<14}{row['factor']:g}"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--root", help="project root holding .slo-as-code.json")
    group.add_argument("--factors", type=int, metavar="DAYS", help="print the burn-rate factors for a period")
    parser.add_argument("--no-tools", action="store_true", help="do not run promtool or terraform")
    args = parser.parse_args()

    if args.factors is not None:
        try:
            print_factors(args.factors)
        except ValueError as exc:
            print(f"slo-as-code: {exc}", file=sys.stderr)
            return 1
        return 0

    try:
        cfg = load_config(args.root)
    except ValueError as exc:
        print(f"slo-as-code: {exc}", file=sys.stderr)
        return 1

    notices = []
    problems = run_all(args.root, cfg, notices, use_tools=not args.no_tools)
    for notice in notices:
        print(f"slo-as-code: {notice}", file=sys.stderr)
    if problems:
        print("slo-as-code found problems:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
