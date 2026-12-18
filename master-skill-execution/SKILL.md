---
name: master-skill-execution
description: Master skill for running the project skills in a controlled way. Asks whether ALL skills or only SOME are to run (for example defer estimation, commercials or high-fidelity), shows the impact of the choice (steps that lose an input, steps placed before one they need, placeholder skills, re-run advice, safeguards for skills that run more than once), waits for the user's confirmation, then writes a skill-execution run file in Markdown plus an HTML twin that records which skills run and in which sequence. Does not run the skills itself; hands the agreed sequence to create-pipeline. Use when the user asks to plan, scope, defer, or sequence a run of skills, or says "master list", "execution run", "which skills to run". Generic for any project. Version 1.2 (9 Dec 2026).
---

# master-skill-execution (v1.2)

Why it exists: a project has about 49 steps (skills and manual gates). Not every project needs all of them in every run
(for example commercials may wait, high-fidelity may come later). This skill makes the choice explicit, shows what the
choice breaks, and keeps a dated record of every run plan.

It plans and records. It does **not** run a skill. Running is done one step at a time through `create-pipeline`,
after the user's go-ahead.

## Files

| File | Purpose |
|---|---|
| `../create-pipeline/registry/skills-registry.json` | The master list (single source: step ids, phases, needs, done-checks, repeatable). |
| `scripts/master_run.py` | `list`, `impact`, `write`. Python 3, no other packages. |
| `<project>/Docs/Pipeline/runs/RUN-NNN_<date>.md` and `.html` | The run file. The `.html` is always made with the `.md`. |
| `<project>/Docs/Pipeline/pipeline-state.json` | Optional input (`--state`): steps already Done are not repeated; re-run advice is shown. |

## Workflow

### 0. Preflight (read-only)
Run `python scripts/master_run.py preflight --project-dir <project> [--scan-refs]`. It checks that the docs folder is spelled `docs`
(lowercase), that git tracks it under one spelling, that no sibling copy such as `docs_new` exists, and (with `--scan-refs`) that
code and tools do not mix `Docs/` and `docs/`. It changes nothing. A mismatch matters on Linux, in CI and in containers, where
the two spellings are different folders. Report the result; the user decides what to do. Never delete or rename on this skill's own initiative.

### 1. Show the master list
Run `python scripts/master_run.py list [--state <pipeline-state.json>]` and show it by phase, with the status of each step
if a state file exists.

### 2. Ask the scope, in one message, and wait
- **What does the project deliver?** Any of `ui` (screens), `api`, `sdk`. Steps tagged for a kind it does not deliver are left out as not applicable (for example an API and SDK platform whose front end comes later has no wireframe or high-fidelity steps), and steps that need them treat the need as met.
- **Which modules or epics** do the repeated steps cover this time? (written into the run file as a step-by-module grid)
- **All skills, or some?**
- If some: by phase letter (A to G, U), by step id, or "all except ...".
- Which steps to **defer** (kept in the list, left out of this run), which to **skip** (not applicable, with a reason).
- Is there a different order wanted? (default: the registry order)
- Purpose of this run, in one line (optional).

### 3. Show the impact before anything is written
Run `python scripts/master_run.py impact --include ... --defer ... --skip ... [--order ...] [--profile ui,api,sdk] [--modules ...] [--state ...]`.
Present it in plain words, most serious first:
- **High:** a step in the run needs a step that is left out and not Done, a step is placed before one it needs, or a step uses a placeholder skill (version 0.x).
- **Medium:** what is affected downstream by each deferred or skipped step; Done steps with a newer skill version (re-run advised).
- **Low / Info:** left-out steps that affect nothing, and steps outside the scope that stay Not started.
- **Provisional work:** steps that run while a step they need is left out. The run file lists them with a re-check trigger (for example "re-check when the baseline sign-off closes").
- **Placeholder skills (version 0.x):** shown once, as one line.
- **Repeated skills:** the steps whose skill runs more than once or that repeat per IA, story or sprint; the safeguards in the next section apply.

Impact is advice. The user decides. Never reorder or drop a step silently.

### 4. Ask: "Is it good to be executed?"
Show the sequence and the impact summary and ask exactly that. Only a clear yes moves on. Anything else returns to step 2.
Nothing is written before this answer.

### 5. Write the run file
Run `python scripts/master_run.py write --project <NAME> --out-dir <project>/Docs/Pipeline/runs --include ... --defer ... --skip ... [--profile ...] [--modules ...] --reason "..." --confirmed-by "<user, date>" [--order ...] [--state ...] [--purpose ...]`.
It makes `RUN-NNN_<date>.md` and `RUN-NNN_<date>.html` (numbered one higher than the last run). Report both paths.
A new scope is a new run file; an old one is never overwritten.

### 5a. Status view (after every step, and on request)
Run `python scripts/master_run.py status --state <project>/docs/Pipeline/pipeline-state.json --runs-dir <project>/docs/Pipeline/runs --out-dir <project>/docs/Pipeline --project <NAME>`.
It writes `PIPELINE-STATUS.md` and `PIPELINE-STATUS.html`: every step with its skill, version, status and one column per run, with a tick for each step done, a marker for in progress, planned, deferred and not applicable, the next step highlighted, and placeholder skills tagged. Refresh it after each step and show the user the path.

### 6. Hand off
Give the `create-pipeline plan` command printed at the end of the run file (section 7). Offer to apply it. Running the
first step needs a separate go-ahead from the user.

## Safeguards for skills that run more than once
Written into every run file for the repeated steps, to be filled in before each of those steps starts:
1. **Scope:** which IA, epic, story or module, and which inputs.
2. **Mode:** new, or update of an existing output (change only what the new inputs affect).
3. **Must not change:** the signed-off artifacts (for example the baseline FRD and HLD).
4. **Snapshot:** copy the previous output to an archive folder, or tag it in git, first.
5. **Version:** compare the skill version with the one the earlier run used.
6. **Done:** run the done-check, show a diff, record the evidence, and get the user's confirmation.

Known repeated skills: create-project-structure (design, then scaffold), frd-from-transcript-v2 (FRD, wireframe re-render,
final Word FRD), create-high-fidelity-mockups (Phase A and B per IA), and the build loop (per story, sprint and module).

## Rules
1. **Ask before writing.** No run file without the scope answer and the "good to be executed" yes.
2. **Impact first, always,** even when the user picks "all".
3. **One run file per decision,** numbered, dated, never overwritten. Markdown and HTML always together.
4. **Do not run skills here.** This skill plans and records; `create-pipeline` runs.
5. **Placeholders are flagged,** not run (a skill at version 0.x, for example `create-system-design` v0.1).
6. **Read-only on the project.** Preflight and impact never change project files; only the run file is written.
7. **Two-pass and covered steps are kept visible:** the run log has one row per pass (for example LLD pass 1 and pass 2) and the run file lists steps the tracker shows as covered by a later step.
8. **Client-agnostic.** No customer or project data in this skill; project data goes in the run file only.
