#!/usr/bin/env python3
"""Validate Hugo blog posts against the configured gates.

Usage:
    validate-post.py --site-root PATH [--file PATH] [--build]

Exits 0 when clean, 1 when any gate reports a violation.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hugo_blog.config import load_config  # noqa: E402
from hugo_blog.gates import run_all  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-root", required=True)
    parser.add_argument("--file", default=None)
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()

    try:
        cfg = load_config(args.site_root)
    except ValueError as exc:
        print(f"hugo-blog: {exc}", file=sys.stderr)
        return 1

    notices = []
    problems = run_all(
        args.site_root, cfg, args.file, include_build=args.build, notices=notices
    )
    for notice in notices:
        print(f"hugo-blog: {notice}", file=sys.stderr)
    if problems:
        print("hugo-blog found problems:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
