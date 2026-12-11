import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(os.path.dirname(HERE), "checks", "validate-slo.py")

GOOD_RULES = "groups:\n  - name: slo\n    rules:\n      - alert: Fast\n        expr: a > (13.44 * b)\n"
GOOD_TEST = "rule_files:\n  - ../rules/slo.yaml\ntests:\n  - input_series:\n      - series: 'x_total'\n        values: '0+1x10'\n"


def project(rules=GOOD_RULES, test=GOOD_TEST, config=None):
    root = tempfile.mkdtemp()
    os.makedirs(os.path.join(root, "rules"))
    os.makedirs(os.path.join(root, "tests"))
    with open(os.path.join(root, "rules", "slo.yaml"), "w", encoding="utf-8") as fh:
        fh.write(rules)
    if test is not None:
        with open(os.path.join(root, "tests", "slo.test.yaml"), "w", encoding="utf-8") as fh:
            fh.write(test)
    config = config or {"periodDays": 28, "ruleFiles": ["rules/*.yaml"], "ruleTests": ["tests/*.test.yaml"]}
    with open(os.path.join(root, ".slo-as-code.json"), "w", encoding="utf-8") as fh:
        json.dump(config, fh)
    return root


def run(*args, path=None):
    env = dict(os.environ)
    if path is not None:
        env["PATH"] = path
    return subprocess.run([sys.executable, CLI, *args], capture_output=True, text=True, env=env)


class TestCli(unittest.TestCase):
    def test_a_clean_project_exits_zero(self):
        result = run("--root", project(), "--no-tools")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("found problems", result.stderr)

    def test_no_tools_is_reported_as_skipped_not_passed(self):
        result = run("--root", project(), "--no-tools")
        self.assertIn("skipped", result.stderr)
        self.assertIn("not checked", result.stderr)

    def test_a_missing_tool_is_reported_as_skipped_not_passed(self):
        result = run("--root", project(), path="/nonexistent")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("promtool is not on PATH", result.stderr)
        self.assertIn("skipped", result.stderr)

    def test_a_copied_factor_fails(self):
        result = run("--root", project(rules=GOOD_RULES.replace("13.44", "14.4")), "--no-tools")
        self.assertEqual(result.returncode, 1)
        self.assertIn("14.4", result.stderr)

    def test_an_invisible_first_sample_fails(self):
        result = run("--root", project(test=GOOD_TEST.replace("0+1x10", "_x5 9+1x10")), "--no-tools")
        self.assertEqual(result.returncode, 1)
        self.assertIn("first sample", result.stderr)

    def test_rules_without_a_scenario_file_fail(self):
        result = run("--root", project(test=GOOD_TEST.replace("slo.yaml", "other.yaml")), "--no-tools")
        self.assertEqual(result.returncode, 1)
        self.assertIn("no test file names", result.stderr)

    def test_a_pattern_that_matches_nothing_fails(self):
        config = {"periodDays": 28, "ruleFiles": ["nowhere/*.yaml"], "ruleTests": ["tests/*.test.yaml"]}
        result = run("--root", project(config=config), "--no-tools")
        self.assertEqual(result.returncode, 1)
        self.assertIn("matches no file", result.stderr)

    def test_a_missing_config_fails(self):
        result = run("--root", tempfile.mkdtemp(), "--no-tools")
        self.assertEqual(result.returncode, 1)
        self.assertIn(".slo-as-code.json", result.stderr)

    def test_the_factor_table_is_printed_for_a_period(self):
        result = run("--factors", "28")
        self.assertEqual(result.returncode, 0, result.stderr)
        for number in ("13.44", "5.6", "2.8", "0.9333"):
            self.assertIn(number, result.stdout)

    def test_root_or_factors_is_required(self):
        self.assertEqual(run().returncode, 2)


if __name__ == "__main__":
    unittest.main()
