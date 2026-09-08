"""Minimal Hugo front-matter parser. Standard library only.

Handles the subset Hugo front matter actually uses: scalar `key: value`
with optional quoting, inline JSON-style lists, and block lists. Anything
outside that subset raises FrontMatterError. This parser never guesses --
silently accepting input it does not understand would be worse than not
parsing at all.
"""

import json

DELIMITER = "---"


class FrontMatterError(Exception):
    """Raised when front matter is absent, unterminated, or unparseable."""


def _scalar(raw):
    value = raw.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _inline_list(raw):
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise FrontMatterError(
            f"unparseable list {raw!r} -- use double-quoted JSON style: [\"a\", \"b\"]"
        ) from exc
    if not isinstance(parsed, list):
        raise FrontMatterError(f"expected a list, got {type(parsed).__name__}: {raw!r}")
    return parsed


def parse_front_matter(text):
    """Parse the leading front-matter block. Returns a dict."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != DELIMITER:
        raise FrontMatterError("no front matter block at the start of the file")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == DELIMITER)
    except StopIteration:
        raise FrontMatterError("unterminated front matter block") from None

    data = {}
    i = 1
    while i < end:
        raw = lines[i]
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue
        if raw[:1].isspace():
            raise FrontMatterError(f"unexpected indentation: {raw.strip()!r}")
        if ":" not in raw:
            raise FrontMatterError(f"unparseable line: {raw.strip()!r}")

        key, _, rest = raw.partition(":")
        key, rest = key.strip(), rest.strip()

        if rest == "":
            items = []
            i += 1
            while i < end and lines[i].lstrip().startswith("- "):
                items.append(_scalar(lines[i].lstrip()[2:]))
                i += 1
            if not items:
                raise FrontMatterError(f"empty value for {key!r}")
            data[key] = items
            continue

        data[key] = _inline_list(rest) if rest.startswith("[") else _scalar(rest)
        i += 1

    return data
