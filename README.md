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
| Protein intake chart | `dist/guides/protein-intake-chart-by-weight.html` | Daily protein targets by weight from 40 to 150 kg across five g/kg ranges, with a 1 kg lookup table |
| TDEE activity levels | `dist/energy/tdee-activity-levels-explained.html` | What the five TDEE activity multipliers mean, with UK job examples |
| Protein calories | `dist/energy/calories-in-protein-grams.html` | Calories and kilojoules for common protein gram amounts at 4 kcal per gram |
| Powder without a scoop | `dist/protein-powder/measure-protein-powder-without-a-scoop.html` | Weigh-and-calibrate method for measuring protein powder without a branded scoop |
| About | `dist/about.html` | Editorial approach, sources, funding and corrections |
| Contact | `dist/contact.html` | Email contact for corrections, sources and accessibility |
| Glossary | `dist/glossary.html` | Plain-English definitions of the nutrition terms used on the site |
| Disclaimer | `dist/disclaimer.html` | Medical and educational disclaimer |
| Privacy | `dist/privacy.html` | Privacy notice |

Every page is `index,follow`. `sitemap.xml` lists all 21 built pages. Four planned trust pages (`/authors`, `/methodology`, `/sources`, `/editorial-policy`) are still missing locally and are skipped by the sitemap.

## Requirements

- Node.js 20 or newer
- npm
- Python 3.11 or newer
- `beautifulsoup4` and `lxml` for the validator
- Pillow only to regenerate the raster hero/OG images; generated images are committed under `dist/img/`

## Install

```sh
npm install
python -m pip install beautifulsoup4 lxml
```

Pillow is optional for a normal build. Install it with `python -m pip install Pillow` when changing the hero backgrounds or `scripts/make_og.py`.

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

The preview is at `http://localhost:4173`. Page-to-page links are clean relative paths such as `bmi-calculator` and `../guides`, so use the preview server to click through the site. Opening `dist/index.html` from disk still loads the stylesheet and images, but extensionless links cannot resolve to `.html` files under `file://`. The server also resolves clean URLs and prefers `guides.html` over the `guides/` directory.

## Build

```sh
npm run build
```

This runs five steps in order:

1. `build:icons` renders favicons, PNG icons, the Apple touch icon and `og-image.png` from `src/mark.svg` using the dev-only `sharp` dependency.
2. `build:images` regenerates the four in-article SVG diagrams and, when Pillow is installed, the four hero/OG raster images from `src/img/src/*-bg.png`. If Pillow is unavailable (for example on a Pages build image), the committed images in `dist/img/` are kept so the build still succeeds without network installs.
3. `build:pages` assembles all pages from `src/pages/**/*.main.html` using the shared shell in `scripts/build-pages.mjs`. It adds metadata, JSON-LD, the header, the native calculators disclosure, the footer, breadcrumbs and quick-answer blocks, rebases internal links and assets for the current page depth, then runs `scripts/build_schema.py` to generate per-page JSON-LD and `scripts/build_sitemap.py` to write `dist/sitemap.xml` from the built pages and `data/pages.json`. It also copies `llms.txt` and `robots.txt` to `dist/`.
4. `build:js` syntax-checks `src/js/calculators.js` and copies the calculator scripts to `dist/js/`. Only calculator pages load JavaScript.
5. `build:css` compiles and minifies `src/input.css` to `dist/output.css`. It runs last so Tailwind sees every class in the generated HTML.

The Python steps are launched through `scripts/py.mjs`, which uses `python`, `python3` or `py` (or the `PYTHON` environment variable) so the same commands work on Windows and Linux build hosts.

## Check

```sh
npm run check
```

`scripts/validate.py` scans `dist/` and is the authoritative check. It covers:

- one H1 and no skipped heading levels;
- title, meta description and canonical length and accuracy;
- indexable robots meta on every page, with no placeholders on an indexable page;
- relative, extensionless internal links that resolve to a real page file, with no root-relative links or `.html` page links;
- no footer headings, no `HowTo` schema and no unresolved JSON-LD `@id`;
- FAQ schema parity with the visible `details.faq` blocks;
- image alt text and dimensions;
- the JavaScript and CSS gzip budgets;
- no external scripts and no storage, cookie, fetch, XHR or beacon APIs;
- no JavaScript on informational pages;
- duplicate keywords, excluded keywords and placeholder text;
- sitemap URLs that are absolute, extensionless, local and match a real page file, with a failure if a listed page is noindex.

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
  pending-links.json     Planned internal links waiting for target pages
src/
  input.css              Tailwind entry point, theme tokens and components
  js/calculators.js      All calculator logic (IIFE, no modules)
  pages/*.main.html      Main content fragments, including pages/guides/
  pages/page-schema.json Carried-over WebApplication and FAQ schema
  llms.txt               LLM discovery summary copied to dist/
  robots.txt             Crawler rules copied to dist/
scripts/
  build-pages.mjs        Assemble pages, metadata, schema and shared shell
  build_schema.py        Generate per-page JSON-LD from fragments and visible content
  build_sitemap.py       Build dist/sitemap.xml from indexable built pages
  build_images.py        Generate diagrams and (with Pillow) hero/OG images
  make_og.py             Composite 1200x630 hero/OG images with Pillow
  make_diagrams.py       Draw in-article SVG diagrams from page data
  make_backgrounds.py    Draw flat-vector hero backgrounds with Pillow
  copy-js.mjs            Syntax-check and copy the calculator JavaScript
  generate-icons.mjs     Render icons and the Open Graph image with sharp
  serve.mjs              Optional local HTTP preview server
  py.mjs                 Cross-platform Python launcher for npm scripts
  validate.py            Authoritative validator for dist/
  readability.py         Readability and sentence checks
  tfidf_check.py         Keyword density and sibling similarity checks
  check_live.py          Compare live URLs with the local build
  launch.py              Launch gate checks for future pages
  apply_pending_links.py Dry-run/apply planned internal links
  tests/test_validate.py Validator fixture harness
dist/                    Deployable output (HTML, CSS, JS, images, sitemap, llms.txt)
```

## Deployment

Deploy the contents of `dist/` to any static host. Assets and internal page links are relative, so the site works from a subdirectory.

Canonicals, Open Graph URLs and sitemap entries use absolute, extensionless production URLs, for example:

```text
https://proteincalculator.uk/bmi-calculator
https://proteincalculator.uk/guides/uk-protein-recommendations
```

Internal links are relative and extensionless too, so hover text and the address bar match the canonical form. The host must serve the clean URL from the matching file. Example nginx rule:

```nginx
location / {
  try_files $uri.html $uri $uri/ =404;
}
```

That makes `/bmi-calculator` serve `bmi-calculator.html` and keeps the self-referencing canonical valid. Optionally add a 301 from each `.html` path to its clean form so the address bar matches the canonical.

`sitemap.xml` is generated from the built pages and `data/pages.json` on every build and lists all 21 built pages with `lastmod` only where `lastSubstantiveEdit` is set. All built pages are indexable, so the validator requires the sitemap to match real page files and fails if a listed page is noindex. The four missing trust pages are skipped until they are built.

### Cloudflare Pages

The production site is a Cloudflare Pages project called `protein-calculator`, connected to `tanvirahmed-tamim/protein-calculator` and serving `https://proteincalculator.uk`.

| Setting | Value |
| --- | --- |
| Production branch | `main` |
| Build command | `npm run build` |
| Build output directory | `dist` |
| Root directory | `/` |

Pushes to `main` build and deploy automatically. Only `main` is production: pushing to a feature branch or opening a pull request does not change the live site until the pull request is merged into `main`.

Automatic Git deployments depend on the Cloudflare GitHub integration. On 20 December 2026 the repository had no GitHub webhook and a merge to `main` did not start a Pages build, so production was updated with a direct upload:

```sh
npm run deploy
```

That runs `npm run build` and then `npx wrangler pages deploy dist --project-name protein-calculator --branch main --commit-dirty=true`. Reconnect the Git integration in the Pages dashboard to restore push-to-deploy. Until then, use `npm run deploy` after merging to `main`.

Do not leave the build command or output directory blank. With blank settings Pages uploads the repository root, which has no `index.html`, so every deployment returns 404 even though the build succeeds.

To deploy the current local build without a Git push:

```sh
npm run build
npx wrangler pages deploy dist --project-name protein-calculator --branch main
```

The project's `*.pages.dev` hostname is the preview target; the custom domain is `proteincalculator.uk`. A direct upload deploys the same files but carries no commit metadata, so prefer a Git push when the change is already committed.

## Notes

- UK units throughout: kg and st/lb, cm and ft/in, kcal, g and `£`.
- BMI thresholds follow NHS adult guidance, including lower thresholds for several ethnic groups.
- The protein model compares every goal with the UK Reference Nutrient Intake of 0.75 g/kg/day.
- All calculations run locally in the browser. No inputs are sent to a server or stored.
- There is no contact form because there is no backend. Email is the only contact route.
