"""Read image dimensions from file headers. Standard library only.

Supports PNG, JPEG and WebP -- the formats Hugo cover images actually use.
An unrecognised format raises rather than returning a guess.
"""

import struct


class ImageSizeError(Exception):
    """Raised when dimensions cannot be determined."""


def _png_size(fh):
    fh.seek(16)
    return struct.unpack(">II", fh.read(8))


def _jpeg_size(fh):
    fh.seek(2)
    while True:
        marker = fh.read(2)
        if len(marker) < 2 or marker[0] != 0xFF:
            raise ImageSizeError("malformed JPEG: lost marker alignment")
        length = struct.unpack(">H", fh.read(2))[0]
        if 0xC0 <= marker[1] <= 0xCF and marker[1] not in (0xC4, 0xC8, 0xCC):
            fh.read(1)
            height, width = struct.unpack(">HH", fh.read(4))
            return width, height
        fh.seek(length - 2, 1)


def _webp_size(fh):
    fh.seek(12)
    tag = fh.read(4)
    if tag == b"VP8 ":
        fh.seek(26)
        w, h = struct.unpack("<HH", fh.read(4))
        return w & 0x3FFF, h & 0x3FFF
    if tag == b"VP8L":
        fh.seek(21)
        bits = struct.unpack("<I", fh.read(4))[0]
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if tag == b"VP8X":
        fh.seek(24)
        raw = fh.read(6)
        w = raw[0] | raw[1] << 8 | raw[2] << 16
        h = raw[3] | raw[4] << 8 | raw[5] << 16
        return w + 1, h + 1
    raise ImageSizeError(f"unsupported WebP variant: {tag!r}")


def image_size(path):
    """Return (width, height). Raises ImageSizeError or OSError."""
    with open(path, "rb") as fh:
        head = fh.read(16)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return _png_size(fh)
        if head[:2] == b"\xff\xd8":
            return _jpeg_size(fh)
        if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
            return _webp_size(fh)
    raise ImageSizeError(f"cannot determine dimensions: unrecognised format ({path})")
