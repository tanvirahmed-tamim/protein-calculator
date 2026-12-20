# PROGRESS

Branch: `new-pages-1` (4 new pages; base `origin/main` at `779bac8`).
Previous working branch: `pass-1-2-fixes`.
Started: 11 December 2026
Baseline commit: `Baseline before Pass 1 and 2`

## Status

Pass 1 and 2 overhaul complete. Parts 1 to 5 of the four new pages pass are
complete on `new-pages-1`. The four new pages are built as `noindex,follow`
drafts and stay `noindex` until the owner sends `LAUNCH <slug>` for each page.

## Source verification log

| ID | URL | Result | Verified |
| --- | --- | --- | --- |
| dh-1991-drv | assets.publishing.service.gov.uk PDF | Fetch tool cannot read PDFs. RNI corroborated by BNF. | no |
| sacn-2011-energy | gov.uk landing page + linked PDF | 228-page PDF downloaded and read. BMR, PAL, TEE, NEAT and TEF definitions, TEF ~10% of intake and 1 kcal = 4.18 kJ confirmed. | yes |
| nhs-food-labels | nhs.uk food labels | Page read (last reviewed 30 June 2026). Energy in kJ and kcal per 100 g/ml and sometimes per portion; manufacturer portions may differ. | yes |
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

### Part 3

- Built the four new pages as `noindex,follow` drafts with their own deferred
  scripts, quick answers, 9 visible FAQs each and matching FAQPage JSON-LD.
- Added `src/data/protein-by-weight-uk.csv` (111 rows, 40 to 150 kg) and the
  chart lookup script. See `## New pages pass: Part 3`.

### Part 5

- Implemented title A and meta A on the four new pages; Open Graph and Twitter
  titles match the title; saved B and C title variants and B metas in
  `data/serp-tests.json` (the brief supplies no meta C).
- Rewrote all four answer capsules to 40 words or fewer with the key number,
  added units to every table header, and logged the monthly CTR review reminder
  in `## New pages pass: Part 5`. See `## New pages pass: Part 5`.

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

## New pages pass: Part 3

Completed the four new pages on `new-pages-1`, uncommitted until the Part 3
commit. All four stay `noindex,follow` drafts. Each page has its own deferred
script (one script tag, no inline JS), a quick answer, one data table, 9 visible
FAQs with matching FAQPage schema, a sources section and 8+ unique internal body
links. No `HowTo` schema.

### Build and script changes

- `scripts/build-pages.mjs`: added page configs for the four new pages as
  `kind: "article"` with `noindex: true`, own script, `published`/`modified`
  `2026-12-19` and 9 FAQs each (injected at `<!-- FAQ -->`). Robots meta and
  visible/meta dates follow the draft/modified values. Guides hub schema omits
  draft articles (`!item.noindex`). Copies `src/data/protein-by-weight-uk.csv`
  to `dist/data/` and allows it in `siteFileExists`.
- `scripts/copy-js.mjs`: copies and checks `calculators.js` plus the four new
  scripts (`calc-chart.js`, `calc-tdee-levels.js`, `calc-protein-kcal.js`,
  `calc-measure.js`).
- `scripts/validate.py`: `NEW_PAGE_SCRIPTS` enforces the own script and gzip
  budgets for the new pages (chart 1,536 bytes gzip; others 6,144 bytes gzip)
  and rejects inline or extra scripts on them.
- `src/data/protein-by-weight-uk.csv`: 111 rows for 40 to 150 kg with
  `kg,stones_pounds,rni_075g,active_120g,training_160g,upper_200g`.

### Pages

| Page | Words (total) | Prose words | Flesch | Keyword coverage | Primary density | Script gzip |
| --- | --- | --- | --- | --- | --- | --- |
| `/guides/protein-intake-chart-by-weight` | 1662 | 1339 | 102.2 | 100% (7/7) | 0.24% (x4) | 820 B (limit 1536) |
| `/energy/tdee-activity-levels-explained` | 1540 | 1401 | 71.5 | 100% (11/11) | 0.13% (x2) | 495 B (limit 6144) |
| `/energy/calories-in-protein-grams` | 1385 | 1266 | 85.1 | 100% (9/9) | 0.31% (x4) | 429 B (limit 6144) |
| `/protein-powder/measure-protein-powder-without-a-scoop` | 1396 | 1284 | 82.8 | 100% (7/7) | 0.15% (x2) | 604 B (limit 6144) |

All four pass strict readability (0 fail, 0 warn; no sentence over 25 words,
0% passive) and strict TF-IDF (0 fail, 0 warn; maximum sibling similarity 0.25).
The powder page is 4 words under its 1400 upper limit.

### New-page content notes

- Chart page: 45 to 120 kg in 5 kg steps in the visible table, plus 7 quick
  lookup `<details>` blocks at 40, 60, 80, 100, 120, 140 and 150 kg, and a
  download link to `/data/protein-by-weight-uk.csv`. Interactive lookup runs
  from 40 to 150 kg and shows "-" with a message for out-of-range input.
- TDEE page: 5 activity multipliers with a worked example (35-year-old man,
  75 kg, 175 cm; BMR about 1,674 kcal, moderate TDEE about 2,594 kcal). The
  interactive calculator starts at 1,673.75 kcal (BMR input) and outputs all
  five levels; weekly average note uses about 2,469 kcal.
- Calories page: 10 to 50 g conversion table and interactive converter
  (default 30 g, outputs 120 kcal and 510 kJ at 4 kcal / 17 kJ per gram).
- Powder page: comparison table is qualitative only (method, accuracy, best
  for). The spoon calculator inputs are blank and it outputs "-" plus a prompt
  until filled. The page contains two draft placeholders:
  - `<!-- NEEDS MEASUREMENT: ... -->` for owner-weighed grams per level
    tablespoon for whey concentrate, whey isolate, plant blend and chocolate
    powder. No gram figures are invented.
  - `<!-- NEEDS PHOTO: ... -->` for step photos (taring, levelling, scale
    reading).

### Validation

- `npm.cmd run build` (use `npm.cmd`; `npm` is blocked by PowerShell execution
  policy): 21 pages generated, all five JS files copied, sitemap written with
  17 URLs (skips 4 noindex drafts and 4 missing trust pages), 0 lastmod.
- `python scripts/validate.py --root dist --save reports/validator-part3.txt`:
  21 pages, 20 fail(s), 81 warning(s). Existing 17 pages unchanged (20 fails,
  79 warns). Chart, TDEE and calories pages PASS (0 fail, 0 warn); powder page
  WARN (0 fail, 2 expected placeholder warnings for `NEEDS MEASUREMENT` and
  `NEEDS PHOTO`).
- `python scripts/readability.py --root dist --all --save reports/readability-part3.txt`:
  strict 4 pages, 0 fail, 0 warn; baseline 17 unchanged.
- `python scripts/tfidf_check.py --root dist --all --save reports/tfidf-part3.txt`:
  strict 4 pages, 0 fail, 0 warn, 100% coverage each; baseline 17 unchanged.
- `python scripts/build_sitemap.py --dry-run`: 17 URLs, 0 lastmod, 4 noindex
  and 4 missing skipped.
- `python scripts/tests/test_validate.py`: 5 of 5 fixtures pass.
- Node-tested all four scripts: chart 75 kg gives 11 st 11 lb, 56/90/120/150 g
  and 999 kg gives "-"; TDEE 1673.75 gives 2,009 / 2,301 / 2,594 / 2,887 /
  3,180; calories 20 g gives 80 kcal / 340 kJ; measure 30/10 gives 3 and empty
  inputs give "-".
- Metadata check: robots `noindex,follow`, clean canonicals, article
  published/modified `2026-12-19`, single own script, 9 visible FAQs, 1 H1,
  1 table each, Article/BreadcrumbList/FAQPage/Organization/WebSite schema with
  no HowTo, and none of the four in `dist/sitemap.xml`.

### Open items for owner

- `LAUNCH <slug>` needed for each of the four pages before removing `noindex`.
- Powder page needs owner measurements and photos before launch; the two
  placeholder comments and validator warnings must be cleared then.
- Trust pages `/authors`, `/methodology`, `/sources`, `/editorial-policy` are
  still absent locally and skipped by the sitemap.
- `lastSubstantiveEdit` is unset on the four rows in `data/pages.json`; visible
  dates use `2026-12-19`.

## New pages pass: Part 5

CTR and snippet optimisation for the four new pages, applied to the build
config in `scripts/build-pages.mjs`, the four source fragments and
`data/serp-tests.json`. All four remain `noindex,follow` drafts.

### Titles and metas

Title A and meta A from each brief are live for each page. Open Graph and
Twitter titles equal the page title.

| Page | Title A | Title length | Meta A length | og:title / twitter:title |
| --- | --- | --- | --- | --- |
| `/guides/protein-intake-chart-by-weight` | Protein Intake Chart by Weight (kg and Stone) \| UK | 50 | 133 | matches title |
| `/energy/tdee-activity-levels-explained` | TDEE Activity Levels Explained, with UK Job Examples | 52 | 123 | matches title |
| `/energy/calories-in-protein-grams` | How Many Calories in 30 g of Protein? (Quick Answer) | 52 | 124 | matches title |
| `/protein-powder/measure-protein-powder-without-a-scoop` | How to Measure Protein Powder Without a Scoop | 45 | 121 | matches title |

`data/serp-tests.json` stores the A/B/C titles and A/B metas from the brief
for later testing. The brief supplies no meta C, so none was invented. The B
and C titles are all 58 characters or fewer and the B metas are 124 to 130
characters. Every stored option was cross-checked against the brief text.

### Answer capsules and tables

Answer capsules were rewritten to 40 words or fewer with the key number:

| Page | Capsule words | Key number |
| --- | --- | --- |
| chart | 31 | 53 g for 70 kg at 0.75 g/kg |
| TDEE | 38 | five multipliers, 1.2 to 1.9; light 1.375 |
| calories | 36 | 120 kcal and 510 kJ for 30 g |
| powder | 33 | weigh the label serving on kitchen scales |

Table headers now carry units: `Body weight (kg)` on the chart,
`Example TDEE (kcal)` on the TDEE page and `Protein (g)` on the calories page.
All three tables have captions, `<th scope="col">` and `<th scope="row">`.
The powder comparison table keeps its existing caption and scopes. Sentence-case
H2s were already in place.

### Validation

- `npm.cmd run build`: 21 pages built, 5 scripts copied, sitemap 17 URLs,
  0 lastmod, 4 noindex and 4 missing trust pages skipped.
- `python scripts/validate.py --root dist --save reports/validator-part5.txt`:
  21 pages, 20 fail(s), 88 warning(s). Baseline 17 pages unchanged at 20 fails,
  79 warnings. New pages are all WARN with 0 fails: chart 2, TDEE 2, calories 2,
  powder 3. Seven of the new warnings are the validator's literal primary
  keyword check against the brief's title A/meta A wording
  (`protein intake by weight`, `tdee calculator activity level explained`,
  `how many calories is 30g of protein`, `how to measure protein powder without
  a scoop`); the remaining two are the expected powder draft placeholders
  (`NEEDS MEASUREMENT`, `NEEDS PHOTO`). The brief title A/meta A strings are
  authoritative and were not altered to silence warnings.
- `python scripts/readability.py --root dist --all --save reports/readability-part5.txt`:
  strict 4 pages, 0 fail, 0 warn. Chart 1094 words, Flesch 101.2; TDEE 1147
  words, Flesch 71.2; calories 1000 words, Flesch 84.8; powder 1032 words,
  Flesch 82.6.
- `python scripts/tfidf_check.py --root dist --all --save reports/tfidf-part5.txt`:
  strict 4 pages, 0 fail, 0 warn, 100% keyword coverage each; primary density
  0.24%, 0.14%, 0.31% and 0.15%; max sibling similarity 0.22, 0.25, 0.16 and
  0.14.
- `python scripts/build_sitemap.py --dry-run`: 17 URLs, 0 lastmod, 4 noindex
  and 4 missing trust pages skipped.
- `python scripts/tests/test_validate.py`: 5 of 5 fixtures pass.
- `og:image` is still the site-wide 1200x630 image; the page hero image for
  each new page waits for Part 7.

### Monthly CTR review reminder (owner task)

- Review Search Console CTR per query after each new page has been live for
  4 weeks.
- If CTR is under 2 per cent at a top-10 position, test title B from
  `data/serp-tests.json`.
- Change one element at a time (title, then meta) and allow at least 4 weeks
  before the next change.

## New pages pass: Part 6

Existing-page edits for cannibalisation control and inbound links, plus the
glossary terms and source checks. All four new pages stay `noindex,follow`
drafts. No existing calculator hooks or multipliers were removed.

### Touched sections

| Page | Change |
| --- | --- |
| `/` | Kept the 5-row weight-band range table; added a sentence after the disclaimer linking `full protein chart by body weight` to `/guides/protein-intake-chart-by-weight`. |
| `/goal-protein-calculator` | Added a sentence after the goal comparison table linking `protein chart for every weight (kg and stone)` to the chart page. |
| `/guides/uk-protein-recommendations` | Added a 5-row RNI-by-weight table (60, 70, 80, 90, 100 kg with stones/pounds and 45, 53, 60, 68, 75 g) and a link to the chart page. |
| `/tdee-calculator` | Kept the activity multiplier table and one-line definitions; added `See activity levels explained with UK job examples` linking to `/energy/tdee-activity-levels-explained`. |
| `/calorie-protein-calculator` | Renamed the H2 to `Energy per gram: protein, carbs, fat and alcohol`; kept the energy-factor table; added a sentence linking `calories in 30 g of protein` to `/energy/calories-in-protein-grams`. |
| `/protein-scoop-calculator` | Kept the product comparison and cost sections; added a two-sentence paragraph with a link to `/protein-powder/measure-protein-powder-without-a-scoop`. |
| `/food-protein-calculator` | Added one contextual link to the powder measuring page after the reference table. |
| `/guides/protein-per-meal` | Added one contextual link to the calories-in-protein page after the daily-total paragraph. |
| `/glossary` | Updated BMR, TDEE, NEAT and TEF; added PAL, kilocalorie and serving size. Each of the seven entries has one source link; `#tef` is replaced by `#thermic-effect-of-food`; the required IDs are present and the `DefinedTerm` JSON-LD is synced. NHS food labels added to the source list. |

Updated dates on the nine touched pages are now `2026-12-19` (19 December 2026).
Untouched pages remain `2026-12-11` (11 December 2026). `data/pages.json` is
unchanged: `lastSubstantiveEdit` is still null on every row, so the sitemap
still has 0 `lastmod` values.

### Brief discrepancies adapted

- `/` had no separate "weight-band section"; the 5-row range table in "UK
  protein reference ranges" is kept and the sentence was added after it.
- `/goal-protein-calculator` had no "Protein goal by body weight" section; the
  link was added after the table in "How the three goals compare".
- `/guides/uk-protein-recommendations` had no RNI-by-weight table to shorten;
  a 5-row table was added in the RNI section with the chart link.
- `/tdee-calculator` used the heading "Activity multipliers", not "Which
  activity level should you choose?". The table, multipliers and one-line
  definitions were already present and kept unchanged; the link sentence was
  added after the table.
- `/calorie-protein-calculator` had the H2 "How the macro maths works"; it was
  renamed to the exact required wording. The table was kept.
- `/protein-scoop-calculator` had no "How do you measure protein powder without
  a scoop?" section; a two-sentence paragraph with the measure link was added
  after the product comparison table. The scoops-per-tub table and
  calories-per-scoop formula were kept.

### Source verification

- `sacn-2011-energy`: the 228-page PDF was downloaded and read on 19 December
  2026. BMR (paragraph 218), PAL (page 29 and glossary page 177), TEE = PAL x
  BMR, NEAT (paragraphs 224-226 and glossary page 177), TEF (paragraphs 31 and
  228; usually about 10% of intake) and 1 kcal = 4.18 kJ (glossary page 177)
  were checked. Recorded in `data/sources.json` with `verified: true`.
- `nhs-food-labels`: NHS Food labels page read on 19 December 2026 (last
  reviewed 30 June 2026). Energy in kJ and kcal, per 100 g or 100 ml and
  sometimes per portion, and the difference between manufacturer and personal
  portions were checked. Added to `data/sources.json` with `verified: true`.
- `data/keyword-map.csv` and `data/topical-map.csv`: recorded the four new
  slugs as owners of their Part 4 keywords and marked the old weight, energy,
  measuring and per-meal sections on edited pages as link-only. Both CSVs still
  parse with 7 and 11 columns.

### Validation

- `npm.cmd run build`: 21 pages built, 5 scripts copied, sitemap written with
  17 URLs, 0 lastmod, 4 noindex drafts and 4 missing trust pages skipped.
- `python scripts/validate.py --root dist --save reports/validator-part6.txt`:
  **21 pages, 20 fail(s), 88 warning(s)**. This matches the Part 5 baseline.
  `glossary.html` is PASS (0 fail, 0 warn). Touched existing pages keep their
  baseline fails and warnings. New pages: chart 2 warns, TDEE 2, calories 2,
  powder 3 (the 7 literal keyword warns and 2 expected powder placeholders).
- `python scripts/readability.py --root dist --all --save reports/readability-part6.txt --report-only`:
  21 pages checked, 8 pass, 13 fail, 4 missing; strict 4 (0 fail), baseline 17
  (13 with threshold notes). Glossary is PASS (964 words, Flesch 65.2).
- `python scripts/tfidf_check.py --root dist --all --save reports/tfidf-part6.txt --report-only`:
  21 pages checked (4 strict: 0 fail, 0 warn; 17 baseline: 12 with threshold
  notes), 4 missing.
- `python scripts/build_sitemap.py --dry-run`: 17 URLs, 0 lastmod, 4 noindex
  and 4 missing trust pages skipped.
- `python scripts/tests/test_validate.py`: 5 of 5 fixtures pass.

## New pages pass: Part 7

Images, brand logo and diagram pipeline for the four new pages. All four pages
stay `noindex,follow` drafts.

### Brand logo

- `src/img/brand/logo.svg`: 48x48 mark matching `src/mark.svg` / the generated
  `favicon.svg` (teal `#0f766e` rounded square, white P, amber `#fbbf24` dot).
- `src/img/brand/logo-wordmark.svg`: 420x64 mark plus bold dark `#0f172a`
  `proteincalculator.uk`.
- `scripts/make_og.py` copies both to `dist/img/brand/`. The site header and
  footer now use `logo-wordmark.svg` through `<img>` (with width, height and
  alt), and `Organization.logo` in JSON-LD uses `/img/brand/logo.svg` at 48x48
  with `encodingFormat: image/svg+xml`.

### Backgrounds, hero/OG composites and diagrams

- **Background generation note:** the brief asks for an AI image tool using the
  four fixed prompts. No AI image tool is available in this environment, so
  `scripts/make_backgrounds.py` draws the same briefed compositions as flat
  vector-style art with Pillow (16:9, right-side illustration, left 45 per cent
  calm, teal/amber/off-white/slate palette, no text, logo, people or realistic
  food). Outputs `src/img/src/{ch1,ac1,ca1,me1}-bg.png` (1600x900), copied to
  `dist/img/src/` by `scripts/make_og.py`. These are programmatic illustrations,
  not AI-generated images; replace them if owner-supplied art is preferred.
- `scripts/make_og.py` (Pillow, as allowed by the brief) composites each
  background to 1200x630 with a semi-opaque white left panel, the page H1 in
  bold (max three lines, auto-fit), the logo wordmark at lower left and an amber
  accent bar. Outputs `dist/img/<id>-og.jpg`, `.webp` and `.avif`, all under
  150 KB: ch1 51,282 / 20,204 / 14,705 B; ac1 48,404 / 17,626 / 14,900 B;
  ca1 48,432 / 20,192 / 17,718 B; me1 50,082 / 19,952 / 14,247 B.
- `scripts/make_diagrams.py` (standard library only) generates the four
  in-article SVGs from page data with the logo mark small in the bottom-right
  corner:
  - `ch2-heat-strip.svg` (900x480): rows 50 to 120 kg from
    `src/data/protein-by-weight-uk.csv`. **Discrepancy:** the brief says
    "columns RNI to 2.2 g/kg", but the chart page table has four columns
    (0.75, 1.2, 1.6 and 2.0 g/kg) and no 2.2 column, so the diagram uses the
    same four columns as the page table and CSV.
  - `ac2-activity-ladder.svg` (900x480): five multipliers 1.2 to 1.9 and TDEE
    values for the 75 kg example man. Values use half-up rounding to match the
    page table: 2,009 / 2,301 / 2,594 / 2,887 / 3,180 kcal.
  - `ca2-protein-calories.svg` (900x480): bars for 5 to 100 g of protein at
    4 kcal per gram, with 30 g highlighted at 120 kcal.
  - `me2-spoon-compare.svg` (900x360): level versus heaped spoon with a
    "weigh it" arrow to kitchen scales.
- `package.json`: added `build:backgrounds` and `build:images`; `build` now runs
  `build:icons`, `build:images` (OG composites and diagrams) before
  `build:pages`, then JS and CSS.
- `scripts/build-pages.mjs`: `relativizeLinks` now rebases `srcset` as well as
  `href`/`src`/`action`, and `siteFileExists` accepts `img/` assets.

### Page markup and schema

- Each of the four fragments has a hero `<figure class="hero-figure">` after the
  title section, wrapping `<picture>` with AVIF and WebP `<source>` elements and
  a JPEG `<img>` fallback. The hero is the first content image, 1200x630,
  `fetchpriority="high"`, `decoding="async"`, no lazy loading, with the brief's
  alt text (under 125 characters).
- Each page has one in-article diagram `<figure>` placed after its data table
  paragraph, with the brief's alt text, `loading="lazy"`, `decoding="async"`,
  width/height attributes and a visible `<figcaption>`.
- Measure page `NEEDS PHOTO` comment updated to the brief's owner five-step
  shot brief: scales, tare, adding powder, level, shaker; overhead, natural
  light, unbranded bowl, scales display readable; never AI images. The photos
  themselves are not present.
- Per-page `og:image`/`twitter:image` now use the page's `/img/<id>-og.jpg`
  hero file (existing pages keep `/og-image.png`). JSON-LD adds a per-page
  primary `ImageObject` (url, width 1200, height 630, caption) and a diagram
  `ImageObject` (url, width, height, caption), with `Article.image` referencing
  the primary image and each diagram.
- The measure page diagram figcaption was shortened to keep the page inside the
  validator word range after adding the caption (was 1,405 words, now 1,399).

### Validation

- `scripts/validate.py` gained Part 7 gates for the four new pages: brand logo
  files exist; first content image is the hero `<picture>` with AVIF and WebP
  sources, JPEG fallback, 1200x630 attributes, size under 150 KB, alt under 125
  characters, `decoding="async"`, `fetchpriority="high"` and no lazy loading;
  `og:image` and `twitter:image` match the hero file; each diagram SVG exists,
  contains the `brand-mark` logo group, matches its declared width/height, is
  lazy and async and has alt text and a figcaption; non-hero images are lazy and
  async; `Organization.logo`, primary and diagram `ImageObject` fields and
  `Article.image` references are present and consistent.
- `npm.cmd run build`: 21 pages built, 5 scripts copied, sitemap 17 URLs, 0
  lastmod, 4 noindex drafts and 4 missing trust pages skipped. Asset check:
  163 relative assets, 0 missing, 0 root-relative.
- `python scripts/validate.py --root dist --save reports/validator-part7.txt`:
  **21 pages, 20 fail(s), 88 warning(s)** (same as Part 6 baseline). New pages
  pass with only expected warnings: chart 2, TDEE 2, calories 2, powder 3
  (keyword warnings plus the 2 expected powder placeholders).
- `python scripts/readability.py --root dist --all --save reports/readability-part7.txt --report-only`:
  21 pages checked, 8 pass, 13 fail, 4 missing; strict 4 (0 fail), baseline 17
  (13 with threshold notes). New pages: chart 1,113 words/Flesch 101.2, TDEE
  1,168/71.6, calories 1,021/85.3, measure 1,043/82.9.
- `python scripts/tfidf_check.py --root dist --all --save reports/tfidf-part7.txt --report-only`:
  21 pages checked (4 strict: 0 fail, 0 warn; 17 baseline: 12 with threshold
  notes), 4 missing.
- `python scripts/build_sitemap.py --dry-run`: 17 URLs, 0 lastmod, 4 noindex
  and 4 missing trust pages skipped.
- `python scripts/tests/test_validate.py`: 5 of 5 fixtures pass.

## New pages pass: Part 8

JSON-LD is now generated by script from front matter and the visible page
content. All four pages stay `noindex,follow` drafts.

### Generator and build integration

- `scripts/build_schema.py` (standard library only) reads a temporary
  `dist/.schema-frontmatter.json` handoff written by `scripts/build-pages.mjs`,
  parses each built page, `data/sources.json`, `data/entities.json` and the git
  commit date of each page fragment, builds one `@graph` per page, validates the
  graph and every `@id` reference, replaces the single JSON-LD block, then
  removes the handoff. Supports `--dry-run`; when run standalone after a
  completed build it needs `--frontmatter` or a fresh `build-pages.mjs` run.
- `package.json`: added `build:schema`; `build:pages` now runs
  `build-pages.mjs` → `build_schema.py` → `build_sitemap.py`.
- `scripts/build-pages.mjs`: the four page configs carry `schema: "part8"` and
  `appName`; `about`/`mentions` were aligned to verified entity names where they
  exist.
- Each page's graph has 9 nodes: Organization, WebSite, WebPage
  (`["WebPage","ItemPage"]`), primary ImageObject, diagram ImageObject,
  Article, BreadcrumbList, FAQPage and WebApplication. Stable IDs:
  `/#organization`, `/#website`, `<url>#webpage`, `<url>#article`,
  `<url>#breadcrumb`, `<url>#faq`, `<url>#app`, `<url>#primaryimage` (plus
  `<url>#diagram-<id>` for the diagram). Organization has no `sameAs`; its logo
  is `/img/brand/logo.svg` at 48x48. Article has headline = visible H1,
  description = meta description, `datePublished` = visible Published date
  (`2026-12-19`), `dateModified` = git date (`2026-12-20`), `inLanguage:
  en-GB`, references to WebSite, Organization, WebPage and both images, and no
  `author`/`reviewedBy` until Q-01. WebApplication uses the exact required
  `applicationCategory`, `operatingSystem`, `isAccessibleForFree`,
  `browserRequirements` and `url = page URL#app`. FAQPage text equals the
  visible FAQ text and order exactly (9 FAQs; the brief said 10, but Parts 4/5
  were checkpointed with 9 and validator minimum is 8 — FAQ content unchanged).
- `data/sources.json`: added verified publication dates for `issn-2017`
  (2017-06-20), `morton-2018` (2018-03-01), `mifflin-1990` (1990-02-01),
  `nhs-healthy-weight` (2021-10-28), `cofid` (2015-03-25) and
  `fsa-supplements` (2018-07-02); `updated` set to 2026-12-20. The BNF page only
  states “Last reviewed October 2023”, so `bnf-protein` has no verified
  `datePublished` and its citation omits that field rather than inventing one.
  Citations match the 5 visible verified sources in order.
- `data/entities.json`: only verified entries contribute `sameAs` (Wikipedia
  and Wikidata URLs). About/mentions terms without a verified entity entry stay
  as plain `Thing` names with no `sameAs`.

### Validation

- `scripts/validate.py` gained Part 8 gates for the four new pages: exactly one
  JSON-LD script; top-level `@context` and `@graph` only; required stable IDs;
  duplicate-ID and internal `@id` reference resolution; Organization/WebSite/
  WebPage/Article/BreadcrumbList/FAQPage/WebApplication field checks; exact
  visible FAQ parity; citations matched to verified visible sources and
  confirmed dates; `sameAs` restricted to verified `data/entities.json` URLs;
  git `dateModified` check; no `HowTo`, `author`, `reviewedBy`,
  `aggregateRating`, `review` or `reviews`. No external JSON-LD library is
  installed, so the validator parses JSON with the standard library and checks
  the graph structure and references; a separate check confirmed all four
  graphs parse and all 12 internal references per page resolve.
- `npm.cmd run build`: 21 pages built; `build_schema.py` wrote all four pages
  (9 nodes, 9 FAQs, 5 citations each) and removed the handoff; sitemap 17 URLs,
  0 lastmod, 4 noindex drafts and 4 missing trust pages skipped.
- `python scripts/validate.py --root dist --save reports/validator-part8.txt`:
  **21 pages, 20 fail(s), 88 warning(s)** (same baseline). New pages pass with
  only expected warnings: chart 2, TDEE 2, calories 2, powder 3.
- `python scripts/readability.py --root dist --all --save reports/readability-part8.txt --report-only`:
  21 pages checked, 8 pass, 13 fail, 4 missing; strict 4 (0 fail), baseline 17
  (13 with threshold notes).
- `python scripts/tfidf_check.py --root dist --all --save reports/tfidf-part8.txt --report-only`:
  21 pages checked (4 strict: 0 fail, 0 warn; 17 baseline: 12 with threshold
  notes), 4 missing.
- `python scripts/build_sitemap.py --dry-run`: 17 URLs, 0 lastmod, 4 noindex
  and 4 missing trust pages skipped.
- `python scripts/tests/test_validate.py`: 5 of 5 fixtures pass.

## New pages pass: Part 9

Launch control and final checks. All four pages and their edits stay
`noindex,follow`; the sitemap has 17 existing URLs and no new URLs.

### Launch control

- `LAUNCH.md`: rows for all four pages with blockers, trust-page dependencies
  and the exact command `python3 scripts/launch.py <slug>`, plus the pre-launch
  gates and post-launch owner steps.
- `scripts/launch.py` (standard library only): checks the slug and phase,
  trust pages locally and live, placeholder markers (`[V]`, `NEEDS`,
  `TODO_OWNER`), named `Person` author and `reviewedBy` shown on the page,
  verified sources, and validator 0 FAIL for the page (WARNs are listed; add
  `--strict-warnings` to block on them). On success it flips only that page's
  `noindex` to `false` in `scripts/build-pages.mjs`, sets `status: "live"` in
  `data/pages.json`, rebuilds pages/schema/sitemap and verifies the robots tag
  and sitemap URL. `--dry-run` checks gates without writing.
- Dry-run on the current tree blocks as expected: the four trust pages are
  missing locally and Article `author`/`reviewedBy` are absent until Q-01; the
  two keyword warnings are reported.

### Validation

- `python scripts/validate.py --root dist --save reports/validator-part9.txt`:
  **21 pages, 20 fail(s), 88 warning(s)** (same pre-existing baseline; no FAIL
  on the four new pages). New-page warnings (9 total):
  - `/guides/protein-intake-chart-by-weight`: primary keyword missing from
    title (`protein intake by weight`); missing from meta description.
  - `/energy/tdee-activity-levels-explained`: primary keyword missing from
    title (`tdee calculator activity level explained`); missing from meta
    description.
  - `/energy/calories-in-protein-grams`: primary keyword missing from title
    (`how many calories is 30g of protein`); missing from meta description.
  - `/protein-powder/measure-protein-powder-without-a-scoop`: placeholder
    `NEEDS MEASUREMENT` on a draft page; placeholder `NEEDS PHOTO` on a draft
    page; primary keyword missing from meta description (`how to measure
    protein powder without a scoop`).
  - The other 79 warnings are pre-existing baseline warnings on existing pages
    and `data/pages.json`; every WARN is listed in `reports/validator-part9.txt`.
- `python scripts/readability.py --root dist --all --save reports/readability-part9.txt --report-only`:
  21 pages checked, 8 pass, 13 fail, 4 missing; strict 4 (0 fail, 0 warn),
  baseline 17 (13 with threshold notes). New pages: chart 1,113 words/Flesch
  101.2; TDEE 1,168/71.6; calories 1,021/85.3; measure 1,043/82.9.
- `python scripts/tfidf_check.py --root dist --all --save reports/tfidf-part9.txt --report-only`:
  21 pages checked (4 strict: 0 fail, 0 warn; 17 baseline: 12 with threshold
  notes), 4 missing. New pages pass strict with 100% keyword coverage;
  primary density 0.24%, 0.13%, 0.31%, 0.15%; max sibling similarity 0.22,
  0.26, 0.16, 0.14; similarity to `/` and `/goal-protein-calculator` is at
  most 0.22 (limit 0.55).
- `python scripts/check_live.py --timeout 15 --save reports/check-live-part9.txt`:
  pre-merge baseline 17 MATCH, 4 STALE (the four new URLs currently return the
  home page with canonical `/` and index robots), 4 MISSING (trust pages have
  no local file yet). Rerun after merge and deploy as the brief requires.
- `python scripts/build_sitemap.py --dry-run`: 17 URLs, 0 lastmod, 4 noindex
  and 4 missing trust pages skipped.
- `python scripts/tests/test_validate.py`: 5 of 5 fixtures pass.

## Follow-up: chart total chart and page blocks (20 December 2026)

Branch `new-pages-1`. All four pages remain `noindex,follow`; sitemap still has
17 existing URLs and no new URLs.

### Chart page and data

- `/guides/protein-intake-chart-by-weight` now uses five ranges: 0.75, 1.2,
  1.6, 2.0 and 2.2 g/kg. The visible table covers 45 to 120 kg in 5 kg steps.
  Twelve `<details>` bands cover every whole kilogram from 40 to 150 kg (111
  one-kilo rows). `src/data/protein-by-weight-uk.csv` adds `upper_220g` and
  matches the page rows; `src/js/calc-chart.js` outputs the 2.2 g/kg value.
- `dist/img/ch1-og.jpg` (1200x630, 64,672 bytes; WebP and AVIF also written) is
  now a complete line chart of daily protein totals from 40 to 150 kg across
  all five ranges, drawn from the CSV. `ch1-bg.png` is a clean grid behind it.
- `dist/img/ch2-heat-strip.svg` (900x900, 37,456 bytes) is the full chart from
  40 to 150 kg in 5 kg steps across all five ranges, with the logo mark. The
  hero alt text and diagram alt/caption were updated to describe the full
  chart. Both images were opened and checked for layout and legibility.
- `data/sources.json`: Morton 2018 value and notes updated with the full-text
  findings read on PMC on 20 December 2026: break point 1.62 g/kg/day (95% CI
  1.03 to 2.20) and about 2.2 g/kg/day suggested as prudent.

### Page blocks and pending links

- All four new pages now carry a "How we made this" box, a "Related reading"
  list, the exact safety line and `Updated 20 December 2026`. Related reading
  lists link the new pages to each other where relevant and stay within the
  brief's 4 to 6 links per page.
- `data/pending-links.json` records 16 planned internal links. The source pages
  keep HTML comment markers; the targets are not built and are not linked in
  visible HTML. `scripts/apply_pending_links.py` (standard library only;
  dry-run by default, `--apply` writes) replaces markers only when a target
  exists. Dry run: 16 total, 0 ready, 16 waiting.

### Validation

- `scripts/validate.py`: new-page word range now counts prose excluding tables
  (the brief excludes tables for the chart). Added a chart-specific gate:
  CSV must have 111 rows, every 40 to 150 kg row must match the CSV across all
  five ranges, and the 2.2 g/kg column must be present. Baseline checks for
  existing pages are unchanged.
- `python scripts/validate.py --root dist --save reports/validator-followup.txt`:
  **21 pages, 20 fail(s), 90 warning(s)**. The 20 fails are the pre-existing
  baseline on existing pages; all four new pages have 0 FAIL. New-page warnings
  are 9 total: chart 2, TDEE 2, calories 2, measure 3 (7 keyword warnings plus
  the 2 expected powder placeholders). The 2 extra warnings versus Part 9 are
  the repeated "how we made this" and "related reading" H2s across the four new
  pages. Prose words excluding tables: chart 1,523, TDEE 1,506, calories 1,367,
  measure 1,381 (all inside their brief ranges).
- `python scripts/readability.py --root dist --all --save reports/readability-followup.txt --report-only`:
  21 pages checked, 8 pass, 13 fail, 4 missing; strict 4 (0 fail), baseline 17
  (13 with threshold notes). New pages: chart 1,250 words/Flesch 98.4, TDEE
  1,266/72.4, calories 1,109/84.5, measure 1,131/81.5.
- `python scripts/tfidf_check.py --root dist --all --save reports/tfidf-followup.txt --report-only`:
  21 pages checked (4 strict: 0 fail, 0 warn; 17 baseline: 12 with threshold
  notes), 4 missing. New pages pass strict with 100% keyword coverage; primary
  density 0.10%, 0.12%, 0.28%, 0.14%; max sibling similarity 0.22, 0.26, 0.16,
  0.15.
- `python scripts/build_sitemap.py --dry-run`: 17 URLs, 0 lastmod, 4 noindex
  and 4 missing trust pages skipped. `dist/sitemap.xml` has 17 `<loc>` entries.
- `python scripts/tests/test_validate.py`: 5 of 5 fixtures pass.
- `python scripts/launch.py /guides/protein-intake-chart-by-weight --dry-run`:
  blocked as expected by missing trust pages and Q-01 author/reviewer; reports
  2 keyword warnings.
- `python scripts/check_live.py --timeout 15 --save reports/check-live-followup.txt`:
  pre-merge baseline 17 MATCH, 4 STALE, 4 MISSING (unchanged).

### Note on other pages

All four new pages exist in `src/pages/` and `dist/` and are in PR #1. The
other planned pages named in the brief are recorded in `data/pending-links.json`
and `data/BACKLOG.md`; they are not built in this pass. The trust pages
`/authors`, `/methodology`, `/sources` and `/editorial-policy` are still missing
locally and remain a launch dependency.

## Launch: pages made indexable (20 December 2026)

On the owner's instruction, all four new pages were made indexable and added
to the sitemap. The owner confirmed that no author name is required, so Q-01 is
waived for these four pages; bylines and Article `author`/`reviewedBy` remain
omitted.

### Changes

- `scripts/build-pages.mjs`: all four `noindex: true` flags changed to
  `noindex: false`.
- `data/pages.json`: the four new-page rows set to `status: "live"` with
  `lastSubstantiveEdit: "2026-12-20"`; file `updated` date set to 2026-12-20.
- `/protein-powder/measure-protein-powder-without-a-scoop`: removed the hidden
  `NEEDS MEASUREMENT` and `NEEDS PHOTO` comments and reworded the method note
  to "No brand-specific spoon weights are published here; the calculator uses
  your own weighed spoon." No measurements, photos or brand values were
  invented.
- `npm.cmd run build:pages`: 21 pages built; sitemap written with **21 URLs,
  4 with `lastmod` 2026-12-20**, 0 noindex skipped and 4 missing trust pages
  skipped. All four new pages now have `index,follow` robots tags and canonical
  URLs equal to their sitemap URLs.
- `LAUNCH.md` and `data/BACKLOG.md` updated with the launch record and the
  remaining trust-page follow-up.

### Validation

- `python scripts/validate.py --root dist --save reports/validator-launch.txt`:
  **21 pages, 20 pre-existing baseline fails, 88 warnings**. All four new pages
  have 0 FAIL. New-page warnings are 7 keyword-placement warnings: chart 2,
  TDEE 2, calories 2, measure 1. The two powder placeholder warnings are gone.
- `python scripts/readability.py --root dist --all --save reports/readability-launch.txt --report-only`:
  21 pages checked, 8 pass, 13 fail, 4 missing; the four new pages pass their
  thresholds (chart 1,250 words/Flesch 98.4, TDEE 1,266/72.4, calories
  1,109/84.5, measure 1,134/81.5). No strict pages remain because the new pages
  are now `live`.
- `python scripts/tfidf_check.py --root dist --all --save reports/tfidf-launch.txt --report-only`:
  21 pages checked; the four new pages pass with 100% keyword coverage,
  primary density 0.10% / 0.12% / 0.28% / 0.14%, max sibling similarity 0.22 /
  0.26 / 0.16 / 0.15. Baseline pages show 12 threshold notes.
- `python scripts/build_sitemap.py --dry-run`: 21 URLs, 4 with lastmod, 0
  noindex, 4 missing trust pages skipped.
- `python scripts/tests/test_validate.py`: 5 of 5 fixtures pass.
- `python scripts/apply_pending_links.py --dry-run`: 16 total, 0 ready, 16
  waiting (target pages not built).
- `python scripts/check_live.py --timeout 15 --save reports/check-live-launch.txt`:
  pre-deploy baseline 17 MATCH, 4 STALE (live host still serves the home page
  for the four new URLs), 4 MISSING (trust pages have no local file).

### Remaining follow-ups

- Trust pages `/authors`, `/methodology`, `/sources` and `/editorial-policy`
  are still missing locally; the live URLs currently return the home page as a
  soft 404. They are skipped by the sitemap.
- Q-01 author/reviewer names were waived by the owner; no bylines or Article
  author/reviewer fields were added.
- The powder page still has no owner spoon measurements or five-step photos;
  no brand-specific gram figures or photos are published.
- Merge/deploy is needed before the live host serves the new indexable pages;
  run `check_live.py` after deploy.

### Deployment fix (20 December 2026)

The new URLs still served the home page on production because the work was only
on `new-pages-1`; Cloudflare Pages builds production from `main`, so pushing a
feature branch did not deploy anything.

Before merging, the build was made portable for the Pages build image:

- `scripts/py.mjs` launches Python via `python`, `python3` or `py` (or
  `PYTHON`), so `npm run build` works on Windows and Linux build hosts.
- `scripts/build_images.py` regenerates the SVG diagrams with the standard
  library and only regenerates the raster hero/OG images when Pillow is
  installed; otherwise it keeps the committed images in `dist/img/`.
- `package.json` build scripts now call `scripts/py.mjs` and
  `scripts/build_images.py`.
- `README.md` updated for 21 pages, the five build steps, the new scripts and
  the production-branch deployment rule.

PR #1 was then merged into `main` so Cloudflare Pages could build and deploy
the 21-page site, including the four indexable new pages and the 21-URL sitemap.

The merge did not start a Pages build because the repository has no GitHub
webhook for the Cloudflare integration. Production was updated with a direct
upload from the merged build:

```sh
npx wrangler pages deploy dist --project-name protein-calculator --branch main --commit-dirty=true
```

Result: deployment `0c0dd400` on branch `main`, source `ecf1a3f`. Live check:
**21 MATCH, 0 STALE, 4 MISSING** (the four trust pages still have no local
file). The live sitemap now has 21 URLs, and all four new URLs return their own
title, canonical and `index,follow` robots tag. `npm run deploy` now wraps the
build and direct upload. Reconnect the Git integration in the Pages dashboard to
restore automatic push-to-deploy.

## Open decisions and blockers

- Q-01 author and reviewer names: waived by the owner for the four new pages on
  20 December 2026; no bylines or Article author/reviewer fields were added.
- Q-02 controller and legal address: open, blocks privacy and contact details.
- Q-04 high body weight rule: open, build behind `TODO_REVIEWER`.
- Q-05 analytics: open, assume no.
- Q-06 keyword volumes: open, do not invent numbers.

Verified live deployment of commit 3d5276a on 14 December 2026; Pages build command and output directory are set correctly.
