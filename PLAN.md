# PLAN: Pass 1 and 2 overhaul

This file records the plan, the owner questions and the defaults used for the
proteincalculator.uk overhaul described in the master brief.

## Execution model

The site is generated. `src/pages/*.main.html` holds the page body fragments and
`scripts/build-pages.mjs` writes the full HTML, head, header, footer and schema
into `dist/`. `dist/` is the publish root.

The brief assumes HTML files sit at the repository root and are edited in place.
Editing `dist/` directly would be lost on the next build, so this pass keeps the
generator as the single source of truth and applies the brief's page changes in
the fragments and the build script. The validator scans `dist/` because that is
the published output.

## Decisions taken (recommended defaults)

- D-01 Blog moves to `/guides`. Source fragments are renamed in Part 4.
- D-02 Every page is `index,follow`. The owner approved indexing on 14 December
  2026, so the earlier launch gate is lifted.
- D-03 Names, credentials and legal details stay `TODO_OWNER` and are hidden
  from visible pages until supplied.
- D-04 No analytics, cookies or third-party scripts.
- D-05 Internal links and assets are relative. Page links are extensionless clean
  paths rebased per page depth, so hover text matches the URL shown to readers.
  Canonicals, Open Graph URLs, JSON-LD and sitemap entries are absolute,
  extensionless and self-referencing, for example `/bmi-calculator`. Preview
  navigation needs `node scripts/serve.mjs` because `file://` cannot map a clean
  path to its `.html` file. The production host must serve the clean URL from the
  matching `.html` file.
- D-06 The calculators menu becomes native `<details>` with a CSS hover rule so
  desktop hover still works and informational pages can drop JavaScript.
- D-07 The Python validator is authoritative. The Node checker is kept until
  parity is reached, then retired.
- D-08 The work is committed on local branch `pass-1-2-fixes`. A pull request
  needs a remote, which has not been supplied.

## Owner questions

- Q-01: Real names and credentials of the author and reviewer, plus a public
  register link. Status: open. Author and reviewer blocks stay hidden.
- Q-02: Data controller and postal address or company number for the privacy
  notice. Status: open. Legal blocks stay hidden.
- Q-03: Reserved.
- Q-04: Approve the high body weight rule for protein results. Status: open.
  Build it behind a warning and a constant marked `TODO_REVIEWER`.
- Q-05: Is Cloudflare Web Analytics wanted later? Status: open. Assume no.
- Q-06: Real UK keyword volumes for the placeholder rows. Status: open. Do not
  invent volumes.

## Phases

1. Parts 1 to 3: data files, validator, baseline. Checkpoint 1.
2. Part 4 and JS-01: global head, link, asset, schema, footer and nav fixes;
   JavaScript audit. Checkpoint 2.
3. Part 5: split JavaScript, progressive enhancement, CSS budget. Checkpoint 3.
4. Part 6: the seven calculator pages. Checkpoint 4.
5. Parts 7 and 8: guides, hubs, glossary, trust pages, two new guides.
   Checkpoint 5.
6. Parts 9 to 12: images, sitemap, robots, headers, final validation, owner
   table, pull request. Checkpoint 6.

## Deviation log

- The brief's ISSN identifier (PMID 28698222) is Morton 2018. The ISSN protein
  position stand is PMID 28642676. `data/sources.json` records the correct IDs.
- The brief's NHS BMI URL returned 404. The current NHS URL is
  `https://www.nhs.uk/health-assessment-tools/calculate-your-body-mass-index/`.
- The brief's FSA supplements URL returned 404. The current URL is
  `https://www.food.gov.uk/business-guidance/food-supplements`.
- The 1991 DH report and the 2011 SACN energy report are PDFs that the fetch
  tool cannot read. Their figures are corroborated by the British Nutrition
  Foundation page and the SACN landing page, but the rows stay unverified until
  the PDFs are read.
- The Node checker was retired in Part 4 once the Python validator had more
  coverage. `npm run check` now runs `scripts/validate.py`.
- The sitemap is generated from the full page list on every build and lists all
  21 pages. Every page is `index,follow`, so the validator fails if a sitemap
  entry points at a noindex page.
- The owner asked for clean links on hover. Internal page links and assets are
  therefore rebased to relative paths, with `.html` stripped from page links.
  Canonicals, Open Graph URLs, JSON-LD and sitemap entries stay absolute and
  extensionless, and each canonical points at its own page. Click-through
  preview now needs `node scripts/serve.mjs`; opening a built file from disk still
  loads its styles but clean page links cannot resolve under `file://`. The
  production host must serve clean URLs from the matching `.html` files.
- `/guides` is both a hub file (`guides.html`) and a directory prefix. The
  preview server still prefers `guides.html` over `guides/` for clean-URL
  requests. Built pages link to the clean `guides` URL, and the host must serve
  it from `guides.html`.
