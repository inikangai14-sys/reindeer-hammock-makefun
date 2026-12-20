#!/usr/bin/env python3
"""Entry point: copy the rendered picture to the output directory.

Standard library only. The picture itself is drawn by draw.py (PIL)
and committed as entry.png next to this file.
"""
import os
import shutil
from pathlib import Path


def main():
    src = Path(__file__).resolve().with_name("entry.png")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out_dir / "entry.png")


if __name__ == "__main__":
    main()
