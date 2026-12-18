---
name: create-test-cases-performance
description: Placeholder. Create performance, load and accuracy-benchmark test cases from the non-functional requirements of the HLD (latency, throughput, concurrency, limits, and for recognition products the accuracy and speed targets). The workflow, inputs, outputs and checks are not defined yet. Do not run for real work until it is defined. Version 0.1 (9 Dec 2026).
---

# create-test-cases-performance (v0.1, placeholder)

Registered as step S43 in the master list (`create-pipeline/registry`). It exists so the step can be planned, deferred or skipped
like any other step, and so the gap is visible.

## Why it is needed
FDAPI has an accuracy-and-speed dashboard epic (TEN-10) and an NFR-and-acceptance epic (API-09). No skill makes the performance cases today.

## If you are asked to run it now
1. Say that this skill is a placeholder (v0.1) with no workflow yet.
2. Do not invent the output. Ask the user whether to (a) defer or skip step S43, or (b) define the skill now.
3. If the user wants to define it, work through "To be defined", write the workflow here, and raise the version to 1.0 (also in CHANGELOG.md).

## To be defined
- Inputs: NFR table of the HLD, NFR epic
- Output rules: case letter, data sets, tools, environment, pass thresholds
- How results enter the trace and the release gate
- Purpose and scope
- Inputs and outputs (HTML and Markdown together)
- Done-check for the tracker
- Rules (client-agnostic)
