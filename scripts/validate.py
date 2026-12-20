#!/usr/bin/env python
"""Validate the built proteincalculator.uk site.

The site is generated into ``dist/`` by ``scripts/build-pages.mjs``. ``dist/`` is
the publish root, so this validator treats it as the site root. Point ``--root``
elsewhere to validate a fixture.

Usage:
    python scripts/validate.py
    python scripts/validate.py --root dist --save reports/validator-baseline.txt
    python scripts/validate.py --root scripts/tests/fixtures/good --no-pages

Exit code is 1 when any FAIL is found, 0 otherwise.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import struct
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse
from xml.etree import ElementTree

from bs4 import BeautifulSoup

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import readability  # noqa: E402
import tfidf_check  # noqa: E402

SITE = "https://proteincalculator.uk"
TODAY = date.today()

LAUNCHED_STATUSES = {"live", "launched", "published"}
NEW_PAGE_PHASE = "new-pages-1"
NEW_PAGE_MIN_FAQS = 8
NEW_PAGE_MIN_INTERNAL_LINKS = 8
NEW_PAGE_MIN_SOURCE_LINKS = 3
NEW_PAGE_MIN_PROSE_WORDS = 500
NEW_PAGE_OG_SIZE = (1200, 630)
PLACEHOLDER_MARKERS = ("TODO_OWNER", "NEEDS SOURCE", "NEEDS MEASUREMENT", "NEEDS PHOTO", "[V]")

NEW_PAGE_SCRIPTS = {
    "guides/protein-intake-chart-by-weight.html": ("calc-chart.js", 1536),
    "energy/tdee-activity-levels-explained.html": ("calc-tdee-levels.js", 6144),
    "energy/calories-in-protein-grams.html": ("calc-protein-kcal.js", 6144),
    "protein-powder/measure-protein-powder-without-a-scoop.html": ("calc-measure.js", 6144),
}

CALCULATOR_FILES = {
    "index.html",
    "goal-protein-calculator.html",
    "food-protein-calculator.html",
    "protein-scoop-calculator.html",
    "calorie-protein-calculator.html",
    "tdee-calculator.html",
    "bmi-calculator.html",
}

EXCLUDED_KEYWORDS = [
    "james smith",
    "jsa protein calculator",
    "built with science",
    "nutri score calculator online",
    "where to buy protein scoops",
    "optimum nutrition protein intake calculator",
]

ROBOTIC_PHRASES = [
    "delve",
    "unlock",
    "game-changer",
    "leverage",
    "seamless",
    "robust",
    "holistic",
    "empower",
    "myriad",
    "in today's",
    "look no further",
    "it is important to note",
]

AMERICAN_SPELLINGS = [
    ("yogurt", "yoghurt"),
    ("color", "colour"),
    ("center", "centre"),
    ("fiber", "fibre"),
    ("gray", "grey"),
    ("liter", "litre"),
    ("program", "programme"),
]

FORBIDDEN_APIS = [
    "localstorage",
    "sessionstorage",
    "document.cookie",
    "xmlhttprequest",
    "navigator.sendbeacon",
]

PASSIVE_RE = re.compile(
    r"\b(am|is|are|was|were|be|been|being)\s+[a-z]+(ed|en)\b", re.IGNORECASE
)
WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’.-]*")
HEADING_RE = re.compile(r"^h[1-6]$")


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def norm_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def visible_faq_pairs(soup: BeautifulSoup) -> list[tuple[str, str]]:
    """Return visible FAQ (question, answer) text without the + icon."""
    pairs: list[tuple[str, str]] = []
    for item in soup.select("details.faq"):
        summary = item.find("summary")
        question = ""
        if summary is not None:
            clone = BeautifulSoup(str(summary), "lxml")
            for icon in clone.select(".faq-icon"):
                icon.decompose()
            question = norm(clone.get_text(" ", strip=True))
        paragraph = item.find("p")
        answer = norm(paragraph.get_text(" ", strip=True)) if paragraph else ""
        pairs.append((question, answer))
    return pairs


def load_schema_data(name: str) -> dict:
    path = Path(__file__).resolve().parents[1] / "data" / name
    return json.loads(path.read_text(encoding="utf-8"))


def git_date_for_fragment(fragment_rel: str) -> str:
    repo_root = Path(__file__).resolve().parents[1]
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", fragment_rel],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return ""
    if result.returncode == 0:
        lines = result.stdout.strip().splitlines()
        if lines and re.fullmatch(r"\d{4}-\d{2}-\d{2}", lines[0]):
            return lines[0]
    return ""


def visible_text(node) -> str:
    if node is None:
        return ""
    clone = BeautifulSoup(str(node), "lxml")
    for bad in clone(["script", "style", "template"]):
        bad.decompose()
    return norm(clone.get_text(" ", strip=True))


def expected_canonical_for(rel: str) -> str:
    if rel == "index.html":
        return SITE + "/"
    if rel.endswith(".html"):
        rel = rel[: -len(".html")]
    return SITE + "/" + rel


def load_pages(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {row["file"]: row for row in data.get("pages", [])}


def resolve_internal(root: Path, page: Path, href: str) -> Path | None:
    href = href.split("#", 1)[0].split("?", 1)[0]
    if not href:
        return None
    if href.startswith("//"):
        return None
    if href.startswith("/"):
        target = root / unquote(href.lstrip("/"))
    else:
        target = page.parent / unquote(href)
    try:
        target = target.resolve()
        target.relative_to(root.resolve())
    except ValueError:
        return None
    return target


def internal_target_exists(root: Path, page: Path, href: str) -> bool:
    target = resolve_internal(root, page, href)
    if target is None:
        return True
    candidates = [
        target,
        Path(str(target) + ".html"),
        target / "index.html",
    ]
    if target.suffix == "":
        candidates.append(target.with_suffix(".html"))
    return any(candidate.exists() for candidate in candidates)


def gzip_len(data: bytes) -> int:
    return len(gzip.compress(data, 9))


def count_words(text: str) -> int:
    return len(WORD_RE.findall(text))


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", norm(text))
    return [part for part in parts if part.strip()]


def flatten_jsonld(data) -> list[dict]:
    nodes: list[dict] = []

    def walk(value):
        if isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, dict):
            nodes.append(value)
            for key, item in value.items():
                if key in {"@context", "@id"}:
                    continue
                if isinstance(item, (dict, list)):
                    walk(item)

    walk(data)
    return nodes


def types_of(node: dict) -> list[str]:
    value = node.get("@type")
    if isinstance(value, list):
        return [str(item) for item in value]
    if value:
        return [str(value)]
    return []


def is_new_page(row: dict) -> bool:
    return bool(row) and row.get("phase") == NEW_PAGE_PHASE


def is_draft_row(row: dict) -> bool:
    """New pages stay noindex,follow until launched (status leaves in-progress)."""
    return is_new_page(row) and row.get("status") not in LAUNCHED_STATUSES


def image_dimensions(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        index = 2
        while index + 9 < len(data):
            if data[index] != 0xFF:
                index += 1
                continue
            marker = data[index + 1]
            if marker in {0xD8, 0xD9} or 0xD0 <= marker <= 0xD7:
                index += 2
                continue
            length = struct.unpack(">H", data[index + 2 : index + 4])[0]
            if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                height, width = struct.unpack(">HH", data[index + 5 : index + 9])
                return width, height
            index += 2 + length
    return None


def validate_new_page_quality(
    soup: BeautifulSoup, scope, html: str, page: dict, root: Path, rel: str
) -> tuple[list[str], list[str]]:
    """Extra quality gates scoped to the four pages in phase new-pages-1."""
    fails: list[str] = []
    warns: list[str] = []
    main_text = visible_text(scope)
    total_words = count_words(main_text)

    # Word range from data/pages.json. The brief's word ranges exclude tables.
    clone = BeautifulSoup(str(scope), "lxml")
    for bad in clone.find_all(["table", "aside", "nav", "footer", "header", "script", "style", "template"]):
        bad.decompose()
    prose_words = count_words(norm(clone.get_text(" ", strip=True)))
    word_range = page.get("wordRange")
    if not (
        isinstance(word_range, (list, tuple))
        and len(word_range) == 2
        and all(isinstance(value, int) for value in word_range)
    ):
        fails.append("new page is missing a valid wordRange [min, max] in data/pages.json")
        word_range = None
    if word_range:
        low, high = word_range
        if not low <= prose_words <= high:
            fails.append(
                f"word count {prose_words} excluding tables is outside the brief range {low}-{high}"
            )

    # Thin content: body copy excluding tables, asides and navigation.
    min_prose = max(NEW_PAGE_MIN_PROSE_WORDS, int((word_range[0] if word_range else 1000) / 2))
    if prose_words < min_prose:
        fails.append(
            f"thin content: {prose_words} words outside tables/asides (needs at least {min_prose})"
        )

    # At least one data table.
    tables = scope.find_all("table")
    data_tables = [
        table
        for table in tables
        if table.find("th") and len(table.find_all("tr")) >= 2
    ]
    if not data_tables:
        fails.append("new page needs at least one data table with headers and rows")

    # Chart page: the CSV and visible tables must cover every whole kilogram
    # from 40 to 150 and all five g/kg ranges.
    if rel == "guides/protein-intake-chart-by-weight.html":
        csv_path = root / "data" / "protein-by-weight-uk.csv"
        if not csv_path.is_file():
            fails.append("chart page is missing data/protein-by-weight-uk.csv")
        else:
            with csv_path.open(encoding="utf-8", newline="") as handle:
                csv_rows = list(csv.DictReader(handle))
            if len(csv_rows) != 111:
                fails.append(f"chart CSV has {len(csv_rows)} rows (needs 111 for 40-150 kg)")
            by_kg = {row.get("kg"): row for row in csv_rows}
            keys = ("rni_075g", "active_120g", "training_160g", "upper_200g", "upper_220g")
            page_rows: dict[str, list[str]] = {}
            for tr in scope.find_all("tr"):
                th = tr.find("th", attrs={"scope": "row"})
                if not th:
                    continue
                weight = norm(th.get_text()).replace(" kg", "")
                cells = [norm(td.get_text()).replace(" g", "") for td in tr.find_all("td")]
                if len(cells) == 6:
                    page_rows[weight] = cells
            for kg in range(40, 151):
                key = str(kg)
                csv_row = by_kg.get(key)
                if not csv_row:
                    fails.append(f"chart CSV is missing {kg} kg")
                    continue
                expected = [csv_row.get("stones_pounds", "")] + [csv_row.get(k, "") for k in keys]
                if page_rows.get(key) != expected:
                    fails.append(f"chart table row for {kg} kg does not match the CSV")
            if not any("2.2 g/kg" in norm(th.get_text()) for th in scope.find_all("th")):
                fails.append("chart table is missing the 2.2 g/kg column")

    # Body links: internal contextual links and external primary-source links.
    link_scope = BeautifulSoup(str(scope), "lxml")
    for bad in link_scope.find_all(["aside", "nav", "footer", "header", "script", "style", "template"]):
        bad.decompose()
    internal_targets: set[str] = set()
    external_links: list[tuple[str, list[str]]] = []
    for anchor in link_scope.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or href.startswith("#"):
            continue
        if re.match(r"^(mailto:|tel:|javascript:|data:)", href, re.IGNORECASE):
            continue
        if href.startswith("//") or re.match(r"^https?://", href, re.IGNORECASE):
            rels = anchor.get("rel") or []
            if isinstance(rels, str):
                rels = rels.split()
            external_links.append((href, [str(item).lower() for item in rels]))
        else:
            target = href.split("#", 1)[0].split("?", 1)[0]
            if target:
                internal_targets.add(target)
    if len(internal_targets) < NEW_PAGE_MIN_INTERNAL_LINKS:
        fails.append(
            f"only {len(internal_targets)} unique internal body links (needs {NEW_PAGE_MIN_INTERNAL_LINKS} or more)"
        )
    with_noopener = [href for href, rels in external_links if "noopener" in rels]
    if len(with_noopener) < NEW_PAGE_MIN_SOURCE_LINKS:
        fails.append(
            f"only {len(with_noopener)} external primary-source links with rel=\"noopener\" "
            f"(needs {NEW_PAGE_MIN_SOURCE_LINKS} or more)"
        )
    without_noopener = [href for href, rels in external_links if "noopener" not in rels]
    if without_noopener:
        warns.append(f"external link without rel=\"noopener\": {without_noopener[0]}")

    # Sources list.
    sources_section = soup.find(id="sources") or scope.find(class_="source-list")
    if sources_section is None:
        fails.append("missing sources section (id=\"sources\")")
    else:
        source_links = [
            anchor["href"]
            for anchor in sources_section.find_all("a", href=True)
            if anchor["href"].strip().startswith(("http://", "https://"))
        ]
        if len(source_links) < NEW_PAGE_MIN_SOURCE_LINKS:
            fails.append(
                f"sources section has {len(source_links)} external links (needs {NEW_PAGE_MIN_SOURCE_LINKS} or more)"
            )

    # Updated date.
    page_meta = soup.find(class_="page-meta")
    meta_html = str(page_meta) if page_meta else ""
    match = re.search(
        r"Updated\s*<time[^>]+datetime=\"([0-9]{4}-[0-9]{2}-[0-9]{2})\"",
        meta_html,
        re.IGNORECASE,
    )
    if not match:
        fails.append("missing visible Updated <time datetime> in .page-meta")
    else:
        updated = match.group(1)
        try:
            parsed_updated = date.fromisoformat(updated)
        except ValueError:
            fails.append(f"Updated date is not a valid date: {updated}")
        else:
            if parsed_updated > TODAY:
                fails.append(f"Updated date is in the future: {updated}")
            expected_edit = page.get("lastSubstantiveEdit")
            if expected_edit and expected_edit != updated:
                fails.append(
                    f"Updated date {updated} does not match lastSubstantiveEdit {expected_edit}"
                )

    # Open Graph image exists at 1200x630.
    og_image = soup.find("meta", attrs={"property": "og:image"})
    if not og_image or not norm(og_image.get("content", "")):
        fails.append("missing og:image meta tag")
    else:
        image_url = norm(og_image.get("content", ""))
        parsed_url = urlparse(image_url)
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.path:
            fails.append(f"og:image is not an absolute URL: {image_url}")
        else:
            image_path = root / unquote(parsed_url.path.lstrip("/"))
            if not image_path.is_file():
                fails.append(f"og:image local file is missing: {parsed_url.path}")
            else:
                dimensions = image_dimensions(image_path)
                if dimensions != NEW_PAGE_OG_SIZE:
                    fails.append(
                        f"og:image is {dimensions or 'not a readable PNG/JPEG'} "
                        f"(needs {NEW_PAGE_OG_SIZE[0]}x{NEW_PAGE_OG_SIZE[1]})"
                    )

    # Readability thresholds.
    metrics = readability.analyze_html(html)
    for problem in readability.violations(metrics):
        fails.append(problem)

    # Part 7: brand logo assets, hero <picture>, diagram figures and image schema.
    page_path = root / rel
    for logo_rel in ("img/brand/logo.svg", "img/brand/logo-wordmark.svg"):
        if not (root / logo_rel).is_file():
            fails.append(f"missing brand logo file: {logo_rel}")

    hero = scope.find("figure", class_="hero-figure")
    hero_target: Path | None = None
    content_images = scope.find_all("img")
    if not content_images:
        fails.append("new page has no content images")
    elif hero is None or not any(image is content_images[0] for image in hero.find_all("img")):
        fails.append("first content image is not the hero figure image")
    if hero is None:
        fails.append("new page is missing the hero figure")
    else:
        picture = hero.find("picture")
        if picture is None:
            fails.append("hero image is not wrapped in <picture>")
        else:
            source_types = {
                norm(source.get("type", "")).lower(): source
                for source in picture.find_all("source")
            }
            for mime in ("image/avif", "image/webp"):
                source = source_types.get(mime)
                if source is None or not norm(source.get("srcset", "")):
                    fails.append(f"hero <picture> is missing a {mime} source")
                else:
                    for candidate in source["srcset"].split(","):
                        parts = candidate.strip().split()
                        if not parts:
                            continue
                        target = resolve_internal(root, page_path, parts[0])
                        if target is None or not target.is_file():
                            fails.append(f"hero {mime} file is missing: {parts[0]}")
        hero_img = picture.find("img") if picture else None
        if hero_img is None:
            fails.append("hero <picture> is missing the fallback <img>")
        else:
            src = norm(hero_img.get("src", ""))
            if not src.lower().endswith((".jpg", ".jpeg")):
                fails.append("hero fallback image must be a JPEG")
            hero_target = resolve_internal(root, page_path, src)
            if hero_target is None or not hero_target.is_file():
                fails.append(f"hero fallback image file is missing: {src}")
                hero_target = None
            else:
                size = hero_target.stat().st_size
                if size > 150 * 1024:
                    fails.append(f"hero image is {size:,} bytes (over 150 KB)")
                dimensions = image_dimensions(hero_target)
                if dimensions != NEW_PAGE_OG_SIZE:
                    fails.append(
                        f"hero image is {dimensions or 'not a readable JPEG'} "
                        f"(needs {NEW_PAGE_OG_SIZE[0]}x{NEW_PAGE_OG_SIZE[1]})"
                    )
            if norm(hero_img.get("width", "")) != str(NEW_PAGE_OG_SIZE[0]) or norm(
                hero_img.get("height", "")
            ) != str(NEW_PAGE_OG_SIZE[1]):
                fails.append("hero image width/height attributes must be 1200x630")
            alt = norm(hero_img.get("alt", ""))
            if not alt:
                fails.append("hero image is missing alt text")
            elif len(alt) >= 125:
                fails.append(f"hero image alt text is {len(alt)} characters (needs under 125)")
            if norm(hero_img.get("decoding", "")).lower() != "async":
                fails.append("hero image must use decoding=\"async\"")
            if norm(hero_img.get("fetchpriority", "")).lower() != "high":
                fails.append("hero image must use fetchpriority=\"high\"")
            if norm(hero_img.get("loading", "")).lower() == "lazy":
                fails.append("hero image must not use lazy loading")

    if hero_target is not None:
        for attr, label in (
            ({"property": "og:image"}, "og:image"),
            ({"name": "twitter:image"}, "twitter:image"),
        ):
            meta = soup.find("meta", attrs=attr)
            if not meta:
                fails.append(f"missing {label} meta tag")
                continue
            parsed = urlparse(norm(meta.get("content", "")))
            target = resolve_internal(root, page_path, parsed.path) if parsed.path else None
            if target is None or target.resolve() != hero_target.resolve():
                fails.append(f"{label} does not match the hero image file")

    diagram_figures = [
        figure
        for figure in scope.find_all("figure")
        if figure is not hero
        and figure.find("img", src=re.compile(r"\.svg(?:\?|$)", re.IGNORECASE))
    ]
    if not diagram_figures:
        fails.append("new page has no in-article SVG diagram figure")
    diagram_specs: list[tuple[Path, int, int, str]] = []
    for figure in diagram_figures:
        diagram_img = figure.find("img")
        src = norm(diagram_img.get("src", ""))
        target = resolve_internal(root, page_path, src)
        if target is None or not target.is_file():
            fails.append(f"diagram SVG file is missing: {src}")
            continue
        svg_text = target.read_text(encoding="utf-8", errors="replace")
        if 'class="brand-mark"' not in svg_text:
            fails.append(f"diagram SVG is missing the brand logo mark: {src}")
        width_attr = norm(diagram_img.get("width", ""))
        height_attr = norm(diagram_img.get("height", ""))
        if not width_attr.isdigit() or not height_attr.isdigit():
            fails.append(f"diagram image needs numeric width/height: {src}")
            continue
        match = re.search(r'<svg[^>]*\bwidth="(\d+)"[^>]*\bheight="(\d+)"', svg_text)
        if not match or (int(match.group(1)), int(match.group(2))) != (
            int(width_attr),
            int(height_attr),
        ):
            fails.append(f"diagram SVG size does not match the img width/height: {src}")
        if not norm(diagram_img.get("alt", "")):
            fails.append(f"diagram image is missing alt text: {src}")
        if norm(diagram_img.get("decoding", "")).lower() != "async":
            fails.append(f"diagram image must use decoding=\"async\": {src}")
        if norm(diagram_img.get("loading", "")).lower() != "lazy":
            fails.append(f"diagram image must use loading=\"lazy\": {src}")
        figcaption = figure.find("figcaption")
        caption = norm(figcaption.get_text(" ", strip=True)) if figcaption else ""
        if not caption:
            fails.append(f"diagram figure is missing a figcaption: {src}")
        diagram_specs.append((target, int(width_attr), int(height_attr), caption))

    for image in content_images:
        if hero is not None and any(image is item for item in hero.find_all("img")):
            continue
        if norm(image.get("loading", "")).lower() != "lazy":
            fails.append(f"non-hero image must use loading=\"lazy\": {image.get('src', '')}")
        if norm(image.get("decoding", "")).lower() != "async":
            fails.append(f"non-hero image must use decoding=\"async\": {image.get('src', '')}")

    jsonld_nodes: list[dict] = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        raw = script.string or script.get_text()
        try:
            jsonld_nodes.extend(flatten_jsonld(json.loads(raw)))
        except json.JSONDecodeError:
            continue  # validate_file already reports unparseable JSON-LD.
    organizations = [node for node in jsonld_nodes if "Organization" in types_of(node)]
    if not organizations:
        fails.append("new page JSON-LD is missing the Organization node")
    else:
        logo = organizations[0].get("logo")
        if not isinstance(logo, dict) or not str(logo.get("url", "")).endswith(
            "/img/brand/logo.svg"
        ):
            fails.append("Organization.logo must use /img/brand/logo.svg")
        elif (logo.get("width"), logo.get("height")) != (48, 48):
            fails.append("Organization.logo must declare width 48 and height 48")

    image_nodes = [node for node in jsonld_nodes if "ImageObject" in types_of(node)]
    primary_nodes = [
        node for node in image_nodes if str(node.get("@id", "")).endswith("#primaryimage")
    ]
    if not primary_nodes:
        fails.append("new page JSON-LD is missing the primary ImageObject")
    else:
        node = primary_nodes[0]
        for key in ("url", "width", "height", "caption"):
            if not node.get(key):
                fails.append(f"primary ImageObject is missing {key}")
        if hero_target is not None and node.get("url"):
            parsed = urlparse(str(node["url"]))
            target = resolve_internal(root, page_path, parsed.path) if parsed.path else None
            if target is None or target.resolve() != hero_target.resolve():
                fails.append("primary ImageObject url does not match the hero image")
    for target, width, height, caption in diagram_specs:
        matched = []
        for node in image_nodes:
            if not isinstance(node.get("url"), str):
                continue
            parsed = urlparse(node["url"])
            resolved = resolve_internal(root, page_path, parsed.path) if parsed.path else None
            if resolved is not None and resolved.resolve() == target.resolve():
                matched.append(node)
        if not matched:
            fails.append(f"diagram ImageObject missing from JSON-LD: {target.name}")
            continue
        node = matched[0]
        for key in ("caption", "width", "height"):
            if not node.get(key):
                fails.append(f"diagram ImageObject for {target.name} is missing {key}")
        if node.get("width") != width or node.get("height") != height:
            fails.append(f"diagram ImageObject size does not match img for {target.name}")
        if norm(str(node.get("caption", ""))) != caption:
            fails.append(f"diagram ImageObject caption does not match figcaption for {target.name}")

    articles = [node for node in jsonld_nodes if "Article" in types_of(node)]
    if not articles:
        fails.append("new page JSON-LD is missing the Article node")
    else:
        refs = articles[0].get("image")
        if isinstance(refs, dict):
            refs = [refs]
        ref_ids = {str(ref.get("@id")) for ref in refs or [] if isinstance(ref, dict)}
        if not any(ref_id.endswith("#primaryimage") for ref_id in ref_ids):
            fails.append("Article.image must reference the primary ImageObject")
        if len(ref_ids) < 1 + len(diagram_specs):
            fails.append("Article.image must reference the hero and every diagram ImageObject")

    # Part 8: script-generated JSON-LD @graph from front matter and visible content.
    ld_scripts = soup.find_all("script", attrs={"type": "application/ld+json"})
    if len(ld_scripts) != 1:
        fails.append(f"new page must have exactly one JSON-LD script (found {len(ld_scripts)})")
    else:
        raw_ld = ld_scripts[0].string or ld_scripts[0].get_text()
        try:
            ld_data = json.loads(raw_ld)
        except json.JSONDecodeError:
            ld_data = None  # validate_file reports unparseable JSON-LD.
        if ld_data is not None and not isinstance(ld_data, dict):
            fails.append("new page JSON-LD must be a single JSON object with @context and @graph")
        elif isinstance(ld_data, dict):
            canonical = ""
            for link in soup.find_all("link", href=True):
                rels = link.get("rel") or []
                if isinstance(rels, str):
                    rels = rels.split()
                if "canonical" in [str(item).lower() for item in rels]:
                    canonical = norm(link.get("href", ""))
                    break
            slug = str(page.get("slug", "")).strip()
            if slug and not slug.startswith("/"):
                slug = "/" + slug
            expected_url = f"{SITE}{slug}" if slug else ""
            if canonical and expected_url and canonical != expected_url:
                fails.append(f"canonical {canonical} does not match page row slug {expected_url}")
            page_url = canonical or expected_url
            if not page_url:
                fails.append("cannot determine page URL for JSON-LD checks")

            if ld_data.get("@context") != "https://schema.org":
                fails.append("new page JSON-LD @context must be https://schema.org")
            if set(ld_data.keys()) != {"@context", "@graph"}:
                fails.append("new page JSON-LD must have only @context and @graph at top level")
            graph = ld_data.get("@graph")
            if not isinstance(graph, list) or not graph:
                fails.append("new page JSON-LD @graph must be a non-empty list")
            elif page_url:
                defined: dict[str, dict] = {}
                for node in graph:
                    if not isinstance(node, dict):
                        fails.append("new page @graph contains a non-object node")
                        continue
                    node_id = node.get("@id")
                    if not node_id:
                        fails.append(f"top-level @graph node is missing @id: {node.get('@type')}")
                        continue
                    if node_id in defined:
                        fails.append(f"duplicate JSON-LD @id: {node_id}")
                    defined[str(node_id)] = node
                    if not types_of(node):
                        fails.append(f"JSON-LD node is missing @type: {node_id}")

                all_nodes = flatten_jsonld(graph)
                for node in all_nodes:
                    if set(node.keys()) == {"@id"}:
                        ref = str(node["@id"])
                        if ref.startswith(SITE) and ref not in defined:
                            fails.append(f"unresolved @id reference: {ref}")
                    node_types = set(types_of(node))
                    if "HowTo" in node_types:
                        fails.append("new page JSON-LD contains a HowTo node")
                    for forbidden in ("aggregateRating", "review", "reviews"):
                        if forbidden in node:
                            fails.append(f"new page JSON-LD contains a forbidden {forbidden} property")

                org_id = f"{SITE}/#organization"
                website_id = f"{SITE}/#website"
                required_ids = [
                    org_id,
                    website_id,
                    f"{page_url}#webpage",
                    f"{page_url}#article",
                    f"{page_url}#breadcrumb",
                    f"{page_url}#faq",
                    f"{page_url}#app",
                    f"{page_url}#primaryimage",
                ]
                for required_id in required_ids:
                    if required_id not in defined:
                        fails.append(f"new page JSON-LD is missing required @id: {required_id}")

                org = defined.get(org_id)
                if org is not None:
                    if "Organization" not in types_of(org):
                        fails.append("JSON-LD node #organization must be an Organization")
                    if "sameAs" in org:
                        fails.append("Organization must not have sameAs until real profiles exist")
                    if not norm(str(org.get("name", ""))):
                        fails.append("Organization.name is missing")
                    if org.get("url") != f"{SITE}/":
                        fails.append("Organization.url must be the site root")
                    logo = org.get("logo")
                    if not isinstance(logo, dict) or "ImageObject" not in types_of(logo):
                        fails.append("Organization.logo must be an ImageObject")
                    else:
                        if not str(logo.get("url", "")).endswith("/img/brand/logo.svg"):
                            fails.append("Organization.logo must use /img/brand/logo.svg")
                        if not isinstance(logo.get("width"), int) or not isinstance(
                            logo.get("height"), int
                        ):
                            fails.append("Organization.logo must declare numeric width and height")

                website = defined.get(website_id)
                if website is not None:
                    if "WebSite" not in types_of(website):
                        fails.append("JSON-LD node #website must be a WebSite")
                    if website.get("publisher") != {"@id": org_id}:
                        fails.append("WebSite.publisher must reference Organization")
                    if website.get("inLanguage") != "en-GB":
                        fails.append("WebSite.inLanguage must be en-GB")

                webpage_id = f"{page_url}#webpage"
                webpage = defined.get(webpage_id)
                if webpage is not None:
                    if "WebPage" not in types_of(webpage):
                        fails.append("JSON-LD #webpage node must include WebPage type")
                    if webpage.get("url") != page_url:
                        fails.append("WebPage.url does not match the page URL")
                    if webpage.get("inLanguage") != "en-GB":
                        fails.append("WebPage.inLanguage must be en-GB")
                    if webpage.get("isPartOf") != {"@id": website_id}:
                        fails.append("WebPage.isPartOf must reference WebSite")
                    if webpage.get("publisher") != {"@id": org_id}:
                        fails.append("WebPage.publisher must reference Organization")
                    if webpage.get("primaryImageOfPage") != {"@id": f"{page_url}#primaryimage"}:
                        fails.append("WebPage.primaryImageOfPage must reference #primaryimage")
                    if webpage.get("breadcrumb") != {"@id": f"{page_url}#breadcrumb"}:
                        fails.append("WebPage.breadcrumb must reference #breadcrumb")
                    if webpage.get("mainEntity") != {"@id": f"{page_url}#app"}:
                        fails.append("WebPage.mainEntity must reference #app")

                h1 = soup.find("h1")
                visible_h1 = norm(h1.get_text(" ", strip=True)) if h1 else ""
                meta_desc_tag = soup.find("meta", attrs={"name": "description"})
                meta_description = norm(meta_desc_tag.get("content", "")) if meta_desc_tag else ""
                published = ""
                page_meta_node = soup.find(class_="page-meta")
                if page_meta_node is not None:
                    times = page_meta_node.find_all("time")
                    if times:
                        published = norm(times[0].get("datetime", ""))
                if not visible_h1:
                    fails.append("visible H1 is missing")
                if not meta_description:
                    fails.append("meta description is missing")

                article_id = f"{page_url}#article"
                article = defined.get(article_id)
                if article is not None:
                    if "Article" not in types_of(article):
                        fails.append("JSON-LD #article node must be an Article")
                    if article.get("headline") != visible_h1:
                        fails.append("Article.headline does not equal the visible H1")
                    if article.get("description") != meta_description:
                        fails.append("Article.description does not equal the meta description")
                    if published and article.get("datePublished") != published:
                        fails.append("Article.datePublished does not equal the visible Published date")
                    if not published:
                        fails.append("Article.datePublished cannot be checked: visible Published date missing")
                    fragment_rel = (
                        f"src/pages/{rel[:-5]}.main.html"
                        if rel.endswith(".html")
                        else f"src/pages/{rel}.main.html"
                    )
                    git_modified = git_date_for_fragment(fragment_rel)
                    schema_modified = str(article.get("dateModified", ""))
                    if git_modified:
                        if schema_modified != git_modified:
                            fails.append(
                                f"Article.dateModified {schema_modified} does not equal git date {git_modified}"
                            )
                    elif not re.fullmatch(r"\d{4}-\d{2}-\d{2}", schema_modified):
                        fails.append("Article.dateModified is missing or not YYYY-MM-DD")
                    else:
                        warns.append("could not verify Article.dateModified against git history")
                    if (
                        re.fullmatch(r"\d{4}-\d{2}-\d{2}", schema_modified)
                        and published
                        and schema_modified < published
                    ):
                        fails.append("Article.dateModified is before Article.datePublished")
                    if article.get("inLanguage") != "en-GB":
                        fails.append("Article.inLanguage must be en-GB")
                    if article.get("isPartOf") != {"@id": website_id}:
                        fails.append("Article.isPartOf must reference WebSite")
                    if article.get("publisher") != {"@id": org_id}:
                        fails.append("Article.publisher must reference Organization")
                    if article.get("mainEntityOfPage") != {"@id": webpage_id}:
                        fails.append("Article.mainEntityOfPage must reference WebPage")
                    for key in ("author", "reviewedBy"):
                        if key in article:
                            fails.append(f"Article must not include {key} until Q-01")

                    # about/mentions: sameAs only from verified data/entities.json entries.
                    try:
                        entities_data = load_schema_data("entities.json")
                    except (OSError, json.JSONDecodeError) as error:
                        fails.append(f"cannot read data/entities.json: {error}")
                        entities_data = {"entities": []}
                    verified_entities: dict[str, set[str]] = {}
                    for entity in entities_data.get("entities", []):
                        if entity.get("verified") is not True or not entity.get("name"):
                            continue
                        urls: set[str] = set()
                        if entity.get("wikipedia_url"):
                            urls.add(str(entity["wikipedia_url"]))
                        if entity.get("wikidata_id"):
                            urls.add(f"https://www.wikidata.org/wiki/{entity['wikidata_id']}")
                        verified_entities[str(entity["name"]).casefold()] = urls
                    for field in ("about", "mentions"):
                        values = article.get(field)
                        if not isinstance(values, list) or not values:
                            fails.append(f"Article.{field} must be a non-empty list")
                            continue
                        for item in values:
                            if not isinstance(item, dict) or "Thing" not in types_of(item):
                                fails.append(f"Article.{field} contains a non-Thing item")
                                continue
                            name = norm(str(item.get("name", "")))
                            if not name:
                                fails.append(f"Article.{field} Thing is missing a name")
                                continue
                            same_as = item.get("sameAs")
                            allowed = verified_entities.get(name.casefold())
                            if same_as is None:
                                if allowed:
                                    fails.append(
                                        f"Article.{field} Thing {name!r} is missing verified sameAs"
                                    )
                                continue
                            if isinstance(same_as, str):
                                same_as = [same_as]
                            if not isinstance(same_as, list) or not all(
                                isinstance(url, str) for url in same_as
                            ):
                                fails.append(f"Article.{field} Thing {name!r} has invalid sameAs")
                                continue
                            if allowed is None:
                                fails.append(
                                    f"Article.{field} Thing {name!r} has sameAs but is not "
                                    "verified in data/entities.json"
                                )
                            else:
                                for url in same_as:
                                    if url not in allowed:
                                        fails.append(
                                            f"Article.{field} Thing {name!r} has unverified "
                                            f"sameAs URL: {url}"
                                        )

                    # citation: verified visible sources; dates only when verified.
                    try:
                        sources_data = load_schema_data("sources.json")
                    except (OSError, json.JSONDecodeError) as error:
                        fails.append(f"cannot read data/sources.json: {error}")
                        sources_data = {"sources": []}
                    sources_by_url = {
                        str(source.get("url", "")): source
                        for source in sources_data.get("sources", [])
                        if source.get("url")
                    }
                    citations = article.get("citation")
                    if not isinstance(citations, list) or not citations:
                        fails.append("Article.citation must be a non-empty list")
                    else:
                        cited_urls: list[str] = []
                        for citation in citations:
                            if not isinstance(citation, dict) or "CreativeWork" not in types_of(
                                citation
                            ):
                                fails.append("Article.citation item is not a CreativeWork")
                                continue
                            url = norm(str(citation.get("url", "")))
                            cited_urls.append(url)
                            if not norm(str(citation.get("name", ""))):
                                fails.append(f"citation is missing name: {url or '(no url)'}")
                            publisher = citation.get("publisher")
                            if not isinstance(publisher, dict) or not norm(
                                str(publisher.get("name", ""))
                            ):
                                fails.append(
                                    f"citation is missing publisher: {url or '(no url)'}"
                                )
                            source = sources_by_url.get(url)
                            if source is None:
                                fails.append(f"citation URL is not in data/sources.json: {url}")
                                continue
                            if source.get("verified") is not True:
                                fails.append(f"citation source is not verified: {source.get('id')}")
                            if norm(str(citation.get("name", ""))) != norm(
                                str(source.get("title", ""))
                            ):
                                fails.append(f"citation name does not match data/sources.json: {url}")
                            if isinstance(publisher, dict) and norm(
                                str(publisher.get("name", ""))
                            ) != norm(str(source.get("publisher", ""))):
                                fails.append(
                                    f"citation publisher does not match data/sources.json: {url}"
                                )
                            verified_date = source.get("datePublished")
                            if verified_date:
                                if citation.get("datePublished") != verified_date:
                                    fails.append(
                                        "citation datePublished does not match verified source "
                                        f"date: {url}"
                                    )
                            elif "datePublished" in citation:
                                fails.append(
                                    "citation has datePublished but source has no verified "
                                    f"date: {url}"
                                )
                        sources_section_for_schema = soup.find(id="sources")
                        visible_source_urls: list[str] = []
                        if sources_section_for_schema is not None:
                            for anchor in sources_section_for_schema.find_all("a", href=True):
                                href = norm(anchor.get("href", ""))
                                if href.startswith(("http://", "https://")):
                                    visible_source_urls.append(href)
                        else:
                            for source_list in scope.find_all("ul", class_="source-list"):
                                for anchor in source_list.find_all("a", href=True):
                                    href = norm(anchor.get("href", ""))
                                    if href.startswith(("http://", "https://")):
                                        visible_source_urls.append(href)
                        if cited_urls != visible_source_urls:
                            fails.append(
                                "Article.citation URLs do not match the visible sources list in order"
                            )

                    primary = defined.get(f"{page_url}#primaryimage")
                    if primary is not None:
                        if "ImageObject" not in types_of(primary):
                            fails.append("#primaryimage must be an ImageObject")
                        if not norm(str(primary.get("caption", ""))):
                            fails.append("primary ImageObject is missing caption")
                        if not isinstance(primary.get("width"), int) or not isinstance(
                            primary.get("height"), int
                        ):
                            fails.append("primary ImageObject must declare numeric width and height")
                    article_refs = article.get("image")
                    if isinstance(article_refs, dict):
                        article_refs = [article_refs]
                    article_ref_ids = {
                        str(ref.get("@id"))
                        for ref in (article_refs or [])
                        if isinstance(ref, dict) and ref.get("@id")
                    }
                    if f"{page_url}#primaryimage" not in article_ref_ids:
                        fails.append("Article.image must reference #primaryimage")
                    if len(article_ref_ids) < 1 + len(diagram_specs):
                        fails.append("Article.image must reference the hero and every diagram ImageObject")
                    for ref_id in article_ref_ids:
                        if ref_id.startswith(SITE) and ref_id not in defined:
                            fails.append(f"Article.image has unresolved @id reference: {ref_id}")

                # FAQPage must equal the visible FAQ text exactly.
                faq_node = defined.get(f"{page_url}#faq")
                if faq_node is not None:
                    if "FAQPage" not in types_of(faq_node):
                        fails.append("JSON-LD #faq node must be an FAQPage")
                    schema_pairs: list[tuple[str, str]] = []
                    main_entity = faq_node.get("mainEntity")
                    if not isinstance(main_entity, list):
                        fails.append("FAQPage.mainEntity must be a list")
                    else:
                        for question in main_entity:
                            if not isinstance(question, dict) or "Question" not in types_of(question):
                                fails.append("FAQPage contains a non-Question item")
                                continue
                            answer_node = question.get("acceptedAnswer")
                            if not isinstance(answer_node, dict) or "Answer" not in types_of(
                                answer_node
                            ):
                                fails.append("FAQPage question is missing an Answer")
                                answer_text = ""
                            else:
                                answer_text = norm(str(answer_node.get("text", "")))
                            schema_pairs.append(
                                (norm(str(question.get("name", ""))), answer_text)
                            )
                    visible_pairs = visible_faq_pairs(soup)
                    if schema_pairs != visible_pairs:
                        fails.append(
                            "FAQPage question/answer text does not equal the visible FAQ text exactly"
                        )

                # BreadcrumbList must match the visible breadcrumb trail.
                breadcrumb_node = defined.get(f"{page_url}#breadcrumb")
                if breadcrumb_node is not None:
                    if "BreadcrumbList" not in types_of(breadcrumb_node):
                        fails.append("JSON-LD #breadcrumb node must be a BreadcrumbList")
                    breadcrumb_nav = next(
                        (
                            nav
                            for nav in soup.find_all("nav")
                            if norm(nav.get("aria-label", "")).lower() == "breadcrumb"
                        ),
                        None,
                    )
                    visible_items: list[dict] = []
                    if breadcrumb_nav is not None:
                        ordered = breadcrumb_nav.find("ol")
                        if ordered is not None:
                            list_items = ordered.find_all("li", recursive=False)
                        else:
                            list_items = breadcrumb_nav.find_all("li", recursive=False)
                        for li in list_items:
                            if str(li.get("aria-hidden", "")).lower() == "true":
                                continue
                            anchor = li.find("a", href=True)
                            current = li.find("span", attrs={"aria-current": "page"})
                            if anchor is not None:
                                name = norm(anchor.get_text(" ", strip=True))
                                item_url = urljoin(page_url, norm(anchor.get("href", "")))
                            elif current is not None:
                                name = norm(current.get_text(" ", strip=True))
                                item_url = page_url
                            else:
                                continue
                            if name:
                                visible_items.append(
                                    {
                                        "@type": "ListItem",
                                        "position": len(visible_items) + 1,
                                        "name": name,
                                        "item": item_url,
                                    }
                                )
                    if breadcrumb_node.get("itemListElement") != visible_items:
                        fails.append("BreadcrumbList does not match the visible breadcrumb trail")

                # WebApplication fields.
                app_node = defined.get(f"{page_url}#app")
                if app_node is not None:
                    if "WebApplication" not in types_of(app_node):
                        fails.append("JSON-LD #app node must be a WebApplication")
                    if not norm(str(app_node.get("name", ""))):
                        fails.append("WebApplication.name is missing")
                    if app_node.get("applicationCategory") != "HealthApplication":
                        fails.append("WebApplication.applicationCategory must be HealthApplication")
                    if app_node.get("operatingSystem") != "Web":
                        fails.append("WebApplication.operatingSystem must be Web")
                    if app_node.get("isAccessibleForFree") is not True:
                        fails.append("WebApplication.isAccessibleForFree must be true")
                    if (
                        app_node.get("browserRequirements")
                        != "Live results need JavaScript. A static example works without it."
                    ):
                        fails.append(
                            "WebApplication.browserRequirements must use the required wording"
                        )
                    if app_node.get("url") != f"{page_url}#app":
                        fails.append("WebApplication.url must equal the page URL#app")
                    if app_node.get("publisher") != {"@id": org_id}:
                        fails.append("WebApplication.publisher must reference Organization")

    return fails, warns


def validate_file(path: Path, root: Path, pages: dict[str, dict]) -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    rel = path.relative_to(root).as_posix()
    html = path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(html, "lxml")
    page = pages.get(rel, {})
    kind = page.get("type")
    if kind is None:
        kind = "calculator" if rel in CALCULATOR_FILES else "unknown"

    # 1. Headings and main landmarks
    main = soup.find("main")
    if soup.find_all("main") and len(soup.find_all("main")) > 1:
        fails.append("more than one <main>")
    scope = main or soup.body or soup
    h1s = scope.find_all("h1")
    if len(h1s) != 1:
        fails.append(f"expected exactly one h1, found {len(h1s)}")
    previous = 0
    for heading in scope.find_all(HEADING_RE):
        level = int(heading.name[1])
        if previous and level > previous + 1:
            fails.append(
                f"skipped heading level: {heading.name} after h{previous} ({norm(heading.get_text())})"
            )
        previous = level

    # 2. Title, description and canonical
    title = norm(soup.title.get_text()) if soup.title else ""
    if not title:
        fails.append("missing <title>")
    elif len(title) > 60:
        fails.append(f"title is {len(title)} characters (over 60): {title}")
    description_tag = soup.find("meta", attrs={"name": "description"})
    description = norm(description_tag.get("content", "")) if description_tag else ""
    if not description:
        fails.append("missing meta description")
    elif not 120 <= len(description) <= 155:
        fails.append(f"meta description is {len(description)} characters (needs 120-155)")
    canonical_tag = soup.find("link", attrs={"rel": "canonical"})
    canonical = norm(canonical_tag.get("href", "")) if canonical_tag else ""
    rel = path.relative_to(root).as_posix()
    expected = expected_canonical_for(rel)
    if not canonical:
        fails.append("missing canonical link")
    elif canonical.endswith(".html"):
        fails.append(f"canonical ends in .html: {canonical}")
    elif canonical != expected:
        fails.append(f"canonical is {canonical}, expected {expected}")

    # 3. Internal links: relative, extensionless clean paths.
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or href.startswith("#"):
            continue
        if re.match(r"^(https?:|mailto:|tel:|javascript:|data:)", href, re.IGNORECASE):
            continue
        if href.startswith("//"):
            continue
        local = href.split("#", 1)[0].split("?", 1)[0]
        if local.startswith("/"):
            fails.append(f"internal link is root-relative: {href}")
        elif local.endswith(".html"):
            fails.append(f"internal link ends in .html: {href}")
        if not internal_target_exists(root, path, href):
            fails.append(f"internal link target missing: {href}")

    # 4. Footer headings
    footer = soup.find("footer")
    if footer:
        for heading in footer.find_all(HEADING_RE):
            fails.append(f"footer uses <{heading.name}>: {norm(heading.get_text())}")

    # 5. JSON-LD
    jsonld_nodes: list[dict] = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        raw = script.string or script.get_text()
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as error:
            fails.append(f"JSON-LD does not parse: {error}")
            continue
        jsonld_nodes.extend(flatten_jsonld(data))
    for node in jsonld_nodes:
        if "HowTo" in types_of(node):
            fails.append("JSON-LD contains a HowTo node")
    defined_ids = {node.get("@id") for node in jsonld_nodes if node.get("@id")}
    for node in jsonld_nodes:
        keys = set(node.keys())
        node_id = node.get("@id")
        if keys == {"@id"} and node_id and str(node_id).startswith(SITE) and node_id not in defined_ids:
            fails.append(f"unresolved @id reference: {node_id}")

    faq_nodes = [node for node in jsonld_nodes if "FAQPage" in types_of(node)]
    visible_faqs = soup.select("details.faq")
    strict_faq = is_new_page(page)
    if faq_nodes:
        if not visible_faqs:
            fails.append("FAQPage JSON-LD exists but no visible details.faq blocks")
        else:
            visible_q = [norm_key(item.find("summary").get_text()) for item in visible_faqs if item.find("summary")]
            visible_a = []
            for item in visible_faqs:
                summary = item.find("summary")
                answer = norm_key(item.get_text(" ", strip=True))
                if summary:
                    answer = answer.replace(norm_key(summary.get_text()), "", 1).strip()
                visible_a.append(answer)
            schema_questions: list[str] = []
            for faq in faq_nodes:
                entities = faq.get("mainEntity", [])
                if isinstance(entities, dict):
                    entities = [entities]
                for entity in entities:
                    if "Question" not in types_of(entity):
                        continue
                    name = norm_key(entity.get("name", ""))
                    schema_questions.append(name)
                    answer_node = entity.get("acceptedAnswer", {})
                    if isinstance(answer_node, list):
                        answer_node = answer_node[0] if answer_node else {}
                    answer = norm_key(answer_node.get("text", ""))
                    if name and name not in visible_q:
                        fails.append(f"FAQ question not visible: {entity.get('name', '')[:70]}")
                    if answer and answer not in visible_a:
                        fails.append(f"FAQ answer not visible: {entity.get('name', '')[:70]}")
            if strict_faq:
                if len(schema_questions) != len(visible_faqs):
                    fails.append(
                        f"FAQ schema has {len(schema_questions)} questions but page shows "
                        f"{len(visible_faqs)} details.faq blocks"
                    )
                for question in visible_q:
                    if question not in schema_questions:
                        fails.append(f"visible FAQ question missing from FAQ schema: {question[:60]}")
    elif strict_faq:
        fails.append("new page is missing FAQPage JSON-LD")

    # 6. Robots: new pages stay noindex,follow until launched; other pages index,follow
    robots_tag = soup.find("meta", attrs={"name": "robots"})
    robots = (robots_tag.get("content", "") if robots_tag else "").lower()
    draft = is_draft_row(page)
    if draft:
        if "noindex" not in robots:
            fails.append("draft page must be noindex,follow until launched")
        if "follow" not in robots:
            fails.append("draft page is missing follow")
    else:
        if "noindex" in robots or "index" not in robots:
            fails.append("page is not indexable")
        if "follow" not in robots:
            fails.append("page is missing follow")

    # 6b. Placeholders are forbidden on indexable pages; drafts warn until launch
    for marker in PLACEHOLDER_MARKERS:
        if marker in html:
            if draft:
                warns.append(f"placeholder {marker} on a draft page (remove before launch)")
            else:
                fails.append(f"placeholder {marker} on an indexable page")

    # 7. FAQ count on calculators and guides
    if kind in {"calculator", "guide"}:
        minimum_faqs = NEW_PAGE_MIN_FAQS if is_new_page(page) else 7
        if len(visible_faqs) < minimum_faqs:
            fails.append(f"only {len(visible_faqs)} visible FAQs (needs {minimum_faqs} or more)")

    # 7b. Extra quality gates scoped to the four new pages
    if is_new_page(page):
        extra_fails, extra_warns = validate_new_page_quality(soup, scope, html, page, root, rel)
        fails.extend(extra_fails)
        warns.extend(extra_warns)

    # 8. Images
    for image in soup.find_all("img"):
        if image.get("alt") is None:
            fails.append(f"image without alt: {image.get('src', '')}")
        if not image.get("width") or not image.get("height"):
            fails.append(f"image without width/height: {image.get('src', '')}")

    # 9. JavaScript and CSS budgets
    scripts = soup.find_all("script")
    inline_js = []
    external_js = []
    external_srcs = []
    external_targets = []
    for script in scripts:
        if (script.get("type") or "").lower() == "application/ld+json":
            continue
        src = script.get("src")
        if src:
            parsed = urlparse(src)
            if parsed.scheme in {"http", "https"}:
                fails.append(f"external script: {src}")
                continue
            if src.startswith("//"):
                fails.append(f"external script: {src}")
                continue
            target = resolve_internal(root, path, src)
            if target and target.exists():
                external_js.append(target.read_bytes())
                external_srcs.append(src)
                external_targets.append(target.resolve())
            else:
                fails.append(f"missing script file: {src}")
        else:
            inline_js.append((script.string or script.get_text() or "").encode("utf-8"))
    own_script = NEW_PAGE_SCRIPTS.get(rel)
    if own_script:
        own_name, own_budget = own_script
        expected_target = (root / "js" / own_name).resolve()
        if inline_js:
            fails.append("new page must not contain inline JavaScript")
        if len(external_srcs) != 1 or len(external_targets) != 1 or external_targets[0] != expected_target:
            fails.append(f"new page must load exactly one own script: js/{own_name}")
        elif gzip_len(b"".join(external_js)) > own_budget:
            fails.append(
                f"new page JavaScript is {gzip_len(b''.join(external_js))} bytes gzip "
                f"(over {own_budget / 1024:g} KB)"
            )
    elif rel not in CALCULATOR_FILES and (inline_js or external_js):
        fails.append("non-calculator page loads JavaScript")
    if kind == "calculator":
        total_js = b"\n".join(external_js + inline_js)
        if gzip_len(total_js) > 8 * 1024:
            fails.append(f"calculator JavaScript is {gzip_len(total_js)} bytes gzip (over 8 KB)")

    css_bytes = b""
    for link in soup.find_all("link", attrs={"rel": "stylesheet"}):
        href = link.get("href", "")
        if href.startswith(("http://", "https://", "//")):
            fails.append(f"external stylesheet: {href}")
            continue
        target = resolve_internal(root, path, href)
        if target and target.exists():
            css_bytes += target.read_bytes()
        else:
            fails.append(f"missing stylesheet: {href}")
    if css_bytes and gzip_len(css_bytes) > 20 * 1024:
        fails.append(f"CSS is {gzip_len(css_bytes)} bytes gzip (over 20 KB)")

    # 10. Forbidden APIs, anywhere in HTML or JS
    haystacks = [(rel, html.lower())]
    for js_file in root.rglob("*.js"):
        haystacks.append((js_file.relative_to(root).as_posix(), js_file.read_text(encoding="utf-8", errors="replace").lower()))
    for name, haystack in haystacks:
        for api in FORBIDDEN_APIS:
            if api in haystack:
                fails.append(f"forbidden API {api} in {name}")
        if re.search(r"<script[^>]+src=[\"']https?://", haystack):
            fails.append(f"external script in {name}")

    # 12. Excluded keywords
    text = visible_text(scope).lower()
    for keyword in EXCLUDED_KEYWORDS:
        if keyword in text:
            fails.append(f"excluded keyword present: {keyword}")

    # WARN: sentence length, passive voice, first sentence after h2
    sentences = split_sentences(text)
    if sentences:
        long_sentences = [sentence for sentence in sentences if count_words(sentence) > 25]
        share = len(long_sentences) / len(sentences)
        if share > 0.10:
            warns.append(f"{len(long_sentences)} of {len(sentences)} sentences are over 25 words ({share:.0%})")
        passive = [sentence for sentence in sentences if PASSIVE_RE.search(sentence)]
        if len(passive) / len(sentences) > 0.10:
            warns.append(f"passive voice in {len(passive)} of {len(sentences)} sentences")
    for heading in scope.find_all("h2"):
        sibling = heading.find_next_sibling()
        while sibling is not None and getattr(sibling, "name", None) not in {"p", "ul", "ol", "table", "div"}:
            sibling = sibling.find_next_sibling()
        if sibling is not None:
            first = split_sentences(visible_text(sibling))
            if first and count_words(first[0]) > 30:
                warns.append(f"first sentence after h2 is {count_words(first[0])} words: {norm(heading.get_text())[:50]}")

    # WARN: American spellings and robotic phrases
    for american, british in AMERICAN_SPELLINGS:
        if re.search(rf"\b{re.escape(american)}\b", text, re.IGNORECASE):
            warns.append(f"American spelling: {american} (use {british})")
    for phrase in ROBOTIC_PHRASES:
        if phrase in text:
            warns.append(f"robotic phrase: {phrase}")
    if "\u2014" in html:
        warns.append("em dash found (U+2014)")

    # WARN: primary keyword placement and density
    primary = (page.get("primaryKeyword") or "").lower()
    if primary:
        h1_text = " ".join(norm(item.get_text()) for item in h1s).lower()
        h2_text = " ".join(norm(item.get_text()) for item in scope.find_all("h2")).lower()
        first_words = " ".join(text.split()[:100])
        if primary not in title.lower():
            warns.append(f"primary keyword missing from title: {primary}")
        if primary not in h1_text:
            warns.append(f"primary keyword missing from h1: {primary}")
        if primary not in description.lower():
            warns.append(f"primary keyword missing from meta description: {primary}")
        if primary not in first_words:
            warns.append(f"primary keyword missing from first 100 words: {primary}")
        if primary not in h2_text:
            warns.append(f"primary keyword missing from any h2: {primary}")
        words = count_words(text)
        count = text.count(primary)
        if words and count / words * 100 > 1.5:
            warns.append(f"primary keyword density {count / words * 100:.2f}% is over 1.5%")
        for secondary in page.get("ownedKeywords", []):
            occurrences = text.count(secondary.lower())
            if occurrences > 2:
                warns.append(f"secondary keyword used {occurrences} times: {secondary}")

    # WARN: range table without a source
    for table in scope.find_all("table"):
        header = norm(table.get_text(" ", strip=True)).lower()
        if "g/kg" in header:
            header_cells = [norm(cell.get_text()).lower() for cell in table.find_all("th")]
            has_source_column = any("source" in cell for cell in header_cells)
            for row in table.find_all("tr"):
                cells = row.find_all(["td", "th"])
                if not cells or row.find("th"):
                    continue
                if not has_source_column and not row.get("data-source"):
                    warns.append("range table row has no data-source or Source column")
                    break

    return fails, warns


def validate_pages(data_path: Path, root: Path) -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    if not data_path.exists():
        return fails, warns
    rows = json.loads(data_path.read_text(encoding="utf-8")).get("pages", [])
    seen: dict[str, str] = {}
    for row in rows:
        keyword = row.get("primaryKeyword")
        if not keyword:
            continue
        key = keyword.lower()
        if key in seen:
            fails.append(f"duplicate primary keyword '{keyword}' in {seen[key]} and {row.get('file')}")
        seen[key] = row.get("file", "")
    # Cannibalisation and duplicate H2 warnings
    page_text: dict[str, dict] = {}
    for row in rows:
        file_path = root / row.get("file", "")
        if not file_path.exists():
            continue
        soup = BeautifulSoup(file_path.read_text(encoding="utf-8", errors="replace"), "lxml")
        scope = soup.find("main") or soup.body or soup
        page_text[row.get("file", "")] = {
            "title": norm(soup.title.get_text()) if soup.title else "",
            "h1": " ".join(norm(item.get_text()) for item in scope.find_all("h1")),
            "h2": [norm(item.get_text()) for item in scope.find_all("h2")],
        }
    for row in rows:
        keyword = (row.get("primaryKeyword") or "").lower()
        if not keyword:
            continue
        for other, values in page_text.items():
            if other == row.get("file"):
                continue
            combined = " ".join([values["title"], values["h1"], " ".join(values["h2"])]).lower()
            if keyword in combined:
                warns.append(f"cannibalisation: '{keyword}' also appears in {other}")
    h2_counts: dict[str, list[str]] = {}
    for file_name, values in page_text.items():
        for heading in values["h2"]:
            h2_counts.setdefault(norm_key(heading), []).append(file_name)
    for heading, files in h2_counts.items():
        if heading and len(files) > 1:
            warns.append(f"same h2 on {len(files)} pages: {heading[:60]}")
    return fails, warns


def validate_sitemap(root: Path) -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    path = root / "sitemap.xml"
    if not path.exists():
        return fails, warns
    try:
        tree = ElementTree.parse(path)
    except ElementTree.ParseError as error:
        return [f"sitemap.xml does not parse: {error}"], warns
    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [norm(loc.text) for loc in tree.findall(".//sm:loc", namespace)]
    if len(urls) != len(set(urls)):
        fails.append("sitemap contains duplicate URLs")
    for url in urls:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            fails.append(f"sitemap URL is not absolute: {url}")
            continue
        if url.endswith(".html"):
            fails.append(f"sitemap URL ends in .html: {url}")
        rel = parsed.path.strip("/")
        target = root / (rel or "index.html")
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            candidate = root / (rel + ".html")
            if candidate.exists():
                target = candidate
        if not target.exists():
            fails.append(f"sitemap URL has no local file: {url}")
            continue
        soup = BeautifulSoup(target.read_text(encoding="utf-8", errors="replace"), "lxml")
        robots_tag = soup.find("meta", attrs={"name": "robots"})
        robots = (robots_tag.get("content", "") if robots_tag else "").lower()
        if "noindex" in robots:
            fails.append(f"sitemap includes a noindex page: {url}")
    for lastmod in tree.findall(".//sm:lastmod", namespace):
        value = norm(lastmod.text)
        if value[:10] > TODAY.isoformat():
            fails.append(f"sitemap lastmod is in the future: {value}")
    return fails, warns


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the built site.")
    parser.add_argument("--root", default="dist", help="Site root to scan (default: dist)")
    parser.add_argument("--pages", default="data/pages.json", help="Path to pages.json")
    parser.add_argument("--keywords", default="data/keyword-map.csv", help="Path to keyword-map.csv")
    parser.add_argument("--save", help="Write the text report to this path")
    parser.add_argument("--no-pages", action="store_true", help="Skip pages.json keyword checks")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"Root does not exist: {root}")
        return 1
    pages = {} if args.no_pages else load_pages(Path(args.pages))

    files = sorted([path for path in root.rglob("*.html") if path.is_file()])
    rows = []
    total_fails = 0
    total_warns = 0
    lines: list[str] = []
    for path in files:
        rel = path.relative_to(root).as_posix()
        fails, warns = validate_file(path, root, pages)
        status = "FAIL" if fails else ("WARN" if warns else "PASS")
        total_fails += len(fails)
        total_warns += len(warns)
        rows.append((rel, status, len(fails), len(warns)))
        if fails or warns:
            lines.append(f"\n{rel}")
            for message in fails:
                lines.append(f"  FAIL  {message}")
            for message in warns:
                lines.append(f"  WARN  {message}")

    page_fails, page_warns = ([], []) if args.no_pages else validate_pages(Path(args.pages), root)
    if not args.no_pages and pages and Path(args.pages).exists():
        raw_rows = json.loads(Path(args.pages).read_text(encoding="utf-8")).get("pages", [])
        tfidf_results, _tfidf_missing = tfidf_check.check_targets(
            root, raw_rows, Path(args.keywords)
        )
        for result in tfidf_results:
            if not result.get("strict"):
                continue
            for message in result["fails"]:
                page_fails.append(f"[tfidf] {result['file']}: {message}")
            for message in result["warns"]:
                page_warns.append(f"[tfidf] {result['file']}: {message}")
    sitemap_fails, sitemap_warns = validate_sitemap(root)
    total_fails += len(page_fails) + len(sitemap_fails)
    total_warns += len(page_warns) + len(sitemap_warns)

    report = []
    report.append(f"Validator report for {root}")
    report.append(f"Date: {TODAY.isoformat()}")
    report.append("")
    report.append(f"{'FILE':<58} {'STATUS':<7} {'FAIL':>4} {'WARN':>4}")
    report.append("-" * 78)
    for rel, status, fail_count, warn_count in rows:
        report.append(f"{rel:<58} {status:<7} {fail_count:>4} {warn_count:>4}")
    if page_fails or page_warns:
        report.append("\ndata/pages.json")
        for message in page_fails:
            report.append(f"  FAIL  {message}")
        for message in page_warns:
            report.append(f"  WARN  {message}")
    if sitemap_fails or sitemap_warns:
        report.append("\nsitemap.xml")
        for message in sitemap_fails:
            report.append(f"  FAIL  {message}")
        for message in sitemap_warns:
            report.append(f"  WARN  {message}")
    report.extend(lines)
    report.append("")
    report.append(
        f"Summary: {len(files)} pages, {total_fails} fail(s), {total_warns} warning(s)"
    )
    text = "\n".join(report) + "\n"
    print(text)
    if args.save:
        save_path = Path(args.save)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_text(text, encoding="utf-8")
    return 1 if total_fails else 0


if __name__ == "__main__":
    sys.exit(main())
