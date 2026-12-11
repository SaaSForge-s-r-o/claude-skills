"""Reads .slo-as-code.json. Anything it does not understand is an error."""

import json
import os

CONFIG_NAME = ".slo-as-code.json"
KNOWN_KEYS = {"periodDays", "ruleFiles", "ruleTests", "terraformDir"}


def _string_list(data, key):
    value = data.get(key, [])
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise ValueError(f"{CONFIG_NAME}: {key} must be a list of non-empty strings")
    return value


def load_config(root):
    path = os.path.join(root, CONFIG_NAME)
    if not os.path.isfile(path):
        raise ValueError(f"{CONFIG_NAME} not found in {root}: nothing says what to check")
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{CONFIG_NAME} is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{CONFIG_NAME} must be a JSON object")

    unknown = sorted(set(data) - KNOWN_KEYS)
    if unknown:
        raise ValueError(f"{CONFIG_NAME}: unknown key(s) {', '.join(unknown)}; known: {', '.join(sorted(KNOWN_KEYS))}")

    period = data.get("periodDays")
    # bool is a subclass of int in Python; True is not a number of days.
    if isinstance(period, bool) or not isinstance(period, int) or period <= 0:
        raise ValueError(f"{CONFIG_NAME}: periodDays is required and must be a positive whole number of days")

    terraform_dir = data.get("terraformDir")
    if terraform_dir is not None and (not isinstance(terraform_dir, str) or not terraform_dir):
        raise ValueError(f"{CONFIG_NAME}: terraformDir must be a non-empty string")

    return {
        "periodDays": period,
        "ruleFiles": _string_list(data, "ruleFiles"),
        "ruleTests": _string_list(data, "ruleTests"),
        "terraformDir": terraform_dir,
    }
