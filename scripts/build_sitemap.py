#!/usr/bin/env python
"""Build dist/sitemap.xml from the built pages and data/pages.json.

Rules:
- Include a URL only when the built page's robots meta tag contains "index"
  and does not contain "noindex".
- Use the clean canonical URL, absolute, with no ".html" and no trailing slash
  (except the home page). Each URL must equal the page's own canonical link.
- lastmod comes only from the page row's ``lastSubstantiveEdit`` field. When
  that field is null or empty, omit <lastmod>; never fall back to a shared or
  deploy date.
- No <changefreq>, no <priority>.
- Check every URL returns 200 from a local preview server, is not noindex and
  is not duplicated.

Standard library only.

Usage:
    python scripts/build_sitemap.py
    python scripts/build_sitemap.py --root dist --pages data/pages.json
"""

from __future__ import annotations

import argparse
import http.client
import json
import re
import sys
import threading
import urllib.parse
from datetime import date
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from xml.sax.saxutils import escape

DEFAULT_SITE = "https://proteincalculator.uk"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def norm(text: str | None) -> str:
    return " ".join((text or "").split())


class HeadFields(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.robots = ""
        self.canonical = ""

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        values = {key.lower(): (value or "") for key, value in attrs}
        if tag == "meta" and values.get("name", "").lower() == "robots":
            self.robots = norm(values.get("content", ""))
        elif tag == "link" and "canonical" in values.get("rel", "").lower().split():
            self.canonical = norm(values.get("href", ""))


def read_head(path: Path) -> HeadFields:
    parser = HeadFields()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    parser.close()
    return parser


def is_indexable(robots: str) -> bool:
    lowered = robots.lower()
    return "index" in lowered and "noindex" not in lowered


def clean_url(site: str, slug: str) -> str:
    site = site.rstrip("/")
    if not slug.startswith("/"):
        slug = "/" + slug
    return site + slug


class CleanPreviewHandler(SimpleHTTPRequestHandler):
    """Serve dist with clean extensionless URLs like scripts/serve.mjs."""

    root: Path

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(self.root), **kwargs)

    def log_message(self, format, *args):  # noqa: A002
        return

    def translate_path(self, path: str) -> str:
        raw = urllib.parse.unquote(urllib.parse.urlsplit(path).path)
        rel = raw.lstrip("/")
        root = Path(self.root).resolve()
        candidates: list[Path] = []
        if not rel:
            candidates.append(root / "index.html")
        else:
            candidates.append(root / rel)
            if not rel.endswith(".html"):
                candidates.append(root / (rel + ".html"))
            candidates.append(root / rel / "index.html")
        for candidate in candidates:
            try:
                resolved = candidate.resolve()
                resolved.relative_to(root)
            except (ValueError, OSError):
                continue
            if resolved.is_file():
                return str(resolved)
        return str(root / "__missing__")


def check_local_http(root: Path, urls: list[str]) -> tuple[list[str], dict[str, tuple[int, str]]]:
    """Fetch every URL from a temporary local clean-URL server."""
    errors: list[str] = []
    results: dict[str, tuple[int, str]] = {}
    if not urls:
        return errors, results

    handler = type("BoundHandler", (CleanPreviewHandler,), {"root": root.resolve()})
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        for url in urls:
            path = urllib.parse.urlsplit(url).path or "/"
            connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            try:
                connection.request("GET", path, headers={"Accept": "text/html"})
                response = connection.getresponse()
                body = response.read(500_000).decode("utf-8", "replace")
                results[url] = (response.status, body)
                if response.status != 200:
                    errors.append(f"{url} returned HTTP {response.status} locally")
            except OSError as error:
                errors.append(f"{url} local request failed: {error}")
            finally:
                connection.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    return errors, results


def validate_lastmod(value, label: str, errors: list[str]) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if not DATE_RE.match(text):
        errors.append(f"{label} lastSubstantiveEdit is not YYYY-MM-DD: {text!r}")
        return None
    try:
        parsed = date.fromisoformat(text)
    except ValueError:
        errors.append(f"{label} lastSubstantiveEdit is not a real date: {text!r}")
        return None
    if parsed > date.today():
        errors.append(f"{label} lastSubstantiveEdit is in the future: {text}")
        return None
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="dist", help="Built site root")
    parser.add_argument("--pages", default="data/pages.json", help="Pages data file")
    parser.add_argument("--site", default=DEFAULT_SITE, help="Production origin")
    parser.add_argument("--output", help="Sitemap output path (default: <root>/sitemap.xml)")
    parser.add_argument("--no-http-check", action="store_true", help="Skip the local 200 check")
    parser.add_argument("--dry-run", action="store_true", help="Validate and report without writing")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    output = Path(args.output) if args.output else root / "sitemap.xml"
    data = json.loads(Path(args.pages).read_text(encoding="utf-8"))
    rows = data.get("pages", [])

    errors: list[str] = []
    urls: list[str] = []
    lastmods: dict[str, str] = {}
    skipped_noindex: list[str] = []
    skipped_missing: list[str] = []
    skipped_no_robots: list[str] = []

    for row in rows:
        slug = row.get("slug")
        file_name = row.get("file")
        label = slug or file_name or "(row without slug)"
        if not slug or not file_name:
            errors.append(f"{label}: row is missing slug or file")
            continue
        if slug.endswith(".html"):
            errors.append(f"{label}: slug ends in .html")
            continue
        if slug != "/" and slug.endswith("/"):
            errors.append(f"{label}: slug has a trailing slash")
            continue
        page_path = root / file_name
        if not page_path.is_file():
            skipped_missing.append(label)
            continue
        head = read_head(page_path)
        if not head.robots:
            skipped_no_robots.append(label)
            continue
        if not is_indexable(head.robots):
            skipped_noindex.append(label)
            continue
        expected = clean_url(args.site, slug)
        if expected.endswith(".html"):
            errors.append(f"{expected}: URL ends in .html")
        if head.canonical != expected:
            errors.append(
                f"{label}: canonical is {head.canonical!r}, expected {expected!r}"
            )
            continue
        lastmod = validate_lastmod(row.get("lastSubstantiveEdit"), label, errors)
        if expected in urls:
            errors.append(f"duplicate sitemap URL: {expected}")
            continue
        urls.append(expected)
        if lastmod:
            lastmods[expected] = lastmod

    # Explicitly confirm no selected page is noindex and all canonicals match.
    for url in urls:
        if ".html" in urllib.parse.urlsplit(url).path:
            errors.append(f"selected URL contains .html: {url}")

    if not args.no_http_check and urls:
        http_errors, results = check_local_http(root, urls)
        errors.extend(http_errors)
        for url in urls:
            status, body = results.get(url, (0, ""))
            if status == 200:
                local = HeadFields()
                local.feed(body)
                local.close()
                if "noindex" in local.robots.lower():
                    errors.append(f"local response is noindex: {url}")
                if local.canonical != url:
                    errors.append(
                        f"local canonical {local.canonical!r} does not equal {url!r}"
                    )

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url in urls:
        lines.append("  <url>")
        lines.append(f"    <loc>{escape(url)}</loc>")
        if url in lastmods:
            lines.append(f"    <lastmod>{lastmods[url]}</lastmod>")
        lines.append("  </url>")
    lines.append("</urlset>")
    xml_text = "\n".join(lines) + "\n"

    if errors:
        print("Sitemap NOT written; errors:")
        for error in errors:
            print(f"  FAIL  {error}")
        return 1

    if args.dry_run:
        print(
            f"Dry run: would write {len(urls)} URL(s) to {output}; "
            f"{len(lastmods)} with lastmod; skipped {len(skipped_noindex)} noindex, "
            f"{len(skipped_missing)} missing file, {len(skipped_no_robots)} without robots tag"
        )
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(xml_text, encoding="utf-8")
        print(
            f"Sitemap written: {len(urls)} URL(s), {len(lastmods)} with lastmod; "
            f"skipped {len(skipped_noindex)} noindex, {len(skipped_missing)} missing file, "
            f"{len(skipped_no_robots)} without robots tag"
        )
    if skipped_noindex:
        print("  noindex skipped: " + ", ".join(skipped_noindex))
    if skipped_missing:
        print("  missing files skipped: " + ", ".join(skipped_missing))
    if skipped_no_robots:
        print("  no robots tag skipped: " + ", ".join(skipped_no_robots))
    return 0


if __name__ == "__main__":
    sys.exit(main())
