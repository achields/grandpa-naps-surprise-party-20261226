"""Grandpa Naps Through the Surprise Party - Make.fun image entry.

Copies the bundled original illustration (image.jpg, 1024x1024 JPEG)
to <output>/entry.png and verifies the gate constraints locally:
whole JPEG, exactly 1024x1024, at most 1 MiB.
"""
import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576


def jpeg_size(data):
    """Return (width, height) parsed from JPEG SOF markers."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing SOI marker)")
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = struct.unpack(">H", data[i + 5:i + 7])[0]
            width = struct.unpack(">H", data[i + 7:i + 9])[0]
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    raise ValueError("no JPEG SOF marker found")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "image.jpg")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    with open(dst, "rb") as f:
        data = f.read()
    width, height = jpeg_size(data)
    assert (width, height) == (1024, 1024), f"bad dimensions {width}x{height}"
    assert 0 < len(data) <= MAX_BYTES, f"bad size {len(data)}"
    # Whole-file check: a complete JPEG ends with the EOI marker.
    assert data[-2:] == b"\xff\xd9", "truncated JPEG (missing EOI marker)"
    digest = hashlib.sha256(data).hexdigest()
    print(f"OK entry.png {width}x{height} {len(data)} bytes sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
