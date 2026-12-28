# Changelog

## 1.5 - 2026-12-27

- `publish_sections.py`: `skip` accepts patterns (fnmatch); automatic `/<to>` redirects to each section's entry page in `vercel.json`.

## 1.4 - 2026-12-17

- Generic left-menu landing page: `templates/StartStopScripts/build/publish_sections.py` + `templates/site-menu.default.json`. `init_startstop.py` writes `site-menu.json` (replaces `site-sections.json`); `rebuild_site.py` runs `build_documents_site.py` then `publish_sections.py`. `sync-site.py`, `site-sections.default.json` and the card-style `site/index.html` are kept in `archive/v1.3/`.
- Three modes per menu item (site, files, link); Markdown without an HTML twin is rendered; keys, `.env`, pseudo-code and source are never copied; a key shape in any copied page fails the run.
- `audience: internal` items (Estimation and Reports by default) are not published until `approved: true`.
- Existing sites: run `init_startstop.py --force` to move to the new page (overwrites everything it writes: the scripts, the landing page, `site-menu.json` and `site-manifest.json`, so keep a copy of your edits to those two; it never touches the documents), then edit `site-menu.json`.

## 1.3 - 2026-12-17

- New section in `SKILL.md`: what every project's site must show (customer testing, LLD, modules, reports, project structure, pipeline status, plus the FRD, HLD, releases, API pages, mockups and system design), the landing page with a left menu and a right panel of links, and four publish rules (stop on a secret, copies only, audience check for internal papers, size limit).

## 1.2.1 - 2026-12-15

- Fix: the rebuild is now `build/rebuild_site.py` (Python only). The `.bat` no longer calls `bash`, which failed on machines where `bash` on PATH is not Git Bash (path with backslashes not found).

## 1.2 - 2026-12-15

- Documents site is set up at the start of a project (pipeline step S50). `init_startstop.py` also writes the site base files (`templates/site`: password gate, vercel.json, ignore files, landing page) and `site-sections.json`; the scripts folder is `StartStopScript` (option `--folder`). New `build/sync-site.py` copies each finished document set (FRD, HLD, structure, system guide, HF screens, estimation, openapi) into the site and adds its card once; `rebuild-site.sh` runs it before the delivery build.
## 1.1 - 2026-12-12
- New mode: documents site. `scripts/build_documents_site.py` builds a landing page with menus from a manifest, copies and renders the listed documents and checks every link.
- `references/site-manifest.default.json`: generic default sections (indexes, rules for the build, traceability and plan, modules). Includes the secure coding baseline, the coding and documentation standard and the HLD.
- `scripts/init_startstop.py` and `templates/StartStopScripts/`: start, pause, menu, README, rebuild script and paused page for a Vercel-hosted site; placeholders filled at set-up; CRLF kept for the `.bat` files.
- No project or client names inside the skill. The release-site mode (`build_releases_site.py`) is unchanged. v1.0 `SKILL.md` is in `archive/v1.0/`.

## 1.0
- Releases site: release plans, sprint papers, test-result summaries and UX pictures.
