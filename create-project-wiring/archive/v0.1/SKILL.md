---
name: create-project-wiring
description: Placeholder. Wire a project so a Claude Code session follows the skills: CLAUDE.md, project commands (/prd, /dev, /test, /merge-fix) that point to the skills, and the one-command quality gate. The workflow, inputs, outputs and checks are not defined yet. Do not run for real work until it is defined. Version 0.1 (9 Dec 2026).
---

# create-project-wiring (v0.1, placeholder)

Registered as step S41 in the master list (`create-pipeline/registry`). It exists so the step can be planned, deferred or skipped
like any other step, and so the gap is visible.

## Why it is needed
IPL has .claude/commands (dev, prd, test). FDAPI has source-code/CLAUDE.md, Makefile with make check, and structure.profile.json.

## If you are asked to run it now
1. Say that this skill is a placeholder (v0.1) with no workflow yet.
2. Do not invent the output. Ask the user whether to (a) defer or skip step S41, or (b) define the skill now.
3. If the user wants to define it, work through "To be defined", write the workflow here, and raise the version to 1.0 (also in CHANGELOG.md).

## Already covered by create-project-structure v1.5
`init_structure.py --scaffold-root` makes the root `Makefile` (`make check`), `scripts/check.sh`, a `CLAUDE.md` template, `.env.example` and `.dockerignore`. This skill will add what that does not: the project commands (/prd, /dev, /test, /merge-fix), filling in `CLAUDE.md`, and a check that the wiring points to existing skill files.

## To be defined
- CLAUDE.md template (service map, gate command, rules, contract files)
- Command files per skill and where the skills root is
- The gate command and what it runs
- A check that the wiring still points to existing skill files
- Purpose and scope
- Inputs and outputs (HTML and Markdown together)
- Done-check for the tracker
- Rules (client-agnostic)
- The documents site: `StartStopScripts/` and `site-manifest.json` come from `publish-releases-site` v1.1 (`init_startstop.py`); the wiring should call it and list the deploy command in CLAUDE.md (note added 12 Dec 2026; the skill stays a placeholder)
