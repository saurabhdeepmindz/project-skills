---
name: manage-change-requests
description: Placeholder. Keep the change-request registers: customer change requests and internal changes (design differences from the HLD), with impact on epics, stories, LLD, tests and estimate. The workflow, inputs, outputs and checks are not defined yet. Do not run for real work until it is defined. Version 0.1 (9 Dec 2026).
---

# manage-change-requests (v0.1, placeholder)

Registered as step S48 in the master list (`create-pipeline/registry`). It exists so the step can be planned, deferred or skipped
like any other step, and so the gap is visible.

## Why it is needed
Both projects have docs/change-requests. IPL has INTERNAL-CHANGE-REGISTER; maintain-rtm has a CR-baseline column.

## If you are asked to run it now
1. Say that this skill is a placeholder (v0.1) with no workflow yet.
2. Do not invent the output. Ask the user whether to (a) defer or skip step S48, or (b) define the skill now.
3. If the user wants to define it, work through "To be defined", write the workflow here, and raise the version to 1.0 (also in CHANGELOG.md).

## To be defined
- CR ID, status, impact, estimate effect, approval
- Baseline handling in the RTM
- When a CR re-opens a signed-off step
- Purpose and scope
- Inputs and outputs (HTML and Markdown together)
- Done-check for the tracker
- Rules (client-agnostic)
