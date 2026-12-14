# proteincalculator.uk

Static UK nutrition calculators and plain-English guides, built with plain HTML, Tailwind CSS v4 and a small amount of vanilla JavaScript. There is no framework, no backend, no analytics and no runtime dependency beyond the browser.

The site is generated. `src/pages/*.main.html` holds the page fragments and `scripts/build-pages.mjs` writes the full HTML into `dist/`. Edit the source fragments and the generator, not the generated files.

## Pages

| Page | Output | Purpose |
| --- | --- | --- |
| Home / daily protein | `dist/index.html` | Daily protein target with UK RNI comparison and energy context |
| BMI | `dist/bmi-calculator.html` | BMI in kg or st/lb with standard and lower ethnic-specific thresholds |
| Goal protein | `dist/goal-protein-calculator.html` | Muscle gain, cut and recomposition targets split across meals |
| Food counter | `dist/food-protein-calculator.html` | Protein and calories from common UK foods with meal subtotals |
| Macro split | `dist/calorie-protein-calculator.html` | Calories and protein converted into carbohydrate and fat grams |
| TDEE | `dist/tdee-calculator.html` | Mifflin-St Jeor BMR, activity multipliers and calorie targets |
| Scoop / cost | `dist/protein-scoop-calculator.html` | Protein gap converted into scoops, with cost per serving and per 25 g |
| Calculators hub | `dist/calculators.html` | Explains which calculator to use and how the tools fit together |
| Guides hub | `dist/guides.html` | Index of the guides, with dates and reading times |
| Protein guide | `dist/guides/uk-protein-recommendations.html` | UK RNI, active-adult ranges, portions and a sample day |
| Protein per meal | `dist/guides/protein-per-meal.html` | Per-meal targets with UK breakfast, lunch and dinner ideas |
| BMI limits | `dist/guides/bmi-limitations.html` | What BMI measures, UK thresholds and what it cannot show |
| About | `dist/about.html` | Editorial approach, sources, funding and corrections |
| Contact | `dist/contact.html` | Email contact for corrections, sources and accessibility |
| Glossary | `dist/glossary.html` | Plain-English definitions of the nutrition terms used on the site |
| Disclaimer | `dist/disclaimer.html` | Medical and educational disclaimer |
| Privacy | `dist/privacy.html` | Privacy notice |

Every page is `noindex,follow` while the site awaits owner approval. `sitemap.xml` lists all 17 clean URLs from the first build, and the validator warns until each page loses `noindex` at launch.

## Requirements

- Node.js 20 or newer
- npm
- Python 3.11 or newer with `beautifulsoup4` and `lxml` for the validator

## Install

```sh
npm install
python -m pip install beautifulsoup4 lxml
```

PowerShell on Windows may block `npm.ps1`. If so, use `npm.cmd install` instead.

## Develop

Run the Tailwind watcher in one terminal:

```sh
npm run dev
```

Serve the built site in another:

```sh
npm run preview
```

The preview is at `http://localhost:4173`. You can also open `dist/index.html` directly from disk: every internal link and asset is written as a relative path, so the pages style and navigate correctly under `file://`. A server is still useful for checking headers and clean-URL fallbacks.

## Build

```sh
npm run build
```

This runs four steps in order:

1. `build:icons` renders favicons, PNG icons, the Apple touch icon and `og-image.png` from `src/mark.svg` using the dev-only `sharp` dependency.
2. `build:pages` assembles all pages from `src/pages/**/*.main.html` using the shared shell in `scripts/build-pages.mjs`. It adds metadata, JSON-LD, the header, the native calculators disclosure, the footer, breadcrumbs and quick-answer blocks, rebases internal links and assets for the current page depth, generates `dist/sitemap.xml` from the page list, and copies `llms.txt` and `robots.txt` to `dist/`.
3. `build:js` syntax-checks `src/js/calculators.js` and copies it to `dist/js/`. Only calculator pages load it.
4. `build:css` compiles and minifies `src/input.css` to `dist/output.css`. It runs last so Tailwind sees every class in the generated HTML.

## Check

```sh
npm run check
```

`scripts/validate.py` scans `dist/` and is the authoritative check. It covers:

- one H1 and no skipped heading levels;
- title, meta description and canonical length and accuracy;
- `noindex,follow` on every page while launch is gated;
- relative `.html` internal links that resolve to a real file, with no root-relative page links;
- no footer headings, no `HowTo` schema and no unresolved JSON-LD `@id`;
- FAQ schema parity with the visible `details.faq` blocks;
- image alt text and dimensions;
- the JavaScript and CSS gzip budgets;
- no external scripts and no storage, cookie, fetch, XHR or beacon APIs;
- no JavaScript on informational pages;
- duplicate keywords, excluded keywords and placeholder text;
- sitemap URLs that are absolute, extensionless, local and match a real page file, with a warning while a listed page is still noindex.

Run the validator fixtures with:

```sh
python scripts/tests/test_validate.py
```

Warnings cover sentence length, passive voice, British spelling, robotic phrases, keyword placement and range-table sourcing.

## Typography and tone

The site uses system font stacks only, with no external font requests. Headings use a warm serif stack (`Iowan Old Style`, `Palatino Linotype`, `Book Antiqua`, Palatino, Georgia) and body copy uses a humanist sans stack (`Segoe UI Variable Text`, `Segoe UI`, `Noto Sans`, `Helvetica Neue`, Arial). The copy is written in British English, avoids em dashes and avoids stock AI phrasing such as "leverage", "seamless", "robust", "delve" and "in today's".

## SEO, GEO and schema

Every page carries a single JSON-LD `@graph` with `Organization`, `WebSite`, `WebPage`, `ImageObject` and `BreadcrumbList` nodes. Page-specific nodes are added where they fit:

- `WebApplication` on the seven calculators, with the calculator `WebPage` pointing to it through `mainEntity`;
- `FAQPage` on calculators, guides and the calculators hub;
- `ItemList` on the calculators hub;
- `CollectionPage` and `ItemList` on the guides hub;
- `Article` and `FAQPage` on each guide;
- `AboutPage`, `ContactPage` with `ContactPoint`, and `DefinedTermSet` on the matching pages.

Pages include answer-first summaries, update dates, publisher entities, `about` and `mentions` links and `speakable` selectors. UK location is expressed through `areaServed` and `inLanguage`, not `geo.*` meta tags or `hreflang`. `dist/llms.txt` gives language models a short, linked summary of the site and its key facts.

## Project structure

```text
data/
  pages.json             Page inventory, keyword ownership and launch batches
  sources.json           Verified source rows and corrected URLs
  entities.json          Wikidata and Wikipedia entity map
src/
  input.css              Tailwind entry point, theme tokens and components
  js/calculators.js      All calculator logic (IIFE, no modules)
  pages/*.main.html      Main content fragments, including pages/guides/
  pages/page-schema.json Carried-over WebApplication and FAQ schema
  llms.txt               LLM discovery summary copied to dist/
  robots.txt             Crawler rules copied to dist/
scripts/
  build-pages.mjs        Assemble pages, metadata, schema and shared shell
  copy-js.mjs            Syntax-check and copy the calculator JavaScript
  generate-icons.mjs     Render icons and the Open Graph image with sharp
  serve.mjs              Optional local HTTP preview server
  validate.py            Authoritative validator for dist/
  tests/test_validate.py Validator fixture harness
dist/                    Deployable output (HTML, CSS, JS, icons, sitemap, llms.txt)
```

## Deployment

Deploy the contents of `dist/` to any static host. Internal links and assets are relative, so the site also works from a subdirectory or straight from disk.

Canonicals, Open Graph URLs and sitemap entries use absolute, extensionless production URLs, for example:

```text
https://proteincalculator.uk/bmi-calculator
https://proteincalculator.uk/guides/uk-protein-recommendations
```

Internal links stay as relative `.html` paths so the pages open directly from disk. For production, configure the host to serve the clean URL from the matching file. Example nginx rule:

```nginx
location / {
  try_files $uri.html $uri $uri/ =404;
}
```

That makes `/bmi-calculator` serve `bmi-calculator.html` and keeps the self-referencing canonical valid. Optionally add a 301 from each `.html` path to its clean form so the address bar matches the canonical.

`sitemap.xml` is generated from the page list on every build and currently lists all 17 pages. Every page is still `noindex,follow` until owner approval, so the validator reports each sitemap entry as a warning. When a page becomes indexable, remove `noindex` first, then keep it in the sitemap.

## Notes

- UK units throughout: kg and st/lb, cm and ft/in, kcal, g and `£`.
- BMI thresholds follow NHS adult guidance, including lower thresholds for several ethnic groups.
- The protein model compares every goal with the UK Reference Nutrient Intake of 0.75 g/kg/day.
- All calculations run locally in the browser. No inputs are sent to a server or stored.
- There is no contact form because there is no backend. Email is the only contact route.
