import json
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGINS = ["hugo-blog", "slo-as-code"]


def marketplace():
    with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as fh:
        return json.load(fh)


class TestManifests(unittest.TestCase):
    def test_marketplace_manifest_is_valid(self):
        data = marketplace()
        self.assertEqual(data["name"], "claude-skills")
        self.assertIn("description", data)
        self.assertEqual(data["owner"]["name"], "SaaSForge s.r.o.")
        self.assertEqual([entry["name"] for entry in data["plugins"]], PLUGINS)

    def test_every_plugin_directory_is_listed(self):
        on_disk = sorted(
            name for name in os.listdir(os.path.join(ROOT, "plugins"))
            if os.path.isdir(os.path.join(ROOT, "plugins", name))
        )
        self.assertEqual(on_disk, sorted(PLUGINS))

    def test_plugin_entries_point_at_real_directories(self):
        for entry in marketplace()["plugins"]:
            with self.subTest(plugin=entry["name"]):
                self.assertEqual(entry["source"], f"./plugins/{entry['name']}")
                source = os.path.join(ROOT, entry["source"])
                self.assertTrue(os.path.isdir(source), f"source missing: {entry['source']}")
                self.assertTrue(os.path.isfile(os.path.join(source, ".claude-plugin", "plugin.json")))

    def test_plugin_manifests_match_their_marketplace_entries(self):
        for entry in marketplace()["plugins"]:
            with self.subTest(plugin=entry["name"]):
                path = os.path.join(ROOT, "plugins", entry["name"], ".claude-plugin", "plugin.json")
                with open(path, encoding="utf-8") as fh:
                    plugin = json.load(fh)
                self.assertEqual(plugin["name"], entry["name"])
                self.assertEqual(plugin["description"], entry["description"])
                # agnix flags a missing `version` as a recommended-field violation.
                # Consumers of a growing marketplace need to know what they installed.
                self.assertRegex(plugin.get("version", ""), r"^\d+\.\d+\.\d+$")

    def test_every_plugin_has_the_test_runner_ci_looks_for(self):
        for name in PLUGINS:
            with self.subTest(plugin=name):
                self.assertTrue(os.path.isfile(os.path.join(ROOT, "plugins", name, "tests", "run-tests.sh")))


if __name__ == "__main__":
    unittest.main()
