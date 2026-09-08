import os
import subprocess
import sys
import tempfile
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(PLUGIN_ROOT, "hooks", "validate-post.py")

GOOD = '---\ntitle: "T"\ndate: 2026-09-18\ntranslationKey: "t"\n---\n'
BAD = '---\ntitle: "T"\ndate: 18/09/2026\n---\n'


def site(tmp, text):
    d = os.path.join(tmp, "content", "blog")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "t.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    with open(os.path.join(tmp, ".hugo-blog.json"), "w", encoding="utf-8") as fh:
        fh.write('{"requiredFrontMatter": ["title", "date", "translationKey"]}')
    return path


class TestCLI(unittest.TestCase):
    def _run(self, tmp, path, extra=()):
        return subprocess.run(
            [sys.executable, CLI, "--site-root", tmp, "--file", path, *extra],
            capture_output=True, text=True,
        )

    def test_exit_zero_on_valid_post(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self._run(tmp, site(tmp, GOOD))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_exit_one_and_message_on_invalid_post(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self._run(tmp, site(tmp, BAD))
        self.assertEqual(result.returncode, 1)
        self.assertIn("translationKey", result.stderr)
        self.assertIn("date", result.stderr)

    def test_skipped_build_is_announced_not_silently_passed(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, ".hugo-blog.json"), "w", encoding="utf-8") as fh:
                fh.write('{"buildCommand": "definitely-not-a-real-binary"}')
            path = site(tmp, GOOD)
            with open(os.path.join(tmp, ".hugo-blog.json"), "w", encoding="utf-8") as fh:
                fh.write('{"buildCommand": "definitely-not-a-real-binary"}')
            result = self._run(tmp, path, ("--build",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skipped", result.stderr)


if __name__ == "__main__":
    unittest.main()
