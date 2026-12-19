# PROGRESS

Branch: `new-pages-1` (4 new pages; base `origin/main` at `779bac8`).
Previous working branch: `pass-1-2-fixes`.
Started: 11 December 2026
Baseline commit: `Baseline before Pass 1 and 2`

## Status

Pass 1 and 2 overhaul complete. Starting the four new pages pass on
`new-pages-1`. Pages stay `noindex` until the owner sends `LAUNCH <slug>`.

## Source verification log

| ID | URL | Result | Verified |
| --- | --- | --- | --- |
| dh-1991-drv | assets.publishing.service.gov.uk PDF | Fetch tool cannot read PDFs. RNI corroborated by BNF. | no |
| sacn-2011-energy | gov.uk landing page | Landing page read. Energy figures are inside the PDF. | no |
| issn-2017 | pubmed.ncbi.nlm.nih.gov/28642676 | Abstract read. Correct PMID is 28642676, not 28698222. | yes |
| morton-2018 | pubmed.ncbi.nlm.nih.gov/28698222 | Abstract read. 1.62 g/kg plateau confirmed. | yes |
| mifflin-1990 | pubmed.ncbi.nlm.nih.gov/2305711 | Abstract read. Equation confirmed. | yes |
| nhs-healthy-weight | nhs.uk/live-well/healthy-weight/ | Page read. | yes |
| nhs-bmi | nhs.uk health assessment tools | Old URL 404. New URL confirmed through NHS pages. | yes |
| nice-ng246 | nice.org.uk/guidance/ng246 | Page read. Published 14 January 2025. Replaces CG189. | yes |
| cofid | gov.uk CoFID page | Page read. Publisher Public Health England, updated 19 March 2021. | yes |
| bnf-protein | nutrition.org.uk | Page read. RNI, label RI, claim thresholds and ranges confirmed. | yes |
| fsa-supplements | food.gov.uk | Old URL 404. New business guidance URL read. | yes |

## Task log

### Part 1

- Created `PLAN.md` and `PROGRESS.md`.
- Created `data/sources.json`, `data/entities.json`, `data/pages.json`,
  `data/BACKLOG.md`.
- Corrected three broken URLs from the brief (ISSN PMID, NHS BMI, FSA
  supplements).
- Installed `beautifulsoup4` and `lxml` for the Python validator.

### Part 2

Global fixes:

- Every page sends `index,follow`. The owner approved indexing on 14 December
  2026, so the launch gate is lifted.
- Internal page links are relative, extensionless clean paths rebased for each
  page depth at build time. The owner asked for clean hover URLs, so the earlier
  relative `.html` link model was dropped. Click-through preview now uses
  `node scripts/serve.mjs`.
- The blog moved to `guides.html` plus `guides/` articles:
  `guides/uk-protein-recommendations.html`, `guides/protein-per-meal.html` and
  `guides/bmi-limitations.html`. Source fragments moved to `src/pages/guides/`.
- Assets are relative (`output.css` or `../output.css`, `js/calculators.js`,
  icons), so a page opened from disk still loads its styles, images and script.
- Internal page links are relative and extensionless (`bmi-calculator`,
  `../guides`), so hover text and the address bar never show `.html`. The
  validator now rejects `.html` page links and root-relative links.
- Removed `geo.region`, `geo.placename` and both `hreflang` alternate links.
- Footer headings are `<p>` elements, not `<h2>`.
- Corrected the SACN link to the energy report and replaced CG189 with NG246.
- Replaced `yogurt` with `yoghurt` in visible copy and labels.
- Replaced review claims with update dates. No reviewer is named while Q-01 is
  open.
- Removed `HowTo` JSON-LD. Calculator `WebPage` nodes now point `mainEntity` at
  their `WebApplication` node. The guides hub uses `CollectionPage`, and guides
  use `Article`.
- The calculators menu is native `<details>` plus `<summary>`. Desktop hover is
  a CSS rule; click and keyboard use native disclosure. `site.js` was deleted.
- Only calculator pages load JavaScript. Informational pages load no scripts.
- Retired the Node checker. `npm run check` now runs the Python validator.

Infrastructure:

- `scripts/serve.mjs` prefers `guides.html` over the `guides/` directory, so
  clean-URL requests preview correctly.
- The build removes stale blog output and the old `dist/js/site.js`.
- `dist/sitemap.xml` is generated from the 17-page list on every build. All 17
  URLs are present and every listed page is indexable; the validator fails if a
  sitemap entry points at a noindex page.
- `src/llms.txt` uses the clean page URLs, NG246 and update dates.
- Canonicals, Open Graph URLs, JSON-LD and sitemap entries use absolute,
  extensionless URLs. Each canonical points at its own page.

## Validator baseline

<!-- validator:start -->
Command: `python scripts/validate.py --root dist --save reports/validator-baseline.txt`
Full report: `reports/validator-baseline.txt`

**Baseline: 17 pages, 916 fails, 61 warnings.**

The count is dominated by the known pre-fix state, not by new work:

- Internal links ending in `.html` across every page: global fix G-02.
- Footer `<h2>` headings on every page: global fix G-05.
- `HowTo` JSON-LD on the seven calculator pages: G-09.
- Only 5 visible FAQs on each calculator page: Part 6.
- Calculator JavaScript at 9,008 bytes gzip: JS-02.
- Informational pages load `site.js`: G-10 and JS-02.
- Current meta descriptions outside 120 to 155 characters: Part 6.
- Primary keyword missing from title, H1 and meta: expected before the Part 6
  rewrites.
- American spelling `yogurt` in food and goal pages: G-07.
- Long sentences and passive voice: Part 6 copy edits.

The validator itself is tested: `python scripts/tests/test_validate.py` reports
4 of 4 fixtures behaving as expected.
<!-- validator:end -->

## Validator after Part 2

Command: `python scripts/validate.py --root dist --save reports/validator-clean-links.txt`
Full report: `reports/validator-clean-links.txt`

**Current build: 17 pages, 21 fails, 81 warnings.** All 17 pages are now
indexable, so the 17 sitemap warnings from the launch gate are gone. FAILs are
down from 916 at baseline.

No remaining FAIL is structural. Every remaining FAIL belongs to a later phase:

| Count | FAIL | Phase |
| --- | --- | --- |
| 7 | Calculators show 5 FAQs, need 7 | Part 6 |
| 3 | Guides show 3 FAQs, need 7 | Part 5 |
| 7 | Calculator JavaScript is 8,613 bytes gzip, budget 8 KB | Part 5 |
| 4 | Meta descriptions outside 120 to 155 characters | Part 6 |

Checks now clean: indexable robots meta on all 17 pages, relative extensionless
internal links with no `.html` page links, canonical URLs, relative assets,
footer headings, `HowTo` removal, `mainEntity` resolution, JSON-LD parse, FAQ
schema parity, external scripts, forbidden APIs, duplicate keywords, sitemap URL
validity, and JavaScript on informational pages.

## JS-01 audit

| Asset | Raw | Gzip | Budget | Result |
| --- | --- | --- | --- | --- |
| `src/js/site.js` (removed) | 2,071 B | 578 B | n/a | Deleted |
| `dist/js/calculators.js` | 38,819 B | 8,613 B | 8 KB gzip | FAIL, 565 B over |
| `dist/output.css` | 60,241 B | 8,495 B | 20 KB gzip | PASS |

- `data-*` hooks: 31 in built HTML, 31 referenced in `calculators.js`, no
  orphan or missing hook.
- Hooks: `data-bar`, `data-bmi-band`, `data-bmi-caption`, `data-bmi-figure`,
  `data-bmi-marker`, `data-bmi-tick`, `data-calculator`, `data-context`,
  `data-cost-note`, `data-food-check`, `data-food-meal`, `data-food-portion`,
  `data-food-row`, `data-hide`, `data-kcal-100g`, `data-lower-note`,
  `data-macro-error`, `data-macro-warning`, `data-meal-grams`, `data-meal-row`,
  `data-name`, `data-out`, `data-preset`, `data-price`, `data-protein`,
  `data-protein-100g`, `data-row-kcal`, `data-row-protein`, `data-scoop-g`,
  `data-servings`, `data-unit-panel`.
- External runtime requests: none. No `fetch`, XHR, WebSocket, beacon or
  third-party URL in `calculators.js`. The only URL in `output.css` is a
  Tailwind comment.
- Storage and cookies: none. No `localStorage`, `sessionStorage`, `cookie`,
  `indexedDB` or cache API.
- Inline JavaScript: none. The only inline scripts are JSON-LD blocks.
- Informational pages: zero script elements. Calculator pages load one local,
  deferred script.
- Browser verification: all calculators still calculate after the link and
  script changes. Native details opens on click and on hover. Mobile menu opens
  with no horizontal overflow at 390 px.
- `file://` verification: all 17 pages still load their stylesheet and images,
  with no broken assets. Article pages load `../output.css`; only calculator
  pages load `js/calculators.js`. Clean page links do not resolve under `file://`,
  so click-through preview uses `http://localhost:4173`.

## Home page search optimisation

On 14 December 2026 the home page title, meta description and visible copy were
rewritten around “free protein calculator”:

- title: `Free Protein Calculator UK | How Much Protein Do You Need?` (58 characters);
- meta description: `Free protein calculator UK: get a daily protein target in kg or st/lb, compare it with the UK RNI. No sign-up, no account.` (122 characters);
- Open Graph title and description updated to match;
- “free protein calculator” added naturally to the home intro and the quick
  answer, plus keywords, WebApplication schema description and `data/pages.json`.

Validated on the live site at commit `2bc0daf`: title 58 characters, description
122 characters, both phrases present in visible copy, all 17 pages 200 with no
`.html` links and no `noindex`, 17 clean sitemap URLs.

## Agentic browsing readiness

Lighthouse 13.8 added an Agentic Browsing category that reports a pass
fraction instead of a score. The site scored 3/4: the accessibility tree,
layout shift and `llms.txt` passed, but the ARD manifest check failed because
`/.well-known/ard.json` returned the HTML home page.

The build now generates a valid Agentic Resource Discovery (ARD v0.91)
manifest at `dist/.well-known/ard.json`, mirrored at
`dist/.well-known/ai-catalog.json` for older crawlers. It declares the site's
AI catalog artifact (`application/ai-catalog+json`), the only standard ARD
media type the site actually publishes; ARD does not accept ordinary
`text/html` pages as discovery resources. Every page also declares the
manifest with `<link rel="ard" type="application/json">`.

Verified with Lighthouse 13.8.0 against the live site on 14 December 2026:
Agentic Browsing reports **4/4**, with the accessibility tree, cumulative
layout shift, `llms.txt` and ARD manifest all passing.

## Deployment

The Cloudflare Workers & Pages project was deleted on 14 December 2026, so the
site returned 530 and then 404. It was recreated as a Cloudflare Pages project
named `protein-calculator`, connected to
`tanvirahmed-tamim/protein-calculator`, with `proteincalculator.uk` attached.

The first Git deployments built successfully but served 404 for every file. The
project's build command and output directory were blank, so Pages uploaded the
repository root, which has no `index.html`. The build configuration is now:

| Setting | Value |
| --- | --- |
| Production branch | `main` |
| Build command | `npm run build` |
| Output directory | `dist` |
| Root directory | `/` |

A retried Git deployment from `b4566b1` then built and deployed successfully.
The current production deployment is the Git build, not a direct upload.

Live verification on 14 December 2026:

- all 17 pages return 200 with no `.html` page links and no `noindex`;
- all 17 canonicals self-reference the clean URL;
- `sitemap.xml` lists 17 clean URLs and no `.html` URLs;
- `robots.txt` is the site's own file, not Cloudflare's managed content signal;
- `output.css`, `js/calculators.js`, icons, `site.webmanifest` and `llms.txt`
  all return 200.

Pushes to `main` now build and deploy automatically. `pass-1-2-fixes` remains a
working branch at the same commit. Never leave the Pages build command or output
directory blank; the build succeeds but deploys no files.

## New pages pass: Part 1

### 1.1 Stale deployment diagnosis

`python scripts/check_live.py` (report: `reports/check-live.txt`) fetches every
URL in `data/pages.json` and compares title, meta description, robots tag,
X-Robots-Tag, canonical and H1 with `dist/`.

Finding: production was not stale. The local `main` branch was stale at
`b4566b1`, eight commits behind `origin/main` (`779bac8`), because the earlier
commits were pushed from `pass-1-2-fixes` directly to `origin/main`. The first
`new-pages-1` branch was cut from that old local `main`, so its built home page
showed the old title and description while the live site showed the new ones.
The branch was re-cut from `origin/main`.

| Check | Result |
| --- | --- |
| `git status` | clean before task files added |
| `git branch -a` | local `main` was `b4566b1`; `origin/main` and `origin/pass-1-2-fixes` are `779bac8` |
| Cloudflare Pages settings | production branch `main`, build command `npm run build`, output directory `dist`, root `/` (verified on 14 December 2026; the API token returned 401 on 19 December 2026 and needs re-login) |
| Duplicate files | only `dist/goal-protein-calculator.html`; no `public/` or second build copy |
| Caching / redirects | `cf-cache-status: DYNAMIC`, no redirects on any checked page |
| Goal page | MATCH (live title `Protein Calculator for Muscle Gain, Fat Loss and Recomp \| UK`); it is not stale |
| Live check after re-cut | 17 MATCH, 0 STALE, 4 MISSING (all four missing are the trust pages below) |

### Missing trust pages

These rows exist in `data/pages.json` but have no source fragment and no file
in `dist/`. They were not created in this task.

| URL | Local file | Live response |
| --- | --- | --- |
| `/authors` | `dist/authors.html` missing | HTTP 200, but body is the home page (title "Free Protein Calculator UK…", canonical `https://proteincalculator.uk/`) |
| `/methodology` | `dist/methodology.html` missing | HTTP 200 home-page fallback, canonical `/` |
| `/sources` | `dist/sources.html` missing | HTTP 200 home-page fallback, canonical `/` |
| `/editorial-policy` | `dist/editorial-policy.html` missing | HTTP 200 home-page fallback, canonical `/` |

The live trust URLs are Cloudflare Pages soft-200 fallbacks to the home page,
not real trust pages. Do not link to them as existing pages until they are
built.

### 1.2 Sitemap

`scripts/build_sitemap.py` replaces the Node sitemap generator. It runs as part
of `npm run build` (`build:pages`), after `scripts/build-pages.mjs`.

Rules implemented:

- include a URL only when the built file's robots meta tag contains `index`
  and not `noindex`;
- URL is the page's own absolute clean canonical, no `.html`, no trailing slash
  except the home page; the script fails if canonical and URL differ;
- `<lastmod>` comes only from `lastSubstantiveEdit` in `data/pages.json` and is
  omitted when null; never a shared date or deploy date;
- no `<changefreq>` or `<priority>`;
- checks duplicates, checks no noindex URL, and fetches every URL from a
  temporary local clean-URL server expecting HTTP 200;
- `--dry-run` validates and prints the summary without writing.

Result on 19 December 2026: 17 URLs written, 0 with `lastmod` (all
`lastSubstantiveEdit` values are null), 0 noindex skipped, 4 missing-file rows
skipped (`/authors`, `/methodology`, `/sources`, `/editorial-policy`). No
unlaunched noindex page can enter the sitemap. Validator unchanged at 20
pre-existing fails, 79 warnings.

### 1.3 Topical and keyword maps

The brief's input files (`data/topical-map.csv`, `data/keyword-map.csv`,
`data/kw/*.txt` and `AGENTS.md`) were absent, so the maps were derived from the
brief and the existing pages.

- `data/topical-map.csv`: 25 rows (17 live pages, 4 trust-pending rows, 4 new
  in-progress pages) across 7 clusters: Protein requirements, Energy and
  calories, Food and protein data, Supplements, BMI and healthy weight, Trust and
  Hub. Notes record planned Part 6 edits and the missing trust pages.
- `data/keyword-map.csv`: 101 rows - 16 primary, 30 secondary, 33 long-tail and
  22 not-owned. Each new page has its primary keyword, secondary terms, long-tail
  queries and not-owned terms pointing to the owning page or `pending:` slug.
- `data/pages.json`: updated to 25 rows (`updated: 2026-12-19`). Existing 17
  pages are `phase: "live"`; the four missing trust pages are
  `phase: "trust-pending"`; the four new slugs are `status: "in-progress"`,
  `phase: "new-pages-1"`, `lastSubstantiveEdit: null`, with unique primary
  keywords.
- New rows: `/guides/protein-intake-chart-by-weight`,
  `/energy/tdee-activity-levels-explained`, `/energy/calories-in-protein-grams`,
  `/protein-powder/measure-protein-powder-without-a-scoop`.

**Weight-page recheck:** the six planned weight pages (`/protein-for/60-kg`
and the 65, 68, 75, 80 and 90 kg equivalents) must be rechecked before any are
built. The 1 kg protein-intake table on
`/guides/protein-intake-chart-by-weight` already answers "protein intake 70kg"
style queries, so keep a weight page only where it adds unique value. Logged in
`data/BACKLOG.md`.

Validator unchanged: 17 pages (built), 20 fail(s), 79 warning(s). CSV files load
cleanly; no duplicate primary keyword in `pages.json`.

## New pages pass: Part 2

Created `scripts/readability.py` and `scripts/tfidf_check.py` (both standard
library only), extended `scripts/validate.py`, and added `wordRange` to the four
in-progress rows in `data/pages.json`.

### Scripts and defaults

- `scripts/readability.py` extracts prose from `<article>`/`<main>`, skipping
  navigation, asides, source lists, stat grids, tables and FAQ summaries. It
  measures average sentence length, longest sentence, Flesch Reading Ease,
  passive voice, the first sentence after every H2 and banned AI-tell terms.
  Existing live pages are reported as non-strict baselines; new pages (`phase:
  "new-pages-1"`, not launched) and `--strict-all` pages are strict.
- `scripts/tfidf_check.py` builds TF-IDF vectors (content unigrams and bigrams,
  stopwords removed) across built pages. Required keywords are the `primary` and
  `secondary` rows for the slug in `data/keyword-map.csv`; coverage must be at
  least 80%. Primary keyword density must be at most 1.5%. Owned keywords used
  more than 4 times warn. Cosine similarity against sibling pages warns above
  0.55 and fails above 0.70. Existing pages report as non-strict baselines.
- `scripts/validate.py` now:
  - treats rows with `phase: "new-pages-1"` and status not in
    `live`/`launched`/`published` as drafts: requires `noindex,follow` on them
    and `index,follow` on every other page;
  - fails on placeholders (`TODO_OWNER`, `NEEDS SOURCE`, `NEEDS MEASUREMENT`,
    `NEEDS PHOTO`, `[V]`) on indexable pages and warns on draft pages;
  - requires 8+ visible FAQs on new pages (7+ elsewhere) and strict two-way
    FAQPage JSON-LD parity for new pages;
  - for new pages only, checks the word range from `wordRange`, prose words
    excluding tables/asides (floor: 500 or half the range lower bound), at least
    one data table, at least 8 unique internal body links, at least 3 external
    source links with `rel="noopener"`, a sources list with 3+ external links, a
    visible Updated date that matches `lastSubstantiveEdit` when set, an OG image
    that exists locally at 1200x630, readability thresholds, and TF-IDF checks;
  - keeps existing baseline checks unchanged.

### Run on an existing page (baseline)

`python scripts/readability.py --root dist --file guides/uk-protein-recommendations.html --save reports/readability-existing.txt`

- 971 words, 72 sentences, average 13.49 words, longest 36 words, Flesch 77.1,
  passive 8.3%. Baseline notes: 3 sentences over 25 words and passive voice at
  8.3% (limit under 8%). Exit 0 as a non-strict baseline; the same thresholds
  fail new pages.

`python scripts/tfidf_check.py --root dist --slug /guides/uk-protein-recommendations --save reports/tfidf-existing.txt`

- 1,252 words, primary keyword 'uk protein recommendations' x0, 0% coverage of
  the one keyword-map row (0/1), max sibling similarity 0.23 vs `index.html`.
  Non-strict baseline note only. Shows existing pages do not carry the new-page
  keyword-map requirements; new pages must.

### Validator result

`python scripts/validate.py --root dist --save reports/validator-part2.txt`
returns **17 pages, 20 fail(s), 79 warning(s)** - byte-identical to the report
before the Part 2 extension. Existing tests: `python
scripts/tests/test_validate.py` passes 5 of 5 fixtures.

Draft-gate fixture test (temporary copy of `dist/`, not committed): a new-page
row with `noindex,follow` passed the robots check; placeholder on the draft
warned; new-page gates fired for FAQ count under 8, under 8 internal links and
readability. No new-page files exist in `dist/` yet.

## Open decisions and blockers

- Q-01 author and reviewer names: open, blocks visible bylines.
- Q-02 controller and legal address: open, blocks privacy and contact details.
- Q-04 high body weight rule: open, build behind `TODO_REVIEWER`.
- Q-05 analytics: open, assume no.
- Q-06 keyword volumes: open, do not invent numbers.

Verified live deployment of commit 3d5276a on 14 December 2026; Pages build command and output directory are set correctly.
