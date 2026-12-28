---
name: create-pipeline
description: Show the master list of skills for a project (order, status, skill file location, latest version), let the user agree the sequence (reorder, defer, skip), ask "is it good to execute?", then run the skills one at a time and record each result. Use when the user asks for the pipeline, the master list or tracker of skills, "what is next", or to run the skills in sequence. Generic for any project. Version 1.4 (29 Dec 2026). Every change also writes an HTML view of the tracker.
---

# create-pipeline (v1.4)

Why it exists: a project runs about thirty skills in a chain, some of them more than once, with manual steps between them
(sending queries, sign-off, waiting for answers). Skills get new versions while a project is under way. This skill keeps
one master list, so the user always sees what has run, with which version, what is next, and what needs a re-run.

It does **not** do the work of the skills. It shows, asks, calls one skill at a time, and records the result.

## What it uses

| File | Purpose |
|---|---|
| `registry/skills-registry.json` | Generic master list: step id, phase, title, kind (skill or manual), skill, folder relative to the skills root, dependencies, done-check, repeatable. No project data. |
| `<project>/Docs/Pipeline/pipeline-state.json` | Per-project status, version each step ran with, dates, evidence, the agreed plan. The only file this skill changes by hand-off. |
| `<project>/Docs/Pipeline/<PREFIX>_Skill-Pipeline-Tracker.xlsx`, `.md` and `.html` | The tracker the user reads. Rewritten after every change. The html is the readable view (phases, status colours, sequence, needs, done-check): always produced, never on request; point the user to it whenever you show the list. |
| `scripts/pipeline.py` | The commands below. Needs Python 3 and `openpyxl`. |

The **skills root** is the folder that holds this skill (for example `Project-Skills`). Skill locations in the tracker are
absolute paths of each `SKILL.md`; the latest version is read from each skill's `CHANGELOG.md` and the head of `SKILL.md`.

## Workflow

### 1. Show the master list (default)
Find the project's `pipeline-state.json` (ask for the folder if none). If it does not exist, ask for the project name and run
`python scripts/pipeline.py init --state <path> --project <NAME>`.
Then run `python scripts/pipeline.py show --state <path>` and show the table. Point out in one line each: steps with
**Re-run advised** (a newer skill version exists than the one the step ran with), steps **Waiting on others**, and the next
open step.

### 2. Ask for the sequence
Ask, in one message, and wait:
- the order the user wants (default: the order shown), by step ids;
- which steps to **defer** (kept in the list, left out of this run);
- which to **skip** as not applicable, with a reason;
- whether to re-run any step flagged "Re-run advised".

Apply with `scripts/pipeline.py plan --state <path> --order S06,S07,... --defer ... --skip ... --reason "..."`.
Show the plan and every WARNING (a step placed before one it needs). Warnings are advice: the user decides.

### 3. Ask: "Is it good to be executed?"
Show the agreed sequence and ask exactly that. Only on a clear yes run `pipeline.py confirm`. Anything else: return to step 2.
Nothing runs before this answer.

### 4. Run one step at a time
For the next step (`pipeline.py next`):
1. Say which step it is, which skill and version, and its done-check.
2. `pipeline.py start <ID>`.
3. **Skill step:** invoke the skill with the Skill tool by its name. If it is not installed as a skill, read the `SKILL.md`
   at the path shown and follow it. Skills keep their own rules (their questions, "go ahead" gates, views first): follow them.
   **Manual step:** tell the user what has to happen; ask them to confirm when it has.
   **Waiting on someone:** `pipeline.py wait <ID> --note "..."` and move to the next step that does not need it.
4. Run the done-check of the step (for example the skill's `verify.py` reports PASS, `check_links.py` reports 0 broken).
5. Show the result and ask the user to confirm it is done.
6. Only after that confirmation: `pipeline.py done <ID> --evidence "<the check result>"` (add `--final` for a repeatable
   step that is now complete; a repeatable step otherwise stays In progress and counts its runs).
7. **Pause.** Show the updated list and ask: continue with the next step, defer it, or stop.

### 5. Close
When the plan is empty or the user stops, show the list, name the next open step, and say where the xlsx, md and html are.

## Documents site (step S50): deploy as you go
S50 sets up `SOW-HTML/`, `StartStopScript/` and `site-menu.json` (the left menu of the landing page, written by `publish-releases-site` v1.4) at the start, right after S38. From then on, **every step that
makes or changes a document (FRD, wireframes, HLD, structure, estimate, HF screens ...) ends with a redeploy**: run
`StartStopScript\start-vercel.bat rebuild`, check it reports the site live and password-protected, and record the URL in the step's
evidence. Add an item to `site-menu.json` when a step makes a new kind of document. The site must show the sets listed in `publish-releases-site` ("What every project's site must show": customer testing, LLD, modules, reports, project structure, pipeline status, FRD, HLD, releases, API pages, mockups, system design); a set with no files yet is left out by itself.

**Audience check (at S50, before the first deploy).** Ask the owner, set by set, whether the customer may see it. Items marked `internal` in `site-menu.json` (Estimation and Reports by default: cost papers, comparisons with another team's code) are not published until the owner says yes and `approved` is set to `true`; the rebuild lists what was left out and why. Record the answers in the step's evidence. Re-ask when a new kind of internal paper is added. A page that holds a key or a private key stops the rebuild (nothing is deployed). The deploy is outward-facing: ask the owner
once, at S50, for a standing go-ahead for this site; without it, ask at each step. Never put the token or password in a file the site serves.

## When to call the stack check (added v1.4)

`create-epic-lld/scripts/check_stack.py` (under the skills root; use the full path) proves that the libraries and database set-up of the HLD are used. It reads `<project>/docs/foundation/stack-map.json`. Call it at these steps without being asked; its result is part of the done-check and of the evidence recorded with `pipeline.py done`.

| Step | When | Call | On FAIL |
|---|---|---|---|
| S04, S14 project structure | after the HLD exists: write or check the stack map; after scaffolding | `--files <source folder> --manifests` | install and set up what is missing before S14 is Done |
| S18 epic LLD | after pass 2, per epic | `--files <pseudo-code folder> --lld <LLD md>` | fix the pseudo-code or the LLD |
| S28 sprint PRD | after the pseudo-code copy, before the sprint files | `--files <pseudo-code folder> --lld <LLD md>` | back to S18 for that epic |
| S29 develop | closing task of every sprint | `--files <source folder> --manifests` | a failure in a file of the sprint keeps it open; older ones are logged as defects |
| release gate | the sprint that closes a release | `--files <source folder> --manifests` | no-go unless the owner accepts it in writing |

`--root <project root>` is given in every call. `scripts/test_check_stack.py` is run only after a change to the check itself. A project without a stack map gets one at the next of these steps; it is never skipped silently: write `STACK: NOT CHECKED` in the evidence.

## Rules

1. **Done is proven, then confirmed.** Never mark a step Done on the skill's say-so alone. Record the check result as evidence
   and get the user's confirmation. If the check fails, leave the step In progress and say why.
2. **One skill at a time, pause after each.** Never chain two skills without the user's reply.
3. **The user owns the order.** Warn about dependencies; do not refuse or reorder silently.
4. **Version honesty.** The version recorded is the one the skill had when it ran. A newer version shows as "Re-run advised"; the
   user decides whether to re-run, or confirms that a later step already covers it (`covered`). Do not change a recorded version afterwards.
5. **No guessing history.** For work done before the tracker existed, record only what the files show (version, date, result) and
   say in the note what is uncertain.
6. **Manual steps stay in the list** (sending to the customer, sign-off, waiting for answers) so the order is complete.
7. **The tracker files are output.** Change status only through `pipeline.py`; a hand edit is overwritten at the next export.
8. **Keep this skill client-agnostic.** No customer, project path or data in the registry, scripts or this file.

**A step is not Done while part of it is deferred (added 28 Dec 2026).** If the done-check names a thing that was not made (for example "Storybook deferred"), the step stays open or is marked Deferred, with the step or person who will finish it written in the note. A note inside a Done step is not read again.

## Commands

```
python scripts/pipeline.py init    --state S --project NAME [--skills-root DIR] [--outputs-prefix NAME]
python scripts/pipeline.py show    --state S [--all]
python scripts/pipeline.py plan    --state S [--order IDS] [--defer IDS] [--skip IDS --reason TEXT]
python scripts/pipeline.py confirm --state S
python scripts/pipeline.py next    --state S
python scripts/pipeline.py start|wait|defer|reopen --state S ID [--note TEXT]
python scripts/pipeline.py skip    --state S ID --reason TEXT
python scripts/pipeline.py covered --state S ID --by Sxx --version X --evidence TEXT   # a later step did the re-run work
python scripts/pipeline.py done    --state S ID --evidence TEXT [--used-version X] [--note TEXT] [--final]
python scripts/pipeline.py refresh --state S        # re-read every skill's latest version
python scripts/pipeline.py export  --state S
```

## Delivery status page
`init` writes `docs/Pipeline/delivery-status.json`, so `DELIVERY-STATUS.md` and `.html` (skill `create-delivery-status`) are built at once and after every tracker change. The sprint skills (`prd-from-lld`, `dev-from-lld`) build the page again after every task, sprint close and release gate, **and after every push**. Its story tables carry a **Code on GitHub (Yes/No)** column read from git, so code commit messages name the story (`US-...`) or the sub-task (`ST-...`).

## Adding or changing a step
Edit `registry/skills-registry.json` (new id, never reuse one; set `needs`, `done_check`, `repeatable`). A skill that is not
in the registry is not in the list. Keep the same skill in several rows when it runs more than once (for example Phase A and
Phase B of the mock-ups).
