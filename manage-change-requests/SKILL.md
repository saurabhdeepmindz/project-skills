---
name: manage-change-requests
description: Keep the change registers of a project from one JSON file: customer change requests (CR) and internal changes (ICR), each with the baseline it differs from, effect on scope, cost, schedule and responsibilities, the affected epics, stories, LLD, tests and HLD place, estimate effect, approval, and the steps to re-open. Makes the register page and checks it. Version 1.0 (12 Dec 2026).
---

# manage-change-requests (v1.0)

Step S48. Generic: no client or project names.

## The rule that picks the register
A change that touches **scope, cost, schedule or responsibilities** is a **customer change request** (`CR-nn`, needs client approval and an estimate effect). A change that only makes the design text match what is built, with none of those four, is **internal** (`ICR-nn`): recorded here and carried into the next HLD version. The checker refuses an internal change that touches any of the four.

## Model
`docs/change-requests/changes.json` is the truth; `CHANGE-REGISTER.md/.html` is made from it (do not edit by hand). Each change: ID, type, title, why, baseline (where the documents say otherwise), requested by, date, status (Draft, Assessed, Approved, Rejected, Implemented, Withdrawn), effect (scope, cost, schedule, responsibility: yes or no), affects (epics, stories, LLD, tests, HLD place), estimate effect, approver and date, `cr_baseline` (criteria built ahead of the change: the same list the RTM shows in its CR-baseline column), steps to re-open, note.

## How to run
1. `python -I scripts/changes.py add --project <root> --type customer|internal --title ... --why ... [--baseline ..] [--scope yes --cost yes ...] [--epics ..] [--stories ..] [--lld ..] [--tests ..] [--hld ..] [--estimate-effect ..]`
2. `changes.py status --id CR-nn --status Assessed|Approved|... [--by who --date d] [--reopen S13,S14|none]`. On Approved it prints the steps to re-open and the documents to change. **A person then runs `pipeline.py reopen` for each step, archives the old document, edits it, and re-runs the checks.** This skill edits no document and re-opens no step itself. A signed-off step is never changed without that re-open note and an archived copy.
3. `changes.py render` (also runs after every change).
4. `python -I scripts/check_changes.py --project <root>`: ID and prefix match the type; statuses valid; internal changes touch none of the four; approved customer changes have approver, date and estimate effect; implemented changes have a re-open list (`none` is valid); named epics and stories exist under `docs/modules`; the page matches the JSON. Warns on a customer change with no affected items and on drafts older than 30 days.

Each change to the register archives the previous JSON in `docs/change-requests/archive/`. After a change, run the pipeline refresh, export and status; show the result before marking the step Done.

## Rules
- Never claim a change is approved without a named approver and date from the person.
- Record the baseline wording exactly as the document says today.
- A decision that closes may cause a change: link them by writing the decision ID in the `why` text (the decision register is a separate skill).

## Limits
- The RTM is not edited by this skill; the `cr_baseline` list is the input the RTM builder reads from the story field. Copying it into story fields is a person's step.
- LLD, test and HLD references are free text; only epics and stories are checked for existence.
- Estimate effect is text; the estimate workbook is not updated.
