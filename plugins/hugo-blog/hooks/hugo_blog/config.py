"""Configuration loading for the hugo-blog plugin. Standard library only."""

import json
import os
import shutil

CONFIG_FILENAME = ".hugo-blog.json"

DEFAULTS = {
    "contentDir": "content",
    "blogSection": "blog",
    "languages": [],
    "primaryLanguage": None,
    "requiredFrontMatter": ["title", "date"],
    "cover": None,
    "buildCommand": None,
}


def load_config(site_root):
    """Return the effective configuration for the Hugo site at site_root.

    Raises ValueError if the config file exists but is not valid JSON. A
    malformed config is an error, never a silent fallback to defaults.
    """
    cfg = dict(DEFAULTS)
    path = os.path.join(site_root, CONFIG_FILENAME)
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                cfg.update(json.load(fh))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{CONFIG_FILENAME} is not valid JSON: {exc}") from exc

    if cfg["languages"] and not cfg["primaryLanguage"]:
        cfg["primaryLanguage"] = cfg["languages"][0]

    if cfg["buildCommand"] is None and shutil.which("hugo"):
        cfg["buildCommand"] = "hugo"

    return cfg


def posts_dir(cfg, site_root, lang=None):
    """Absolute directory holding posts for lang (or the single-language site)."""
    parts = [site_root, cfg["contentDir"]]
    if cfg["languages"]:
        parts.append(lang or cfg["primaryLanguage"])
    parts.append(cfg["blogSection"])
    return os.path.join(*parts)
