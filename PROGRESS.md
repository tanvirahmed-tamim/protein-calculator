# PROGRESS

Branch: `pass-1-2-fixes`
Started: 11 December 2026
Baseline commit: `Baseline before Pass 1 and 2`

## Status

Part 1 in progress. Data files created. Validator baseline pending.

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

## Open decisions and blockers

- Q-01 author and reviewer names: open, blocks visible bylines.
- Q-02 controller and legal address: open, blocks privacy and contact details.
- Q-04 high body weight rule: open, build behind `TODO_REVIEWER`.
- Q-05 analytics: open, assume no.
- Q-06 keyword volumes: open, do not invent numbers.
- Git remote and pull request: no remote supplied, so the deliverable is a
  local branch and a written report.
