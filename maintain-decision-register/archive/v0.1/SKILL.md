---
name: maintain-decision-register
description: Placeholder. Keep the decision register and the open-points documents: what was decided, by whom and when, what is still pending, and what is only suggested by us. The workflow, inputs, outputs and checks are not defined yet. Do not run for real work until it is defined. Version 0.1 (9 Dec 2026).
---

# maintain-decision-register (v0.1, placeholder)

Registered as step S47 in the master list (`create-pipeline/registry`). It exists so the step can be planned, deferred or skipped
like any other step, and so the gap is visible.

## Why it is needed
FDAPI has ToDo/DECISIONS-TAKEN.md and DECISIONS-PENDING.md and docs/foundation/DECISIONS-LLD. IPL has OPEN-POINTS-* documents and queries for the customer; suggested items are marked blue.

## If you are asked to run it now
1. Say that this skill is a placeholder (v0.1) with no workflow yet.
2. Do not invent the output. Ask the user whether to (a) defer or skip step S47, or (b) define the skill now.
3. If the user wants to define it, work through "To be defined", write the workflow here, and raise the version to 1.0 (also in CHANGELOG.md).

## To be defined
- Decision ID scheme and status values
- How a decision flows into the artifacts it changes
- Link to the provisional-steps list of master-skill-execution (re-check when a decision closes)
- Purpose and scope
- Inputs and outputs (HTML and Markdown together)
- Done-check for the tracker
- Rules (client-agnostic)
