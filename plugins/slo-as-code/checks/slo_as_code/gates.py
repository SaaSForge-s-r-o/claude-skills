"""Runs every gate. Returns problems; things that could not be checked go to `notices`."""

import glob
import os
import shutil
import subprocess

from .factors import copied_factor_problems
from .promtests import invisible_first_sample_problems

TOOL_TIMEOUT_SECONDS = 600


def _expand(root, patterns, key, problems):
    paths = []
    for pattern in patterns:
        matched = sorted(glob.glob(os.path.join(root, pattern), recursive=True))
        if not matched:
            problems.append(f"{key}: pattern {pattern} matches no file")
        paths.extend(matched)
    return paths


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _tool(command, cwd, label, problems):
    try:
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=TOOL_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        problems.append(f"{label}: no result after {TOOL_TIMEOUT_SECONDS} s")
        return
    if result.returncode != 0:
        tail = "\n      ".join((result.stdout + result.stderr).strip().splitlines()[-12:])
        problems.append(f"{label} failed:\n      {tail}")


def run_all(root, cfg, notices, use_tools=True):
    problems = []
    rule_files = _expand(root, cfg["ruleFiles"], "ruleFiles", problems)
    test_files = _expand(root, cfg["ruleTests"], "ruleTests", problems)
    rel = lambda path: os.path.relpath(path, root)  # noqa: E731

    test_texts = {path: _read(path) for path in test_files}
    for path in rule_files:
        problems.extend(copied_factor_problems(_read(path), cfg["periodDays"], rel(path)))
        if not any(os.path.basename(path) in text for text in test_texts.values()):
            problems.append(f"{rel(path)}: no test file names it under rule_files; rules without scenarios are not checked")
    for path, text in test_texts.items():
        problems.extend(invisible_first_sample_problems(text, rel(path)))

    if not use_tools:
        notices.append("skipped (not checked): promtool and terraform gates, because of --no-tools")
        return problems

    if rule_files or test_files:
        if shutil.which("promtool"):
            for path in rule_files:
                _tool(["promtool", "check", "rules", path], root, f"promtool check rules {rel(path)}", problems)
            for path in test_files:
                _tool(["promtool", "test", "rules", path], root, f"promtool test rules {rel(path)}", problems)
        else:
            notices.append("skipped (not checked): rule syntax and scenarios, because promtool is not on PATH")

    if cfg["terraformDir"]:
        directory = os.path.join(root, cfg["terraformDir"])
        if not os.path.isdir(directory):
            problems.append(f"terraformDir: {cfg['terraformDir']} is not a directory")
        elif not shutil.which("terraform"):
            notices.append("skipped (not checked): Terraform format and tests, because terraform is not on PATH")
        else:
            _tool(["terraform", "fmt", "-check", "-recursive"], directory, "terraform fmt -check", problems)
            if os.path.isdir(os.path.join(directory, ".terraform")):
                _tool(["terraform", "validate"], directory, "terraform validate", problems)
                _tool(["terraform", "test"], directory, "terraform test", problems)
            else:
                notices.append(
                    f"skipped (not checked): terraform validate and terraform test, because {cfg['terraformDir']} "
                    "is not initialised; run `terraform init -backend=false` there first"
                )
    return problems
