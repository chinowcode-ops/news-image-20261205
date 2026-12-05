#!/usr/bin/env python3
"""Ship the 5 December 2026 front page for make.fun.

The picture itself lives in this repo as news.png (drawn by
build_image.py). This entrypoint only moves it to the grader's output
directory and reports any gate limit it breaks, so the run stays
standard-library-only and deterministic.

Run it locally with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PICTURE = Path(__file__).resolve().parent / "news.png"
BYTE_LIMIT = 1_048_576
SIDE_LIMIT = 1024


def read_png_dims(path):
    """Return (width, height) from the IHDR chunk, or None if unreadable."""
    try:
        blob = path.read_bytes()[:33]
    except OSError:
        return None
    if len(blob) < 24:
        return None
    if blob[:8] != b"\x89PNG\r\n\x1a\n" or blob[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", blob[16:24])


def broken_limits(path):
    """Gate complaints about the picture, empty when it is within limits."""
    complaints = []
    size = path.stat().st_size
    if size > BYTE_LIMIT:
        complaints.append(
            f"picture cap: news.png is {size:,} bytes (max {BYTE_LIMIT:,})"
        )
    dims = read_png_dims(path)
    if dims is None:
        complaints.append("picture: news.png is not a PNG whose size can be read")
    elif dims[0] > SIDE_LIMIT or dims[1] > SIDE_LIMIT:
        complaints.append(
            f"picture cap: news.png is {dims[0]}x{dims[1]} pixels "
            f"(max {SIDE_LIMIT}x{SIDE_LIMIT})"
        )
    return complaints


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(PICTURE, target)
    if target.stat().st_size != PICTURE.stat().st_size:
        print("main.py: copied file size differs from news.png",
              file=sys.stderr)
    print(f"main.py: wrote {target} ({target.stat().st_size:,} bytes)")
    for complaint in broken_limits(PICTURE):
        print(f"main.py: copied news.png, but the gate refuses it: {complaint}",
              file=sys.stderr)


if __name__ == "__main__":
    main()
