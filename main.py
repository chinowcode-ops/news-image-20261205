#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261205 submission.

Copies the rendered front page (news.png, sitting next to this file)
into the output directory the harness expects, so the judge receives it
as entry.png.

Standard library only. The output directory comes from the
MAKEFUN_OUTPUT_DIR environment variable and defaults to /output.

Before copying, a small gate self-check reads the PNG header and the
file size and refuses to hand over anything that breaks the bounty
limits (at most 1,048,576 bytes, at most 1024x1024 pixels). Any gate
complaint goes to stderr and the run exits non-zero without copying.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_size(path):
    """Return (width, height) from a PNG file's IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file: %s" % path)
    # After the 8-byte signature: 4-byte length, 4-byte "IHDR",
    # then width and height as big-endian unsigned 32-bit ints.
    if header[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk first: %s" % path)
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "news.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        print("gate: news.png missing next to main.py", file=sys.stderr)
        return 1

    try:
        width, height = read_png_size(source)
    except (OSError, ValueError) as exc:
        print("gate: cannot read news.png: %s" % exc, file=sys.stderr)
        return 1

    size = os.path.getsize(source)
    problems = []
    if size > MAX_BYTES:
        problems.append(
            "file is %d bytes, over the %d byte limit" % (size, MAX_BYTES)
        )
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        problems.append(
            "image is %dx%d, over the %dx%d limit"
            % (width, height, MAX_WIDTH, MAX_HEIGHT)
        )
    if problems:
        for problem in problems:
            print("gate: " + problem, file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, target)
    print("wrote %s (%dx%d, %d bytes)" % (target, width, height, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
