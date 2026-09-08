"""Executable gates. Each returns a list of violation strings; empty means pass."""

import os
import re
import shlex
import subprocess

from .config import posts_dir
from .frontmatter import FrontMatterError, parse_front_matter
from .imagesize import ImageSizeError, image_size

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def read_front_matter(path):
    with open(path, encoding="utf-8") as fh:
        return parse_front_matter(fh.read())


def gate_front_matter(path, cfg):
    """Gate 1: required keys present and well-typed."""
    try:
        data = read_front_matter(path)
    except FrontMatterError as exc:
        return [f"{path}: {exc}"]
    except OSError as exc:
        return [f"{path}: cannot read file ({exc})"]

    problems = []
    for key in cfg.get("requiredFrontMatter", []):
        if key not in data:
            problems.append(f"{path}: missing required front matter key {key!r}")
        elif data[key] in ("", [], None):
            problems.append(f"{path}: front matter key {key!r} is empty")

    date = data.get("date")
    if isinstance(date, str) and date and not DATE_RE.match(date):
        problems.append(f"{path}: 'date' must be YYYY-MM-DD, got {date!r}")

    if "tags" in data and not isinstance(data["tags"], list):
        problems.append(f"{path}: 'tags' must be a list, got {type(data['tags']).__name__}")

    return problems


def is_post(path):
    """True when a Markdown file is a post rather than a Hugo section index.

    Hugo treats `_index.md` as list-page front matter, so it carries none of a
    post's required keys. Both run_all branches must agree on this or the hook
    blocks on files a directory scan would have skipped.
    """
    name = os.path.basename(path)
    return name.endswith(".md") and not name.startswith("_")


def _slugs(directory):
    if not os.path.isdir(directory):
        return set()
    return {f[:-3] for f in os.listdir(directory) if is_post(f)}


def gate_language_parity(site_root, cfg):
    """Gate 2: every post exists in every language with an identical translationKey."""
    languages = cfg.get("languages") or []
    if not languages:
        return []

    problems = []
    by_lang = {lang: _slugs(posts_dir(cfg, site_root, lang)) for lang in languages}
    every_slug = set().union(*by_lang.values()) if by_lang else set()

    for slug in sorted(every_slug):
        present = [lang for lang in languages if slug in by_lang[lang]]
        for lang in languages:
            if slug not in by_lang[lang]:
                problems.append(
                    f"{slug}: missing {lang!r} translation "
                    f"(present in {', '.join(repr(p) for p in present)})"
                )

        keys = {}
        for lang in present:
            path = os.path.join(posts_dir(cfg, site_root, lang), f"{slug}.md")
            try:
                keys[lang] = read_front_matter(path).get("translationKey")
            except (FrontMatterError, OSError) as exc:
                problems.append(f"{path}: {exc}")

        distinct = {k for k in keys.values() if k is not None}
        if len(distinct) > 1:
            detail = ", ".join(f"{lang}={keys[lang]!r}" for lang in sorted(keys))
            problems.append(f"{slug}: translationKey differs across languages ({detail})")

    return problems


def gate_cover_image(path, site_root, cfg):
    """Gate 3: the cover image exists and has the configured dimensions."""
    cover_cfg = cfg.get("cover")
    if not cover_cfg:
        return []

    try:
        data = read_front_matter(path)
    except (FrontMatterError, OSError) as exc:
        return [f"{path}: {exc}"]

    reference = data.get("cover")
    if not reference:
        return [f"{path}: no 'cover' in front matter but cover checking is enabled"]

    image_path = os.path.join(site_root, cover_cfg.get("root", "static"), reference)
    if not os.path.isfile(image_path):
        return [f"{path}: cover image not found at {image_path}"]

    try:
        width, height = image_size(image_path)
    except (ImageSizeError, OSError) as exc:
        return [f"{image_path}: {exc}"]

    want_w, want_h = cover_cfg.get("width"), cover_cfg.get("height")
    if want_w and want_h and (width, height) != (want_w, want_h):
        return [f"{image_path}: cover must be {want_w}x{want_h}, got {width}x{height}"]
    return []


def gate_build(site_root, cfg, notices=None):
    """Gate 4: the configured build command exits 0.

    When the command is unavailable the gate is SKIPPED, not passed. The
    distinction is reported through `notices` so a machine without Hugo can
    never present a green run as evidence the site builds.
    """
    command = cfg.get("buildCommand")
    if not command:
        if notices is not None:
            notices.append("build gate skipped: no buildCommand configured")
        return []
    try:
        result = subprocess.run(
            shlex.split(command), cwd=site_root,
            capture_output=True, text=True, timeout=300,
        )
    except FileNotFoundError:
        if notices is not None:
            notices.append(f"build gate skipped: {shlex.split(command)[0]!r} not on PATH")
        return []
    except subprocess.TimeoutExpired:
        return [f"build command timed out after 300s: {command}"]
    if result.returncode != 0:
        tail = (result.stderr or result.stdout).strip().splitlines()[-10:]
        return [f"build failed ({command}):\n" + "\n".join(tail)]
    return []


def run_all(site_root, cfg, changed_path=None, include_build=False, notices=None):
    """Run the gates. changed_path limits per-file gates to one post.

    Returns violations only. Skipped gates are appended to `notices` when a
    list is supplied, so callers can distinguish "passed" from "not checked".
    """
    problems = []
    if changed_path:
        if not is_post(changed_path):
            return []
        problems += gate_front_matter(changed_path, cfg)
        problems += gate_cover_image(changed_path, site_root, cfg)
    else:
        for lang in (cfg.get("languages") or [None]):
            directory = posts_dir(cfg, site_root, lang)
            if not os.path.isdir(directory):
                continue
            for name in sorted(os.listdir(directory)):
                if is_post(name):
                    full = os.path.join(directory, name)
                    problems += gate_front_matter(full, cfg)
                    problems += gate_cover_image(full, site_root, cfg)

    problems += gate_language_parity(site_root, cfg)
    if include_build:
        problems += gate_build(site_root, cfg, notices)
    return problems
