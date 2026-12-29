---
name: dev-from-lld
description: Story-driven replacement of the generic /dev command. Picks the next task from sprints/vN/TASKS.md, writes the named test cases first (TDD), elaborates the copied pseudo-code, saves test results and screenshots with the sprint and release (docs/releases/R<n>/sprints/S<nn>/test-results), re-runs all earlier sprints and releases as regression, runs the security scan, and keeps the LLD in step with the code (living LLD). Client-agnostic. Version 1.5 (27 Nov 2026: a defined security gate with the secure coding baseline controls and their security tests, test data seeding, security results folder, defect handling; v1.4 in archive/, which also holds v1.0 and v1.1). The earlier title said v1.4 while this description said 1.2; both now say 1.5.
---

# dev-from-lld (v1.15)

Use as `/dev`. One task per run. Do not call the generic `dev` skill; follow this file.

**Console checkpoints (mandatory).** Print a visible banner at each point so the user can see the run has crossed it: `/dev checkpoint: TASK PICKED`, `TESTS WRITTEN AND FAILING`, `TESTS PASSING (counts)`, `REGRESSION BASELINE GREEN`, `RESULTS SAVED (folder)`, `REGRESSION CLOSING GREEN`, `SECURITY CONTROLS TESTED (n controls, n security tests passing)`, `SECURITY SCAN PASSED`, `LLD IN STEP (version)`, `TASK CLOSED (commit)`. Use the form: a line of `=`, the text, the counts, a line of `=`.

**Decisions first.** Before coding, read the "Decisions already taken" part of the foundation document (`docs/foundation/PROJECT-FOUNDATION-v*.md`) and the Standard. Where the code or the pseudo-code disagrees with a decision (for example Prisma is the only ORM; repositories are abstract classes with only `database.ts` files importing Prisma; the failure body is `{error:{code,message,fields[]}}`), stop and ask.

**Where things live.** Sprint papers (`TASKS.md`) are in the documents project and are not committed; the code is in `source-code/backend` and `source-code/frontend`, each its own git repository. Commit in the repository that holds the code. Commands are in each repository's `README.md` (back end: `npm test`, `npm run lint`, `npm run build:all`; Postgres and Redis through `docker compose up -d`). The task names its sub-task, test cases, files and the pseudo-code it started from.

## Step 1 - Pick and read
Take the first unchecked task of the latest `<docs root>/docs/releases/R<n>/sprints/S<nn>/TASKS.md` (P0 first). When a sprint is finished, write its `WALKTHROUGH.md` in the same folder. Read the task, the pseudo-code file(s) it names, the sub-task card and the story's acceptance criteria. Announce: `Working on Task N [ST-...]`.

**Security reading (v1.5).** If the sub-task card has an **OWASP** row (or the story has `AC-SEC-...` criteria), also read: the LLD's **OWASP control table** (section 7a) rows for this sub-task, the platform class to **reuse** (named in the card's "Depends on"), the `@owasp` tag in the pseudo-code, and the story's security test IDs (`S01`, ...). Announce them: `Security: A03 · AC-SEC-... · reuse <class> · test TC-...-S01`.

**Defect tasks (v1.5).** A task that names a defect (`DEF-<MODULE>-nnn`) is **not coded here**: a defect fix goes through the fix copy in the LLD, review and `merge-accepted-fixes`. `/dev` does only what the task says: write the **failing test** of the defect, or write the **fix proposal** (the LLD and pseudo-code copy with the yellow `<mark class="fix">` marks and `@fix` tags under `docs/defects/fixes/DEF-.../`). If the task asks for code on main for a defect, stop and ask. Rules: `reference/DEFECT-SEVERITY-v0.2.md`.

## Step 2 - Write the tests first
- Use the **test-case IDs** of the task. Each test has the header `@tc @story @ac @contract @subtask` and an "In plain words" line (Standard section 10).
- Tools: Jest (back end), Vitest (front end), pytest (API and contract), Playwright (end to end). Run every tool the task names (Jest and pytest for the back end; Vitest and Playwright for the front end), and the whole existing suite at the end, so nothing earlier breaks. Browser mode keeps screenshots, video and trace; API mode keeps traces only and adds no fake screenshots (no browser, no screenshot). Playwright artifacts are proof for the team: never delete or git-ignore them.
- Run them and watch them fail for the right reason.
- **Security tests (v1.5).** Each security criterion has one `S` test (`TC-<epic>-<story>-S<nn>`): pytest on the API for Backend and Integration, Playwright for Frontend. Write it first from the criterion's Given / When / Then: it must test the **behaviour** (refused, logged, locked, masked), through the real entry point, **not** the internal call. A security test that passes before the control exists is a wrong test; fix the test, not the code.
- **Test data (v1.5).** If the task names a dataset, seed it before the tests (the named seed of `create-test-data` when that skill exists; otherwise the fixtures the task lists) into the **test** database only, never into a shared or real one, and remove it afterwards. Data is synthetic: never real people, employees, vendors or credentials. Security tests may use hostile input strings (injection, script, oversize) from the dataset.

## Step 3 - Elaborate the code
- Start from the copied pseudo-code. Replace each `// TODO:` step with code; keep the header, the class RTM block, the method tags and the dependencies.
- Set `@status elaborated` on a method when it is written and `built` when its tests pass.
- Respect the limits: one class per file, 250 lines (200 for a component), 30 per method, 4 parameters, nesting 3.
- No secret, token or password in code or in logs.
- **Reuse the platform security classes** named in the card (access guard, validator, audit interceptor and so on); do not write a second copy. Keep the `@owasp <code> <AC-SEC-id>` tag in the class block. A class that carries a control is set to `@status built` **only when its security test (`S`) passes**.

## Step 4 - Run the tests and save the results
- All tests of the task pass. Results go **with the sprint**: `docs/releases/R<n>/sprints/S<nn>/test-results/<layer>/<YYYY-MM-DD>_<run>/` where `<layer>` is `jest`, `pytest`, `vitest`, `e2e` or **`security`** (the `S` tests, v1.5): report, counts, screenshots named `<TC-ID>_<step>.png`, traces, and a one-line `summary.md`. End-to-end journeys that span sprints go to `docs/releases/R<n>/test-results/e2e/<date>_<run>/`. Never overwrite an earlier run and never delete saved artifacts. Keep the sprint's `test-results/summary.md` and `docs/modules/<MODULE>/test-results-index/INDEX.md` up to date.

## Regression (every sprint and release)
- **Baseline task (Task 0 of the sprint).** Run all earlier tests first (Jest, pytest and, once the front end exists, Vitest and Playwright), **including the security (`S`) tests of every earlier sprint** (v1.5: a control that regresses is a defect, S1 or S2 by the severity reference). Save to `.../test-results/regression/<date>_baseline/`. Not green: stop, report which test cases fail and since which sprint; do not start the sprint and do not edit an earlier test to pass.
- **Closing task.** Run the same set plus the new tests; save to `.../regression/<date>_closing/`; compare with the baseline (counts and test-case IDs). Earlier cases must all pass and none may be newly skipped. A skip is allowed only for a case that names a later, unbuilt story.
- **Release gate.** In the sprint that closes a release, also run the regression of all earlier releases; save to `docs/releases/R<n>/test-results/regression/<date>_release/`; write the result and the go / no-go in `RELEASE.md`. A failure blocks the client UAT week.
- Show the banner `/dev checkpoint: REGRESSION BASELINE GREEN (counts)` and `REGRESSION CLOSING GREEN (counts, none lost)`.
- A front-end regression (Vitest and the visual Playwright baselines) is run in every sprint that touches the front end, and once per release otherwise.

## Step 5 - Security gate (v1.5)
The gate has five parts. All must pass before the task can close. Tools are the ones named in the project foundation (for example a static-analysis tool such as Semgrep and the package manager's dependency audit); this skill does not pin them.

1. **Security tests.** Every `S` test of the task passes. Show the banner `/dev checkpoint: SECURITY CONTROLS TESTED (n controls, n security tests passing)`.
2. **Control check.** If the LLD has an OWASP control table: `create-epic-lld/scripts/check_owasp.py --lld <latest LLD> --stories <stories.json> --pseudo <pseudo-code or source folder> --require` prints RESULT: PASS (every control class carries its `@owasp` tag; the table matches the stories). Use the full path under `D:\Saurabh Verma\NewPresales\Skills\Project-Skills\`.
3. **Static analysis and dependency audit.** Run both on the files of the task. Rate each finding with the severity of `reference/DEFECT-SEVERITY-v0.2.md` (S1 to S4).
4. **Secrets.** No secret, token, key or password in the code, the tests, the fixtures or the logs (static scan or search).
5. **Findings.** **S1 and S2: fix them now**, run the tests again, and the task does not close while one is open. **S3 and S4: log them** in the defect register (`docs/defects/DEFECT-REGISTER.csv`, status Open, evidence path, severity proposed in blue) and list them in the sprint summary; do not widen the task to fix them. A dependency finding with no fix available is logged with the reason and is an owner decision.

Then show `/dev checkpoint: SECURITY SCAN PASSED`. If a tool is not installed, say so; never print the banner for a check that was not run.

The **performance run**, the whole-system security run and the OWASP suite belong to the `run-tests` skill at release gates, not to `/dev`. `/dev` keeps the `S` tests of earlier sprints in the regression (see Regression).

## Step 6 - Keep the LLD in step (living LLD)
If the code differs from the pseudo-code (a better design, a fix, a changed rule):
1. Update the pseudo-code file in `docs/modules/<MODULE>/lld/<EPIC>/pseudo-code/` and the LLD text.
2. Raise the LLD version and move the old version to `archive/`.
3. Set `@lld-synced` in every file of the story to the new version.
4. Run `create-epic-lld\scripts\check_pseudo.py` and `create-subtasks\scripts\check_subtasks.py` (both under `D:\Saurabh Verma\NewPresales\Skills\Project-Skills\`; use the full path); both must print RESULT: PASS. For a story and LLD written from v1.2 / v1.3 on, add `check_subtasks.py --require-owasp` and `check_owasp.py --require` (step 5, part 2); a control that changed in the code changes section 7a of the LLD in the same piece of work.

A class is never added without a line in the LLD: change the LLD first.

## Step 7 - Close the task
Mark the task `[x]` with the date, a one-line note, the test counts and the result folder. Commit as `feat(<scope>): <what> [US-...][ST-...]` with the test counts and the scan result.

## Rules
- Never skip the tests-first step, the security scan or the regression tasks.
- One task per run. A bug found elsewhere becomes a new task, not a fix. **From v1.5 it is also logged as a defect** in `docs/defects/DEFECT-REGISTER.csv` (status Open, with the test or steps, evidence and a proposed severity); the RCA, the recommended fix and the developer decision are filled in by the defect process, not here.
- Never set a security-carrying class to `built` before its `S` test passes; never edit a security test to make it pass; never print a security banner for a check that was not run.
- Never put real data, real credentials or a real person's details in a seed, a fixture or a test.
- UI work follows Standard section 9 (UX4G first, tokens, `tw:` layout) and uses `data-testid`.

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.

## High-fidelity design (added 26 Nov 2026, v1.3)
Build every screen from the HF page: use the ported stylesheet and the HF markup, texts and icons (`check-hf-fidelity`); do not re-draw it with another component library. Write the UX spec first and see it fail; after the code, run `UX=1 npx playwright test ux/`, **read each `diff.png`**, fix the application until every screen is within its limit, and save the pictures with the sprint. A front-end task is not closed while a UX test of its screens fails. A difference you cannot or should not fix is shown to the user as a decision (never silently accepted) and recorded as `accepted` in the screen entry. If the HF page and the story or the API disagree (a field the API does not give), say so in the LLD change list and build what the API can give.

## Publish the results (added 26 Nov 2026)
At the end of a sprint (and at every release gate) run `publish-releases-site` so the team can read the sprint papers, the test summary and the UX pictures in the browser; tell the user which pages work only after the site is deployed.

## Coming soon and UX decisions (added 26 Nov 2026, v1.4)
Never leave a control of the design disabled or missing because its story is later: link it to the Coming soon page and register it (`check-hf-fidelity`). When you build the real screen, replace the placeholder at the same address and close the register line. Write every UX decision with its screen name and HF id in the text of the decision (`UX-ACC-nn · <screen> (<HF id>)`), in the sprint summary and in `RELEASE.md`.

## Project structure rule (v1.6)
Place every file where the project's structure rules say (one folder per component with an `index.ts`; no loose file in a feature root; controllers grouped by module). After each task run the project's structure check (for example `npm run lint:structure`) with the lint and the type check. A server page imports the component folder, not a feature's `index.ts` when that door also exports client hooks (the Next.js build fails otherwise): run the project's build after a front-end change that touches imports. The rules and the commands come from the project notes; this skill names no project.

(v1.7) Back end: a controller goes in `controllers/<module>/` and imports no repository or database client (the structure check tests both); settings are read through the typed configuration, not `process.env`; a library has `src/index.ts` and `src/module.ts`.

## Defect trend and security report at the close (added 30 Nov 2026, v1.8)
The closing task of a release runs `analyse-defect-trends`: `defect_trend.py` and `security_report.py` on the register, saves the reports under `docs/reports/defects` and `docs/reports/security`, and copies their first lines (found this release, open, prevention actions that do not work) into the release gate table. A prevention action named in a task is built test-first like any other task (the check must fail on the faulty case, then pass).

## Step S31 before a sprint closes (added 28 Dec 2026, v1.9)
The closing task of a sprint that touched a screen, a shared component or a stylesheet runs `check-hf-fidelity` (its section "Pipeline step S31") and the production build. Show the banner `/dev checkpoint: HF FIDELITY CHECKED (n screens, n passed, n accepted)`. Never print it for a markup comparison or a run that did not happen; write `NOT CHECKED` and leave the sprint open for the owner.

## Storybook is part of every front-end task (added 28 Dec 2026, v1.10)
- **A shared component** is not done without its story (`stories/<area>/<Name>.stories.tsx`, rule F12, checked by the structure check).
- **A screen component** gets one story for each state of its HF page (for example main, empty, error, Hindi, kiosk), with fake data and the network faked. A change to a screen updates its stories.
- **Before the task closes** run `npm run build-storybook`, open the new or changed stories beside the HF page, and write `STORYBOOK: <n> stories checked against HF` in the task note. If they were not opened, write `NOT CHECKED`.
- Storybook does **not** replace step S31: a story shows a component, it does not compare it. The pixel comparison and the production build still run.
- If the project has no Storybook, stop and set it up first (`create-project-structure`); never carry on and note it as deferred.

## A new screen is registered before it is done (added 28 Dec 2026, v1.11)
The task of a screen is done only when: the page header says `@hf HF-<screen>.html` (or `@hf none`), the screen is in `tests/ux/hf-screens.ux.ts`, its stories exist, and the structure check passes with rule F20. Never switch F20 off or add a `notCompared` entry without the owner's written reason. Never write a `style` attribute where the content security policy refuses inline styles: use a style-sheet rule.

## Delivery status page is kept current (added 28 Dec 2026)
If `docs/Pipeline/delivery-status.json` exists, the page does **not** update by itself during a sprint (only `pipeline.py` tracker changes rebuild it). Run `create-delivery-status/scripts/delivery_status.py --root <docs root>` with the `order`, `title` and `audience` of that file **after every task is ticked, after the closing regression and after the release gate**, and commit `docs/Pipeline/DELIVERY-STATUS.md` and `.html` with that step's commit. A step is not closed while the page does not show it. The page has a **Code on GitHub (Yes/No)** column read from git: name the story or sub-task (`US-...`, `ST-...`) in every code commit, and after every push run the script again, then commit and push the two files.

## HLD libraries and a real database before a task closes (added v1.14)
- Use the libraries of the LLD section "3a. Libraries from the HLD". Never hand-make what one of them does, and never swap one for another without the owner's decision.
- The closing task of a sprint runs `create-epic-lld/scripts/check_stack.py --root <project> --files <source folder> --manifests` (full path) and shows the banner `/dev checkpoint: HLD STACK CHECKED`. A failure in a file the sprint added or changed keeps the sprint open. Older failures are listed as defects, not hidden.
- A story that keeps data is closed only when its migrations run up and down and its integration tests pass on a real database engine. If no engine can be started, write `DATABASE: NOT CHECKED` and leave the task open. Tests on fakes alone do not close it.
- The same closing task starts each app of the sprint once and calls its health check.

## Schema rules while building (added v1.15)
- Table and column names come from the LLD exactly; a class suffix such as `_model` is never part of a table name. If the pseudo-code and the LLD disagree, stop and say so.
- Never edit a migration that has been applied. Add a new one, in the way of the HLD's ORM (a new Knex file; or a `schema.prisma` change with a new Prisma migration, with policies, partial indexes and triggers added by hand to its SQL).
- After a schema change run the migrations up on an empty database and on a copy that has data, then the integration tests.
- A difference from the LLD found while coding is written into the LLD in the same piece of work.
