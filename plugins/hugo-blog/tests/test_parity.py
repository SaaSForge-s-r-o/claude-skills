import os
import sys
import tempfile
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN_ROOT, "hooks"))

from hugo_blog.gates import gate_language_parity  # noqa: E402

CFG = {
    "contentDir": "content",
    "blogSection": "blog",
    "languages": ["en", "cs"],
    "primaryLanguage": "en",
}


def write_post(root, lang, slug, key):
    d = os.path.join(root, "content", lang, "blog")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{slug}.md"), "w", encoding="utf-8") as fh:
        fh.write(f'---\ntitle: "T"\ntranslationKey: "{key}"\n---\n')


class TestParity(unittest.TestCase):
    def test_matched_pair_passes(self):
        with tempfile.TemporaryDirectory() as d:
            write_post(d, "en", "post", "post")
            write_post(d, "cs", "post", "post")
            self.assertEqual(gate_language_parity(d, CFG), [])

    def test_missing_translation_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            write_post(d, "en", "post", "post")
            problems = gate_language_parity(d, CFG)
        self.assertTrue(any("cs" in p and "post" in p for p in problems))

    def test_orphaned_translation_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            write_post(d, "cs", "sirotek", "sirotek")
            problems = gate_language_parity(d, CFG)
        self.assertTrue(any("sirotek" in p for p in problems))

    def test_mismatched_translation_key_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            write_post(d, "en", "post", "post")
            write_post(d, "cs", "post", "different-key")
            problems = gate_language_parity(d, CFG)
        self.assertTrue(any("translationKey" in p for p in problems))

    def test_skipped_for_single_language_sites(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(gate_language_parity(d, {"languages": []}), [])


if __name__ == "__main__":
    unittest.main()
