#!/usr/bin/env python
"""Measure readability of built proteincalculator.uk pages.

Thresholds for the new pages (Part 2 quality spec):

- average sentence length: 16 words or fewer (FAIL above);
- no sentence over 25 words (FAIL if any);
- Flesch Reading Ease: 65 or higher (FAIL below);
- passive voice: under 8% of sentences (FAIL at 8% or more);
- first sentence after every H2: under 30 words (FAIL at 30 or more);
- no banned AI-tell words or phrases (FAIL if present).

The script reads built HTML from ``--root`` (default ``dist``), finds the
content in ``<article>`` or ``<main>``, ignores navigation, asides, source
lists and tables, and reports metrics per page.

Standard library only.

Usage:
    python scripts/readability.py --root dist --file guides/uk-protein-recommendations.html
    python scripts/readability.py --root dist --slug /guides/protein-intake-chart-by-weight
    python scripts/readability.py --root dist --all --save reports/readability.txt
    python scripts/readability.py --root dist --all --report-only
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

# ---------------------------------------------------------------------------
# Thresholds (shared with scripts/validate.py)
# ---------------------------------------------------------------------------

MAX_AVG_SENTENCE_WORDS = 16.0
MAX_SENTENCE_WORDS = 25
MIN_FLESCH = 65.0
MAX_PASSIVE_RATIO = 0.08
MAX_FIRST_SENTENCE_WORDS = 30  # must be strictly under 30

# Matches the existing validator phrases plus common AI-tell wording.
BANNED_AI_TELLS = [
    "delve",
    "delves",
    "delving",
    "unlock",
    "unlocks",
    "game-changer",
    "game changer",
    "leverage",
    "leverages",
    "seamless",
    "seamlessly",
    "robust",
    "holistic",
    "empower",
    "empowers",
    "myriad",
    "in today's",
    "look no further",
    "it is important to note",
    "in the realm of",
    "tapestry",
    "testament to",
    "pivotal",
    "unparalleled",
    "embark",
    "foster",
    "underscore",
    "in conclusion",
    "furthermore",
    "moreover",
]

# ---------------------------------------------------------------------------
# Minimal stdlib HTML tree
# ---------------------------------------------------------------------------

VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}

SKIP_TAGS = {
    "script",
    "style",
    "template",
    "noscript",
    "svg",
    "nav",
    "aside",
    "footer",
    "header",
    "form",
    "select",
    "button",
    "summary",
    "table",
}

# Classes whose whole subtree is not body prose (tables, source lists, stats).
SKIP_CLASSES = {
    "source-list",
    "stat-grid",
    "table-wrap",
    "page-meta",
    "toc",
    "quick-answer-label",
    "source-list-item",
    "range-table",
}

PROSE_TAGS = {"p", "li", "blockquote"}

WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['\u2019-][A-Za-z0-9]+)*")

ABBREVIATIONS = [
    "e.g.",
    "i.e.",
    "etc.",
    "vs.",
    "approx.",
    "dr.",
    "mr.",
    "mrs.",
    "ms.",
    "no.",
    "fig.",
    "st.",
    "u.k.",
]

# be-verb + past participle / irregular participle
PASSIVE_RE = re.compile(
    r"\b(?:am|is|are|was|were|be|been|being|get|gets|got)\s+"
    r"(?:not\s+|also\s+|often\s+|usually\s+|sometimes\s+|still\s+|already\s+|"
    r"being\s+|then\s+|only\s+|commonly\s+|generally\s+|typically\s+)?"
    r"(?:[a-z]+ed|[a-z]+en|done|made|known|shown|seen|found|held|kept|left|"
    r"said|told|thought|brought|caught|chosen|driven|eaten|given|taken|"
    r"written|spoken|broken|built|sent|spent|lost|met|paid|put|read|run|"
    r"set|cut|let|hit|felt|meant|led|fed|drawn)\b",
    re.IGNORECASE,
)


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag: str = "", attrs: dict[str, str] | None = None, parent: "Node | None" = None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children: list["Node | str"] = []
        self.parent = parent

    @property
    def classes(self) -> set[str]:
        return set((self.attrs.get("class") or "").split())

    def iter(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.iter()

    def find_all(self, tag: str) -> list["Node"]:
        return [node for node in self.iter() if node.tag == tag]

    def find(self, tag: str) -> "Node | None":
        for node in self.iter():
            if node.tag == tag:
                return node
        return None


class TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document")
        self.current = self.root

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        node = Node(tag, {key.lower(): (value or "") for key, value in attrs}, self.current)
        self.current.children.append(node)
        if tag not in VOID_TAGS:
            self.current = node

    def handle_startendtag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        node = Node(tag, {key.lower(): (value or "") for key, value in attrs}, self.current)
        self.current.children.append(node)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        node = self.current
        while node is not None and node.tag != tag:
            node = node.parent
        if node is not None and node.parent is not None:
            self.current = node.parent

    def handle_data(self, data: str) -> None:
        if data:
            self.current.children.append(data)


def parse_html(html: str) -> Node:
    parser = TreeBuilder()
    parser.feed(html)
    parser.close()
    return parser.root


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def node_text(node: Node, skip_tags: set[str] | None = None, skip_classes: set[str] | None = None) -> str:
    """Collect visible text under a node, skipping ignored subtrees."""
    parts: list[str] = []
    skip_tags = skip_tags or set()
    skip_classes = skip_classes or set()

    def walk(item: Node | str) -> None:
        if isinstance(item, str):
            parts.append(item)
            return
        if item.tag in skip_tags or (item.classes & skip_classes):
            return
        for child in item.children:
            walk(child)

    walk(node)
    return norm(" ".join(parts))


def find_content_root(root: Node) -> Node:
    main = root.find("main")
    scope = main or root.find("body") or root
    article = scope.find("article")
    return article or scope


def extract_content_text(html: str) -> str:
    """Visible main-content text (no nav, aside, header, footer, scripts)."""
    tree = parse_html(html)
    main = tree.find("main") or tree.find("body") or tree
    text = node_text(
        main,
        skip_tags={"script", "style", "template", "noscript", "svg", "nav", "aside", "footer", "header"},
    )
    return text


def extract_blocks(html: str) -> list[tuple[str, int, str]]:
    """Return ordered ('heading'|'prose', level, text) blocks for readability."""
    tree = parse_html(html)
    content = find_content_root(tree)
    blocks: list[tuple[str, int, str]] = []

    def walk(node: Node) -> None:
        if node.tag in SKIP_TAGS or (node.classes & SKIP_CLASSES):
            return
        if node.tag == "h2":
            text = node_text(node)
            if text:
                blocks.append(("heading", 2, text))
            return
        if node.tag in {"h1", "h3", "h4", "h5", "h6"}:
            text = node_text(node)
            if text:
                blocks.append(("heading", int(node.tag[1]), text))
            return
        if node.tag in PROSE_TAGS:
            text = node_text(node)
            if text:
                blocks.append(("prose", 0, text))
            return
        for child in node.children:
            if isinstance(child, Node):
                walk(child)
            elif isinstance(child, str):
                text = norm(child)
                if text and len(text.split()) >= 3 and node.tag not in {"body", "html", "#document"}:
                    # Direct short text in a container (e.g. a bare answer).
                    blocks.append(("prose", 0, text))

    walk(content)
    return blocks


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


def count_words(text: str) -> int:
    return len(WORD_RE.findall(text or ""))


def split_sentences(text: str) -> list[str]:
    text = norm(text)
    if not text:
        return []
    protected = text
    tokens: dict[str, str] = {}
    for index, abbreviation in enumerate(ABBREVIATIONS):
        placeholder = f"@@ABBR{index}@@"
        pattern = re.compile(r"(?<![A-Za-z])" + re.escape(abbreviation), re.IGNORECASE)
        if pattern.search(protected):
            protected = pattern.sub(placeholder, protected)
            tokens[placeholder] = abbreviation
    # Split after sentence-ending punctuation followed by whitespace.
    raw = re.split(r"(?<=[.!?])[\"'\u201d\u2019)]*\s+(?=[\"'\u201c\u2018(]?[A-Z0-9])", protected)
    if len(raw) == 1:
        raw = re.split(r"(?<=[.!?])\s+", protected)
    parts: list[str] = []
    for part in raw:
        restored = part
        for placeholder, abbreviation in tokens.items():
            restored = restored.replace(placeholder, abbreviation)
        restored = norm(restored)
        if restored and WORD_RE.search(restored):
            parts.append(restored)
    return parts


def count_syllables(word: str) -> int:
    word = re.sub(r"[^a-z]", "", word.lower())
    if not word:
        return 0
    if len(word) <= 3:
        return 1
    groups = re.findall(r"[aeiouy]+", word)
    count = len(groups)
    if word.endswith("e") and not word.endswith(("le", "ee", "ye")):
        count -= 1
    if word.endswith("ed") and len(word) > 3 and word[-3] not in "td":
        count -= 1
    if word.endswith("es") and len(word) > 3 and word[-3] not in "sxzh":
        count -= 1
    return max(1, count)


def flesch_reading_ease(words: int, sentences: int, syllables: int) -> float:
    if not words or not sentences:
        return 0.0
    return 206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)


def analyze_blocks(blocks: list[tuple[str, int, str]]) -> dict:
    prose = [text for kind, _level, text in blocks if kind == "prose"]
    sentences: list[str] = []
    for text in prose:
        sentences.extend(split_sentences(text))

    words_total = sum(count_words(sentence) for sentence in sentences)
    syllable_total = 0
    for sentence in sentences:
        for word in WORD_RE.findall(sentence):
            syllable_total += count_syllables(word)

    sentence_lengths = [count_words(sentence) for sentence in sentences]
    avg_len = (words_total / len(sentences)) if sentences else 0.0
    max_len = max(sentence_lengths) if sentence_lengths else 0
    long_sentences = [
        {"words": length, "text": sentence}
        for sentence, length in zip(sentences, sentence_lengths)
        if length > MAX_SENTENCE_WORDS
    ]
    passive = [sentence for sentence in sentences if PASSIVE_RE.search(sentence)]
    passive_ratio = (len(passive) / len(sentences)) if sentences else 0.0
    async_flesch = flesch_reading_ease(words_total, len(sentences), syllable_total)

    # First sentence after each H2 (until the next heading).
    first_after_h2: list[dict] = []
    for index, (kind, level, text) in enumerate(blocks):
        if kind != "heading" or level != 2:
            continue
        first_sentence = None
        for next_kind, next_level, next_text in blocks[index + 1 :]:
            if next_kind == "heading":
                if next_level <= 2:
                    break
                continue
            candidate = split_sentences(next_text)
            if candidate:
                first_sentence = candidate[0]
                break
        if first_sentence is not None:
            first_after_h2.append(
                {
                    "heading": text,
                    "words": count_words(first_sentence),
                    "text": first_sentence,
                }
            )
    long_first = [item for item in first_after_h2 if item["words"] >= MAX_FIRST_SENTENCE_WORDS]

    joined = norm(" ".join(text for _kind, _level, text in blocks)).lower()
    banned_found: list[dict] = []
    for term in BANNED_AI_TELLS:
        pattern = re.compile(r"(?<![a-z])" + re.escape(term.lower()) + r"(?![a-z])")
        count = len(pattern.findall(joined))
        if count:
            banned_found.append({"term": term, "count": count})

    return {
        "words": words_total,
        "sentences": len(sentences),
        "syllables": syllable_total,
        "avg_sentence_words": round(avg_len, 2),
        "max_sentence_words": max_len,
        "long_sentences": long_sentences,
        "flesch": round(async_flesch, 1),
        "passive_sentences": len(passive),
        "passive_ratio": round(passive_ratio, 4),
        "first_after_h2": first_after_h2,
        "long_first_after_h2": long_first,
        "banned_terms": banned_found,
    }


def analyze_html(html: str) -> dict:
    return analyze_blocks(extract_blocks(html))


def violations(result: dict) -> list[str]:
    """Return FAIL messages for readability thresholds."""
    problems: list[str] = []
    if not result.get("sentences"):
        problems.append("readability: no prose sentences found")
        return problems
    if result["avg_sentence_words"] > MAX_AVG_SENTENCE_WORDS:
        problems.append(
            f"readability: average sentence is {result['avg_sentence_words']} words (limit {MAX_AVG_SENTENCE_WORDS:.0f})"
        )
    if result["long_sentences"]:
        sample = result["long_sentences"][0]
        problems.append(
            f"readability: {len(result['long_sentences'])} sentence(s) over {MAX_SENTENCE_WORDS} words "
            f"(longest {sample['words']}): {sample['text'][:80]}"
        )
    if result["flesch"] < MIN_FLESCH:
        problems.append(f"readability: Flesch Reading Ease {result['flesch']} is below {MIN_FLESCH:.0f}")
    if result["passive_ratio"] >= MAX_PASSIVE_RATIO:
        problems.append(
            f"readability: passive voice in {result['passive_sentences']} of {result['sentences']} sentences "
            f"({result['passive_ratio'] * 100:.1f}%, limit under {MAX_PASSIVE_RATIO * 100:.0f}%)"
        )
    for item in result["long_first_after_h2"]:
        problems.append(
            f"readability: first sentence after H2 is {item['words']} words "
            f"(limit under {MAX_FIRST_SENTENCE_WORDS}): {item['heading'][:50]}"
        )
    for item in result["banned_terms"]:
        problems.append(f"readability: banned AI-tell term '{item['term']}' x{item['count']}")
    return problems


# ---------------------------------------------------------------------------
# Page loading and CLI
# ---------------------------------------------------------------------------


def load_page_rows(pages_path: Path) -> list[dict]:
    if not pages_path.exists():
        return []
    data = json.loads(pages_path.read_text(encoding="utf-8"))
    return data.get("pages", [])


def select_targets(root: Path, rows: list[dict], slugs: list[str] | None, files: list[str] | None, all_pages: bool) -> list[dict]:
    targets: list[dict] = []
    if slugs:
        wanted = set(slugs)
        targets = [row for row in rows if row.get("slug") in wanted]
        if not targets:
            for slug in slugs:
                rel = slug.lstrip("/")
                candidate = root / (rel + ".html")
                if candidate.exists():
                    targets.append({"slug": slug, "file": relative_posix(candidate, root)})
    if files:
        for file_name in files:
            targets.append({"slug": "", "file": file_name.replace("\\", "/")})
    if all_pages or (not slugs and not files):
        return [row for row in rows if row.get("file")]
    return targets


def relative_posix(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


LAUNCHED_STATUSES = {"live", "launched", "published"}


def is_strict_row(row: dict | None) -> bool:
    if not row:
        return True
    if row.get("phase") == "new-pages-1":
        return row.get("status") not in LAUNCHED_STATUSES
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Report readability metrics for built pages.")
    parser.add_argument("--root", default="dist", help="Built site root")
    parser.add_argument("--pages", default="data/pages.json", help="Path to pages.json")
    parser.add_argument("--slug", action="append", help="Page slug to check (repeatable)")
    parser.add_argument("--file", action="append", help="Built file relative to root (repeatable)")
    parser.add_argument("--all", action="store_true", help="Check every page in pages.json")
    parser.add_argument("--strict-all", action="store_true", help="Apply thresholds to baseline pages too")
    parser.add_argument("--report-only", action="store_true", help="Always exit 0; report failures only")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of the text report")
    parser.add_argument("--save", help="Write the text report to this path")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"Root does not exist: {root}")
        return 1
    rows = load_page_rows(Path(args.pages))
    rows_by_file = {row.get("file"): row for row in rows if row.get("file")}
    targets = select_targets(root, rows, args.slug, args.file, args.all)

    results: list[dict] = []
    missing: list[str] = []
    for row in targets:
        rel = row.get("file", "")
        path = root / rel
        if not path.is_file():
            missing.append(rel)
            continue
        html = path.read_text(encoding="utf-8", errors="replace")
        result = analyze_html(html)
        result["file"] = rel
        result["slug"] = row.get("slug", "")
        result["strict"] = args.strict_all or is_strict_row(rows_by_file.get(rel) or row)
        result["problems"] = violations(result)
        results.append(result)

    if args.json:
        print(json.dumps({"results": results, "missing": missing}, indent=2))
    else:
        lines: list[str] = []
        lines.append(f"Readability report for {root}")
        lines.append(
            "Thresholds: avg sentence <= 16 words, no sentence > 25, "
            "Flesch >= 65, passive < 8%, first sentence after H2 < 30 words"
        )
        lines.append("")
        for result in results:
            status = "FAIL" if result["problems"] else "PASS"
            label = "strict" if result.get("strict") else "baseline"
            lines.append(f"{result['file']}  [{status}; {label}]")
            lines.append(
                f"  words={result['words']} sentences={result['sentences']} "
                f"avg={result['avg_sentence_words']} max={result['max_sentence_words']} "
                f"flesch={result['flesch']} passive={result['passive_ratio'] * 100:.1f}%"
            )
            if result["long_sentences"]:
                lines.append(
                    "  longest sentences: "
                    + "; ".join(f"{item['words']}w: {item['text'][:60]}" for item in result["long_sentences"][:3])
                )
            if result["long_first_after_h2"]:
                lines.append(
                    "  long first sentences after H2: "
                    + "; ".join(f"{item['heading'][:30]}={item['words']}w" for item in result["long_first_after_h2"])
                )
            if result["banned_terms"]:
                lines.append(
                    "  banned terms: "
                    + ", ".join(f"{item['term']} x{item['count']}" for item in result["banned_terms"])
                )
            for problem in result["problems"]:
                lines.append(f"  FAIL  {problem}")
            lines.append("")
        for rel in missing:
            lines.append(f"{rel}  [MISSING]")
        strict_results = [result for result in results if result.get("strict")]
        strict_failed = sum(1 for result in strict_results if result["problems"])
        baseline_results = [result for result in results if not result.get("strict")]
        baseline_noted = sum(1 for result in baseline_results if result["problems"])
        passed = sum(1 for result in results if not result["problems"])
        failed = len(results) - passed
        lines.append(
            f"Summary: {len(results)} page(s) checked, {passed} pass, {failed} fail, {len(missing)} missing; "
            f"strict: {len(strict_results)} ({strict_failed} fail); baseline: {len(baseline_results)} "
            f"({baseline_noted} with threshold notes)"
        )
        text = "\n".join(lines) + "\n"
        print(text)
        if args.save:
            save_path = Path(args.save)
            save_path.parent.mkdir(parents=True, exist_ok=True)
            save_path.write_text(text, encoding="utf-8")

    strict_fail = any(result.get("strict") and result["problems"] for result in results)
    if args.report_only:
        return 0
    return 1 if strict_fail or missing else 0


if __name__ == "__main__":
    sys.exit(main())
