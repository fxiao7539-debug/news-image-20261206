#!/usr/bin/env python3
"""Entry program for make.fun bounty news-image-20261206.

Writes the front-page image (entry.png, bundled in this repository) to
the output path the harness expects. Standard library only, no network,
no randomness, no timestamps: running it twice writes the same bytes.

Usage:
    python3 main.py                 # writes /output/entry.png
    python3 main.py <output.png>    # writes to the given path
    OUTPUT_DIR=<dir> python3 main.py
"""
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"


def main() -> int:
    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
    else:
        target = Path(os.environ.get("OUTPUT_DIR", "/output")) / "entry.png"
    if not SOURCE.is_file():
        print(f"missing bundled image: {SOURCE}", file=sys.stderr)
        return 1
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, target)
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
