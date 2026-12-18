---
name: create-pipeline
description: Show the master list of skills for a project (order, status, skill file location, latest version), let the user agree the sequence (reorder, defer, skip), ask "is it good to execute?", then run the skills one at a time and record each result. Use when the user asks for the pipeline, the master list or tracker of skills, "what is next", or to run the skills in sequence. Generic for any project. Version 1.0 (5 Dec 2026).
---

# create-pipeline (v1.0)

Why it exists: a project runs about thirty skills in a chain, some of them more than once, with manual steps between them
(sending queries, sign-off, waiting for answers). Skills get new versions while a project is under way. This skill keeps
one master list, so the user always sees what has run, with which version, what is next, and what needs a re-run.

It does **not** do the work of the skills. It shows, asks, calls one skill at a time, and records the result.

## What it uses

| File | Purpose |
|---|---|
| `registry/skills-registry.json` | Generic master list: step id, phase, title, kind (skill or manual), skill, folder relative to the skills root, dependencies, done-check, repeatable. No project data. |
| `<project>/Docs/Pipeline/pipeline-state.json` | Per-project status, version each step ran with, dates, evidence, the agreed plan. The only file this skill changes by hand-off. |
| `<project>/Docs/Pipeline/<PREFIX>_Skill-Pipeline-Tracker.xlsx` and `.md` | The tracker the user reads. Rewritten after every change. |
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
When the plan is empty or the user stops, show the list, name the next open step, and say where the xlsx and md are.

## Rules

1. **Done is proven, then confirmed.** Never mark a step Done on the skill's say-so alone. Record the check result as evidence
   and get the user's confirmation. If the check fails, leave the step In progress and say why.
2. **One skill at a time, pause after each.** Never chain two skills without the user's reply.
3. **The user owns the order.** Warn about dependencies; do not refuse or reorder silently.
4. **Version honesty.** The version recorded is the one the skill had when it ran. A newer version shows as "Re-run advised"; the
   user decides whether to re-run. Do not change a recorded version afterwards.
5. **No guessing history.** For work done before the tracker existed, record only what the files show (version, date, result) and
   say in the note what is uncertain.
6. **Manual steps stay in the list** (sending to the customer, sign-off, waiting for answers) so the order is complete.
7. **The tracker files are output.** Change status only through `pipeline.py`; a hand edit is overwritten at the next export.
8. **Keep this skill client-agnostic.** No customer, project path or data in the registry, scripts or this file.

## Commands

```
python scripts/pipeline.py init    --state S --project NAME [--skills-root DIR] [--outputs-prefix NAME]
python scripts/pipeline.py show    --state S [--all]
python scripts/pipeline.py plan    --state S [--order IDS] [--defer IDS] [--skip IDS --reason TEXT]
python scripts/pipeline.py confirm --state S
python scripts/pipeline.py next    --state S
python scripts/pipeline.py start|wait|defer|reopen --state S ID [--note TEXT]
python scripts/pipeline.py skip    --state S ID --reason TEXT
python scripts/pipeline.py done    --state S ID --evidence TEXT [--used-version X] [--note TEXT] [--final]
python scripts/pipeline.py refresh --state S        # re-read every skill's latest version
python scripts/pipeline.py export  --state S
```

## Adding or changing a step
Edit `registry/skills-registry.json` (new id, never reuse one; set `needs`, `done_check`, `repeatable`). A skill that is not
in the registry is not in the list. Keep the same skill in several rows when it runs more than once (for example Phase A and
Phase B of the mock-ups).
