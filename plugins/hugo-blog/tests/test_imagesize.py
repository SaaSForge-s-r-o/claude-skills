import os
import struct
import sys
import tempfile
import unittest
import zlib

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN_ROOT, "hooks"))

from hugo_blog.gates import gate_build, gate_cover_image  # noqa: E402
from hugo_blog.imagesize import ImageSizeError, image_size  # noqa: E402


def make_png(path, width, height):
    def chunk(tag, payload):
        body = tag + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n")
        fh.write(chunk(b"IHDR", ihdr))
        fh.write(chunk(b"IEND", b""))


class TestCoverGate(unittest.TestCase):
    CFG = {
        "requiredFrontMatter": [],
        "cover": {"root": "static", "width": 1200, "height": 630},
    }

    def _site(self, tmp, cover_line, image=None):
        os.makedirs(os.path.join(tmp, "content", "blog"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "static", "assets"), exist_ok=True)
        post = os.path.join(tmp, "content", "blog", "p.md")
        with open(post, "w", encoding="utf-8") as fh:
            fh.write(f'---\ntitle: "T"\n{cover_line}\n---\n')
        if image:
            make_png(os.path.join(tmp, "static", "assets", "c.png"), *image)
        return post

    def test_passes_with_correct_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            post = self._site(tmp, 'cover: "assets/c.png"', (1200, 630))
            self.assertEqual(gate_cover_image(post, tmp, self.CFG), [])

    def test_reports_wrong_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            post = self._site(tmp, 'cover: "assets/c.png"', (800, 400))
            problems = gate_cover_image(post, tmp, self.CFG)
        self.assertTrue(any("1200x630" in p and "800x400" in p for p in problems))

    def test_reports_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            post = self._site(tmp, 'cover: "assets/c.png"')
            problems = gate_cover_image(post, tmp, self.CFG)
        self.assertTrue(any("not found" in p for p in problems))

    def test_reports_missing_cover_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            post = self._site(tmp, "date: 2026-09-18")
            problems = gate_cover_image(post, tmp, self.CFG)
        self.assertTrue(any("no 'cover'" in p for p in problems))

    def test_skipped_when_cover_not_configured(self):
        with tempfile.TemporaryDirectory() as tmp:
            post = self._site(tmp, "date: 2026-09-18")
            self.assertEqual(gate_cover_image(post, tmp, {"cover": None}), [])


class TestBuildGateSkip(unittest.TestCase):
    def test_missing_command_is_reported_as_skipped_not_passed(self):
        notices = []
        with tempfile.TemporaryDirectory() as tmp:
            problems = gate_build(
                tmp, {"buildCommand": "definitely-not-a-real-binary"}, notices
            )
        self.assertEqual(problems, [])
        self.assertTrue(any("skipped" in n for n in notices), notices)

    def test_no_command_configured_is_also_a_skip(self):
        notices = []
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(gate_build(tmp, {"buildCommand": None}, notices), [])
        self.assertTrue(any("skipped" in n for n in notices), notices)


class TestImageSize(unittest.TestCase):
    def test_reads_png_dimensions(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "cover.png")
            make_png(p, 1200, 630)
            self.assertEqual(image_size(p), (1200, 630))

    def test_unknown_format_raises_rather_than_guessing(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "cover.jpg")
            with open(p, "wb") as fh:
                fh.write(b"not an image at all")
            with self.assertRaises(ImageSizeError):
                image_size(p)

    def test_missing_file_raises(self):
        with self.assertRaises(OSError):
            image_size("/nonexistent/cover.png")


if __name__ == "__main__":
    unittest.main()
