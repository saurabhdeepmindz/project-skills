---
name: create-status-report
description: Placeholder. Create the project status report: work done, defects, root causes, prevention, ticks, next to-do. On demand, repeated per period or release. The workflow, inputs, outputs and checks are not defined yet. Do not run for real work until it is defined. Version 0.1 (9 Dec 2026).
---

# create-status-report (v0.1, placeholder)

Registered as step S46 in the master list (`create-pipeline/registry`). It exists so the step can be planned, deferred or skipped
like any other step, and so the gap is visible.

## Why it is needed
IPL has docs/reports/status/PROJECT-STATUS-REPORT-2026-12-01. FDAPI has docs/reports/status. Defect trend and security reports come from analyse-defect-trends.

## If you are asked to run it now
1. Say that this skill is a placeholder (v0.1) with no workflow yet.
2. Do not invent the output. Ask the user whether to (a) defer or skip step S46, or (b) define the skill now.
3. If the user wants to define it, work through "To be defined", write the workflow here, and raise the version to 1.0 (also in CHANGELOG.md).

## To be defined
- Sources: tracker, RTM, defect register, release files
- Audience: customer or internal
- Format: md and html together
- Purpose and scope
- Inputs and outputs (HTML and Markdown together)
- Done-check for the tracker
- Rules (client-agnostic)
