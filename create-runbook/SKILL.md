---
name: create-runbook
description: Placeholder. Create the runbooks of a project: run locally, deploy, operate, back up, recover, and rotate secrets. The workflow, inputs, outputs and checks are not defined yet. Do not run for real work until it is defined. Version 0.1 (9 Dec 2026).
---

# create-runbook (v0.1, placeholder)

Registered as step S45 in the master list (`create-pipeline/registry`). It exists so the step can be planned, deferred or skipped
like any other step, and so the gap is visible.

## Why it is needed
FDAPI has docs/runbook (RUN-LOCAL, DEPLOY-ADMIN). IPL has INSTALL-LOCALHOST.md and run-local.bat.

## If you are asked to run it now
1. Say that this skill is a placeholder (v0.1) with no workflow yet.
2. Do not invent the output. Ask the user whether to (a) defer or skip step S45, or (b) define the skill now.
3. If the user wants to define it, work through "To be defined", write the workflow here, and raise the version to 1.0 (also in CHANGELOG.md).

## To be defined
- One runbook per task, written as steps that can be followed cold
- Verification line after each runbook
- Link from the master index and the release notes
- Purpose and scope
- Inputs and outputs (HTML and Markdown together)
- Done-check for the tracker
- Rules (client-agnostic)
