import json
import os
import tempfile
import unittest

import _path  # noqa: F401
from slo_as_code.config import load_config


def root_with(config):
    root = tempfile.mkdtemp()
    if config is not None:
        with open(os.path.join(root, ".slo-as-code.json"), "w", encoding="utf-8") as fh:
            fh.write(config if isinstance(config, str) else json.dumps(config))
    return root


class TestConfig(unittest.TestCase):
    def test_a_full_config_is_read(self):
        cfg = load_config(root_with({"periodDays": 28, "ruleFiles": ["r/*.yaml"], "ruleTests": ["t/*.yaml"], "terraformDir": "terraform"}))
        self.assertEqual(cfg["periodDays"], 28)
        self.assertEqual(cfg["ruleFiles"], ["r/*.yaml"])
        self.assertEqual(cfg["terraformDir"], "terraform")

    def test_optional_keys_default_to_nothing(self):
        cfg = load_config(root_with({"periodDays": 30}))
        self.assertEqual((cfg["ruleFiles"], cfg["ruleTests"], cfg["terraformDir"]), ([], [], None))

    def test_a_missing_file_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "not found"):
            load_config(root_with(None))

    def test_broken_json_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "not valid JSON"):
            load_config(root_with("{periodDays: 28"))

    def test_the_period_is_required_and_must_be_a_positive_whole_number(self):
        for bad in [{}, {"periodDays": 0}, {"periodDays": -7}, {"periodDays": "28"}, {"periodDays": 28.5}, {"periodDays": True}]:
            with self.assertRaisesRegex(ValueError, "periodDays"):
                load_config(root_with(bad))

    def test_an_unknown_key_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "periodDay"):
            load_config(root_with({"periodDays": 28, "periodDay": 30}))

    def test_lists_must_be_lists_of_strings(self):
        for bad in [{"ruleFiles": "r/*.yaml"}, {"ruleTests": [1]}, {"terraformDir": ["terraform"]}]:
            with self.assertRaises(ValueError):
                load_config(root_with(dict(bad, periodDays=28)))


if __name__ == "__main__":
    unittest.main()
