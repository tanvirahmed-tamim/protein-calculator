#!/usr/bin/env python3
"""Launch one new page after the pre-launch gates pass.

The command flips one page in ``phase: new-pages-1`` from ``noindex,follow`` to
indexable, marks its row in ``data/pages.json`` as live, and rebuilds pages,
JSON-LD and the sitemap. It refuses to change anything if any gate fails.

Gates checked before any file is changed:
- the slug is in data/pages.json, still in phase new-pages-1 and not live yet;
- the trust pages /authors, /methodology, /sources and /editorial-policy exist
  locally, are indexable and are live with their own canonical URL;
- the built page has no [V], NEEDS or TODO_OWNER markers left;
- the Article JSON-LD has named Person author and reviewedBy entries and both
  names are shown in the visible page text;
- every visible source link is verified in data/sources.json (at least 3);
- the validator reports 0 FAIL for the page (WARNs are listed; add
  --strict-warnings to block on them too).

Standard library only.

Usage:
    python3 scripts/launch.py /guides/protein-intake-chart-by-weight
    python3 scripts/launch.py guides/protein-intake-chart-by-weight --dry-run
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import date
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://proteincalculator.uk"
TRUST_SLUGS = ("/authors", "/methodology", "/sources", "/editorial-policy")
LAUNCHED_STATUSES = {"live", "launched", "published"}
PLACEHOLDER_MARKERS = ("[V]", "NEEDS", "TODO_OWNER")
USER_AGENT = "proteincalculator-launch/1.0 (+https://proteincalculator.uk/)"


def norm(text: str | None) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


class HeadFields(HTMLParser):
    """Collect title, robots meta and canonical link from an HTML page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.robots = ""
        self.canonical = ""
        self._in_title = False
        self._title_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        values = {key.lower(): (value or "") for key, value in attrs}
        if tag == "meta" and values.get("name", "").lower() == "robots":
            self.robots = norm(values.get("content", ""))
        elif tag == "link":
            rels = values.get("rel", "").lower().split()
            if "canonical" in rels:
                self.canonical = norm(values.get("href", ""))
        elif tag == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)

    def close(self) -> None:
        super().close()
        self.title = norm("".join(self._title_parts))


def parse_head(html: str) -> HeadFields:
    parser = HeadFields()
    parser.feed(html)
    parser.close()
    return parser


def visible_text(html: str) -> str:
    text = re.sub(
        r"<(script|style|template)\b[^>]*>.*?</\1>",
        " ",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    text = re.sub(r"<[^>]+>", " ", text)
    return norm(unescape(text))


def source_links(html: str) -> list[str]:
    section = re.search(
        r'<section[^>]*\bid=["\']sources["\'][^>]*>(.*?)</section>',
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if section is None:
        section = re.search(
            r'<ul[^>]*class=["\'][^"\']*source-list[^"\']*["\'][^>]*>(.*?)</ul>',
            html,
            flags=re.IGNORECASE | re.DOTALL,
        )
    if section is None:
        return []
    return [
        norm(unescape(href))
        for href in re.findall(
            r'<a\b[^>]*\bhref=["\'](https?://[^"\']+)["\']',
            section.group(1),
            flags=re.IGNORECASE,
        )
    ]


def jsonld_nodes(html: str) -> tuple[list[dict], str]:
    scripts = re.findall(
        r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if len(scripts) != 1:
        return [], f"expected exactly one JSON-LD block, found {len(scripts)}"
    try:
        data = json.loads(scripts[0])
    except json.JSONDecodeError as error:
        return [], f"JSON-LD does not parse: {error}"
    if isinstance(data, dict) and isinstance(data.get("@graph"), list):
        return [node for node in data["@graph"] if isinstance(node, dict)], ""
    if isinstance(data, dict):
        return [data], ""
    return [], "JSON-LD top level is not an object"


def node_types(node: dict) -> list[str]:
    value = node.get("@type")
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [str(item) for item in value]
    return []


def person_names(nodes: list[dict], article: dict, key: str) -> list[str]:
    value = article.get(key)
    items = value if isinstance(value, list) else [value] if value else []
    by_id = {node.get("@id"): node for node in nodes if node.get("@id")}
    names: list[str] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        node = by_id.get(item.get("@id"), {}) if set(item) == {"@id"} else item
        if "Person" not in node_types(node):
            continue
        name = norm(str(node.get("name", "")))
        if name:
            names.append(name)
    return names


def fetch(url: str, timeout: float) -> tuple[int | None, str, str]:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", "replace")
            return response.status, body, ""
    except urllib.error.HTTPError as error:
        return error.code, "", f"HTTP {error.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        return None, "", str(error)


def normalize_slug(value: str) -> str:
    slug = value.strip()
    if not slug.startswith("/"):
        slug = "/" + slug
    return slug.rstrip("/") or "/"


def check_trust_pages(site: str, timeout: float, rows_by_slug: dict[str, dict]) -> list[str]:
    fails: list[str] = []
    local_ok = True
    for slug in TRUST_SLUGS:
        row = rows_by_slug.get(slug, {})
        rel = row.get("file") or (slug.strip("/") + ".html")
        path = ROOT / "dist" / rel
        if not path.is_file():
            fails.append(f"trust page missing locally: dist/{rel}")
            local_ok = False
            continue
        fields = parse_head(path.read_text(encoding="utf-8", errors="replace"))
        robots = fields.robots.lower()
        if "noindex" in robots or "index" not in robots:
            fails.append(f"trust page is not indexable locally: {slug} ({fields.robots or 'no robots'})")
            local_ok = False
    if not local_ok:
        return fails

    for slug in TRUST_SLUGS:
        expected_url = site.rstrip("/") + slug
        status, body, error = fetch(expected_url, timeout)
        if error or status != 200:
            fails.append(f"trust page is not live: {slug} ({error or f'HTTP {status}'})")
            continue
        fields = parse_head(body)
        robots = fields.robots.lower()
        if "noindex" in robots or "index" not in robots:
            fails.append(f"live trust page is not indexable: {slug} ({fields.robots or 'no robots'})")
        if fields.canonical != expected_url:
            fails.append(
                f"live trust page canonical is {fields.canonical or '(missing)'}, expected {expected_url}"
            )
    return fails


def check_validator(rel: str, strict_warnings: bool) -> tuple[list[str], list[str]]:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate.py"), "--root", str(ROOT / "dist")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    output = result.stdout + result.stderr
    match = re.search(
        rf"^{re.escape(rel)}\s+(PASS|WARN|FAIL)\s+(\d+)\s+(\d+)\s*$",
        output,
        flags=re.MULTILINE,
    )
    if match is None:
        return [f"validator did not report a row for {rel}"], []
    fails_count = int(match.group(2))
    warns_count = int(match.group(3))
    fails: list[str] = []
    warns: list[str] = []
    if fails_count:
        fails.append(f"validator reports {fails_count} FAIL for {rel}")
    if warns_count:
        warns.append(f"validator reports {warns_count} WARN for {rel}")
        if strict_warnings:
            fails.append("validator WARNs block launch because --strict-warnings is set")
    detail = re.search(
        rf"^{re.escape(rel)}\n((?:  (?:FAIL|WARN)  .*\n)+)",
        output,
        flags=re.MULTILINE,
    )
    if detail:
        for line in detail.group(1).splitlines():
            if line.strip().startswith("FAIL"):
                fails.append("validator: " + line.strip()[6:].strip())
            elif line.strip().startswith("WARN"):
                warns.append("validator: " + line.strip()[6:].strip())
    return list(dict.fromkeys(fails)), list(dict.fromkeys(warns))


def update_build_config(rel: str) -> None:
    path = ROOT / "scripts" / "build-pages.mjs"
    text = path.read_text(encoding="utf-8")
    anchor = f'file: "{rel}"'
    index = text.find(anchor)
    if index == -1:
        raise RuntimeError(f"page config not found in scripts/build-pages.mjs: {rel}")
    match = re.search(r"noindex:\s*true\s*,", text[index:])
    if match is None:
        raise RuntimeError(f"noindex: true not found after {anchor} in scripts/build-pages.mjs")
    start = index + match.start()
    end = index + match.end()
    text = text[:start] + "noindex: false," + text[end:]
    path.write_text(text, encoding="utf-8")


def update_pages_json(slug: str) -> None:
    path = ROOT / "data" / "pages.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for row in data.get("pages", []):
        if row.get("slug") == slug:
            row["status"] = "live"
            break
    else:
        raise RuntimeError(f"slug not found in data/pages.json: {slug}")
    data["updated"] = date.today().isoformat()
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_build() -> None:
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("node is not on PATH")
    steps = [
        [node, "scripts/build-pages.mjs"],
        [sys.executable, "scripts/build_schema.py"],
        [sys.executable, "scripts/build_sitemap.py"],
    ]
    for command in steps:
        print("Running:", " ".join(command))
        result = subprocess.run(command, cwd=ROOT, check=False)
        if result.returncode != 0:
            raise RuntimeError(f"build step failed ({result.returncode}): {' '.join(command)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug", help="Page slug, with or without a leading slash")
    parser.add_argument("--dry-run", action="store_true", help="Check gates and report without writing")
    parser.add_argument("--site", default=SITE, help="Production site origin for live trust checks")
    parser.add_argument("--timeout", type=float, default=20.0, help="Live request timeout in seconds")
    parser.add_argument(
        "--strict-warnings",
        action="store_true",
        help="Treat validator WARNs for this page as blocking",
    )
    args = parser.parse_args()

    slug = normalize_slug(args.slug)
    pages_path = ROOT / "data" / "pages.json"
    pages_data = json.loads(pages_path.read_text(encoding="utf-8"))
    rows = pages_data.get("pages", [])
    rows_by_slug = {row.get("slug"): row for row in rows}
    row = rows_by_slug.get(slug)
    if row is None:
        print(f"LAUNCH BLOCKED: slug not found in data/pages.json: {slug}", file=sys.stderr)
        return 1

    fails: list[str] = []
    warns: list[str] = []
    if row.get("phase") != "new-pages-1":
        fails.append(f"{slug} is not in phase new-pages-1 (phase={row.get('phase')!r})")
    if row.get("status") in LAUNCHED_STATUSES:
        fails.append(f"{slug} is already marked {row.get('status')!r}")
    rel = str(row.get("file", ""))
    dist_path = ROOT / "dist" / rel
    if not rel or not dist_path.is_file():
        fails.append(f"built page missing: dist/{rel or '(no file)'}")
        html = ""
    else:
        html = dist_path.read_text(encoding="utf-8", errors="replace")

    # Gate: trust pages exist locally and are live and indexable.
    fails.extend(check_trust_pages(args.site, args.timeout, rows_by_slug))

    if html:
        # Gate: no placeholders left in the built page.
        for marker in PLACEHOLDER_MARKERS:
            if marker in html:
                fails.append(f"placeholder marker left in page: {marker}")

        # Gate: named author and reviewer (Q-01) in Article schema and visible text.
        nodes, jsonld_error = jsonld_nodes(html)
        if jsonld_error:
            fails.append(f"JSON-LD: {jsonld_error}")
        else:
            article = next((node for node in nodes if "Article" in node_types(node)), None)
            if article is None:
                fails.append("JSON-LD Article node is missing")
            else:
                page_text = visible_text(html).casefold()
                for key, label in (("author", "author"), ("reviewedBy", "reviewer")):
                    names = person_names(nodes, article, key)
                    if not names:
                        fails.append(
                            f"Q-01 gate: Article.{key} must name a Person {label} before launch"
                        )
                        continue
                    for name in names:
                        lowered = name.casefold()
                        if any(
                            bad in lowered
                            for bad in ("todo", "needs", "placeholder", "editorial team")
                        ):
                            fails.append(f"Q-01 gate: {key} name looks like a placeholder: {name!r}")
                        elif lowered not in page_text:
                            fails.append(f"Q-01 gate: {label} name is not shown on the page: {name}")

        # Gate: every visible source is verified in data/sources.json.
        sources_path = ROOT / "data" / "sources.json"
        sources_data = json.loads(sources_path.read_text(encoding="utf-8"))
        sources_by_url = {
            str(source.get("url", "")): source
            for source in sources_data.get("sources", [])
            if source.get("url")
        }
        links = source_links(html)
        if len(links) < 3:
            fails.append(f"visible sources list has {len(links)} links (needs at least 3)")
        for url in links:
            source = sources_by_url.get(url)
            if source is None:
                fails.append(f"visible source is not in data/sources.json: {url}")
            elif source.get("verified") is not True:
                fails.append(f"visible source is not verified: {source.get('id')} ({url})")

        # Gate: validator reports no FAIL for the page.
        validator_fails, validator_warns = check_validator(rel, args.strict_warnings)
        fails.extend(validator_fails)
        warns.extend(validator_warns)

    if fails:
        print(f"LAUNCH BLOCKED for {slug}:", file=sys.stderr)
        for message in dict.fromkeys(fails):
            print(f"  BLOCKER  {message}", file=sys.stderr)
        for message in dict.fromkeys(warns):
            print(f"  WARN     {message}", file=sys.stderr)
        return 1

    for message in dict.fromkeys(warns):
        print(f"WARN  {message}")

    if args.dry_run:
        print(f"DRY RUN OK: {slug} passes all gates.")
        print("Would set noindex: false in scripts/build-pages.mjs,")
        print("set status: live in data/pages.json, then rebuild pages, schema and sitemap.")
        return 0

    update_build_config(rel)
    update_pages_json(slug)
    try:
        run_build()
    except RuntimeError as error:
        print(f"LAUNCH BUILD FAILED: {error}", file=sys.stderr)
        return 1

    rebuilt = (ROOT / "dist" / rel).read_text(encoding="utf-8", errors="replace")
    fields = parse_head(rebuilt)
    robots = fields.robots.lower()
    if "index" not in robots or "noindex" in robots:
        print(f"LAUNCH VERIFY FAILED: built robots tag is {fields.robots!r}", file=sys.stderr)
        return 1
    sitemap = (ROOT / "dist" / "sitemap.xml").read_text(encoding="utf-8")
    if f"<loc>{args.site.rstrip('/')}{slug}</loc>" not in sitemap:
        print("LAUNCH VERIFY FAILED: page URL is not in dist/sitemap.xml", file=sys.stderr)
        return 1

    post_fails, _post_warns = check_validator(rel, args.strict_warnings)
    if post_fails:
        print("LAUNCH POST-BUILD VALIDATION FAILED:", file=sys.stderr)
        for message in post_fails:
            print(f"  FAIL  {message}", file=sys.stderr)
        return 1

    print(f"LAUNCHED {slug}")
    print(f"  robots: {fields.robots}")
    print("  sitemap: URL included")
    print("  next: deploy, then run check_live.py to confirm the live robots tag changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
