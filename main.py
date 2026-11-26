#!/usr/bin/env python3
"""Write the entry image for the make.fun bounty "news-image-20261126".

The picture is the repository's own entry.png, drawn by tools/render.py (see
NOTES.md for the sourcing of every story it shows). This program only places
those exact bytes where the harness expects them, so every run is identical.

Output: $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png when that variable
is unset. Python 3.13 standard library only; no network is used.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

IMAGE_NAME = "entry.png"


def main() -> int:
    source = Path(__file__).resolve().parent / IMAGE_NAME
    data = source.read_bytes()

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / IMAGE_NAME

    # Write the whole file in one call, then flush to disk, so the judge never
    # sees a partial PNG.
    with open(target, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())

    print(f"wrote {target} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
