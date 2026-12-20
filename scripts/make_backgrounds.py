#!/usr/bin/env python
"""Generate the four flat-vector background illustrations for the new pages.

The brief asks for an AI image tool with a fixed prompt and palette. No AI image
tool is available in this environment, so this script draws the same briefed
compositions as flat vector-style art with Pillow: 16:9, right-side illustration,
left 45 per cent calm and empty, teal #0f766e, amber #fbbf24, off-white #f8fafc
and slate #0f172a. No text, logos, people or realistic food.

Outputs (1600x900 PNG):
    src/img/src/ch1-bg.png  chart: rising bar chart and bathroom scale
    src/img/src/ac1-bg.png  activity: five-step staircase, chair to dumbbell
    src/img/src/ca1-bg.png  calories: balance scale, weight and flame, molecule
    src/img/src/me1-bg.png  measure: kitchen scale, bowl, level spoon, shaker

Pillow is used (same dependency as scripts/make_og.py, allowed by the brief).

Usage:
    python scripts/make_backgrounds.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

W, H = 3200, 1800
OUT_W, OUT_H = 1600, 900
OUT_DIR = Path("src/img/src")

TEAL = "#0f766e"
TEAL_DARK = "#115e59"
TEAL_LIGHT = "#ccfbf1"
TEAL_MID = "#5eead4"
AMBER = "#fbbf24"
AMBER_LIGHT = "#fef3c7"
OFF_WHITE = "#f8fafc"
SLATE = "#0f172a"
GRID = "#e2e8f0"
MUTED = "#94a3b8"


def base_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", (W, H), OFF_WHITE)
    draw = ImageDraw.Draw(image)
    # Subtle grid lines across the canvas; the left 45 per cent stays calm.
    step = 160
    for x in range(step, W, step):
        draw.line([(x, 0), (x, H)], fill=GRID, width=2)
    for y in range(step, H, step):
        draw.line([(0, y), (W, y)], fill=GRID, width=2)
    return image, draw


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill=None, outline=None, width=0):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def thick_line(draw: ImageDraw.ImageDraw, points, fill=TEAL, width=22):
    draw.line(points, fill=fill, width=width, joint="curve")
    r = width // 2
    for x, y in (points[0], points[-1]):
        draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def finish(image: Image.Image, name: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    final = image.resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)
    final.save(OUT_DIR / f"{name}-bg.png", optimize=True)


# ---------------------------------------------------------------------------
# IM-CH1: rising bar chart and bathroom-style weighing scale
# ---------------------------------------------------------------------------

def make_ch1() -> None:
    image, draw = base_canvas()
    # Axis
    thick_line(draw, [(1720, 1480), (2960, 1480)], fill=SLATE, width=16)
    thick_line(draw, [(1720, 1480), (1720, 520)], fill=SLATE, width=16)
    # Five rising bars
    bars = [(1810, 1120, 2050, TEAL_LIGHT), (2110, 980, 2350, TEAL_MID),
            (2410, 840, 2650, TEAL), (2710, 680, 2950, TEAL_DARK)]
    for x1, top, x2, colour in bars:
        rounded(draw, [x1, top, x2, 1470], 26, fill=colour, outline=TEAL, width=14)
    # Amber highlight cap on the tallest bar
    rounded(draw, [2710, 640, 2950, 720], 22, fill=AMBER, outline=TEAL, width=14)
    # Trend line with dots
    points = [(1930, 1040), (2230, 900), (2530, 760), (2830, 600)]
    thick_line(draw, points, fill=AMBER, width=14)
    for x, y in points:
        draw.ellipse([x - 24, y - 24, x + 24, y + 24], fill=AMBER, outline=OFF_WHITE, width=8)

    # Bathroom-style weighing scale, lower left of the illustration area
    rounded(draw, [1700, 1180, 2080, 1470], 46, fill="#ffffff", outline=TEAL, width=18)
    # Dial
    draw.ellipse([1820, 1235, 1960, 1375], fill=TEAL_LIGHT, outline=TEAL, width=14)
    # Needle
    thick_line(draw, [(1890, 1305), (1935, 1265)], fill=SLATE, width=12)
    draw.ellipse([1878, 1293, 1902, 1317], fill=SLATE)
    # Scale feet
    rounded(draw, [1745, 1445, 1815, 1500], 18, fill=TEAL, outline=TEAL, width=4)
    rounded(draw, [1965, 1445, 2035, 1500], 18, fill=TEAL, outline=TEAL, width=4)
    finish(image, "ch1")


# ---------------------------------------------------------------------------
# IM-AC1: five-step staircase from desk chair to dumbbell
# ---------------------------------------------------------------------------

def make_ac1() -> None:
    image, draw = base_canvas()
    # Staircase: five steps rising left to right
    x0 = 1720
    y_base = 1480
    step_w, step_h = 240, 150
    for i in range(5):
        x1 = x0 + i * step_w
        y1 = y_base - (i + 1) * step_h
        fill = TEAL_LIGHT if i % 2 == 0 else "#ffffff"
        draw.rectangle([x1, y1, x1 + step_w, y_base], fill=fill, outline=TEAL, width=16)
    # Amber top step accent
    rounded(draw, [x0 + 4 * step_w, y_base - 5 * step_h, x0 + 5 * step_w, y_base - 5 * step_h + 44],
            14, fill=AMBER, outline=AMBER, width=4)

    # Desk chair (lower left, before the first step)
    cx, cy = 1660, 1320
    rounded(draw, [cx - 100, cy - 120, cx + 70, cy - 20], 20, fill=TEAL_LIGHT, outline=TEAL, width=14)  # back
    rounded(draw, [cx - 70, cy - 40, cx + 110, cy + 20], 18, fill="#ffffff", outline=TEAL, width=14)  # seat
    thick_line(draw, [(cx - 20, cy + 20), (cx - 20, cy + 120)], fill=TEAL, width=14)  # post
    thick_line(draw, [(cx - 20, cy + 120), (cx - 110, cy + 170)], fill=TEAL, width=14)
    thick_line(draw, [(cx - 20, cy + 120), (cx + 90, cy + 170)], fill=TEAL, width=14)

    # Dumbbell at the top right
    dx, dy = 2860, 600
    thick_line(draw, [(dx - 110, dy), (dx + 110, dy)], fill=SLATE, width=22)
    rounded(draw, [dx - 170, dy - 80, dx - 100, dy + 80], 18, fill=AMBER, outline=SLATE, width=14)
    rounded(draw, [dx + 100, dy - 80, dx + 170, dy + 80], 18, fill=AMBER, outline=SLATE, width=14)
    rounded(draw, [dx - 230, dy - 55, dx - 170, dy + 55], 14, fill=TEAL, outline=SLATE, width=12)
    rounded(draw, [dx + 170, dy - 55, dx + 230, dy + 55], 14, fill=TEAL, outline=SLATE, width=12)

    # Small icons on the steps: walking shoe, bicycle, toolbox
    # Shoe on step 2
    sx, sy = 2140, 1160
    rounded(draw, [sx - 90, sy - 40, sx + 60, sy + 10], 22, fill=TEAL_MID, outline=TEAL, width=12)
    rounded(draw, [sx + 40, sy - 30, sx + 110, sy + 10], 18, fill=TEAL_MID, outline=TEAL, width=12)
    # Bicycle on step 3
    bx, by = 2440, 1020
    draw.ellipse([bx - 110, by - 60, bx - 10, by + 40], outline=TEAL, width=12)
    draw.ellipse([bx + 10, by - 60, bx + 110, by + 40], outline=TEAL, width=12)
    thick_line(draw, [(bx - 60, by - 10), (bx - 10, by - 70), (bx + 30, by - 10), (bx - 60, by - 10)], fill=TEAL, width=10)
    thick_line(draw, [(bx + 30, by - 10), (bx + 60, by - 70), (bx + 90, by - 70)], fill=TEAL, width=10)
    # Toolbox on step 4
    tx, ty = 2750, 850
    rounded(draw, [tx - 90, ty - 40, tx + 90, ty + 60], 16, fill=AMBER_LIGHT, outline=TEAL, width=12)
    thick_line(draw, [(tx - 45, ty - 40), (tx - 45, ty - 75), (tx + 45, ty - 75), (tx + 45, ty - 40)], fill=TEAL, width=12)
    finish(image, "ac1")


# ---------------------------------------------------------------------------
# IM-CA1: balance scale, gram weight, flame and molecule cluster
# ---------------------------------------------------------------------------

def make_ca1() -> None:
    image, draw = base_canvas()
    cx = 2380
    # Central post and base
    thick_line(draw, [(cx, 1440), (cx, 660)], fill=SLATE, width=20)
    rounded(draw, [cx - 230, 1420, cx + 230, 1490], 26, fill=TEAL_LIGHT, outline=TEAL, width=16)
    draw.ellipse([cx - 40, 630, cx + 40, 710], fill=AMBER, outline=SLATE, width=12)
    # Beam, slightly tilted to show the gram weight side lower
    left_y, right_y = 760, 720
    thick_line(draw, [(cx - 430, left_y), (cx + 430, right_y)], fill=SLATE, width=20)

    # Left pan and gram weight
    thick_line(draw, [(cx - 430, left_y), (cx - 430, 860)], fill=TEAL, width=12)
    draw.arc([cx - 560, 830, cx - 300, 1010], 0, 180, fill=TEAL, width=16)
    thick_line(draw, [(cx - 560, 920), (cx - 300, 920)], fill=TEAL, width=16)
    # Weight silhouette (no text)
    wx, wy = cx - 430, 810
    rounded(draw, [wx - 70, wy - 40, wx + 70, wy + 60], 18, fill=AMBER, outline=SLATE, width=14)
    draw.ellipse([wx - 28, wy - 100, wx + 28, wy - 44], outline=SLATE, width=14)

    # Right pan and flame
    thick_line(draw, [(cx + 430, right_y), (cx + 430, 820)], fill=TEAL, width=12)
    draw.arc([cx + 300, 790, cx + 560, 970], 0, 180, fill=TEAL, width=16)
    thick_line(draw, [(cx + 300, 880), (cx + 560, 880)], fill=TEAL, width=16)
    fx, fy = cx + 430, 770
    draw.polygon([(fx, fy - 150), (fx + 75, fy - 20), (fx + 50, fy + 70),
                  (fx, fy + 100), (fx - 55, fy + 65), (fx - 75, fy - 20)],
                 fill=AMBER, outline=SLATE)
    draw.line([(fx, fy - 150), (fx + 75, fy - 20), (fx + 50, fy + 70),
               (fx, fy + 100), (fx - 55, fy + 65), (fx - 75, fy - 20), (fx, fy - 150)],
              fill=SLATE, width=14, joint="curve")
    draw.polygon([(fx, fy + 20), (fx + 32, fy + 65), (fx, fy + 88), (fx - 32, fy + 62)], fill=AMBER_LIGHT)

    # Molecule-style cluster of circles (protein) at the lower right
    mx, my = 2860, 1240
    atoms = [(-110, -40, 56, TEAL), (0, -100, 50, AMBER), (100, -20, 58, TEAL_LIGHT),
             (10, 70, 52, TEAL_MID), (140, 110, 40, AMBER)]
    bonds = [(0, 1), (1, 2), (0, 3), (2, 4), (3, 4)]
    for a, b in bonds:
        ax, ay = atoms[a][0] + mx, atoms[a][1] + my
        bx, by = atoms[b][0] + mx, atoms[b][1] + my
        thick_line(draw, [(ax, ay), (bx, by)], fill=SLATE, width=12)
    for ox, oy, r, colour in atoms:
        draw.ellipse([mx + ox - r, my + oy - r, mx + ox + r, my + oy + r],
                     fill=colour, outline=SLATE, width=14)
    finish(image, "ca1")


# ---------------------------------------------------------------------------
# IM-ME1: digital kitchen scale with bowl, level spoon and shaker
# ---------------------------------------------------------------------------

def make_me1() -> None:
    image, draw = base_canvas()
    # Digital kitchen scale
    rounded(draw, [1700, 1090, 2380, 1490], 48, fill="#ffffff", outline=TEAL, width=18)
    # Display
    rounded(draw, [1790, 1230, 2080, 1340], 22, fill=TEAL_LIGHT, outline=TEAL, width=14)
    # Buttons
    draw.ellipse([2160, 1245, 2240, 1325], fill=AMBER, outline=SLATE, width=12)
    draw.ellipse([2270, 1245, 2350, 1325], fill=TEAL_MID, outline=SLATE, width=12)
    # Empty bowl on top
    draw.pieslice([1780, 820, 2300, 1220], 0, 180, fill=TEAL_LIGHT, outline=TEAL, width=18)
    draw.rectangle([1780, 1000, 2300, 1040], fill=TEAL_LIGHT)
    thick_line(draw, [(1780, 1020), (2300, 1020)], fill=TEAL, width=18)
    draw.arc([1780, 820, 2300, 1220], 0, 180, fill=TEAL, width=18)

    # Level spoon (long handle, flat top)
    sx, sy = 2420, 1100
    rounded(draw, [sx, sy, sx + 240, sy + 56], 26, fill="#ffffff", outline=SLATE, width=14)  # handle
    draw.pieslice([sx + 190, sy - 55, sx + 460, sy + 135], 0, 180, fill=TEAL_MID, outline=SLATE, width=14)
    draw.rectangle([sx + 190, sy + 40, sx + 460, sy + 66], fill=TEAL_MID)
    thick_line(draw, [(sx + 190, sy + 53), (sx + 460, sy + 53)], fill=SLATE, width=14)

    # Tall shaker bottle
    rounded(draw, [2880, 780, 3100, 1460], 60, fill="#ffffff", outline=TEAL, width=18)
    rounded(draw, [2860, 720, 3120, 850], 34, fill=TEAL, outline=TEAL, width=10)
    rounded(draw, [2950, 640, 3030, 730], 24, fill=AMBER, outline=SLATE, width=12)
    # Measurement ticks (no text)
    for i in range(5):
        y = 980 + i * 90
        thick_line(draw, [(2900, y), (2965, y)], fill=TEAL, width=12)
    finish(image, "me1")


def main() -> None:
    make_ch1()
    make_ac1()
    make_ca1()
    make_me1()
    for name in ("ch1", "ac1", "ca1", "me1"):
        path = OUT_DIR / f"{name}-bg.png"
        print(f"Wrote {path} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
