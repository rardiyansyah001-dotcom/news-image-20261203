#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261203.

Copies the pre-rendered front page (entry.png, drawn at build time by
generate.py from the 3 December 2026 world news) to /output/entry.png.
Standard library only, no network, deterministic: the same bytes out on
every run.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get(
        "OUTPUT_DIR") or "/output"
    out_path = os.path.join(out_dir, "entry.png")
    with open(SRC, "rb") as fh:
        magic = fh.read(len(PNG_MAGIC))
    if magic != PNG_MAGIC:
        sys.exit("entry.png is not a PNG file")
    with open(SRC, "rb") as fh:
        data = fh.read()
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(data)
    os.chmod(out_path, 0o644)
    size = os.path.getsize(out_path)
    if size > 1048576:
        sys.exit("entry.png is over the 1 MiB limit")
    print("wrote", out_path, size, "bytes")


if __name__ == "__main__":
    main()
