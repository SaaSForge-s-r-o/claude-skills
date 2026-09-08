import os
import sys
import tempfile
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN_ROOT, "hooks"))

from hugo_blog.frontmatter import FrontMatterError, parse_front_matter  # noqa: E402
from hugo_blog.gates import gate_front_matter  # noqa: E402

VALID = '''---
title: "A Post"
date: 2026-09-18
description: "Something"
tags: ["AI", "Hugo"]
translationKey: "a-post"
---

Body text.
'''

BLOCK_LIST = '''---
title: "A Post"
tags:
  - AI
  - Hugo
---
'''


class TestParser(unittest.TestCase):
    def test_parses_scalars_and_inline_list(self):
        data = parse_front_matter(VALID)
        self.assertEqual(data["title"], "A Post")
        self.assertEqual(data["date"], "2026-09-18")
        self.assertEqual(data["tags"], ["AI", "Hugo"])
        self.assertEqual(data["translationKey"], "a-post")

    def test_parses_block_list(self):
        self.assertEqual(parse_front_matter(BLOCK_LIST)["tags"], ["AI", "Hugo"])

    def test_missing_block_raises(self):
        with self.assertRaises(FrontMatterError):
            parse_front_matter("no front matter here\n")

    def test_unterminated_block_raises(self):
        with self.assertRaises(FrontMatterError):
            parse_front_matter("---\ntitle: x\n")

    def test_unparseable_line_raises_rather_than_skipping(self):
        with self.assertRaises(FrontMatterError):
            parse_front_matter("---\nthis line has no colon\n---\n")

    def test_single_quoted_list_raises_rather_than_guessing(self):
        with self.assertRaises(FrontMatterError):
            parse_front_matter("---\ntags: ['A', 'B']\n---\n")


class TestGate(unittest.TestCase):
    def _write(self, tmp, text):
        path = os.path.join(tmp, "post.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def test_passes_when_all_required_keys_present(self):
        cfg = {"requiredFrontMatter": ["title", "date", "translationKey"]}
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(gate_front_matter(self._write(tmp, VALID), cfg), [])

    def test_reports_missing_key(self):
        cfg = {"requiredFrontMatter": ["title", "date", "cover"]}
        with tempfile.TemporaryDirectory() as tmp:
            problems = gate_front_matter(self._write(tmp, VALID), cfg)
        self.assertEqual(len(problems), 1)
        self.assertIn("cover", problems[0])

    def test_reports_malformed_date(self):
        cfg = {"requiredFrontMatter": ["date"]}
        bad = VALID.replace("date: 2026-09-18", "date: 18/09/2026")
        with tempfile.TemporaryDirectory() as tmp:
            problems = gate_front_matter(self._write(tmp, bad), cfg)
        self.assertTrue(any("date" in p for p in problems))

    def test_reports_non_list_tags(self):
        cfg = {"requiredFrontMatter": ["tags"]}
        bad = VALID.replace('tags: ["AI", "Hugo"]', 'tags: "AI"')
        with tempfile.TemporaryDirectory() as tmp:
            problems = gate_front_matter(self._write(tmp, bad), cfg)
        self.assertTrue(any("tags" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
