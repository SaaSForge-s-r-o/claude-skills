import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestManifests(unittest.TestCase):
    def test_marketplace_manifest_is_valid(self):
        path = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["name"], "claude-skills")
        self.assertIn("description", data)
        self.assertEqual(data["owner"]["name"], "SaaSForge s.r.o.")
        self.assertEqual(len(data["plugins"]), 1)

    def test_plugin_entry_points_at_a_real_directory(self):
        path = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
        with open(path, encoding="utf-8") as fh:
            entry = json.load(fh)["plugins"][0]
        self.assertEqual(entry["name"], "hugo-blog")
        source = os.path.join(ROOT, entry["source"])
        self.assertTrue(os.path.isdir(source), f"source missing: {entry['source']}")
        self.assertTrue(
            os.path.isfile(os.path.join(source, ".claude-plugin", "plugin.json"))
        )

    def test_plugin_manifest_name_matches_marketplace_entry(self):
        with open(
            os.path.join(ROOT, "plugins", "hugo-blog", ".claude-plugin", "plugin.json"),
            encoding="utf-8",
        ) as fh:
            plugin = json.load(fh)
        self.assertEqual(plugin["name"], "hugo-blog")
        self.assertIn("description", plugin)
        # agnix flags a missing `version` as a recommended-field violation.
        # Consumers of a growing marketplace need to know what they installed.
        self.assertRegex(plugin.get("version", ""), r"^\d+\.\d+\.\d+$")


if __name__ == "__main__":
    unittest.main()
