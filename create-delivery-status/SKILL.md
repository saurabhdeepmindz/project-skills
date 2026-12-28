---
name: create-delivery-status
description: Create and keep up to date DELIVERY-STATUS.md and .html for a project - pipeline steps done and open, one row per epic (stories, LLD, pseudo-code, sub-tasks, test cases), and once code is built the modules, releases and user stories built and pending. Run after every pipeline step and every sprint close. Client-agnostic; one script.
---

# create-delivery-status (v1.6)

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
1. **Totals** - modules, stories built and pending, releases and sprints (closed sprints only), pace and estimate, planning totals.
2. **Running now** - the open sprint (has `TASKS.md`, not marked closed in the release note), its next open task and story, and each story of the sprint with tasks done and status. A sprint with no planned story (a defect sprint, e.g. S17.5) shows its open tasks and the defects of `docs/defects/DEFECT-REGISTER.csv` with `Fix sprint` equal to it, plus open defects with no sprint.
3. **Modules (build order)** - per module: stories, built, pending, done %, releases used, next story.
4. **Release, sprint and user story map** - one collapsible block per release: sprint, story, name, kind, status. Release notes win over the release plan.
5. **User stories still to build** - by module, with release, sprint and status.
6. **Planning documents per epic**, 7. **Pipeline steps**, 8. **Project documents** (latest activity).

**Code on GitHub (Yes/No)** is a column of the story tables (running now, release map, stories to build), with a total of built stories that are on GitHub. It is read from git, never typed: Yes when every code commit that names the story (`US-...` or `ST-...` in the message) is on the upstream branch and no code file tagged `@story` for it is uncommitted; for a story that no commit names, its tagged files must match the upstream branch. A skeleton (`@status pseudo`) is not written code. Not written, still a skeleton, not committed or not pushed gives No; outside a git repository the column shows a dash. The script makes no network call, so it shows the state as of the last push or fetch. So: commit messages of code name the story or the sub-task, and **after every push the page is built again, committed and pushed**.

Story statuses: Done (sprint closed), Running, Built, sprint not closed, In sprint, waiting, Planned, Not in the plan.

The mapping needs: `docs/releases/RELEASE-PLAN-v*.md` (`### Sn (release Rn)` headings with story rows), the scope table of each `RELEASE.md` (`| Sn | ... | status |`), and `sprints/Sn/TASKS.md` (`- [x] Task n:` with a `Story / criterion:` line).

The module build order comes from `--order`; without it the modules are alphabetical.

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
