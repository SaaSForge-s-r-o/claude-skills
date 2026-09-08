import json
import os
import sys
import tempfile
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN_ROOT, "hooks"))

from hugo_blog.config import load_config, posts_dir  # noqa: E402


class TestConfig(unittest.TestCase):
    def test_defaults_when_file_absent(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = load_config(d)
        self.assertEqual(cfg["contentDir"], "content")
        self.assertEqual(cfg["blogSection"], "blog")
        self.assertEqual(cfg["languages"], [])
        self.assertEqual(cfg["requiredFrontMatter"], ["title", "date"])
        self.assertIsNone(cfg["cover"])

    def test_file_overrides_defaults(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, ".hugo-blog.json"), "w", encoding="utf-8") as fh:
                json.dump({"languages": ["en", "cs"], "blogSection": "articles"}, fh)
            cfg = load_config(d)
        self.assertEqual(cfg["languages"], ["en", "cs"])
        self.assertEqual(cfg["blogSection"], "articles")
        self.assertEqual(cfg["contentDir"], "content")

    def test_primary_language_defaults_to_first(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, ".hugo-blog.json"), "w", encoding="utf-8") as fh:
                json.dump({"languages": ["en", "cs"]}, fh)
            cfg = load_config(d)
        self.assertEqual(cfg["primaryLanguage"], "en")

    def test_posts_dir_single_language(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = load_config(d)
            self.assertEqual(posts_dir(cfg, d), os.path.join(d, "content", "blog"))

    def test_posts_dir_multilingual(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, ".hugo-blog.json"), "w", encoding="utf-8") as fh:
                json.dump({"languages": ["en", "cs"]}, fh)
            cfg = load_config(d)
            self.assertEqual(
                posts_dir(cfg, d, "cs"), os.path.join(d, "content", "cs", "blog")
            )

    def test_malformed_config_raises(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, ".hugo-blog.json"), "w", encoding="utf-8") as fh:
                fh.write("{not json")
            with self.assertRaises(ValueError):
                load_config(d)


if __name__ == "__main__":
    unittest.main()
