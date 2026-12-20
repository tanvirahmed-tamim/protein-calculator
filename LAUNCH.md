# Launch control

All four pages in phase `new-pages-1` were made indexable on 20 December 2026
on the owner's instruction. They now carry `index,follow` robots tags and are
included in `dist/sitemap.xml` (21 URLs, with `lastmod` 2026-12-20 on the four
new URLs). The owner confirmed that no author name is required (Q-01 waived), so
the visible bylines and Article `author`/`reviewedBy` fields remain omitted.

Trust pages `/authors`, `/methodology`, `/sources` and `/editorial-policy` are
still missing locally, and their live URLs currently serve the home page as a
soft 404. They remain skipped by the sitemap and are a follow-up dependency.
The powder page launched without brand-specific spoon measurements or owner
photos; the hidden `NEEDS` comments were removed and the page states that no
brand-specific spoon weights are published.

## Page rows

| Page | Status | Remaining follow-ups | Original command |
| --- | --- | --- | --- |
| `/guides/protein-intake-chart-by-weight` | Indexable, in sitemap, `lastmod` 2026-12-20 | Q-01 waived by owner; trust pages missing; chart Dataset licence decision still open (Dataset omitted from JSON-LD). | `python3 scripts/launch.py /guides/protein-intake-chart-by-weight` |
| `/energy/tdee-activity-levels-explained` | Indexable, in sitemap, `lastmod` 2026-12-20 | Q-01 waived by owner; trust pages missing. | `python3 scripts/launch.py /energy/tdee-activity-levels-explained` |
| `/energy/calories-in-protein-grams` | Indexable, in sitemap, `lastmod` 2026-12-20 | Q-01 waived by owner; trust pages missing; no brand label numbers are published. | `python3 scripts/launch.py /energy/calories-in-protein-grams` |
| `/protein-powder/measure-protein-powder-without-a-scoop` | Indexable, in sitemap, `lastmod` 2026-12-20 | Q-01 waived by owner; trust pages missing; owner spoon measurements and five-step photos were not supplied, so no brand-specific weights or photos are published. | `python3 scripts/launch.py /protein-powder/measure-protein-powder-without-a-scoop` |

`scripts/launch.py` is retained for future launches and still enforces the
original gates. For these four pages the owner waived the Q-01 author/reviewer
gate and the trust-page dependency, and the pages were flipped through
`scripts/build-pages.mjs` plus `data/pages.json`, then rebuilt.

## Gates for future LAUNCH commands

1. **Trust pages live:** `/authors`, `/methodology`, `/sources` and
   `/editorial-policy` exist locally, are indexable, return HTTP 200 on
   production and carry their own canonical URLs.
2. **Named author and reviewer (Q-01):** both names shown on the page and
   present as `Person` `author` and `reviewedBy` in the Article JSON-LD, unless
   the owner explicitly waives this again. Never use placeholders.
3. **No placeholders left in the page:** no `[V]`, `NEEDS` or `TODO_OWNER`
   markers anywhere in the built page, including hidden comments.
4. **Validator clean for the page:** 0 FAIL in `scripts/validate.py`. WARNs are
   listed below and must be cleared or explicitly accepted; pass
   `--strict-warnings` to make WARNs blocking.
5. **Sources verified:** every visible source link maps to a source in
   `data/sources.json` with `"verified": true`, and Article citations match the
   visible sources in order.
6. **Owner sign-off:** the owner has asked for the launch. Do not push to
   `main` or deploy from the agent side.

## Known validator WARNs on the four pages

These are the only validator warnings on the four new pages (the other
warnings in `reports/validator-launch.txt` are pre-existing baseline warnings
on other pages). The seven keyword warnings are caused by the brief's
authoritative title/meta wording and were not changed to silence them.

- `/guides/protein-intake-chart-by-weight`: primary keyword missing from title
  (`protein intake by weight`); primary keyword missing from meta description.
- `/energy/tdee-activity-levels-explained`: primary keyword missing from title
  (`tdee calculator activity level explained`); primary keyword missing from
  meta description.
- `/energy/calories-in-protein-grams`: primary keyword missing from title
  (`how many calories is 30g of protein`); primary keyword missing from meta
  description.
- `/protein-powder/measure-protein-powder-without-a-scoop`: primary keyword
  missing from meta description (`how to measure protein powder without a
  scoop`).

Readability and TF-IDF checks pass for all four pages.

## Current check_live baseline (before merge and deploy)

`reports/check-live-launch.txt`: 17 existing pages MATCH; the four new pages
are STALE because the live host still serves the home page for those URLs
(canonical `https://proteincalculator.uk/`, index robots); the four trust pages
are MISSING locally. Re-run after merge and deploy:

```sh
python scripts/check_live.py
```

## After deploy (owner)

1. Run Search Console URL inspection for the four launched URLs and submit the
   updated sitemap.
2. Run `check_live.py` to confirm the live robots tags changed to indexable and
   the canonical URLs match.
3. Review CTR after 4 weeks (Part 5).

## Deployment fix

Cloudflare Pages builds production from `main`, so the feature branch push did
not change the live site. The build was made portable first (`scripts/py.mjs`,
`scripts/build_images.py`), then PR #1 was merged into `main` to trigger the
Pages build. `npm run build` now succeeds on hosts without Pillow by keeping
the committed images in `dist/img/`.

The merge did not trigger a Pages build because the repository has no GitHub
webhook for the Cloudflare integration. Production was updated with
`npx wrangler pages deploy dist --project-name protein-calculator --branch main
--commit-dirty=true` (deployment `0c0dd400`, source `ecf1a3f`). Live check after
deploy: **21 MATCH, 0 STALE, 4 MISSING** (trust pages). The live sitemap has 21
URLs and the four new URLs serve their own canonicals and `index,follow` robots
tags. Use `npm run deploy` for future releases until the Git integration is
reconnected in the Pages dashboard.
