#!/usr/bin/env python
"""Apply planned internal links once their target pages exist.

Reads data/pending-links.json. Each entry has from, to, anchor and section.
The source page carries a marker comment:

    <!-- pending-link: /target | anchor text -->

When the target page exists in dist/ or src/pages/, the marker is replaced
with a list item linking to the target. Markers for missing pages are left
untouched so the HTML never links to a page that does not exist.

Standard library only.

Usage:
    python scripts/apply_pending_links.py --dry-run
    python scripts/apply_pending_links.py --apply
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(".")
PENDING_PATH = ROOT / "data" / "pending-links.json"
PAGES_PATH = ROOT / "data" / "pages.json"
SRC_PAGES = ROOT / "src" / "pages"
DIST = ROOT / "dist"


def load_pages() -> dict[str, str]:
    if not PAGES_PATH.is_file():
        return {}
    data = json.loads(PAGES_PATH.read_text(encoding="utf-8"))
    return {
        row["slug"]: row["file"]
        for row in data.get("pages", [])
        if row.get("slug") and row.get("file")
    }


def source_fragment(slug: str, pages: dict[str, str]) -> Path:
    if slug in pages:
        return SRC_PAGES / pages[slug].replace(".html", ".main.html")
    return SRC_PAGES / (slug.lstrip("/") + ".main.html")


def target_exists(target: str, pages: dict[str, str]) -> bool:
    if target in pages:
        return (DIST / pages[target]).is_file()
    rel = target.lstrip("/")
    candidates = [
        DIST / (rel + ".html"),
        DIST / rel / "index.html",
        SRC_PAGES / (rel + ".main.html"),
    ]
    return any(path.is_file() for path in candidates)


def marker_for(entry: dict) -> str:
    return f"<!-- pending-link: {entry['to']} | {entry['anchor']} -->"


def link_item(entry: dict) -> str:
    return f'<li><a href="{entry["to"]}">{entry["anchor"]}</a></li>'


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", help="Report without writing (default)")
    group.add_argument("--apply", action="store_true", help="Replace markers for existing targets")
    args = parser.parse_args()

    if not PENDING_PATH.is_file():
        print(f"Missing {PENDING_PATH}")
        return 1
    data = json.loads(PENDING_PATH.read_text(encoding="utf-8"))
    entries = data.get("links", [])
    pages = load_pages()

    ready = []
    waiting = []
    for entry in entries:
        source = source_fragment(entry["from"], pages)
        if not source.is_file():
            waiting.append((entry, "source page missing"))
            continue
        text = source.read_text(encoding="utf-8")
        marker = marker_for(entry)
        if marker not in text:
            waiting.append((entry, "marker missing or already applied"))
            continue
        if target_exists(entry["to"], pages):
            ready.append((entry, source))
        else:
            waiting.append((entry, "target page not built"))

    print(f"Pending links: {len(entries)} total, {len(ready)} ready, {len(waiting)} waiting")
    for entry, source in ready:
        print(f"  READY   {entry['from']} -> {entry['to']} ({source})")
    for entry, reason in waiting:
        print(f"  WAITING {entry['from']} -> {entry['to']} ({reason})")

    if args.apply and ready:
        by_source: dict[Path, str] = {}
        for entry, source in ready:
            text = by_source.get(source) or source.read_text(encoding="utf-8")
            text = text.replace(marker_for(entry), link_item(entry), 1)
            by_source[source] = text
        for source, text in by_source.items():
            source.write_text(text, encoding="utf-8")
            print(f"Updated {source}")
        print("Next: run npm run build:pages")
    elif args.apply:
        print("Nothing to apply.")
    elif args.dry_run:
        print("Dry run: no files written.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
