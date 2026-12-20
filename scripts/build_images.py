#!/usr/bin/env python
"""Generate the raster hero/OG images and the in-article SVG diagrams.

The SVG diagrams use the standard library only. The raster hero images need
Pillow. On hosts where Pillow is not installed (for example a Pages build
image), keep the generated images already committed under ``dist/img`` so the
build still succeeds without network installs.

Usage:
    python scripts/build_images.py
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST_IMG = ROOT / "dist" / "img"
SRC_IMG = ROOT / "src" / "img"

REQUIRED_RASTER = [
    DIST_IMG / f"{page_id}-og.{suffix}"
    for page_id in ("ch1", "ac1", "ca1", "me1")
    for suffix in ("jpg", "webp", "avif")
]
REQUIRED_COPIES = [
    DIST_IMG / "brand" / "logo.svg",
    DIST_IMG / "brand" / "logo-wordmark.svg",
    *(DIST_IMG / "src" / f"{page_id}-bg.png" for page_id in ("ch1", "ac1", "ca1", "me1")),
]


def run(script: str) -> None:
    subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT, check=True)


def main() -> int:
    if importlib.util.find_spec("PIL") is None:
        missing = [p for p in REQUIRED_RASTER + REQUIRED_COPIES if not p.is_file()]
        if missing:
            print(
                "Pillow is not installed and these generated images are missing:",
                file=sys.stderr,
            )
            for path in missing:
                print(f"  {path.relative_to(ROOT)}", file=sys.stderr)
            print(
                "Install Pillow with: python -m pip install Pillow",
                file=sys.stderr,
            )
            return 1
        print(
            "Pillow not installed; keeping committed hero images in dist/img."
        )
    else:
        run("scripts/make_og.py")

    # SVG diagrams use only the standard library, so always regenerate them.
    run("scripts/make_diagrams.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
