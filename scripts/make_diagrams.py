#!/usr/bin/env python
"""Generate the four in-article SVG diagrams from page data.

Standard library only. Outputs into dist/img/:
    ch2-heat-strip.svg   full chart 40 to 150 kg in 5 kg steps, RNI to 2.2 g/kg
    ac2-activity-ladder.svg  five multipliers and TDEE values for the example man
    ca2-protein-calories.svg  bars for 5 to 100 g of protein at 4 kcal per gram
    me2-spoon-compare.svg  level vs heaped spoon with a weigh-it arrow

Every diagram carries the logo mark small in the bottom-right corner.

Usage:
    python scripts/make_diagrams.py
"""

from __future__ import annotations

import csv
from pathlib import Path

OUT_DIR = Path("dist/img")
CSV_PATH = Path("src/data/protein-by-weight-uk.csv")

FONT = "Segoe UI, Helvetica, Arial, sans-serif"
TEAL = "#0f766e"
TEAL_DARK = "#115e59"
TEAL_MID = "#2dd4bf"
TEAL_LIGHT = "#ccfbf1"
AMBER = "#fbbf24"
AMBER_LIGHT = "#fef3c7"
OFF_WHITE = "#f8fafc"
SLATE = "#0f172a"
MUTED = "#475569"
LINE = "#e2e8f0"


def esc(text: object) -> str:
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(width: int, height: int, title: str, desc: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="diagram-title diagram-desc">',
        f'  <title id="diagram-title">{esc(title)}</title>',
        f'  <desc id="diagram-desc">{esc(desc)}</desc>',
        f'  <rect width="{width}" height="{height}" rx="18" fill="{OFF_WHITE}"/>',
    ]


def logo_mark(x: int, y: int, scale: float = 0.75) -> list[str]:
    return [
        f'  <g class="brand-mark" transform="translate({x} {y}) scale({scale})" aria-hidden="true">',
        f'    <rect width="48" height="48" rx="12" fill="{TEAL}"/>',
        '    <path d="M16 36.5V11.5" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round"/>',
        '    <path d="M16 14h8.4a7.1 7.1 0 0 1 0 14.2H16" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
        f'    <circle cx="36" cy="36.5" r="3.25" fill="{AMBER}"/>',
        "  </g>",
    ]


def make_ch2() -> None:
    rows = {}
    with CSV_PATH.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            rows[int(row["kg"])] = row
    weights = list(range(40, 151, 5))
    width, height = 900, 900
    cols = [
        ("RNI", "0.75 g/kg", "rni_075g", TEAL_LIGHT, SLATE),
        ("Active", "1.2 g/kg", "active_120g", "#99f6e4", SLATE),
        ("Training", "1.6 g/kg", "training_160g", TEAL_MID, SLATE),
        ("Upper", "2.0 g/kg", "upper_200g", TEAL, "#ffffff"),
        ("Upper", "2.2 g/kg", "upper_220g", AMBER_LIGHT, SLATE),
    ]
    out = svg_open(
        width,
        height,
        "Protein per day by body weight, 40 to 150 kg",
        "Grams of protein per day by body weight and grams per kilogram for 40 to 150 kg across five ranges",
    )
    out.append(f'  <text x="40" y="36" font-family="{FONT}" font-size="20" font-weight="700" fill="{SLATE}">Daily protein by body weight (g/day)</text>')
    out.append(f'  <text x="40" y="58" font-family="{FONT}" font-size="12" fill="{MUTED}">Full chart: 40 to 150 kg in 5 kg steps across all five ranges.</text>')
    left, top = 40, 76
    label_w, stone_w, col_w, row_h = 82, 104, 124, 30
    total_w = label_w + stone_w + 5 * col_w
    # Column headers
    out.append(f'  <text x="{left + 10}" y="{top + 22}" font-family="{FONT}" font-size="12" font-weight="700" fill="{MUTED}">Weight</text>')
    out.append(f'  <text x="{left + label_w + stone_w / 2:.0f}" y="{top + 22}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{MUTED}">Stone / lb</text>')
    for i, (name, rate, _, _, _) in enumerate(cols):
        x = left + label_w + stone_w + i * col_w
        out.append(f'  <text x="{x + col_w / 2:.0f}" y="{top + 12}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{SLATE}">{esc(name)}</text>')
        out.append(f'  <text x="{x + col_w / 2:.0f}" y="{top + 28}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{MUTED}">{esc(rate)}</text>')
    grid_top = top + 40
    for r, kg in enumerate(weights):
        y = grid_top + r * row_h
        if r % 2 == 0:
            out.append(f'  <rect x="{left}" y="{y}" width="{total_w}" height="{row_h}" fill="#ffffff"/>')
        out.append(f'  <text x="{left + 10}" y="{y + 20}" font-family="{FONT}" font-size="13" font-weight="700" fill="{SLATE}">{kg} kg</text>')
        out.append(f'  <text x="{left + label_w + stone_w / 2:.0f}" y="{y + 20}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{MUTED}">{esc(rows[kg]["stones_pounds"])}</text>')
        for i, (_, _, key, fill, ink) in enumerate(cols):
            x = left + label_w + stone_w + i * col_w
            value = rows[kg][key]
            out.append(f'  <rect x="{x + 3}" y="{y + 3}" width="{col_w - 6}" height="{row_h - 6}" rx="7" fill="{fill}"/>')
            out.append(f'  <text x="{x + col_w / 2:.0f}" y="{y + 20}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{ink}">{esc(value)} g</text>')
    grid_bottom = grid_top + len(weights) * row_h
    out.append(f'  <rect x="{left}" y="{grid_top}" width="{total_w}" height="{grid_bottom - grid_top}" fill="none" stroke="{LINE}" stroke-width="2" rx="10"/>')
    out.append(f'  <text x="{left}" y="{grid_bottom + 34}" font-family="{FONT}" font-size="12" fill="{MUTED}">Values match the page table, 1 kg details and CSV. Round to the nearest gram.</text>')
    out.extend(logo_mark(832, 824, 0.75))
    out.append("</svg>")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "ch2-heat-strip.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def make_ac2() -> None:
    width, height = 900, 480
    bmr = 1673.75
    levels = [
        ("Sedentary", 1.2),
        ("Light", 1.375),
        ("Moderate", 1.55),
        ("Very active", 1.725),
        ("Extra active", 1.9),
    ]
    out = svg_open(
        width,
        height,
        "Five activity levels with multipliers and example TDEE",
        "Five activity levels with multipliers and calories for a 75 kg man",
    )
    out.append(f'  <text x="48" y="44" font-family="{FONT}" font-size="20" font-weight="700" fill="{SLATE}">Five activity levels for a 75 kg man</text>')
    out.append(f'  <text x="48" y="66" font-family="{FONT}" font-size="13" fill="{MUTED}">BMR 1,673.75 kcal x multiplier = estimated daily TDEE</text>')
    base_y = 388
    x0, step_w, step_h = 48, 146, 52
    out.append(f'  <line x1="{x0}" y1="{base_y}" x2="{x0 + 5 * step_w}" y2="{base_y}" stroke="{SLATE}" stroke-width="3"/>')
    for i, (name, mult) in enumerate(levels):
        kcal = int(bmr * mult + 0.5)
        x = x0 + i * step_w
        y = base_y - (i + 1) * step_h
        fill = TEAL_LIGHT if i % 2 == 0 else "#ffffff"
        out.append(f'  <rect x="{x}" y="{y}" width="{step_w}" height="{(i + 1) * step_h}" fill="{fill}" stroke="{TEAL}" stroke-width="4"/>')
        # Amber cap on each step top
        out.append(f'  <rect x="{x + 2}" y="{y}" width="{step_w - 4}" height="8" fill="{AMBER}"/>')
        cx = x + step_w / 2
        out.append(f'  <text x="{cx:.0f}" y="{y - 28}" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="700" fill="{SLATE}">{mult:g}</text>')
        out.append(f'  <text x="{cx:.0f}" y="{y - 10}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="600" fill="{TEAL_DARK}">{kcal:,} kcal</text>')
        out.append(f'  <text x="{cx:.0f}" y="{base_y + 24}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="600" fill="{SLATE}">{esc(name)}</text>')
    out.append(f'  <text x="48" y="448" font-family="{FONT}" font-size="12" fill="{MUTED}">Example values match the page table: 2,009 / 2,301 / 2,594 / 2,887 / 3,180 kcal.</text>')
    out.extend(logo_mark(838, 424, 0.75))
    out.append("</svg>")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "ac2-activity-ladder.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def make_ca2() -> None:
    width, height = 900, 480
    out = svg_open(
        width,
        height,
        "Calories in 5 to 100 grams of protein",
        "Calories in 5 to 100 grams of protein at 4 kilocalories per gram",
    )
    out.append(f'  <text x="48" y="44" font-family="{FONT}" font-size="20" font-weight="700" fill="{SLATE}">Calories in 5 to 100 g of protein</text>')
    out.append(f'  <text x="48" y="66" font-family="{FONT}" font-size="13" fill="{MUTED}">At 4 kcal per gram. The 30 g bar gives 120 kcal.</text>')
    left, right, base_y, top_y = 64, 792, 384, 92
    out.append(f'  <line x1="{left}" y1="{base_y}" x2="{right}" y2="{base_y}" stroke="{SLATE}" stroke-width="2"/>')
    grams = list(range(5, 101, 5))
    max_kcal = 400
    slot = (right - left) / len(grams)
    bar_w = slot * 0.66
    for i, g in enumerate(grams):
        kcal = g * 4
        h = (kcal / max_kcal) * (base_y - top_y)
        x = left + i * slot + (slot - bar_w) / 2
        y = base_y - h
        fill = AMBER if g == 30 else (TEAL if g % 10 == 0 else TEAL_MID)
        out.append(f'  <rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" rx="4" fill="{fill}"/>')
        if g in (5, 10, 30, 50, 100):
            label = f"{kcal} kcal" if g == 30 else str(kcal)
            weight = "700" if g == 30 else "600"
            colour = SLATE if g == 30 else MUTED
            out.append(f'  <text x="{x + bar_w / 2:.1f}" y="{y - 8:.1f}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="{weight}" fill="{colour}">{label}</text>')
        if g % 10 == 0:
            out.append(f'  <text x="{x + bar_w / 2:.1f}" y="{base_y + 22}" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{SLATE}">{g} g</text>')
    out.append(f'  <text x="{left}" y="{base_y + 48}" font-family="{FONT}" font-size="12" fill="{MUTED}">Protein grams x 4 = kcal. Multiply the same grams by 17 for kJ.</text>')
    out.extend(logo_mark(838, 424, 0.75))
    out.append("</svg>")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "ca2-protein-calories.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def make_me2() -> None:
    width, height = 900, 360
    out = svg_open(
        width,
        height,
        "Level spoon and heaped spoon of protein powder",
        "A level spoon and a heaped spoon of protein powder next to scales",
    )
    out.append(f'  <text x="48" y="44" font-family="{FONT}" font-size="20" font-weight="700" fill="{SLATE}">Level spoon vs heaped spoon: weigh it</text>')
    # Level spoon (left)
    out.append(f'  <text x="120" y="112" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{SLATE}">Level</text>')
    out.append(f'  <rect x="36" y="170" width="120" height="16" rx="8" fill="#ffffff" stroke="{SLATE}" stroke-width="4"/>')
    out.append(f'  <path d="M132 162 h84 a34 34 0 0 1 0 48 h-84 z" fill="{TEAL_LIGHT}" stroke="{SLATE}" stroke-width="4"/>')
    out.append(f'  <line x1="132" y1="162" x2="216" y2="162" stroke="{SLATE}" stroke-width="5"/>')
    # Heaped spoon (right of level)
    out.append(f'  <text x="330" y="112" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{SLATE}">Heaped</text>')
    out.append(f'  <rect x="246" y="170" width="120" height="16" rx="8" fill="#ffffff" stroke="{SLATE}" stroke-width="4"/>')
    out.append(f'  <path d="M342 162 h84 a34 34 0 0 1 0 48 h-84 z" fill="{AMBER_LIGHT}" stroke="{SLATE}" stroke-width="4"/>')
    out.append(f'  <path d="M348 162 q42 -50 84 0 z" fill="{AMBER}" stroke="{SLATE}" stroke-width="4"/>')
    # Arrow to scales
    out.append(f'  <path d="M470 188 H540" stroke="{TEAL}" stroke-width="6" stroke-linecap="round"/>')
    out.append(f'  <path d="M528 174 L548 188 L528 202" fill="none" stroke="{TEAL}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'  <text x="506" y="160" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{TEAL_DARK}">Weigh it</text>')
    # Scale icon
    out.append(f'  <rect x="568" y="130" width="170" height="120" rx="18" fill="#ffffff" stroke="{TEAL}" stroke-width="5"/>')
    out.append(f'  <rect x="590" y="188" width="82" height="34" rx="8" fill="{TEAL_LIGHT}" stroke="{TEAL}" stroke-width="4"/>')
    out.append(f'  <circle cx="696" cy="205" r="14" fill="{AMBER}" stroke="{SLATE}" stroke-width="4"/>')
    out.append(f'  <circle cx="726" cy="205" r="10" fill="{TEAL_MID}" stroke="{SLATE}" stroke-width="4"/>')
    out.append(f'  <path d="M588 130 q65 46 130 0" fill="{TEAL_LIGHT}" stroke="{TEAL}" stroke-width="5"/>')
    out.append(f'  <text x="653" y="286" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{MUTED}">Use grams on the label</text>')
    out.append(f'  <text x="48" y="322" font-family="{FONT}" font-size="12" fill="{MUTED}">A level spoon weighs less than a heaped spoon. Check your own spoon once on scales.</text>')
    out.extend(logo_mark(838, 300, 0.75))
    out.append("</svg>")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "me2-spoon-compare.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def main() -> None:
    make_ch2()
    make_ac2()
    make_ca2()
    make_me2()
    for name in ("ch2-heat-strip.svg", "ac2-activity-ladder.svg", "ca2-protein-calories.svg", "me2-spoon-compare.svg"):
        path = OUT_DIR / name
        print(f"Wrote {path} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
