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

import csv
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SRC_DIR = Path("src/img")
DIST_DIR = Path("dist/img")
CHART_CSV = Path("src/data/protein-by-weight-uk.csv")
W, H = 1200, 630
MAX_BYTES = 150 * 1024

INK = (15, 23, 42)
MUTED = (71, 85, 105)
TEAL = (15, 118, 110)
AMBER = (251, 191, 36)
WHITE = (255, 255, 255)
PAPER = (248, 250, 252)
LINE = (226, 232, 240)

CHART_RANGES = [
    ("0.75 g/kg", "rni_075g", (94, 234, 212)),
    ("1.2 g/kg", "active_120g", (45, 212, 191)),
    ("1.6 g/kg", "training_160g", (20, 184, 166)),
    ("2.0 g/kg", "upper_200g", (15, 118, 110)),
    ("2.2 g/kg", "upper_220g", (217, 119, 6)),
]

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


def draw_chart(draw: ImageDraw.ImageDraw) -> None:
    """Draw the complete protein-by-weight chart on the right of the OG image."""
    with CHART_CSV.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_weight = {int(row["kg"]): row for row in rows}

    # Chart panel on the right, clear of the 45 per cent title panel.
    draw.rounded_rectangle([556, 46, 1170, 592], radius=18, fill=PAPER, outline=LINE, width=2)
    draw.text((578, 62), "Daily protein targets (g/day)", font=font("bold", 19), fill=INK)
    draw.text((578, 88), "By body weight, 40 to 150 kg", font=font("regular", 12), fill=MUTED)

    x0, x1, y0, y1 = 624, 1108, 118, 510
    max_g = 340
    # Horizontal grid and y-axis labels.
    for value in (0, 100, 200, 300):
        y = y1 - (value / max_g) * (y1 - y0)
        draw.line([(x0, y), (x1, y)], fill=LINE, width=1)
        draw.text((x0 - 10, y), str(value), font=font("regular", 11), fill=MUTED, anchor="rm")
    # Vertical grid and x-axis labels.
    for weight in (40, 60, 80, 100, 120, 140):
        x = x0 + ((weight - 40) / 110) * (x1 - x0)
        draw.line([(x, y0), (x, y1)], fill=LINE, width=1)
        draw.text((x, y1 + 16), str(weight), font=font("regular", 11), fill=MUTED, anchor="mm")
    draw.text(((x0 + x1) / 2, y1 + 34), "Body weight (kg)", font=font("regular", 11), fill=MUTED, anchor="mm")

    # Five lines from the CSV values.
    weights = sorted(by_weight)
    for label, key, colour in CHART_RANGES:
        points = [
            (
                x0 + ((kg - 40) / 110) * (x1 - x0),
                y1 - (int(by_weight[kg][key]) / max_g) * (y1 - y0),
            )
            for kg in weights
        ]
        draw.line(points, fill=colour, width=3, joint="curve")
        end_x, end_y = points[-1]
        draw.ellipse([end_x - 3, end_y - 3, end_x + 3, end_y + 3], fill=colour)
        ink = INK if colour == (217, 119, 6) else MUTED
        draw.text((end_x + 8, end_y), by_weight[150][key], font=font("bold", 11), fill=ink, anchor="lm")

    # Legend along the bottom of the panel.
    legend_x = 580
    legend_y = 564
    for label, _key, colour in CHART_RANGES:
        draw.line([(legend_x, legend_y), (legend_x + 16, legend_y)], fill=colour, width=3)
        draw.text((legend_x + 22, legend_y), label, font=font("regular", 11), fill=INK, anchor="lm")
        legend_x += 22 + int(font("regular", 11).getlength(label)) + 18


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
    if page["id"] == "ch1":
        draw_chart(draw)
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
