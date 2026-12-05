# Archread — The Architecture of Claude

Independent English-first / Vietnamese-assisted CCAR-F reading handbook. Edition 01, 5 December 2026.

## Read or deploy

The `site/` directory contains the complete static site (no Node, framework, build service, database, API key, or login required). Use this folder as the publishing root. The reading edition uses Allo (public versioned CDN, system fallback) and the approved warm-paper editorial design.

### Cloudflare Pages (fastest)

1. Open https://dash.cloudflare.com/ and choose Workers & Pages > Create application > Get started > Drag and drop your files (the exact label may vary).
2. Choose project name `archread` (or an available variant). Upload the separate `archread-site.zip`, whose root contains `index.html`.
3. Deploy. Cloudflare assigns a `*.pages.dev` URL according to project-name availability. No custom domain purchase is required. The candidate `archread.pages.dev` is not reserved or verified.
4. On a phone, open the assigned HTTPS URL. In Aa choose Save book offline while connected; when the status confirms, the pages are cached locally. The optional Allo font may fall back offline. Use your browser's Add to Home Screen if desired.

For Git integration instead of direct upload, create a separate GitHub repository, upload this project's contents, then connect Cloudflare Pages to it. Framework preset None; no build command; output directory `site`. Direct Upload and Git integration are different project modes; choose the one you want initially.

### GitHub Pages

1. Create a dedicated repository (suggested name `archread`): https://github.com/new
2. Upload **the contents of `site/`** at the root of a `main` branch, including `.nojekyll`.
3. Settings > Pages > Deploy from a branch > main / (root) > Save. Availability for private repositories depends on GitHub plan; Pages visibility may be public even from a private source. Publish only intended public content.
4. GitHub supplies a project URL, normally `https://<account>.github.io/archread/`. No custom domain configuration has been performed.

### Run locally

```sh
python3 -m http.server 8000 --directory site
```

Open http://localhost:8000. Use localhost, not `file://`, for service-worker and offline testing. Reading links and basic HTML work when opened from disk as well, but browser storage behaviour varies.

### Edit the book

The source content is in `content/`: 30 core readings, 30 applied readings, six cases, questions, mental models and reading cues. The pipe-separated text fields are editorial source files (do not insert an unescaped `|` inside a field). `tools/build.py` generates the static HTML, full-text index, manifest and service worker; it requires Python 3 and the standard library only. Design assets live in `site/assets/`. Rebuild after editing:

```sh
python3 tools/build.py
```

An optional font setup script may download the public OFL web font into your own local project and rewrite its CSS URL before deployment. No font binaries are included in this archive. For offline-first typography, run `python3 tools/font_local.py` on a machine with Internet access before uploading the generated `site/` folder; the script updates the service worker's asset list. Otherwise, the versioned CDN and local fallback are used.

## Scope

- 30 official blueprint objectives, mapped to Cevo's 30 note topics; 30 paired applied readings.
- 6 original production-system case studies, 12 cross-domain questions (including select-two); 30 original topic questions and 30 short active-recall prompts.
- 12 mental models, 35 reading cues, 185 glossary entries, 30 decision contrasts, five domain revision sections.
- Original vector diagrams and local reading settings, bookmarks, continue reading, search and offline caching.
- Official Exam Guide v1.1 November 2026, official technical documentation and community source links. Community sources are not official or guaranteed accurate.

This is an initial study edition, not a complete professional editorial audit or an official exam. It does not contain the proposed two full mock exams. The external independent mock links on the Practice page are not endorsed or fully audited. No recalled exam content is used. See `site/sources.html` for source notes, licensing treatment and implementation-version cautions.

The design uses no telemetry, trackers or third-party APIs. Preferences, reading position, bookmarks and quiz attempts are local only. The public font CDN is the only normal remote asset request; source links open externally only when selected.
