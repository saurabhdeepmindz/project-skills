---
name: publish-releases-site
description: Publish a project's documents as a password-protected static site, in two modes. (1) Documents site: a landing page with menus for the baseline, coding standard, HLD, epics, stories, designs, sub-tasks, test cases, traceability, plan and to-do, built from a site manifest, plus ready StartStopScripts to deploy it. (2) Releases: release plans, sprint PRD and tasks, test-result summaries and UX comparison pictures. Rebuilt after every sprint or document change.
---

# publish-releases-site (v1.4)

Why: the release papers and test results live in the documents project (`docs/releases/R<n>/sprints/S<nn>/`), which is not a website. The team needs to read them, with the pictures, without opening folders.

## Run
```
python -I <skills>/publish-releases-site/scripts/build_releases_site.py --docs <project>/docs/releases --out <site>/Releases --render-md <skills>/create-epic-lld/scripts/render_md.py
```
Then add `Releases/index.html` to the site's main menu once, and deploy the site as usual. The output folder is rebuilt from scratch each time.

## What is published
- A page per release (`RELEASE.md`), per sprint (`PRD.md`, `TASKS.md`, `WALKTHROUGH.md`) and per test summary or report (`*.md` under `test-results/`), each with the usual left menu.
- A **UX pictures** page per sprint that ran the pixel comparison (`check-hf-fidelity`): for every screen the design, the application and the difference, with the result line.
- An index of all releases with scope, sprints, links to the UX pictures and the go / no-go line.

## What is not published (kept in the project folder)
Raw logs, JSON and XML reports, traces, videos and the journey screenshots (hundreds of MB). The index page says how many files and how large. Add `--with-images <glob>` to publish more pictures on purpose.

## Rules
1. The site is behind the same password as the other pages; never publish customer secrets or personal data in test results.
2. Run it at the end of every sprint and release gate (`dev-from-lld`, `prd-from-lld`), and before a customer UAT week.
3. Links between papers written as `.md` are rewritten to the published `.html` pages; a link to a folder is not followed.

## Mode 2: documents site (v1.1)
Why: the documents of a project (foundation, standards, epics, stories, designs, tests, traceability, plan) must be readable in a browser by the team and the customer, with one landing page of menus.

Set up once per project, at the START of the project (pipeline step S50), not at the end:
```
python -I <skills>/publish-releases-site/scripts/init_startstop.py --project <root> --name <vercel project> --scope <vercel team scope> --site-dir <site folder> --label "<site label>" --provider "<provider> presales"
```
It writes the site folder base (`middleware.js` password gate, `vercel.json`, `.vercelignore`, `.gitignore`, `package.json`, landing `index.html`), `site-menu.json` (the left menu of the landing page and what each item shows: which `docs/` folders are copied, how they are listed, which items are internal), and `StartStopScript/` (singular, default; `--folder` to change) (start, pause, menu, README, `build/rebuild_site.py`, `build/publish_sections.py`, paused page) and `site-manifest.json` from `references/site-manifest.default.json`. Edit the manifest: product name, client, output folder, HLD link, and the card texts.

Run after any document change:
```
StartStopScripts\start-vercel.bat rebuild      (rebuild the Delivery folder, then deploy)
python StartStopScript/build/rebuild_site.py     (rebuild only; prints the link-check result; no bash needed)
```
`scripts/build_documents_site.py` does the work: it copies the listed folders, renders the listed Markdown files with the left menu, writes the landing page from the manifest's sections, adds the card to the main site page once, and checks every link (the exit code is 1 when a link is broken).

### Menus that every project's landing page carries (in the default manifest)
- **Indexes:** epics, user stories, low-level designs, sub-tasks, test cases.
- **Rules for the build:** secure coding baseline, coding and documentation standard, high-level design.
- **Traceability and plan:** RTM master, integration matrix and gaps, module checklist and completion plan, standby sprint plans, web probes, UX inventory, master to-do, master index.
- **Modules** table. A card whose target file does not exist yet is left out, so a young project shows only what it has.
When a skill creates a new kind of project document, add its card to the default manifest and to the project's manifest.

### Rules for this mode
1. The deploy is outward-facing: it needs the owner's go-ahead each time. The scripts read `VERCEL_TOKEN` from `.env` and never print it; the site password is never written in a script, a log or a document.
2. No secret, `.env` file or log goes into the site folder; keep `.env`, `StartStopScripts/` and `logs/` out of the deployment (`.vercelignore`).
3. Keep CRLF line endings in the `.bat` files.
4. The documents site is a copy: edit the project documents, never the copies under the site folder.

## What every project's site must show (v1.3, generated by `publish_sections.py` since v1.4)
Rule: the site is the reading room of the project. The menu items below are the rows of `site-menu.json` (default: `templates/site-menu.default.json`); `build/publish_sections.py` copies the sets, renders Markdown, writes the landing page and fails on a secret. Every document set below is on it, each as a menu item, and is refreshed after every release and at each document change. A set with no files yet is left out, not shown empty.

| Menu item | Source (project `docs/`) | What is published | What is NOT published |
|---|---|---|---|
| Feature list (FRD) | `FRD/` | the FRD site, workflows, wireframes | build sources, master JSON, status notes |
| High-level design (HLD) and annexes | `HLD/` | the HLD and its annexes | |
| Releases | `releases/` | release notes, sprint papers, test summaries (`build_releases_site.py`) | logs, traces, videos, raw reports |
| API documentation | `openapi/` | the Swagger pages of every API | |
| Mockups and system design | `HF-Mockups/`, `system-design/` | clickable screens, style guide | |
| **Customer testing** | `customer-testing/` | the testing steps, the checklist workbooks (with the API address and body of every step), the test helper, the test reports and results | the folder of test keys, any `.env`, anything that looks like a key |
| **LLD** | `Epics/_work/*/LLD-*.html` (or `.md`) | one low-level design per epic | stories, sub-task JSON, test-case JSON, the working briefs |
| **Modules** | `modules/` | module home pages, epics, stories, sub-tasks, test cases, traceability, coverage (HTML and rendered Markdown) | pseudo-code and source (`.py`, `.ts`, `.tsx`), JSON, CSV |
| **Reports** | `reports/` | gap analysis, recommendations, picture checks, defect trends, security defect reports | |
| **Project structure** | `ProjectStructure/` | the folder layout, layers and rules | |
| **Pipeline status** | `Pipeline/` | built, partly built and pending epics | |
| Runbooks, privacy papers | `runbook/`, `privacy/` | add when the customer asks for them | |

### Landing page (menu on the left, links on the right)
- One page with a **left menu** (one item per row of the table, grouped under two headings) and a **right panel**. Choosing a menu item fills the right panel with the title, a one-line description and the **links** of that set, grouped by folder; a set with more than 12 links gets a filter box. The address carries the chosen item (`#customer-testing`), so a link to one set can be shared.
- The menu is **generated** from `site-menu.json` and the copied folders at every `start-vercel.bat rebuild`; never edit the landing page by hand. An item whose source is missing is left out; an item marked `"audience": "internal"` stays out until `"approved": true` (the owner's decision at S50). Page titles come from the first heading of each page.
- Markdown files that have no HTML twin are rendered to HTML in the copy, and links to `.md` files are rewritten to `.html`.

### Rules for this part
1. **Stop on a secret.** `publish_sections.py` scans every copied page for API-key shapes and private-key blocks and fails when it finds one (the rebuild fails, nothing is deployed). Folders of keys, `.env` files and Word copies of pages that already exist as HTML are never copied.
2. **Copies only.** The copied folders are generated; keep them out of version control (`.gitignore`) and out of review. Edit the documents under `docs/`.
3. **Check the audience before the first publish** of a set that is internal in kind (comparisons with another team's code, cost or estimation papers). The default `site-menu.json` marks Estimation and Reports `internal`; they are not published until the owner says yes and `approved` is set to `true`. The rebuild prints what was left out and why.
4. **Size.** A deployment must stay well below the host's upload limit (about 100 MB, 15,000 files on the free plan): publish HTML and rendered Markdown only, no images of test runs.
5. The deploy is outward-facing and needs the owner's go-ahead each time (see "Rules for this mode").

## Version history
| Version | Date | Change |
|---|---|---|
| 1.0 | Dec 2026 | Releases site (`build_releases_site.py`) |
| 1.4 | 17 Dec 2026 | The left-menu landing page is now generic: `templates/StartStopScripts/build/publish_sections.py` reads `site-menu.json` (written by `init_startstop.py` from `templates/site-menu.default.json`) and replaces `sync-site.py` and `site-sections.json` (kept in `archive/v1.3/`). Items marked internal wait for the owner's approval. `rebuild_site.py` runs it after `build_documents_site.py`. Sites set up with v1.2 or v1.3 keep their old page until `init_startstop.py --force` is run (it overwrites everything it writes: the scripts, the landing page, `site-menu.json` and `site-manifest.json`, so keep a copy of your edits to those two; it never touches the documents) |
| 1.3 | 17 Dec 2026 | New section "What every project's site must show": the required menu items (customer testing, LLD, modules, reports, project structure, pipeline status and the earlier ones), the left-menu and right-panel landing page, and the publish rules (stop on a secret, copies only, audience check, size) |
| 1.2.1 | 15 Dec 2026 | Fix: `start-vercel.bat rebuild` failed when the `bash` on PATH was not Git Bash; the rebuild is now `build/rebuild_site.py` (Python only) |
| 1.2 | 15 Dec 2026 | Set up at project start (S50). `init_startstop.py` also writes the site base files and `site-sections.json`; folder is `StartStopScript` (`--folder`); new `build/sync-site.py` copies each finished document set into the site and adds its card once, so every pipeline step's latest version is deployed with `start-vercel.bat rebuild` |
| 1.1 | 12 Dec 2026 | Documents-site mode: `build_documents_site.py`, manifest `references/site-manifest.default.json`, `init_startstop.py` and `templates/StartStopScripts`. v1.0 text in `archive/v1.0/` |
| 1.5 | 27 Dec 2026 | `publish_sections.py`: (1) `skip` in `site-menu.json` takes names OR patterns (`*DECISIONS*`, `ToDo*`); before, only exact names matched, so partial names let internal files through; (2) every site-mode section gets an automatic redirect `/<to>` to `/<to>/<entry>` in the site's `vercel.json` (with `trailingSlash` false a bare folder address returned 404). Existing sites: copy `templates/StartStopScripts/build/publish_sections.py` over the project's copy |
