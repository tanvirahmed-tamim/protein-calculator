#!/usr/bin/env python
"""Composite the four 1200x630 hero/OG images and copy brand image assets.

Input:  src/img/src/<id>-bg.png (16:9 background illustration)
Output: dist/img/<id>-og.jpg, .webp and .avif (each under 150 KB)
        dist/img/brand/logo.svg, logo-wordmark.svg
        dist/img/src/<id>-bg.png

The composite uses a semi-opaque white panel on the left, the page H1 in bold
(max three lines, auto-fit), the logo wordmark at the lower left and an amber
accent bar. Pillow is used, as allowed by the brief for scripts/make_og.py.

Usage:
    python scripts/make_og.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SRC_DIR = Path("src/img")
DIST_DIR = Path("dist/img")
W, H = 1200, 630
MAX_BYTES = 150 * 1024

INK = (15, 23, 42)
MUTED = (71, 85, 105)
TEAL = (15, 118, 110)
AMBER = (251, 191, 36)
WHITE = (255, 255, 255)

PAGES = [
    {
        "id": "ch1",
        "h1": "Protein intake by weight: chart and daily targets",
    },
    {
        "id": "ac1",
        "h1": "TDEE calculator activity level explained",
    },
    {
        "id": "ca1",
        "h1": "How many calories is 30g of protein?",
    },
    {
        "id": "me1",
        "h1": "How to measure protein powder without a scoop",
    },
]

FONT_CANDIDATES = {
    "bold": [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ],
    "regular": [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ],
}


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES[kind]:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


def wrap(text: str, face: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if not current or face.getlength(trial) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_title(text: str, max_width: int, max_height: int) -> tuple[ImageFont.FreeTypeFont, list[str], int]:
    for size in range(50, 25, -2):
        face = font("bold", size)
        lines = wrap(text, face, max_width)
        line_height = int(size * 1.24)
        if len(lines) <= 3 and len(lines) * line_height <= max_height:
            return face, lines, line_height
    face = font("bold", 26)
    return face, wrap(text, face, max_width)[:3], 32


def draw_mark(draw: ImageDraw.ImageDraw, x: int, y: int, size: int = 48) -> None:
    radius = int(size * 0.25)
    draw.rounded_rectangle([x, y, x + size, y + size], radius=radius, fill=TEAL)
    scale = size / 48
    width = max(3, int(5 * scale))
    # P stem and bowl
    draw.line([(x + 16 * scale, y + 36.5 * scale), (x + 16 * scale, y + 11.5 * scale)],
              fill=WHITE, width=width)
    draw.line([(x + 16 * scale, y + 14 * scale), (x + 24.4 * scale, y + 14 * scale)],
              fill=WHITE, width=width)
    draw.arc([x + 17 * scale, y + 14 * scale, x + 31.6 * scale, y + 28.2 * scale],
             270, 90, fill=WHITE, width=width)
    draw.line([(x + 24.4 * scale, y + 28.2 * scale), (x + 16 * scale, y + 28.2 * scale)],
              fill=WHITE, width=width)
    r = max(2, 3.25 * scale)
    cx, cy = x + 36 * scale, y + 36.5 * scale
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=AMBER)


def draw_wordmark(draw: ImageDraw.ImageDraw, x: int, baseline_y: int) -> None:
    draw_mark(draw, x, baseline_y - 48, 48)
    face = font("bold", 24)
    draw.text((x + 62, baseline_y - 24), "proteincalculator.uk", font=face, fill=INK, anchor="lm")


def save_under_limit(image: Image.Image, path: Path, fmt: str) -> None:
    quality = 84
    while True:
        if fmt == "JPEG":
            image.convert("RGB").save(path, "JPEG", quality=quality, optimize=True, progressive=True)
        elif fmt == "WEBP":
            image.convert("RGB").save(path, "WEBP", quality=quality, method=6)
        elif fmt == "AVIF":
            image.convert("RGB").save(path, "AVIF", quality=quality, speed=6)
        if path.stat().st_size <= MAX_BYTES or quality <= 35:
            return
        quality -= 6


def make_page(page: dict) -> None:
    bg_path = SRC_DIR / "src" / f"{page['id']}-bg.png"
    if not bg_path.is_file():
        raise SystemExit(f"Missing background: {bg_path}. Run python scripts/make_backgrounds.py first.")
    background = Image.open(bg_path).convert("RGB")
    # Crop to 1200x630 aspect ratio, then resize.
    bg_ratio = background.width / background.height
    target_ratio = W / H
    if bg_ratio > target_ratio:
        new_w = int(background.height * target_ratio)
        left = (background.width - new_w) // 2
        background = background.crop((left, 0, left + new_w, background.height))
    else:
        new_h = int(background.width / target_ratio)
        top = (background.height - new_h) // 2
        background = background.crop((0, top, background.width, top + new_h))
    canvas = background.resize((W, H), Image.Resampling.LANCZOS).convert("RGBA")

    # Semi-opaque white panel on the left 45 per cent.
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    panel_draw = ImageDraw.Draw(panel)
    panel_draw.rectangle([0, 0, int(W * 0.45), H], fill=(255, 255, 255, 228))
    canvas = Image.alpha_composite(canvas, panel)

    draw = ImageDraw.Draw(canvas)
    # Amber accent bar.
    draw.rounded_rectangle([56, 62, 132, 72], radius=5, fill=AMBER)

    # H1, max three lines, auto-fit inside the panel.
    face, lines, line_height = fit_title(page["h1"], 420, 300)
    y = 104
    for line in lines:
        draw.text((56, y), line, font=face, fill=INK)
        y += line_height

    # Logo wordmark at the lower left.
    draw_wordmark(draw, 56, 552)

    out_dir = DIST_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    save_under_limit(canvas, out_dir / f"{page['id']}-og.jpg", "JPEG")
    save_under_limit(canvas, out_dir / f"{page['id']}-og.webp", "WEBP")
    save_under_limit(canvas, out_dir / f"{page['id']}-og.avif", "AVIF")
    for suffix in ("jpg", "webp", "avif"):
        path = out_dir / f"{page['id']}-og.{suffix}"
        print(f"Wrote {path} ({path.stat().st_size:,} bytes)")


def copy_assets() -> None:
    brand_dst = DIST_DIR / "brand"
    brand_dst.mkdir(parents=True, exist_ok=True)
    for name in ("logo.svg", "logo-wordmark.svg"):
        shutil.copyfile(SRC_DIR / "brand" / name, brand_dst / name)
    src_dst = DIST_DIR / "src"
    src_dst.mkdir(parents=True, exist_ok=True)
    for bg in sorted((SRC_DIR / "src").glob("*-bg.png")):
        shutil.copyfile(bg, src_dst / bg.name)


def main() -> None:
    for page in PAGES:
        make_page(page)
    copy_assets()


if __name__ == "__main__":
    main()
