#!/usr/bin/env python3
"""PostToolUse hook: validate a Hugo post the moment it is written.

Contract: read JSON on stdin, write JSON on stdout, ALWAYS exit 0. A hook
that crashes must never wedge the session, so every path is wrapped and the
exit code is fixed in a finally block.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

WATCHED_TOOLS = ("Write", "Edit", "MultiEdit")


def find_site_root(start):
    """Walk up from a file looking for a Hugo site root."""
    current = os.path.abspath(start)
    while True:
        if any(
            os.path.exists(os.path.join(current, m))
            for m in (".hugo-blog.json", "hugo.toml", "hugo.yaml", "config.toml")
        ):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            return None
        current = parent


def evaluate(payload):
    if payload.get("tool_name") not in WATCHED_TOOLS:
        return {}

    path = (payload.get("tool_input") or {}).get("file_path")
    if not path or not path.endswith(".md"):
        return {}

    site_root = find_site_root(os.path.dirname(path))
    if not site_root:
        return {}

    from hugo_blog.config import load_config, posts_dir
    from hugo_blog.gates import run_all

    cfg = load_config(site_root)
    directories = [
        posts_dir(cfg, site_root, lang) for lang in (cfg.get("languages") or [None])
    ]
    if not any(os.path.abspath(path).startswith(os.path.abspath(d)) for d in directories):
        return {}

    problems = run_all(site_root, cfg, path, include_build=False)
    if not problems:
        return {}
    return {
        "decision": "block",
        "reason": "hugo-blog gates failed:\n"
        + "\n".join(f"  - {p}" for p in problems),
    }


def main():
    output = {}
    try:
        output = evaluate(json.load(sys.stdin))
    except Exception as exc:  # noqa: BLE001 -- a hook must never crash a session
        output = {"systemMessage": f"hugo-blog hook error: {exc}"}
    finally:
        print(json.dumps(output))
        sys.exit(0)


if __name__ == "__main__":
    main()
