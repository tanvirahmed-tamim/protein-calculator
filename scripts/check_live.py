#!/usr/bin/env python
"""Compare the live proteincalculator.uk pages with the local build.

For every page in ``data/pages.json`` the script fetches the live URL and
compares the title, meta description, robots meta tag, X-Robots-Tag header,
canonical and H1 with the matching local file in ``dist/``. It also reports
the HTTP status, redirect chain and the ``cf-cache-status`` response header,
then prints MATCH, STALE or MISSING for each row.

Standard library only.

Usage:
    python scripts/check_live.py
    python scripts/check_live.py --only /goal-protein-calculator
    python scripts/check_live.py --save reports/check-live.txt
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SITE = "https://proteincalculator.uk"
USER_AGENT = "proteincalculator-check-live/1.0 (+https://proteincalculator.uk/)"


def norm(text: str | None) -> str:
    return " ".join((text or "").split())


class PageFields(HTMLParser):
    """Collect title, meta description, robots, canonical and first H1."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.description = ""
        self.robots = ""
        self.canonical = ""
        self.h1 = ""
        self._in_title = False
        self._title_parts: list[str] = []
        self._in_h1 = False
        self._h1_done = False
        self._h1_parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        values = {key.lower(): (value or "") for key, value in attrs}
        if tag in {"script", "style", "noscript", "template"}:
            self._skip += 1
        elif tag == "title":
            self._in_title = True
        elif tag == "h1" and not self._h1_done:
            self._in_h1 = True
        elif tag == "meta":
            name = values.get("name", "").lower()
            if name == "description":
                self.description = values.get("content", "")
            elif name == "robots":
                self.robots = values.get("content", "")
        elif tag == "link":
            rels = values.get("rel", "").lower().split()
            if "canonical" in rels:
                self.canonical = values.get("href", "")
        elif tag == "br" and self._in_title:
            self._title_parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "noscript", "template"}:
            self._skip = max(0, self._skip - 1)
        elif tag == "title":
            self._in_title = False
        elif tag == "h1" and self._in_h1:
            self._in_h1 = False
            self._h1_done = True

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        if self._in_title:
            self._title_parts.append(data)
        if self._in_h1 and not self._h1_done:
            self._h1_parts.append(data)

    def close(self) -> None:
        super().close()
        self.title = norm("".join(self._title_parts))
        self.description = norm(self.description)
        self.robots = norm(self.robots)
        self.canonical = norm(self.canonical)
        self.h1 = norm("".join(self._h1_parts))


def parse_fields(html: str) -> PageFields:
    parser = PageFields()
    parser.feed(html)
    parser.close()
    return parser


class RecordingRedirect(urllib.request.HTTPRedirectHandler):
    """Follow redirects and record each hop."""

    def __init__(self) -> None:
        super().__init__()
        self.chain: list[tuple[int, str, str]] = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.chain.append((code, req.full_url, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url: str, timeout: float):
    """Return (status, headers, body, final_url, chain, error)."""
    handler = RecordingRedirect()
    opener = urllib.request.build_opener(handler)
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    try:
        with opener.open(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", "replace")
            return (
                response.status,
                response.headers,
                body,
                response.geturl(),
                handler.chain,
                None,
            )
    except urllib.error.HTTPError as error:
        try:
            body = error.read().decode("utf-8", "replace")
        except Exception:
            body = ""
        return error.code, error.headers, body, error.geturl(), handler.chain, None
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        return None, None, "", url, handler.chain, str(error)


def compare_fields(local: PageFields, live: PageFields, live_headers):
    """Return a list of (field, local value, live value) mismatches."""
    mismatches: list[tuple[str, str, str]] = []
    for name, local_value, live_value in (
        ("title", local.title, live.title),
        ("description", local.description, live.description),
        ("robots", local.robots, live.robots),
        ("canonical", local.canonical, live.canonical),
        ("h1", local.h1, live.h1),
    ):
        if local_value != live_value:
            mismatches.append((name, local_value, live_value))

    x_robots = norm(live_headers.get("x-robots-tag", "")) if live_headers else ""
    local_noindex = "noindex" in local.robots.lower()
    live_header_noindex = "noindex" in x_robots.lower()
    if local_noindex != live_header_noindex:
        mismatches.append(
            ("x-robots-tag", "noindex" if local_noindex else "(no noindex)", x_robots or "(absent)")
        )
    return mismatches


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", default="data/pages.json")
    parser.add_argument("--root", default="dist")
    parser.add_argument("--site", default=SITE)
    parser.add_argument("--timeout", type=float, default=25.0)
    parser.add_argument("--only", help="Check a single slug")
    parser.add_argument("--save", help="Write the report to this path")
    args = parser.parse_args()

    pages = json.loads(Path(args.pages).read_text(encoding="utf-8")).get("pages", [])
    root = Path(args.root)
    if args.only:
        pages = [page for page in pages if page.get("slug") == args.only]

    lines: list[str] = []
    lines.append(f"Live check against {args.site} ({len(pages)} pages)")
    lines.append("")
    header = f"{'URL':<50} {'LIVE':<6} {'CF-CACHE':<12} {'RESULT':<8} DIFF"
    lines.append(header)
    lines.append("-" * len(header))

    counts = {"MATCH": 0, "STALE": 0, "MISSING": 0}
    details: list[str] = []
    for page in pages:
        slug = page.get("slug", "")
        local_path = root / page.get("file", "")
        live_url = args.site.rstrip("/") + (slug if slug.startswith("/") else "/" + slug)
        live_url = live_url or args.site
        if slug == "/":
            live_url = args.site.rstrip("/") + "/"

        status, headers, body, final_url, chain, error = fetch(live_url, args.timeout)
        cf_cache = ""
        if headers is not None:
            cf_cache = headers.get("cf-cache-status", "") or ""
        redirects = " -> ".join(
            f"{code} {target}" for code, _source, target in chain
        )
        if error:
            result = "MISSING"
            reason = f"request failed: {error}"
            counts[result] += 1
            lines.append(
                f"{live_url:<50} {'ERR':<6} {cf_cache:<12} {result:<8} {reason[:80]}"
            )
            details.append(f"\n{live_url}\n  {reason}")
            continue

        if not local_path.exists():
            result = "MISSING"
            reason = f"local file missing: {local_path.as_posix()}"
            counts[result] += 1
            lines.append(
                f"{live_url:<50} {str(status):<6} {cf_cache:<12} {result:<8} {reason[:80]}"
            )
            details.append(f"\n{live_url}\n  {reason}; live HTTP {status}")
            continue

        local = parse_fields(local_path.read_text(encoding="utf-8", errors="replace"))
        if status != 200:
            result = "MISSING"
            reason = f"live HTTP {status}"
            counts[result] += 1
            lines.append(
                f"{live_url:<50} {str(status):<6} {cf_cache:<12} {result:<8} {reason}"
            )
            details.append(f"\n{live_url}\n  {reason}")
            if redirects:
                details.append(f"  redirects: {redirects}")
            continue

        live = parse_fields(body)
        mismatches = compare_fields(local, live, headers)
        if mismatches:
            result = "STALE"
            names = ", ".join(name for name, _local, _live in mismatches)
            counts[result] += 1
            lines.append(
                f"{live_url:<50} {str(status):<6} {cf_cache:<12} {result:<8} {names}"
            )
            detail = [f"\n{live_url}  [{result}]", f"  final url: {final_url}"]
            if redirects:
                detail.append(f"  redirects: {redirects}")
            detail.append(f"  cf-cache-status: {cf_cache or '(absent)'}")
            for name, local_value, live_value in mismatches:
                detail.append(f"  {name}:")
                detail.append(f"    local: {local_value!r}")
                detail.append(f"    live : {live_value!r}")
            details.append("\n".join(detail))
        else:
            result = "MATCH"
            counts[result] += 1
            lines.append(
                f"{live_url:<50} {str(status):<6} {cf_cache:<12} {result:<8}"
            )

    lines.append("")
    lines.append(
        f"Summary: {counts['MATCH']} MATCH, {counts['STALE']} STALE, {counts['MISSING']} MISSING"
    )
    if details:
        lines.append("")
        lines.append("Details")
        lines.extend(details)

    text = "\n".join(lines) + "\n"
    print(text)
    if args.save:
        save_path = Path(args.save)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_text(text, encoding="utf-8")
    return 0 if counts["STALE"] == 0 and counts["MISSING"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
