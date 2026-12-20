# Launch control

All four pages in phase `new-pages-1` are **not launched**. They remain
`noindex,follow` and are skipped by `dist/sitemap.xml` (17 existing URLs, no new
URLs). Do not remove `noindex` until the owner writes `LAUNCH <slug>` and every
gate below passes.

## Page rows

| Page | Blockers | Dependencies | Exact launch command |
| --- | --- | --- | --- |
| `/guides/protein-intake-chart-by-weight` | Q-01 named author and reviewer names shown on the page and in Article schema; owner licence decision for the chart Dataset (the brief allows a Dataset only if a licence is confirmed; it is omitted from JSON-LD for now). | Trust pages live: `/authors`, `/methodology`, `/sources`, `/editorial-policy`. | `python3 scripts/launch.py /guides/protein-intake-chart-by-weight` |
| `/energy/tdee-activity-levels-explained` | Q-01 named author and reviewer names shown on the page and in Article schema. | Trust pages live: `/authors`, `/methodology`, `/sources`, `/editorial-policy`. | `python3 scripts/launch.py /energy/tdee-activity-levels-explained` |
| `/energy/calories-in-protein-grams` | Q-01 named author and reviewer names shown on the page and in Article schema; verified label data for the calories page (confirm any label-specific values before publishing; do not add unverified brand or label numbers). | Trust pages live: `/authors`, `/methodology`, `/sources`, `/editorial-policy`. | `python3 scripts/launch.py /energy/calories-in-protein-grams` |
| `/protein-powder/measure-protein-powder-without-a-scoop` | Q-01 named author and reviewer names shown on the page and in Article schema; owner calibration measurements for grams per level tablespoon of whey concentrate, whey isolate, plant blend and chocolate powder (`NEEDS MEASUREMENT` comments); owner five-step photos (`NEEDS PHOTO` comments). | Trust pages live: `/authors`, `/methodology`, `/sources`, `/editorial-policy`. | `python3 scripts/launch.py /protein-powder/measure-protein-powder-without-a-scoop` |

`python3 scripts/launch.py <slug>` accepts the slug with or without a leading
slash and supports `--dry-run`. It checks the gates below, flips only that
page's `noindex: true` to `noindex: false` in `scripts/build-pages.mjs`, marks
the row `status: "live"` in `data/pages.json`, then rebuilds pages, JSON-LD and
the sitemap and verifies the page's robots tag and sitemap entry. It refuses to
change anything if a gate fails.

## Gates before any LAUNCH

1. **Trust pages live:** `/authors`, `/methodology`, `/sources` and
   `/editorial-policy` exist locally, are indexable, return HTTP 200 on
   production and carry their own canonical URLs. They are missing locally now
   and are skipped by the sitemap.
2. **Named author and reviewer (Q-01):** both names are shown on the page and
   present as `Person` `author` and `reviewedBy` in the Article JSON-LD. Never
   use placeholders.
3. **No placeholders left in the page:** no `[V]`, `NEEDS` or `TODO_OWNER`
   markers anywhere in the built page, including hidden comments.
4. **Validator clean for the page:** 0 FAIL in `scripts/validate.py`. WARNs are
   listed below and must be cleared or explicitly accepted; pass
   `--strict-warnings` to make WARNs blocking.
5. **Sources verified:** every visible source link maps to a source in
   `data/sources.json` with `"verified": true`, and Article citations match the
   visible sources in order.
6. **Owner sign-off:** the owner has written `LAUNCH <slug>` for that page. Do
   not push to `main` or deploy from the agent side.

## Known validator WARNs on the four pages

These are the only validator warnings on the four new pages (the other
warnings in `reports/validator-followup.txt` are pre-existing baseline warnings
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
- `/protein-powder/measure-protein-powder-without-a-scoop`: placeholder
  `NEEDS MEASUREMENT` on a draft page (remove before launch); placeholder
  `NEEDS PHOTO` on a draft page (remove before launch); primary keyword missing
  from meta description (`how to measure protein powder without a scoop`).

Strict readability and TF-IDF checks pass with 0 FAIL and 0 WARN for all four
pages.

## Current check_live baseline (before merge and deploy)

`reports/check-live-followup.txt`: 17 existing pages MATCH; the four new pages are
STALE because the live host currently serves the home page for those URLs
(canonical `https://proteincalculator.uk/`, index robots); the four trust pages
are MISSING locally (the live host returns 200 for them, but no local file
exists). Re-run after merge and deploy:

```sh
python scripts/check_live.py
```

## After launch (owner)

1. Run Search Console URL inspection for the launched URL and submit the
   updated sitemap.
2. Run `check_live.py` to confirm the live robots tag changed from
   `noindex,follow` to indexable and the other fields still match.
3. Review CTR after 4 weeks (Part 5).
