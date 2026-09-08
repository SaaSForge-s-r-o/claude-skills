import json
import os
import subprocess
import sys
import tempfile
import unittest

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(PLUGIN_ROOT, "hooks", "post_write_hook.py")

BAD = '---\ntitle: "T"\ndate: 18/09/2026\n---\n'
GOOD = '---\ntitle: "T"\ndate: 2026-09-18\n---\n'


def make_site(tmp, text, name="t.md"):
    d = os.path.join(tmp, "content", "blog")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(tmp, ".hugo-blog.json"), "w", encoding="utf-8") as fh:
        fh.write('{"requiredFrontMatter": ["title", "date"]}')
    path = os.path.join(d, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def run_hook(tmp, path, tool="Write"):
    payload = {"tool_name": tool, "tool_input": {"file_path": path}, "cwd": tmp}
    return subprocess.run(
        [sys.executable, HOOK], input=json.dumps(payload),
        capture_output=True, text=True,
    )


class TestHook(unittest.TestCase):
    def test_always_exits_zero_even_when_blocking(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_hook(tmp, make_site(tmp, BAD))
        self.assertEqual(result.returncode, 0)

    def test_blocks_on_invalid_post(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_hook(tmp, make_site(tmp, BAD))
        payload = json.loads(result.stdout)
        self.assertEqual(payload.get("decision"), "block")
        self.assertIn("date", payload.get("reason", ""))

    def test_silent_on_valid_post(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_hook(tmp, make_site(tmp, GOOD))
        self.assertNotEqual(json.loads(result.stdout).get("decision"), "block")

    def test_ignores_files_outside_the_blog_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_site(tmp, GOOD)
            other = os.path.join(tmp, "README.md")
            with open(other, "w", encoding="utf-8") as fh:
                fh.write("not a post")
            result = run_hook(tmp, other)
        self.assertNotEqual(json.loads(result.stdout).get("decision"), "block")

    def test_ignores_underscore_prefixed_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = make_site(tmp, "---\nnope\n", name="_index.md")
            result = run_hook(tmp, path)
        self.assertNotEqual(json.loads(result.stdout).get("decision"), "block")

    def test_ignores_non_watched_tools(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_hook(tmp, make_site(tmp, BAD), tool="Bash")
        self.assertEqual(json.loads(result.stdout), {})

    def test_malformed_stdin_does_not_crash(self):
        result = subprocess.run(
            [sys.executable, HOOK], input="{not json",
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0)
        json.loads(result.stdout)


if __name__ == "__main__":
    unittest.main()
