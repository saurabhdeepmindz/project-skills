---
name: create-test-cases-performance
description: Rules for performance, load, scalability and recovery test cases (letter F) on top of create-test-cases-core. Turns the non-functional targets of the HLD (latency, processing time, throughput, scale, availability, recovery) into scenarios with a workload, a data set, a tool, an environment and a pass threshold, one per target and per owning story, plus a project-level sheet for whole-system runs. Includes scripts/check_perf.py. Generic. Version 1.0 (11 Dec 2026; v0.1 placeholder in archive/).
---

# create-test-cases-performance (v1.0)

Builds on `create-test-cases-core` (ID letter `F`, already reserved in the story test plan) and on the non-functional section of the HLD. The cases are **specified now and run later**, in a staging environment, once the application exists.

## Inputs
1. The non-functional targets of the HLD (the table of targets and the "how it is checked" table). A target marked as an assumption stays marked in the test case.
2. The stories and contracts of each epic (`stories.json`): which story owns which route, screen or pipeline step.
3. The test data sets (`create-test-data`): accounts, tenants, sample documents.
4. The workflow list (for the user mix of a scenario).

## Scenario rules
1. **One scenario per target and per owning story.** ID `TC-<epic><no>-<story>-F<nn>`. A target that no story owns goes into the project sheet with the ID `TC-PERF-SYS-F<nn>`.
2. Every scenario states: the target and where it is written (HLD section), the story and the route, screen or step, the **workload** (users, request rate or document count, duration, ramp), the **data** (a data set of the test-data step; documents of the sizes the target names), the **tool**, the **environment**, the **pass threshold** (a number with its unit and the statistic, for example p95 under 300 ms), and the run status.
3. **Tools:** API latency and throughput with a load tool (k6 or an equivalent); screen load time with Playwright timing at the sizes of the UX run; processing time and accuracy with the language's own test runner and a stopwatch around the step; recovery with the platform's own fail-over and restore commands.
4. **Environment:** staging only, never a client production system. While staging is smaller than production the result is **indicative** and any severity is proposed, not final.
5. **Thresholds** are copied from the HLD. Where the HLD gives no number for a route, the scenario carries a suggested threshold in blue (`{blue}...{/blue}`), says that no target exists, and is listed in the open points.
6. **Workload numbers** come from the sizing basis of the HLD (documents per month, users, tenants). The normal load is derived from it and written out; the scale run is the stated multiple (for example ten times). Every derived number is marked as an assumption.
7. **Accuracy benchmarks** (for recognition and AI steps) need an agreed target and a golden set. Until both exist the scenario is not written; the gap is an open point with the customer query that asks for them.
8. A scenario that cannot run yet is a **named skip with an owner**, never a silent pass. A failed scenario is a defect; the severity comes from the defect policy (a missed hard target is S2, a missed suggested target S3, proposed).
9. Results enter the trace as `Proposed`, then `Passed` or `Failed` with the run date and environment. Performance is **informative in the traceability matrix** (never a story gap) and is part of the module completion release (performance smoke) and the final release (full run).

## What to write
- One document per epic that owns a target: `docs/modules/<MODULE>/testcases/<EPIC>/TESTCASES-PERFORMANCE-<EPIC>-v<N>.md` and `.html`, with a trace `TRACE-PERFORMANCE-<EPIC>-v<N>.csv`.
- One project sheet `docs/test-cases/TESTCASES-PERFORMANCE-SYSTEM-v<N>.md` and `.html`: whole-system scenarios (multiple of the launch load, a long soak, loss of a service instance, backup restore, fail-over), the workload derivation, the tools and the environment needs.
- Add each document to the test-case index, the module home and the master index.

## Check
`python -I scripts/check_perf.py --root <docs folder> [--require-targets]` prints `RESULT: PASS` when every scenario ID is unique and follows the pattern, every scenario has all the fields of rule 2, every threshold has a number and a unit, every environment is staging, and every scenario has a run status with an owner. It never edits a file.

## Version history
See `CHANGELOG.md`.
