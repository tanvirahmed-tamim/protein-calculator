# proteincalculator.uk

Static UK nutrition calculators and plain-English guides, built with plain HTML, Tailwind CSS v4 and a small amount of vanilla JavaScript. There is no framework, no backend, no analytics and no runtime dependency beyond the browser.

## Pages

| Page | File | Purpose |
| --- | --- | --- |
| Home / daily protein | `dist/index.html` | Daily protein target with UK RNI comparison and energy context |
| BMI | `dist/bmi-calculator.html` | BMI in kg or st/lb with standard and lower ethnic-specific thresholds |
| Goal protein | `dist/goal-protein-calculator.html` | Muscle gain, cut and recomposition targets split across meals |
| Food counter | `dist/food-protein-calculator.html` | Protein and calories from common UK foods with meal subtotals |
| Macro split | `dist/calorie-protein-calculator.html` | Calories and protein converted into carbohydrate and fat grams |
| TDEE | `dist/tdee-calculator.html` | Mifflin-St Jeor BMR, activity multipliers and calorie targets |
| Scoop / cost | `dist/protein-scoop-calculator.html` | Protein gap converted into scoops, with cost per serving and per 25 g |
| Calculators hub | `dist/calculators.html` | Explains which calculator to use and how the tools fit together |
| Blog index | `dist/blog.html` | Index of the guides, with dates and reading times |
| Protein guide | `dist/blog-protein-uk-guide.html` | UK RNI, active-adult ranges, portions and a sample day |
| Protein per meal | `dist/blog-protein-per-meal.html` | Per-meal targets with UK breakfast, lunch and dinner ideas |
| BMI limits | `dist/blog-bmi-limitations.html` | What BMI measures, UK thresholds and what it cannot show |
| About | `dist/about.html` | Editorial approach, sources, funding and corrections |
| Contact | `dist/contact.html` | Email contact for corrections, sources and accessibility |
| Glossary | `dist/glossary.html` | Plain-English definitions of the nutrition terms used on the site |
| Disclaimer | `dist/disclaimer.html` | Medical and educational disclaimer |
| Privacy | `dist/privacy.html` | Privacy notice |

## Requirements

- Node.js 20 or newer
- npm

## Install

```sh
npm install
```

PowerShell on Windows may block `npm.ps1`. If so, use `npm.cmd install` instead.

## Develop

Run the Tailwind watcher in one terminal:

```sh
npm run dev
```

Then either open `dist/index.html` directly in your browser, or serve `dist/` with a local server:

```sh
npm run preview
```

Every built page uses relative asset and page links, so double-clicking any HTML file in `dist/` will render and calculate correctly. The header menu, calculator dropdown and mobile navigation also work from `file://`. The preview server maps clean URLs such as `/bmi-calculator` to the matching `.html` file.

## Build

```sh
npm run build
```

This runs four steps in order:

1. `build:icons` renders favicons, PNG icons, the Apple touch icon and `og-image.png` from `src/mark.svg` using the dev-only `sharp` dependency.
2. `build:pages` assembles all 17 pages from `src/pages/*.main.html` using the shared shell in `scripts/build-pages.mjs`. It adds metadata, JSON-LD, the header, the hoverable calculators menu, the footer, breadcrumbs and quick-answer blocks, then copies `src/llms.txt` to `dist/llms.txt`.
3. `build:js` syntax-checks `src/js/calculators.js` and `src/js/site.js`, then copies both to `dist/js/`.
4. `build:css` compiles and minifies `src/input.css` to `dist/output.css`. It runs last so Tailwind sees every class in the generated HTML.

## Check

```sh
npm run check
```

`scripts/check-site.mjs` validates the built output:

- required files and assets exist, including `llms.txt` and `js/site.js`;
- all 17 pages have UK language, metadata, clean canonical URLs, hreflang, OG image dimensions, landmarks, a skip link, one H1, the primary navigation and the calculators dropdown;
- calculator output hooks in HTML are all wired in the JavaScript;
- internal links and anchors resolve, with no root-absolute local paths;
- there are no duplicate IDs and no broken `aria-labelledby`/`aria-describedby` references;
- JSON-LD parses and each page carries the expected schema types;
- no page contains a U+2014 em dash or a banned robotic phrase;
- the sitemap lists 17 extensionless URLs that map to real pages;
- `llms.txt` includes the main calculator and guide URLs;
- the compiled CSS contains no unprocessed Tailwind directives.

## Typography and tone

The site uses system font stacks only, with no external font requests. Headings use a warm serif stack (`Iowan Old Style`, `Palatino Linotype`, `Book Antiqua`, Palatino, Georgia) and body copy uses a humanist sans stack (`Segoe UI Variable Text`, `Segoe UI`, `Noto Sans`, `Helvetica Neue`, Arial). The copy is written in British English, avoids em dashes and avoids stock AI phrasing such as "leverage", "seamless", "robust", "delve" and "in today's".

## SEO, GEO and schema

Every page carries a single JSON-LD `@graph` with `Organization`, `WebSite`, `WebPage`, `ImageObject` and `BreadcrumbList` nodes. Page-specific nodes are added where they fit:

- `WebApplication`, `FAQPage` and `HowTo` on the seven calculators;
- `ItemList` and `FAQPage` on the calculators hub;
- `Blog` and `ItemList` on the blog index;
- `BlogPosting` and `FAQPage` on each article;
- `AboutPage`, `ContactPage` with `ContactPoint`, and `DefinedTermSet` on the matching pages.

Pages include answer-first summaries, visible review dates, author and publisher entities, `about` and `mentions` links, `speakable` selectors, UK geo metadata, large image preview directives and visible sources. `dist/llms.txt` gives language models a short, linked summary of the site and its key facts.

## Project structure

```text
src/
  input.css              Tailwind entry point, theme tokens and components
  js/calculators.js      All calculator logic (IIFE, no modules)
  js/site.js             Header dropdown and mobile menu behaviour
  pages/*.main.html      Main content fragments for every page
  pages/page-schema.json Carried-over WebApplication and FAQ schema for the original pages
  llms.txt               LLM discovery summary copied to dist/
scripts/
  build-pages.mjs        Assemble pages, metadata, schema and shared shell
  copy-js.mjs            Syntax-check and copy the JavaScript
  generate-icons.mjs     Render icons and the Open Graph image with sharp
  check-site.mjs         Static output validation
  serve.mjs              Local preview server with clean-URL fallback
dist/                    Deployable output (HTML, CSS, JS, icons, sitemap, llms.txt)
```

## Deployment

Deploy the contents of `dist/` to any static host. Assets and page links are relative, so the site works at the domain root, in a subdirectory, or when opened directly from disk.

Canonicals, Open Graph URLs, hreflang links and the sitemap use clean, extensionless URLs, for example:

```text
https://proteincalculator.uk/bmi-calculator
```

Internal navigation uses `.html` files so the site previews correctly from `file://`. On a host that supports clean URLs (Netlify, Vercel, Cloudflare Pages, most nginx setups), add a rewrite that maps each clean URL to its `.html` file. Do not point the sitemap at URLs the host cannot serve.

Example nginx rewrite:

```nginx
location / {
  try_files $uri $uri.html $uri/ =404;
}
```

## Notes

- UK units throughout: kg and st/lb, cm and ft/in, kcal, g and `£`.
- BMI thresholds follow NHS adult guidance, including lower thresholds for several ethnic groups.
- The protein model compares every goal with the UK Reference Nutrient Intake of 0.75 g/kg/day.
- All calculations run locally in the browser. No inputs are sent to a server or stored.
- There is no contact form because there is no backend. Email is the only contact route.
