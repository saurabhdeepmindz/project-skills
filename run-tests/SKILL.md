---
name: run-tests
description: The /test command. Runs the planned test cases of a module or epic in the test or staging environment, with the test data seeded first, collects JUnit results per layer, writes the result into the trace, files a defect for every failed case, and writes a run record under docs/releases/R<n>/test-results. Generic for any <CLIENT> project. Version 1.0 (30 Nov 2026).
---

# run-tests (v1.1) - `/test <MODULE or EPIC> [--layer api|ui|journey|security|all]`

Pipeline: `TEST CASES -> TEST DATA -> /test -> DEFECT REGISTER -> /merge-fix -> /test again`.

## Steps
1. **Read the plan**: the latest `TESTCASES-<EPIC>` and `TRACE-<EPIC>` of the module; the data sets they name.
2. **Environment check (stop here when it fails)**: name the environment (test or staging) and the build (commit) in the run record; the APIs answer on their ports; the database is the test database. Stop and ask when the environment is not the one the plan says.
3. **Seed**: build the data sets with `create-test-data` (`seed_test_data`), and print the counts.
4. **Run per layer**, each with a JUnit file in `docs/releases/R<n>/test-results/<run>/junit/`:
   - API: `pytest tests/api --junitxml=...` (back end), Jest `jest --reporters=...` for units.
   - UI: Vitest `--reporter=junit`; browser journeys `playwright test --reporter=junit,html` (screenshots, video and traces kept).
   - Security: the security tests and the tools of `create-test-cases-owasp-web` (Semgrep, header check, dependency audit).
5. **Apply results**: `python scripts/apply_results.py --trace <TRACE csv> --junit <each xml> --run <RUN ID> --out <run folder>`.
6. **Defects**: every Fail goes to the defect register (copy the register to `docs/defects/archive/` first) with severity from `DEFECT-SEVERITY`, the test case, steps, expected, actual, evidence path, and the RCA fields. A skip needs a named reason and an owner. A test that failed once and passed on repeat is recorded as flaky with both results, not hidden.
7. **Run record**: `docs/releases/R<n>/test-results/<run>/RUN.md` with the environment, commit, data counts, results per layer (Pass, Fail, Skipped, Not run), defects raised, gaps (criteria without an automated case), and the go / no-go suggestion. Open S1 and S2 defects mean no-go.
8. **Checkpoint banners** (visible in the console): `/test checkpoint: ENVIRONMENT CHECKED`, `SEEDED`, `RUN FINISHED`, `RESULTS APPLIED`, `DEFECTS FILED`.

## Rules
1. Nothing is fixed during `/test`; a failure is a finding. Fixes go through `/prd`, `/dev` and `/merge-fix`.
2. Never edit a test to make it pass unless the test itself is wrong; say so in the run record.
3. Never run against production. Staging needs the written name of the environment from the owner.
4. A run that cannot run a layer (no browser, no server) says "Not run" for those cases; the counts never hide them.
5. Keep artifacts (reports, screenshots, videos, traces); never delete a previous run folder.

## Preflight and defect prevention (added 30 Nov 2026, v1.1)
1. **Step 0 is a preflight.** Before any run a script checks and prints a table: Docker and the database, Redis, both APIs with the settings the tests need (mail transport, retry delays, test mode), exactly **one** mail worker with the retry settings, the mail trap, the privileged seeded account unlocked, and the state of the demo data. A red row stops the run with the fix named. The project writes the script (`tests/preflight`); the pilot found that environment faults cost more time than product defects.
2. **First run and repeat side by side.** The run record shows the first result and the repeat of every step; a case that changes result is counted as flaky and appears in the trend.
3. **Test data collisions.** Demo, random and seeded codes live in reserved ranges kept in one file; a test fails when a code is used from another range.
4. **Defect step.** Every failure is filed with RCA category, escape point and a prevention recommendation (skill `analyse-defect-trends`); an environment or process fault is filed too (category Data or environment or Process, S4).
5. **Closing step.** After the last run of a release write the defect trend and the security defect report (`analyse-defect-trends`) and put their first lines into the gate table.
6. **Shared limits.** A test that spends a shared limit (rate limit, queue, quota) restores it in a fixture, so a later test is not refused (found in R34: a sweep over every route used up the import limit).
7. **Queries on large pages.** In component tests avoid role-and-name queries on a page with many rows; use label or text queries (they take milliseconds, the others seconds under the parallel load of a full run).

## Vitest in two steps (added 30 Nov 2026)
Run the front-end Vitest as two steps: the unit project first, then the Storybook project (it opens a browser and is slower). Each step has its own log and counts. A story that fails in the first run and passes on the repeat is a defect, not noise: keep both logs. Names of the projects come from the project's Vitest configuration.

## One test, several case IDs (added 30 Nov 2026)
A test may carry more than one `@tc` tag in its comment or docstring (for example when one existing test already checks the rule of a second case). The first tag is the main one; `apply_results.py` gives the result of the test to every tag, worst result first. Use this to show that an existing test covers a case; do not add a tag the test does not really check.
