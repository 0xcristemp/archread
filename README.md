# Archread — The Architecture of Claude

Full reading & practice edition · December 2026. Independent CCAR-F study resource, English first with Vietnamese support.

**[Read Archread](https://0xcristemp.github.io/archread/)**

## Build and publish

GitHub Actions builds the full edition on every push to main. Deployment is gated on the static navigation, question data, exam scoring and clock tests. The site uses static HTML/CSS/JS with no backend or accounts.

```sh
python -m pip install -r tools/requirements.txt
python tools/full.py
python tools/check.py
node tools/test-exam.cjs
python -m http.server 8000 --directory site
```

Use the generated site/ directory as the publishing root (including on Cloudflare Pages). The committed original edition is the base; tools/full.py generates the complete release including the community reading pages and exam data. Do not publish the base site without running the full build.

## Contents

- 30 core readings and 30 applied readings, with 30 additional technical field notes and illustrative pseudocode.
- 6 original production-system cases, 6 independent fixture-based field labs, 12 mental models, 30 decision contrasts, 5 revision summaries, expanded bilingual glossary and a question-reading workshop.
- 14 licensed source readings presented directly in the reader, with Vietnamese orientation and a source/version note.
- 42 original Archread selectable questions plus 360 community practice items: 240 guided items and two reserved four-scenario, 60-question, 120-minute timed sets. Local timer, answer persistence, marked items, exact-match scoring and domain feedback. Practice scores are not official scaled scores.

## Sources and licenses

Pinned community Markdown is in content/community. Saqif's seven volumes are CC BY 4.0, as declared in the upstream README; see SAQIF-ATTRIBUTION.md and source catalog. Utkarsh Agarwal and contributors' seven readings and six original practice sets are MIT; the full copyright and license notice is included in content/community/UTKARSH-LICENSE.txt and in the deployed site. The presentation and navigation are adapted; source English text and explanations remain attributable to the original authors. Upstream material is not independently reviewed in full and is not a full Vietnamese translation.

Cevo Australia and dnacenta are sources for the original Archread explanations, not republished collections. No clear reuse license was identified. aderegil is CC BY-NC-ND 4.0: linked only, not adapted; Archread's six fixture-based exercises are original. No real or recalled exam items are used; upstream question provenance is declared by its author. The guide and product names are trademarks of their respective owners. No affiliation, endorsement or exam result guarantee.

Preferences, bookmarks and quiz progress stay in local browser storage. Allo is configured via a public pinned CDN with system font fallback. Offline caching requires HTTPS or localhost. No telemetry or external account required.

## Vietnamese Reader Edition

Build: `python tools/vi.py` after installing `tools/requirements.txt`. Run `python tools/check.py`, `python tools/check-vi.py`, and `node tools/test-exam.cjs`.

Vietnamese is the default reading mode. Core and applied readings, six cases, six independent labs and 14 source reading syntheses are available in Vietnamese; English originals and extended readings remain available. These community syntheses are not complete source translations. The 42 original questions and 60 Foundation community questions include Vietnamese question/option renderings and explanations. Other community sets keep English wording and contextual glossary support, with no language support during timed mock attempts. No new translation network service or account is required. Local preferences and exam attempts are preserved.

## Study navigation revision 4

Build with `python tools/study.py` after installing `tools/requirements.txt`. Run `python tools/check.py`, `python tools/check-vi.py`, `python tools/check-study.py`, `node tools/test-exam.cjs` and `node tools/test-study.cjs`.

The original 105 URLs remain stable. The home page follows a 30-objective / 60-step route; all learning pages have paired theory/application links, previous/next, a domain breadcrumb, and a compact mobile navigation bar. Domain maps show both steps and explicit local completion. "Complete and continue" records the current step, while ordinary navigation does not. The home "Học tiếp" action finds the first unfinished step. Existing reading preferences, bookmarks, quiz attempts and timed exam data are unchanged. Progress is device-local, not a mastery score or account sync.
