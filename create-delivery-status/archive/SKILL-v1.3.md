---
name: create-delivery-status
description: Create and keep up to date DELIVERY-STATUS.md and .html for a project - pipeline steps done and open, one row per epic (stories, LLD, pseudo-code, sub-tasks, test cases), and once code is built the modules, releases and user stories built and pending. Run after every pipeline step and every sprint close. Client-agnostic; one script.
---

# create-delivery-status (v1.3)

Why it exists: the product owner wants one page that answers "where are we?" without reading the tracker, the run files or the
module folders. The page is generated, never hand-written, so it cannot drift from the work.

Pipeline position: runs after **every** step of `create-pipeline` (when a step is marked Done, Deferred or Waiting) and after
every sprint close in the build phase. It reads only; it writes `DELIVERY-STATUS.md` and `DELIVERY-STATUS.html`.

## Inputs (read only)
1. `docs/Pipeline/pipeline-state.json` and the skills registry (`<skills root>/create-pipeline/registry/skills-registry.json`) - step titles, phases, status, date, evidence.
2. `docs/modules/<MOD>/stories/<EPIC>-*/stories.json` - epics, stories, kinds (BE, FE, INT).
3. `docs/modules/<MOD>/lld/<EPIC>/` (LLD file, `pseudo-code/` files), `subtasks/<EPIC>/SUBTASKS-*.md` (cards `ST-...`), `testcases/<EPIC>/TRACE-*.csv` (cases, Proposed or Automated).
4. `docs/releases/R*/RELEASE.md` (optional, from the build phase) - releases, sprints and the stories built.

## How to run
```
python <skills root>/create-delivery-status/scripts/delivery_status.py --root <project root> [--order "<module codes in build order>"] [--title "<project>"] [--audience "<who reads it>"] [--date YYYY-MM-DD]
```
Output: `docs/Pipeline/DELIVERY-STATUS.md` and `.html` (change with `--out`).

## What the page holds
Sections 1 to 4 follow the delivery-status page of the earlier project (kept in the same order and wording); sections 5 and 6 are additions for the planning phase. All sections are always shown; a section with nothing to list says so.
1. **Totals** - modules (complete), stories in the plan, built and pending, releases cut, sprints built, stories per release, estimate of releases to come; then the planning totals: steps done, last step, epics, stories by kind, LLDs, pseudo-code files, sub-task documents and cards, test cases proposed and automated.
2. **Modules (build order)** - per module: stories, built, pending, done %, releases used, next story (back-end and integration stories before screens, "screens last").
3. **Releases** - release, sprints, stories built ("No release cut yet" before the build phase).
4. **User stories still to build** - grouped by module: story, name, kind.
5. **Planning documents per epic** - stories (BE / FE / INT), LLD, pseudo-code files, sub-task documents, cards, test cases, automated, built.
6. **Pipeline steps** - every step of the master list with phase, title, skill, status, date and evidence.

The module build order comes from `--order` (for example customer modules first); without it the modules are alphabetical.

## When to run it (the rule)
1. After `pipeline.py done`, `defer` or `wait` of any step, run the script, then open the HTML and read the totals line.
2. After every sprint close (release file written) and after a rebuild of any epic document.
3. Add the page to the project's document index and to the site menu if the project has one; publishing the page to a site is outward-facing and needs the user's go-ahead like any other deploy.

## Rules
1. Never edit the output by hand; change the source files and run again.
2. The evidence text of a step is shown as written in the tracker; keep it free of local paths, secrets and other clients' names (the page is for the product owner and may be shared).
3. Client-agnostic: the title comes from the state file or `--title`; no names, paths or data in the script.
4. If a source is missing (no releases yet, no test cases yet) the section is left out or shows a dash; the script never invents numbers.
5. Add the document to `docs/MASTER-INDEX.md` once.
