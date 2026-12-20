#!/usr/bin/env python
"""TF-IDF, keyword coverage, density, stuffing and sibling-similarity checks.

Rules for the new pages:

- required n-gram coverage: at least 80% of the page's primary and secondary
  keyword phrases from ``data/keyword-map.csv`` must appear in the page text;
- keyword density: primary keyword occurrences / total words at most 1.5%;
- stuffing: any owned keyword phrase used more than 4 times warns;
- sibling similarity: cosine similarity of TF-IDF vectors (content unigrams and
  bigrams). Warn above 0.55, fail above 0.70.

Existing live pages are reported as a baseline (non-strict) unless
``--strict-all`` is passed. New pages in ``data/pages.json`` are strict.

Standard library only. Uses the HTML extractor from scripts/readability.py.

Usage:
    python scripts/tfidf_check.py --root dist --keywords data/keyword-map.csv
    python scripts/tfidf_check.py --root dist --slug /guides/uk-protein-recommendations
    python scripts/tfidf_check.py --root dist --file guides/uk-protein-recommendations.html
    python scripts/tfidf_check.py --root dist --all --save reports/tfidf-all.txt
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

from readability import extract_content_text

MIN_COVERAGE = 0.80
MAX_KEYWORD_DENSITY = 1.5  # percent
MAX_STUFFING = 4
SIMILARITY_WARN = 0.55
SIMILARITY_FAIL = 0.70

STOPWORDS = set(
    """a about above after again against all am an and any are aren't as at be because been
    before being below between both but by can't cannot could couldn't did didn't do does
    doesn't doing don't down during each few for from further had hadn't has hasn't have
    haven't having he he'd he'll he's her here here's hers herself him himself his how
    how's i i'd i'll i'm i've if in into is isn't it it's its itself let's me more most
    mustn't my myself no nor not of off on once only or other ought our ours ourselves out
    over own same shan't she she'd she'll she's should shouldn't so some such than that
    that's the their theirs them themselves then there there's these they they'd they'll
    they're they've this those through to too under until up very was wasn't we we'd we'll
    we're we've were weren't what what's when when's where where's which while who who's
    whom why why's with won't would wouldn't you you'd you'll you're you've your yours
    yourself yourselves""".split()
)

ALPHA_TOKEN_RE = re.compile(r"[a-z]+")
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['\u2019-][A-Za-z0-9]+)*")


def normalize_phrase(text: str) -> str:
    """Lowercase, split digit/letter joins (30g -> 30 g) and keep alphanumerics."""
    text = (text or "").lower()
    text = re.sub(r"(?<=[0-9])(?=[a-z])", " ", text)
    text = re.sub(r"(?<=[a-z])(?=[0-9])", " ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def phrase_tokens(text: str) -> list[str]:
    return normalize_phrase(text).split()


def count_phrase(haystack: list[str], needle: list[str]) -> int:
    if not needle or len(needle) > len(haystack):
        return 0
    size = len(needle)
    total = 0
    for index in range(len(haystack) - size + 1):
        if haystack[index : index + size] == needle:
            total += 1
    return total


def content_features(text: str) -> Counter:
    """Content unigrams and bigrams after stopword removal."""
    tokens = [token for token in ALPHA_TOKEN_RE.findall(text.lower()) if len(token) > 1 and token not in STOPWORDS]
    features: Counter = Counter(tokens)
    features.update(f"{first} {second}" for first, second in zip(tokens, tokens[1:]))
    return features


def build_tfidf(docs: dict[str, str]) -> tuple[dict[str, dict[str, float]], dict[str, Counter]]:
    """Return normalized TF-IDF vectors and raw feature counts per document."""
    raw: dict[str, Counter] = {name: content_features(text) for name, text in docs.items()}
    df: Counter = Counter()
    for counts in raw.values():
        df.update(counts.keys())
    total_docs = max(1, len(raw))
    vectors: dict[str, dict[str, float]] = {}
    for name, counts in raw.items():
        weighted: dict[str, float] = {}
        for feature, count in counts.items():
            idf = math.log((total_docs + 1) / (df[feature] + 1)) + 1.0
            weighted[feature] = (1.0 + math.log(count)) * idf
        norm = math.sqrt(sum(value * value for value in weighted.values())) or 1.0
        vectors[name] = {feature: value / norm for feature, value in weighted.items()}
    return vectors, raw


def cosine(left: dict[str, float], right: dict[str, float]) -> float:
    if len(left) > len(right):
        left, right = right, left
    return sum(value * right.get(feature, 0.0) for feature, value in left.items())


def load_keyword_map(path: Path) -> dict[str, list[dict]]:
    by_slug: dict[str, list[dict]] = {}
    if not path.exists():
        return by_slug
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            slug = (row.get("slug") or "").strip()
            if not slug:
                continue
            by_slug.setdefault(slug, []).append(
                {
                    "keyword": (row.get("keyword") or "").strip(),
                    "role": (row.get("role") or "").strip().lower(),
                    "owner": (row.get("owner") or "").strip(),
                    "notes": (row.get("notes") or "").strip(),
                }
            )
    return by_slug


def is_strict_row(row: dict) -> bool:
    if not row:
        return False
    return row.get("phase") == "new-pages-1" and row.get("status") not in {"live", "launched", "published"}


def check_target(
    rel: str,
    slug: str,
    row: dict,
    html: str,
    keywords: list[dict],
    vectors: dict[str, dict[str, float]],
    strict: bool,
) -> dict:
    text = extract_content_text(html)
    words = len(WORD_RE.findall(text))
    doc_tokens = phrase_tokens(text)

    keyword_rows = keywords or []
    required_rows = [item for item in keyword_rows if item["role"] in {"primary", "secondary"} and item["keyword"]]
    owned_rows = [item for item in keyword_rows if item["role"] in {"primary", "secondary", "long-tail"} and item["keyword"]]

    coverage_items: list[dict] = []
    for item in required_rows:
        needle = phrase_tokens(item["keyword"])
        count = count_phrase(doc_tokens, needle) if needle else 0
        coverage_items.append(
            {
                "keyword": item["keyword"],
                "role": item["role"],
                "count": count,
                "present": count > 0,
            }
        )
    covered = sum(1 for item in coverage_items if item["present"])
    coverage = (covered / len(coverage_items)) if coverage_items else None
    missing = [item["keyword"] for item in coverage_items if not item["present"]]

    primary = (row.get("primaryKeyword") or "").strip()
    if not primary:
        for item in keyword_rows:
            if item["role"] == "primary":
                primary = item["keyword"]
                break
    primary_needle = phrase_tokens(primary)
    primary_count = count_phrase(doc_tokens, primary_needle) if primary_needle else 0
    primary_density = (primary_count / words * 100.0) if words else 0.0

    stuffing: list[dict] = []
    for item in owned_rows:
        needle = phrase_tokens(item["keyword"])
        count = count_phrase(doc_tokens, needle) if needle else 0
        if count > MAX_STUFFING:
            stuffing.append({"keyword": item["keyword"], "role": item["role"], "count": count})

    own_vector = vectors.get(rel, {})
    similarities: list[dict] = []
    for other, vector in vectors.items():
        if other == rel:
            continue
        similarities.append({"file": other, "similarity": cosine(own_vector, vector)})
    similarities.sort(key=lambda item: item["similarity"], reverse=True)
    max_similarity = similarities[0] if similarities else {"file": "", "similarity": 0.0}

    top_features = sorted(own_vector.items(), key=lambda pair: pair[1], reverse=True)[:8]
    top_ngrams = [feature for feature, _weight in top_features]

    fails: list[str] = []
    warns: list[str] = []
    if coverage is not None and coverage < MIN_COVERAGE:
        fails.append(
            f"required n-gram coverage {coverage * 100:.0f}% is below {MIN_COVERAGE * 100:.0f}% "
            f"(missing: {', '.join(missing[:3])})"
        )
    if primary_density > MAX_KEYWORD_DENSITY:
        fails.append(
            f"primary keyword density {primary_density:.2f}% is over {MAX_KEYWORD_DENSITY:.1f}% "
            f"('{primary}' x{primary_count})"
        )
    for item in stuffing:
        warns.append(
            f"keyword stuffing: '{item['keyword']}' used {item['count']} times (limit {MAX_STUFFING})"
        )
    if max_similarity["similarity"] > SIMILARITY_FAIL:
        fails.append(
            f"sibling similarity {max_similarity['similarity']:.2f} is over {SIMILARITY_FAIL:.2f} "
            f"vs {max_similarity['file']}"
        )
    elif max_similarity["similarity"] > SIMILARITY_WARN:
        warns.append(
            f"sibling similarity {max_similarity['similarity']:.2f} is over {SIMILARITY_WARN:.2f} "
            f"vs {max_similarity['file']}"
        )

    return {
        "file": rel,
        "slug": slug,
        "strict": strict,
        "words": words,
        "primary": primary,
        "primary_count": primary_count,
        "primary_density": round(primary_density, 3),
        "required_count": len(coverage_items),
        "covered_count": covered,
        "coverage": round(coverage * 100, 1) if coverage is not None else None,
        "missing": missing,
        "stuffing": stuffing,
        "similarities": similarities[:3],
        "max_similarity": round(max_similarity["similarity"], 4),
        "max_similarity_file": max_similarity["file"],
        "top_ngrams": top_ngrams,
        "fails": fails,
        "warns": warns,
    }


def check_targets(
    root: Path,
    rows: list[dict],
    keywords_path: Path,
    slugs: list[str] | None = None,
    files: list[str] | None = None,
    all_pages: bool = False,
    strict_all: bool = False,
) -> tuple[list[dict], list[str]]:
    """Run the TF-IDF checks for the selected pages.

    Returns ``(results, missing_files)``. Each result has ``fails`` and
    ``warns`` lists; callers decide whether to treat non-strict rows strictly.
    """
    by_slug = load_keyword_map(keywords_path)
    docs: dict[str, str] = {}
    row_by_file: dict[str, dict] = {}
    for row in rows:
        rel = row.get("file", "")
        if not rel:
            continue
        path = root / rel
        if not path.is_file():
            continue
        html = path.read_text(encoding="utf-8", errors="replace")
        docs[rel] = extract_content_text(html)
        row_by_file[rel] = row

    vectors, _raw = build_tfidf(docs)

    selected: list[tuple[str, dict]] = []
    if files:
        for file_name in files:
            rel = file_name.replace("\\", "/")
            selected.append((rel, row_by_file.get(rel, {"file": rel})))
    elif slugs:
        wanted = set(slugs)
        for row in rows:
            if row.get("slug") in wanted:
                selected.append((row.get("file", ""), row))
        if not selected:
            for slug in slugs:
                rel = slug.lstrip("/") + ".html"
                selected.append((rel, row_by_file.get(rel, {"file": rel, "slug": slug})))
    elif all_pages:
        selected = [(row.get("file", ""), row) for row in rows if row.get("file")]
    else:
        selected = [
            (row.get("file", ""), row)
            for row in rows
            if is_strict_row(row) and row.get("file")
        ]

    results: list[dict] = []
    missing: list[str] = []
    for rel, row in selected:
        if not rel:
            continue
        path = root / rel
        if not path.is_file():
            missing.append(rel)
            continue
        slug = row.get("slug") or ("/" + rel[: -len(".html")] if rel.endswith(".html") else "/" + rel)
        html = path.read_text(encoding="utf-8", errors="replace")
        keywords = by_slug.get(slug, [])
        strict = strict_all or is_strict_row(row)
        results.append(check_target(rel, slug, row, html, keywords, vectors, strict))
    return results, missing


def format_report(root: Path, results: list[dict], missing: list[str]) -> str:
    lines: list[str] = []
    lines.append(f"TF-IDF and keyword report for {root}")
    lines.append(
        f"Thresholds: coverage >= {MIN_COVERAGE * 100:.0f}%, primary density <= {MAX_KEYWORD_DENSITY:.1f}%, "
        f"stuffing > {MAX_STUFFING} warns, sibling similarity warn > {SIMILARITY_WARN:.2f} / fail > {SIMILARITY_FAIL:.2f}"
    )
    lines.append("")
    for result in results:
        label = "strict" if result["strict"] else "baseline"
        status = "FAIL" if result["fails"] else ("WARN" if result["warns"] else "PASS")
        lines.append(f"{result['file']}  [{status}; {label}]")
        coverage = "n/a" if result["coverage"] is None else f"{result['coverage']:.1f}% ({result['covered_count']}/{result['required_count']})"
        lines.append(
            f"  words={result['words']} primary='{result['primary']}' x{result['primary_count']} "
            f"density={result['primary_density']:.2f}% coverage={coverage}"
        )
        if result["missing"]:
            lines.append("  missing required keywords: " + "; ".join(result["missing"][:5]))
        lines.append(
            f"  max sibling similarity={result['max_similarity']:.2f} vs {result['max_similarity_file']}"
        )
        if result["top_ngrams"]:
            lines.append("  top TF-IDF n-grams: " + ", ".join(result["top_ngrams"]))
        for item in result["warns"]:
            lines.append(f"  WARN  {item}")
        for item in result["fails"]:
            lines.append(f"  FAIL  {item}")
        lines.append("")
    for rel in missing:
        lines.append(f"{rel}  [MISSING]")
    strict_results = [item for item in results if item["strict"]]
    strict_fail = sum(1 for item in strict_results if item["fails"])
    strict_warn = sum(1 for item in strict_results if item["warns"] and not item["fails"])
    baseline = [item for item in results if not item["strict"]]
    baseline_issues = sum(1 for item in baseline if item["fails"] or item["warns"])
    lines.append(
        f"Summary: {len(results)} page(s) checked ({len(strict_results)} strict: {strict_fail} fail, "
        f"{strict_warn} warn; {len(baseline)} baseline: {baseline_issues} with threshold notes); "
        f"{len(missing)} missing"
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run TF-IDF and keyword checks on built pages.")
    parser.add_argument("--root", default="dist", help="Built site root")
    parser.add_argument("--pages", default="data/pages.json", help="Path to pages.json")
    parser.add_argument("--keywords", default="data/keyword-map.csv", help="Path to keyword-map.csv")
    parser.add_argument("--slug", action="append", help="Page slug to check (repeatable)")
    parser.add_argument("--file", action="append", help="Built file relative to root (repeatable)")
    parser.add_argument("--all", action="store_true", help="Check every built page")
    parser.add_argument("--strict-all", action="store_true", help="Apply strict thresholds to every target")
    parser.add_argument("--report-only", action="store_true", help="Always exit 0")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of text")
    parser.add_argument("--save", help="Write the text report to this path")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"Root does not exist: {root}")
        return 1
    pages_path = Path(args.pages)
    rows = []
    if pages_path.exists():
        rows = json.loads(pages_path.read_text(encoding="utf-8")).get("pages", [])
    keywords_path = Path(args.keywords)
    results, missing = check_targets(
        root,
        rows,
        keywords_path,
        slugs=args.slug,
        files=args.file,
        all_pages=args.all,
        strict_all=args.strict_all,
    )
    if args.json:
        print(json.dumps({"results": results, "missing": missing}, indent=2))
    else:
        text = format_report(root, results, missing)
        print(text)
        if args.save:
            save_path = Path(args.save)
            save_path.parent.mkdir(parents=True, exist_ok=True)
            save_path.write_text(text, encoding="utf-8")

    strict_fail = any(item["strict"] and item["fails"] for item in results)
    if args.report_only:
        return 0
    return 1 if strict_fail or missing else 0


if __name__ == "__main__":
    sys.exit(main())
