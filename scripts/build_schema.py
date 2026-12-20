#!/usr/bin/env python
"""Build JSON-LD for the four new pages from front matter and visible content.

Inputs:
- dist/.schema-frontmatter.json written by scripts/build-pages.mjs
- built HTML pages in dist/
- data/sources.json (only verified sources with confirmed dates are cited)
- data/entities.json (only verified entities contribute sameAs URLs)
- git commit date of each page fragment for Article.dateModified

The script replaces the single JSON-LD block in each new page with one @graph,
validates the graph structure and every @id reference, then writes the page.

Standard library only.

Usage:
    python scripts/build_schema.py --dry-run
    python scripts/build_schema.py
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://proteincalculator.uk"
SCHEMA_CONTEXT = "https://schema.org"
BROWSER_REQUIREMENTS = "Live results need JavaScript. A static example works without it."
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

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


def norm(text: str | None) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag: str, attrs: dict[str, str], parent: "Node | None") -> None:
        self.tag = tag
        self.attrs = attrs
        self.children: list["Node | str"] = []
        self.parent = parent

    def classes(self) -> list[str]:
        return self.attrs.get("class", "").split()

    def has_class(self, name: str) -> bool:
        return name in self.classes()

    def text(self, skip_classes: tuple[str, ...] = ()) -> str:
        if self.tag in {"script", "style", "template"}:
            return ""
        if any(self.has_class(name) for name in skip_classes):
            return ""
        parts: list[str] = []
        for child in self.children:
            if isinstance(child, str):
                parts.append(child)
            else:
                parts.append(child.text(skip_classes))
        return "".join(parts)

    def child_nodes(self) -> list["Node"]:
        return [child for child in self.children if isinstance(child, Node)]

    def find_all(
        self,
        tag: str | None = None,
        *,
        cls: str | None = None,
        node_id: str | None = None,
        **attrs: str,
    ) -> list["Node"]:
        found: list[Node] = []

        def matches(node: Node) -> bool:
            if tag is not None and node.tag != tag:
                return False
            if cls is not None and not node.has_class(cls):
                return False
            if node_id is not None and node.attrs.get("id") != node_id:
                return False
            for key, value in attrs.items():
                key = key.rstrip("_").replace("_", "-")
                if node.attrs.get(key) != value:
                    return False
            return True

        def walk(node: Node) -> None:
            for child in node.child_nodes():
                if matches(child):
                    found.append(child)
                walk(child)

        walk(self)
        return found

    def find(self, tag: str | None = None, **kwargs) -> "Node | None":
        matches = self.find_all(tag, **kwargs)
        return matches[0] if matches else None


class TreeParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {}, None)
        self.stack = [self.root]

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        values = {key.lower(): (value or "") for key, value in attrs}
        node = Node(tag, values, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        values = {key.lower(): (value or "") for key, value in attrs}
        node = Node(tag, values, self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in VOID_TAGS:
            return
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data: str) -> None:
        if data:
            self.stack[-1].children.append(data)


def parse_html(html: str) -> Node:
    parser = TreeParser()
    parser.feed(html)
    parser.close()
    return parser.root


def attr_int(node: Node | None, name: str) -> int | None:
    if node is None:
        return None
    value = node.attrs.get(name, "").strip()
    if value.isdigit():
        return int(value)
    return None


def find_previous_h2(card: Node) -> str:
    parent = card.parent
    if parent is None:
        return ""
    siblings = parent.child_nodes()
    try:
        index = siblings.index(card)
    except ValueError:
        return ""
    for sibling in reversed(siblings[:index]):
        if sibling.tag == "h2":
            return norm(sibling.text())
    return ""


def extract_visible(html: str, page_url: str) -> dict:
    doc = parse_html(html)

    title_node = doc.find("title")
    title = norm(title_node.text()) if title_node else ""

    meta_description = ""
    for meta in doc.find_all("meta"):
        if meta.attrs.get("name", "").lower() == "description":
            meta_description = norm(meta.attrs.get("content", ""))
            break

    canonical = ""
    for link in doc.find_all("link"):
        if "canonical" in link.attrs.get("rel", "").lower().split():
            canonical = norm(link.attrs.get("href", ""))
            break

    h1_node = doc.find("h1")
    h1 = norm(h1_node.text()) if h1_node else ""

    published = ""
    updated_visible = ""
    page_meta = next((node for node in doc.find_all() if node.has_class("page-meta")), None)
    if page_meta is not None:
        times = page_meta.find_all("time")
        if times:
            published = norm(times[0].attrs.get("datetime", ""))
        if len(times) > 1:
            updated_visible = norm(times[1].attrs.get("datetime", ""))

    hero: dict | None = None
    hero_figure = next(
        (node for node in doc.find_all("figure") if node.has_class("hero-figure")), None
    )
    if hero_figure is not None:
        img = hero_figure.find("img")
        if img is not None:
            src = norm(img.attrs.get("src", ""))
            sources = []
            picture = hero_figure.find("picture")
            if picture is not None:
                for source in picture.find_all("source"):
                    sources.append(
                        {
                            "type": norm(source.attrs.get("type", "")),
                            "srcset": norm(source.attrs.get("srcset", "")),
                        }
                    )
            hero = {
                "src": src,
                "url": urljoin(page_url, src) if src else "",
                "width": attr_int(img, "width"),
                "height": attr_int(img, "height"),
                "alt": norm(img.attrs.get("alt", "")),
                "sources": sources,
            }

    diagrams: list[dict] = []
    for figure in doc.find_all("figure"):
        if figure is hero_figure:
            continue
        img = figure.find("img")
        if img is None:
            continue
        src = norm(img.attrs.get("src", ""))
        if not src.lower().split("?", 1)[0].endswith(".svg"):
            continue
        figcaption = figure.find("figcaption")
        diagrams.append(
            {
                "src": src,
                "url": urljoin(page_url, src),
                "width": attr_int(img, "width"),
                "height": attr_int(img, "height"),
                "alt": norm(img.attrs.get("alt", "")),
                "caption": norm(figcaption.text()) if figcaption else "",
            }
        )

    faqs: list[tuple[str, str]] = []
    for details in doc.find_all("details"):
        if not details.has_class("faq"):
            continue
        summary = details.find("summary")
        question = norm(summary.text(skip_classes=("faq-icon",))) if summary else ""
        paragraph = details.find("p")
        answer = norm(paragraph.text()) if paragraph else ""
        faqs.append((question, answer))

    source_links: list[dict[str, str]] = []
    sources_section = doc.find(node_id="sources")
    if sources_section is not None:
        for anchor in sources_section.find_all("a"):
            href = norm(anchor.attrs.get("href", ""))
            if href.startswith(("http://", "https://")):
                source_links.append({"url": href, "text": norm(anchor.text())})
    if not source_links:
        for source_list in doc.find_all("ul", cls="source-list"):
            for anchor in source_list.find_all("a"):
                href = norm(anchor.attrs.get("href", ""))
                if href.startswith(("http://", "https://")):
                    source_links.append({"url": href, "text": norm(anchor.text())})

    breadcrumbs: list[dict[str, str]] = []
    breadcrumb_nav = next(
        (
            node
            for node in doc.find_all("nav")
            if node.attrs.get("aria-label", "").lower() == "breadcrumb"
        ),
        None,
    )
    if breadcrumb_nav is not None:
        ordered = breadcrumb_nav.find("ol")
        items = ordered.child_nodes() if ordered is not None else breadcrumb_nav.child_nodes()
        for item in items:
            if item.tag != "li" or item.attrs.get("aria-hidden", "").lower() == "true":
                continue
            anchor = item.find("a")
            current = item.find("span", aria_current="page")
            if anchor is not None:
                name = norm(anchor.text())
                item_url = urljoin(page_url, norm(anchor.attrs.get("href", "")))
            elif current is not None:
                name = norm(current.text())
                item_url = page_url
            else:
                continue
            if name:
                breadcrumbs.append({"name": name, "item": item_url})

    tool_heading = ""
    for field in doc.find_all("input"):
        if any(key.startswith("data-") and key.endswith("-input") for key in field.attrs):
            node = field
            while node is not None and not node.has_class("card"):
                node = node.parent
            if node is not None:
                tool_heading = find_previous_h2(node)
            break

    return {
        "title": title,
        "meta_description": meta_description,
        "canonical": canonical,
        "h1": h1,
        "published": published,
        "updated_visible": updated_visible,
        "hero": hero,
        "diagrams": diagrams,
        "faqs": faqs,
        "sources": source_links,
        "breadcrumbs": breadcrumbs,
        "tool_heading": tool_heading,
    }


def load_verified_entities(path: Path) -> dict[str, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    entities: dict[str, dict] = {}
    for entity in data.get("entities", []):
        if entity.get("verified") is True and entity.get("name"):
            entities[str(entity["name"]).casefold()] = entity
    return entities


def load_sources(path: Path) -> dict[str, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {str(source.get("url", "")): source for source in data.get("sources", [])}


def git_commit_date(repo_root: Path, fragment: str, fallback: str) -> str:
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", fragment],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return fallback
    if result.returncode == 0:
        value = result.stdout.strip().splitlines()
        if value and DATE_RE.match(value[0]):
            return value[0]
    return fallback


def entity_thing(name: str, entities: dict[str, dict]) -> dict:
    entity = entities.get(name.casefold())
    if entity is None:
        return {"@type": "Thing", "name": name}
    same_as: list[str] = []
    if entity.get("wikipedia_url"):
        same_as.append(str(entity["wikipedia_url"]))
    if entity.get("wikidata_id"):
        same_as.append(f"https://www.wikidata.org/wiki/{entity['wikidata_id']}")
    thing = {"@type": "Thing", "name": entity.get("name", name)}
    if same_as:
        thing["sameAs"] = same_as
    return thing


def unique_names(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        name = norm(str(value))
        key = name.casefold()
        if name and key not in seen:
            seen.add(key)
            result.append(name)
    return result


def build_citations(
    visible_sources: list[dict[str, str]],
    sources_by_url: dict[str, dict],
    errors: list[str],
) -> list[dict]:
    citations: list[dict] = []
    for link in visible_sources:
        source = sources_by_url.get(link["url"])
        if source is None:
            errors.append(f"visible source not in data/sources.json: {link['url']}")
            continue
        if source.get("verified") is not True:
            errors.append(f"visible source is not verified in data/sources.json: {source.get('id')}")
            continue
        citation = {
            "@type": "CreativeWork",
            "name": source.get("title", link["text"]),
            "publisher": {
                "@type": "Organization",
                "name": source.get("publisher", ""),
            },
            "url": source.get("url", link["url"]),
        }
        if source.get("datePublished"):
            citation["datePublished"] = source["datePublished"]
        citations.append(citation)
    if not citations:
        errors.append("no verified visible sources available for citation")
    return citations


def page_url_for(front: dict) -> str:
    slug = str(front.get("slug", ""))
    if not slug.startswith("/"):
        slug = "/" + slug
    return f"{SITE}{slug}"


def build_graph(
    front: dict,
    visible: dict,
    sources_by_url: dict[str, dict],
    entities: dict[str, dict],
    date_modified: str,
    errors: list[str],
) -> dict:
    slug = str(front.get("slug", ""))
    if not slug:
        errors.append("front matter slug is missing")
    page_url = page_url_for(front)

    if visible["canonical"] and visible["canonical"] != page_url:
        errors.append(f"visible canonical {visible['canonical']} does not match {page_url}")
    if not visible["h1"]:
        errors.append("visible H1 is missing")
    if not visible["meta_description"]:
        errors.append("visible meta description is missing")
    if front.get("description") and front["description"] != visible["meta_description"]:
        errors.append("front matter description does not match the meta description")

    published = visible["published"] or str(front.get("published", ""))
    if not DATE_RE.match(published):
        errors.append(f"visible published date is missing or invalid: {published!r}")
    if front.get("published") and front["published"] != published:
        errors.append(f"front matter published {front['published']} does not match visible {published}")
    if not DATE_RE.match(date_modified):
        errors.append(f"dateModified is not YYYY-MM-DD: {date_modified!r}")
    elif DATE_RE.match(published) and date_modified < published:
        errors.append(f"dateModified {date_modified} is before datePublished {published}")

    hero = visible["hero"]
    if hero is None or not hero.get("url"):
        errors.append("hero image is missing from the page")
        hero = {"url": "", "width": 1200, "height": 630, "alt": ""}
    else:
        front_hero_src = (front.get("hero") or {}).get("src")
        if front_hero_src:
            expected_hero_url = urljoin(f"{SITE}/", front_hero_src)
            if expected_hero_url != hero["url"]:
                errors.append(
                    f"hero image url {hero['url']} does not match front matter {expected_hero_url}"
                )
    hero_caption = str((front.get("hero") or {}).get("caption") or hero.get("alt") or visible["h1"])

    if not visible["diagrams"]:
        errors.append("no in-article diagram found")
    front_diagram_ids: dict[str, str] = {}
    for diagram in front.get("diagrams") or []:
        src = str(diagram.get("src", ""))
        if src:
            front_diagram_ids[urljoin(f"{SITE}/", src)] = str(diagram.get("id", ""))
    diagram_nodes: list[dict] = []
    diagram_refs: list[dict] = []
    seen_diagram_ids: set[str] = set()
    for index, diagram in enumerate(visible["diagrams"], start=1):
        diagram_id = front_diagram_ids.get(diagram["url"])
        if not diagram_id:
            stem = Path(urlsplit(diagram["url"]).path).stem
            diagram_id = stem.split("-", 1)[0] or f"diagram-{index}"
        if diagram_id in seen_diagram_ids:
            errors.append(f"duplicate diagram id: {diagram_id}")
        seen_diagram_ids.add(diagram_id)
        if diagram["width"] is None or diagram["height"] is None:
            errors.append(f"diagram is missing numeric width/height: {diagram['src']}")
        if not diagram["caption"]:
            errors.append(f"diagram is missing a figcaption: {diagram['src']}")
        node = {
            "@type": "ImageObject",
            "@id": f"{page_url}#diagram-{diagram_id}",
            "url": diagram["url"],
            "width": diagram["width"],
            "height": diagram["height"],
            "caption": diagram["caption"],
        }
        diagram_nodes.append(node)
        diagram_refs.append({"@id": node["@id"]})

    if not visible["breadcrumbs"]:
        errors.append("visible breadcrumb trail is missing")
    breadcrumb_items = [
        {
            "@type": "ListItem",
            "position": index,
            "name": item["name"],
            "item": item["item"],
        }
        for index, item in enumerate(visible["breadcrumbs"], start=1)
    ]

    if not visible["faqs"]:
        errors.append("no visible details.faq blocks found")
    for question, answer in visible["faqs"]:
        if not question:
            errors.append("visible FAQ has an empty question")
        if not answer:
            errors.append(f"visible FAQ has an empty answer: {question[:60]}")

    about_names = unique_names(list(front.get("about") or []))
    mention_names = unique_names(list(front.get("mentions") or []))
    about = [entity_thing(name, entities) for name in about_names]
    mentions = [entity_thing(name, entities) for name in mention_names]

    citations = build_citations(visible["sources"], sources_by_url, errors)

    app_name = norm(str(front.get("appName") or visible.get("tool_heading") or ""))
    if not app_name:
        errors.append("WebApplication name is missing from front matter and visible tool heading")

    organization_id = f"{SITE}/#organization"
    website_id = f"{SITE}/#website"
    webpage_id = f"{page_url}#webpage"
    article_id = f"{page_url}#article"
    breadcrumb_id = f"{page_url}#breadcrumb"
    faq_id = f"{page_url}#faq"
    app_id = f"{page_url}#app"
    primary_id = f"{page_url}#primaryimage"

    organization = {
        "@type": "Organization",
        "@id": organization_id,
        "name": "proteincalculator.uk",
        "url": f"{SITE}/",
        "logo": {
            "@type": "ImageObject",
            "url": f"{SITE}/img/brand/logo.svg",
            "width": 48,
            "height": 48,
            "encodingFormat": "image/svg+xml",
        },
    }

    website = {
        "@type": "WebSite",
        "@id": website_id,
        "url": f"{SITE}/",
        "name": "proteincalculator.uk",
        "inLanguage": "en-GB",
        "publisher": {"@id": organization_id},
    }

    keywords = str(front.get("keywords") or ", ".join(front.get("tags") or []))

    webpage = {
        "@type": ["WebPage", "ItemPage"],
        "@id": webpage_id,
        "url": page_url,
        "name": visible["title"] or str(front.get("title", "")),
        "description": visible["meta_description"],
        "inLanguage": "en-GB",
        "datePublished": published,
        "dateModified": date_modified,
        "isPartOf": {"@id": website_id},
        "publisher": {"@id": organization_id},
        "primaryImageOfPage": {"@id": primary_id},
        "breadcrumb": {"@id": breadcrumb_id},
        "mainEntity": {"@id": app_id},
        "about": about,
        "mentions": mentions,
        "keywords": keywords,
    }

    primary_image = {
        "@type": "ImageObject",
        "@id": primary_id,
        "url": hero["url"],
        "width": hero.get("width") or 1200,
        "height": hero.get("height") or 630,
        "caption": hero_caption,
    }

    article = {
        "@type": "Article",
        "@id": article_id,
        "headline": visible["h1"],
        "description": visible["meta_description"],
        "url": page_url,
        "mainEntityOfPage": {"@id": webpage_id},
        "image": [{"@id": primary_id}, *diagram_refs],
        "datePublished": published,
        "dateModified": date_modified,
        "inLanguage": "en-GB",
        "isPartOf": {"@id": website_id},
        "publisher": {"@id": organization_id},
        "articleSection": str(front.get("section") or ""),
        "keywords": keywords,
        "about": about,
        "mentions": mentions,
        "citation": citations,
    }

    breadcrumb = {
        "@type": "BreadcrumbList",
        "@id": breadcrumb_id,
        "itemListElement": breadcrumb_items,
    }

    faq_page = {
        "@type": "FAQPage",
        "@id": faq_id,
        "mainEntity": [
            {
                "@type": "Question",
                "name": question,
                "acceptedAnswer": {"@type": "Answer", "text": answer},
            }
            for question, answer in visible["faqs"]
        ],
    }

    web_application = {
        "@type": "WebApplication",
        "@id": app_id,
        "name": app_name,
        "url": app_id,
        "applicationCategory": "HealthApplication",
        "operatingSystem": "Web",
        "isAccessibleForFree": True,
        "browserRequirements": BROWSER_REQUIREMENTS,
        "publisher": {"@id": organization_id},
    }

    return {
        "@context": SCHEMA_CONTEXT,
        "@graph": [
            organization,
            website,
            webpage,
            primary_image,
            *diagram_nodes,
            article,
            breadcrumb,
            faq_page,
            web_application,
        ],
    }


def flatten_nodes(value, nodes: list[dict]) -> None:
    if isinstance(value, list):
        for item in value:
            flatten_nodes(item, nodes)
    elif isinstance(value, dict):
        nodes.append(value)
        for key, item in value.items():
            if key in {"@context", "@id"}:
                continue
            if isinstance(item, (dict, list)):
                flatten_nodes(item, nodes)


def is_reference(node: dict) -> bool:
    return set(node.keys()) == {"@id"}


def validate_graph(
    graph: dict,
    front: dict,
    visible: dict,
    sources_by_url: dict[str, dict],
    entities: dict[str, dict],
    date_modified: str,
) -> list[str]:
    errors: list[str] = []
    page_url = page_url_for(front)

    if not isinstance(graph, dict):
        return ["graph is not a JSON object"]
    if graph.get("@context") != SCHEMA_CONTEXT:
        errors.append("@context must be https://schema.org")
    if set(graph.keys()) != {"@context", "@graph"}:
        errors.append("top-level graph must contain only @context and @graph")
    top_nodes = graph.get("@graph")
    if not isinstance(top_nodes, list) or not top_nodes:
        return errors + ["@graph must be a non-empty list"]

    nodes: list[dict] = []
    flatten_nodes(graph, nodes)
    defined: dict[str, dict] = {}
    for node in nodes:
        node_id = node.get("@id")
        if not node_id:
            continue
        if is_reference(node):
            continue
        if node_id in defined:
            errors.append(f"duplicate @id definition: {node_id}")
        defined[node_id] = node
        if not node.get("@type"):
            errors.append(f"node {node_id} is missing @type")
    for node in nodes:
        if is_reference(node):
            ref = str(node["@id"])
            if ref.startswith(SITE) and ref not in defined:
                errors.append(f"unresolved @id reference: {ref}")

    required_ids = {
        f"{SITE}/#organization",
        f"{SITE}/#website",
        f"{page_url}#webpage",
        f"{page_url}#article",
        f"{page_url}#breadcrumb",
        f"{page_url}#faq",
        f"{page_url}#app",
        f"{page_url}#primaryimage",
    }
    for required in sorted(required_ids):
        if required not in defined:
            errors.append(f"missing required node: {required}")
    if errors:
        return errors

    def types_of(node: dict) -> list[str]:
        value = node.get("@type")
        if isinstance(value, list):
            return [str(item) for item in value]
        if value:
            return [str(value)]
        return []

    for node in nodes:
        types = set(types_of(node))
        if "HowTo" in types:
            errors.append("graph contains a HowTo node")
        for forbidden in ("aggregateRating", "review", "reviews"):
            if forbidden in node:
                errors.append(f"graph contains a forbidden {forbidden} property")

    organization = defined[f"{SITE}/#organization"]
    if "sameAs" in organization:
        errors.append("Organization must not have sameAs until real profiles exist")
    logo = organization.get("logo")
    if not isinstance(logo, dict):
        errors.append("Organization.logo is missing")
    else:
        if not str(logo.get("url", "")).endswith("/img/brand/logo.svg"):
            errors.append("Organization.logo must use /img/brand/logo.svg")
        if logo.get("width") != 48 or logo.get("height") != 48:
            errors.append("Organization.logo must declare width 48 and height 48")

    website = defined[f"{SITE}/#website"]
    if website.get("publisher") != {"@id": f"{SITE}/#organization"}:
        errors.append("WebSite.publisher must reference Organization")
    if website.get("inLanguage") != "en-GB":
        errors.append("WebSite.inLanguage must be en-GB")

    webpage = defined[f"{page_url}#webpage"]
    if webpage.get("url") != page_url:
        errors.append("WebPage.url does not match the page URL")
    if webpage.get("inLanguage") != "en-GB":
        errors.append("WebPage.inLanguage must be en-GB")
    if webpage.get("isPartOf") != {"@id": f"{SITE}/#website"}:
        errors.append("WebPage.isPartOf must reference WebSite")
    if webpage.get("publisher") != {"@id": f"{SITE}/#organization"}:
        errors.append("WebPage.publisher must reference Organization")
    if webpage.get("primaryImageOfPage") != {"@id": f"{page_url}#primaryimage"}:
        errors.append("WebPage.primaryImageOfPage must reference #primaryimage")
    if webpage.get("breadcrumb") != {"@id": f"{page_url}#breadcrumb"}:
        errors.append("WebPage.breadcrumb must reference #breadcrumb")
    if webpage.get("mainEntity") != {"@id": f"{page_url}#app"}:
        errors.append("WebPage.mainEntity must reference #app")
    if webpage.get("description") != visible["meta_description"]:
        errors.append("WebPage.description must equal the meta description")

    article = defined[f"{page_url}#article"]
    if article.get("headline") != visible["h1"]:
        errors.append("Article.headline must equal the visible H1")
    if article.get("description") != visible["meta_description"]:
        errors.append("Article.description must equal the meta description")
    if article.get("datePublished") != (visible["published"] or front.get("published")):
        errors.append("Article.datePublished must equal the visible published date")
    if article.get("dateModified") != date_modified:
        errors.append("Article.dateModified must equal the git date")
    if article.get("inLanguage") != "en-GB":
        errors.append("Article.inLanguage must be en-GB")
    if article.get("isPartOf") != {"@id": f"{SITE}/#website"}:
        errors.append("Article.isPartOf must reference WebSite")
    if article.get("publisher") != {"@id": f"{SITE}/#organization"}:
        errors.append("Article.publisher must reference Organization")
    if article.get("mainEntityOfPage") != {"@id": f"{page_url}#webpage"}:
        errors.append("Article.mainEntityOfPage must reference WebPage")
    for key in ("author", "reviewedBy"):
        if key in article:
            errors.append(f"Article must not include {key} until Q-01")
    image_refs = {
        str(ref.get("@id"))
        for ref in article.get("image", [])
        if isinstance(ref, dict)
    }
    if f"{page_url}#primaryimage" not in image_refs:
        errors.append("Article.image must reference #primaryimage")
    expected_diagram_refs = {
        f"{page_url}#diagram-{front_diagram.get('id')}"
        for front_diagram in (front.get("diagrams") or [])
    }
    if not expected_diagram_refs.issubset(image_refs):
        errors.append("Article.image must reference every diagram ImageObject")

    verified_entity_urls: dict[str, set[str]] = {}
    for entity in entities.values():
        urls = set()
        if entity.get("wikipedia_url"):
            urls.add(str(entity["wikipedia_url"]))
        if entity.get("wikidata_id"):
            urls.add(f"https://www.wikidata.org/wiki/{entity['wikidata_id']}")
        verified_entity_urls[str(entity["name"]).casefold()] = urls
    for field in ("about", "mentions"):
        values = article.get(field)
        if not isinstance(values, list) or not values:
            errors.append(f"Article.{field} must be a non-empty list")
            continue
        for thing in values:
            if not isinstance(thing, dict) or thing.get("@type") != "Thing":
                errors.append(f"Article.{field} contains a non-Thing item")
                continue
            name = str(thing.get("name", ""))
            same_as = thing.get("sameAs")
            allowed = verified_entity_urls.get(name.casefold())
            if allowed is None:
                if same_as:
                    errors.append(f"unverified sameAs for {name!r}")
            elif set(same_as or []) != allowed:
                errors.append(f"sameAs for {name!r} does not match data/entities.json")

    citations = article.get("citation")
    if not isinstance(citations, list) or not citations:
        errors.append("Article.citation must be a non-empty list")
    else:
        cited_urls: list[str] = []
        for citation in citations:
            if not isinstance(citation, dict) or citation.get("@type") != "CreativeWork":
                errors.append("citation item is not a CreativeWork")
                continue
            url = str(citation.get("url", ""))
            cited_urls.append(url)
            source = sources_by_url.get(url)
            if source is None:
                errors.append(f"citation URL is not in data/sources.json: {url}")
                continue
            if source.get("verified") is not True:
                errors.append(f"citation source is not verified: {source.get('id')}")
            if citation.get("name") != source.get("title"):
                errors.append(f"citation name does not match source title: {url}")
            publisher = citation.get("publisher")
            if not isinstance(publisher, dict) or publisher.get("name") != source.get("publisher"):
                errors.append(f"citation publisher does not match source publisher: {url}")
            if source.get("datePublished"):
                if citation.get("datePublished") != source["datePublished"]:
                    errors.append(f"citation datePublished does not match verified source date: {url}")
            elif "datePublished" in citation:
                errors.append(f"citation has datePublished but source has no verified date: {url}")
        visible_urls = [link["url"] for link in visible["sources"]]
        if cited_urls != visible_urls:
            errors.append("citation URLs do not match the visible source list in order")

    faq_page = defined[f"{page_url}#faq"]
    questions = faq_page.get("mainEntity")
    if not isinstance(questions, list):
        errors.append("FAQPage.mainEntity must be a list")
    else:
        schema_pairs = []
        for question in questions:
            if not isinstance(question, dict) or question.get("@type") != "Question":
                errors.append("FAQPage contains a non-Question item")
                continue
            answer_node = question.get("acceptedAnswer")
            answer = answer_node.get("text", "") if isinstance(answer_node, dict) else ""
            schema_pairs.append((str(question.get("name", "")), str(answer)))
        if schema_pairs != visible["faqs"]:
            errors.append("FAQPage text does not equal the visible FAQ text exactly")

    breadcrumb = defined[f"{page_url}#breadcrumb"]
    items = breadcrumb.get("itemListElement")
    expected_items = [
        {
            "@type": "ListItem",
            "position": index,
            "name": item["name"],
            "item": item["item"],
        }
        for index, item in enumerate(visible["breadcrumbs"], start=1)
    ]
    if items != expected_items:
        errors.append("BreadcrumbList does not match the visible breadcrumb trail")

    app = defined[f"{page_url}#app"]
    if app.get("applicationCategory") != "HealthApplication":
        errors.append("WebApplication.applicationCategory must be HealthApplication")
    if app.get("operatingSystem") != "Web":
        errors.append("WebApplication.operatingSystem must be Web")
    if app.get("isAccessibleForFree") is not True:
        errors.append("WebApplication.isAccessibleForFree must be true")
    if app.get("browserRequirements") != BROWSER_REQUIREMENTS:
        errors.append("WebApplication.browserRequirements is not the required text")
    if app.get("url") != f"{page_url}#app":
        errors.append("WebApplication.url must equal page URL#app")
    if app.get("publisher") != {"@id": f"{SITE}/#organization"}:
        errors.append("WebApplication.publisher must reference Organization")
    if not norm(str(app.get("name", ""))):
        errors.append("WebApplication.name is missing")

    primary = defined[f"{page_url}#primaryimage"]
    hero = visible["hero"] or {}
    if primary.get("url") != hero.get("url"):
        errors.append("primary ImageObject url does not match the hero image")
    if primary.get("width") != (hero.get("width") or 1200) or primary.get("height") != (
        hero.get("height") or 630
    ):
        errors.append("primary ImageObject size does not match the hero image")
    if not norm(str(primary.get("caption", ""))):
        errors.append("primary ImageObject caption is missing")

    for diagram in visible["diagrams"]:
        matched = [
            node
            for node in nodes
            if "ImageObject" in types_of(node) and node.get("url") == diagram["url"]
        ]
        if not matched:
            errors.append(f"diagram ImageObject missing: {diagram['url']}")
            continue
        node = matched[0]
        if node.get("width") != diagram["width"] or node.get("height") != diagram["height"]:
            errors.append(f"diagram ImageObject size mismatch: {diagram['url']}")
        if node.get("caption") != diagram["caption"]:
            errors.append(f"diagram ImageObject caption mismatch: {diagram['url']}")

    return errors


def replace_jsonld(html: str, graph: dict) -> tuple[str, list[str]]:
    errors: list[str] = []
    pattern = re.compile(r'<script type="application/ld\+json">.*?</script>', re.DOTALL)
    matches = pattern.findall(html)
    if len(matches) != 1:
        errors.append(f"expected exactly one JSON-LD script, found {len(matches)}")
        return html, errors
    text = json.dumps(graph, ensure_ascii=False, indent=2).replace("</", "<\\/")
    script = f'<script type="application/ld+json">\n{text}\n  </script>'
    return pattern.sub(lambda _match: script, html, count=1), errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="dist", help="Built site root")
    parser.add_argument(
        "--frontmatter",
        help="Front matter handoff JSON (default: <root>/.schema-frontmatter.json)",
    )
    parser.add_argument("--sources", default="data/sources.json", help="Sources data file")
    parser.add_argument("--entities", default="data/entities.json", help="Entities data file")
    parser.add_argument(
        "--dry-run",
        "--dry",
        dest="dry_run",
        action="store_true",
        help="Validate and report without writing pages",
    )
    args = parser.parse_args()

    root = Path(args.root)
    if not root.is_absolute():
        root = ROOT / root
    root = root.resolve()
    frontmatter_path = (
        Path(args.frontmatter).resolve()
        if args.frontmatter
        else root / ".schema-frontmatter.json"
    )
    sources_path = Path(args.sources)
    if not sources_path.is_absolute():
        sources_path = ROOT / sources_path
    entities_path = Path(args.entities)
    if not entities_path.is_absolute():
        entities_path = ROOT / entities_path

    if not frontmatter_path.is_file():
        print(
            f"Front matter handoff not found: {frontmatter_path}. "
            "Run node scripts/build-pages.mjs first.",
            file=sys.stderr,
        )
        return 1
    frontmatter = json.loads(frontmatter_path.read_text(encoding="utf-8"))
    pages = frontmatter.get("pages", [])
    if not pages:
        print("No pages in front matter handoff.", file=sys.stderr)
        return 1
    sources_by_url = load_sources(sources_path)
    entities = load_verified_entities(entities_path)

    prepared: list[tuple[Path, str, dict, dict]] = []
    failures: list[str] = []
    for front in pages:
        file_name = str(front.get("file", ""))
        html_path = root / file_name
        if not file_name or not html_path.is_file():
            failures.append(f"{file_name or '(missing file)'}: built page not found at {html_path}")
            continue
        html = html_path.read_text(encoding="utf-8")
        page_url = page_url_for(front)
        visible = extract_visible(html, page_url)
        fragment = str(front.get("fragment", ""))
        fallback_modified = str(front.get("modified") or front.get("published") or "")
        date_modified = git_commit_date(ROOT, fragment, fallback_modified)
        errors: list[str] = []
        graph = build_graph(
            front, visible, sources_by_url, entities, date_modified, errors
        )
        errors.extend(
            validate_graph(graph, front, visible, sources_by_url, entities, date_modified)
        )
        if errors:
            failures.append(f"{file_name}: " + "; ".join(dict.fromkeys(errors)))
            continue
        new_html, replace_errors = replace_jsonld(html, graph)
        if replace_errors:
            failures.append(f"{file_name}: " + "; ".join(replace_errors))
            continue
        prepared.append((html_path, new_html, front, visible))

    if failures:
        print("Schema build failed:", file=sys.stderr)
        for failure in failures:
            print(f"  FAIL  {failure}", file=sys.stderr)
        return 1

    for html_path, new_html, front, visible in prepared:
        file_name = str(front.get("file", ""))
        graph = json.loads(
            re.search(
                r'<script type="application/ld\+json">(.*?)</script>',
                new_html,
                re.DOTALL,
            ).group(1)
        )
        nodes = graph["@graph"]
        citations = len(
            next(node for node in nodes if node.get("@id", "").endswith("#article"))[
                "citation"
            ]
        )
        if not args.dry_run:
            html_path.write_text(new_html, encoding="utf-8")
        action = "DRY" if args.dry_run else "WROTE"
        print(
            f"{action} {file_name}: {len(nodes)} nodes, {len(visible['faqs'])} FAQs, "
            f"{citations} citations, dateModified={next(node for node in nodes if node.get('@id', '').endswith('#article'))['dateModified']}"
        )

    if not args.dry_run:
        frontmatter_path.unlink(missing_ok=True)
    print(f"{'Would update' if args.dry_run else 'Updated'} {len(prepared)} page(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
