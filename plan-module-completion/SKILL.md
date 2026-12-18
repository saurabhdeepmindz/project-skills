---
name: plan-module-completion
description: Keep a master module checklist for a multi-module project. A module is complete only when its dependent modules are built and the hand-overs between them are tested. After every module the checklist is revisited, the earlier modules that must be re-tested are marked, their pre-planned standby integration sprints are triggered, and a dedicated regression release of all earlier modules is run. Includes scripts/trigger_check.py. Generic for any <CLIENT> project built module by module. Version 1.3 (27 Nov 2026: security and defect suites in the module completion release and in every regression release, defect gate rules, open defects per module in `trigger_check.py --defects`, final release with security and staging performance; v1.2 in archive/). Earlier: 1.0 26 Nov 2026; 1.1 UX completion run; 1.2 Coming soon register.
---

# plan-module-completion (v1.3)

Why it exists: each module is tested on its own, but a module is only really finished when the modules it hands work to (or takes work from) also exist and the hand-overs are tested. Without a master list, the "re-test module A now that module B is built" work is forgotten, and a new module can silently break an old one. This skill keeps that list and the sprints that go with it.

Related skills: `check-workflow-coverage` (finds the hand-overs and gaps), `maintain-rtm` (traceability), `prd-from-lld` and `dev-from-lld` (turn a triggered standby sprint into a real sprint and run it).

## Module states
| State | Meaning | Who sets it |
|---|---|---|
| Not started | Module is known (an IA role or a group of workflows) but has no epic | - |
| Mapped | Assignment map approved | after `create-epics` step 2 |
| Built | Every story built, release gate Go | after the last release gate of the module |
| Completion-tested | The module completion testing release passed (functional, workflow, integration with what already exists, RTM, access, **security suite (S tests and, once it exists, the OWASP suite)**, UX, **defect gate**) | after that release |
| Complete | Completion-tested **and** every dependency row of the module is `done` (or `accepted-open` by the owner with a reason) **and the module has no open S1 or S2 defect** | by `trigger_check.py --defects` plus the owner |

A module can be "Completion-tested" for a long time and not "Complete" because a module it depends on is still to be built. That is normal and the checklist shows it.

## Files (one folder per project: `docs/module-checklist/`)
1. `MODULE-CHECKLIST.md` (+ `.html`), the master file. Three tables:
   - **Modules:** `Code | Module | State | Built | Completion tested | Complete | Open re-tests`
   - **Dependencies:** `ID | Needs | Gives | Hand-overs | IT journeys | Standby sprint | Status` (status: `waiting`, `ready`, `triggered`, `done`, `accepted-open`)
   - **Regression releases:** `ID | After module | Scope | Standby file | Status` (status: `standby`, `triggered`, `done`)
2. Standby sprint files in `docs/releases/planned/`: `STANDBY-DEP-nn-<A>-<B>.md` (one per dependency), `STANDBY-MCT-<module>.md` (module completion testing), `STANDBY-REG-nn.md` (regression release). They are plans, not releases. No release or sprint number is given until `/prd` makes it.
3. Old versions go to `docs/module-checklist/archive/`; the checklist is a living file, so it is edited in place after the old copy is archived.

## Steps
1. **When a module is mapped.** Add its row (state Mapped). From the Integration Matrix (`check-workflow-coverage`) add one dependency row for every pair of modules with an open hand-over, and write its standby sprint file at once (trigger, scope, `IT-` journeys, stand-in to remove, tasks, exit). Standby files are written **before** they are needed.
2. **When a module is Built.** Set state Built with the date. Run `scripts/trigger_check.py MODULE-CHECKLIST.md --completed <CODE>`. It lists the dependency rows that became `ready` (both sides built) and the regression release that is due.
3. **Trigger.** For every `ready` row the owner says go ahead; the status becomes `triggered`; `/prd` turns the standby file into a sprint (release and sprint numbers are given then). Its `IT-` journeys are written and run; stand-ins are switched off.
4. **Module completion testing release.** Triggered from `STANDBY-MCT-<module>.md`: functional re-run from the RTM, one `WF-` journey per workflow, integration journeys with modules that already exist, access pack, **security: every `S` test of the module and the dedicated security and OWASP suites when they exist, plus the static analysis and dependency audit (`run-tests`, mode `mct`)**, RTM check (`maintain-rtm --require-security`), coverage check, **defect gate**: no open S1 or S2 defect of the module, every open S3 has a plan (a release and sprint in the register), and no S3 raised by a security or workflow test. A staging **performance smoke** of the module's heaviest scenarios is added when a staging environment exists (results are indicative while staging is smaller than production). Result: state Completion-tested.
5. **Regression release after every module, starting with the second.** When a second or later module becomes Completion-tested, a dedicated release `STANDBY-REG-nn.md` is triggered: the whole suites of all earlier modules (unit, API, access, **security (`S`)**, journeys, `WF-` and `IT-`), no new feature. A failure blocks the client UAT of the new module. It is cheap because the suites are automated; the first run also fixes the baseline. A control that regresses is a defect of S1 or S2 by the severity reference.
6. **Revisit the checklist** after every release gate. Use `trigger_check.py <checklist> --defects docs/defects/DEFECT-REGISTER.csv`; read its output; update statuses and "Open re-tests". A module shown **BLOCKED** has an open S1 or S2 defect: plan a defect sprint (`/prd DEFECTS`) before anything else for that module.
7. **Mark Complete** only when `trigger_check.py` shows no `waiting`, `ready` or `triggered` row for the module. A row may be closed as `accepted-open` only by the owner, with a reason and a date.
8. **At the end of the project** add one final release: all `WF-` and `IT-` journeys of all modules, as a whole-system regression, before go-live. **(v1.3)** It also holds the whole security and OWASP suites, the **full performance run in staging** (workload, thresholds and profiles of the performance test skill; a staging smaller than production makes the results indicative, and the severity is proposed, not final), and the **go-live defect gate**: 0 open S1 and S2, every open S3 listed and accepted by the owner (`reference/DEFECT-SEVERITY-v0.2.md`, section 4). The list of **CR-baseline** work (`maintain-rtm`) is attached to the release notes, so that the secure coding baseline built ahead of a change request can be invoiced once the change request is approved.
9. Run `maintain-rtm` after every status change, so the RTM and the checklist agree.

## Standby sprint file (fixed headings)
`# STANDBY <ID>: <title>` · `## Trigger` (condition, e.g. "module LGN state Built") · `## Scope` (modules, hand-over IDs, `IT-` journeys, stories touched, stand-ins to remove; **for an MCT or regression file also: the `S` security tests and OWASP suite, the open-defect gate and, where staging exists, the performance smoke** (v1.3)) · `## Work` (Task 0 baseline; tests first; build; closing regression; RTM; release gate) · `## Exit` (what must pass) · `## Status` (standby / triggered / done with dates). Sizes are relative; dates come from sprint planning, never from here.

## Script
```
python -I trigger_check.py <MODULE-CHECKLIST.md> [--completed CODE] [--check] [--defects <docs/defects/DEFECT-REGISTER.csv>]
```
- `--defects` (v1.3) prints the **open defects per module** (S1 to S4, and defects reopened twice or more). A module that is Built or later with an open S1 or S2 is **BLOCKED**: it is not offered under "can be marked Complete", and `--check` exits 1. Open S3 and S4 are listed only; the owner accepts or plans them at the gate. The module code is read from the defect ID (`DEF-<MODULE>-nnn`). Without the flag the output is the same as v1.2.
- Prints the module states, every dependency row with a verdict (`READY`, `waits for <module>`, `triggered`, `done`), the regression releases that are due, and which modules can now be marked Complete.
- `--completed CODE` limits the verdicts to the rows that involve that module.
- `--check` exits with code 1 when something is READY or DUE (so it can be run at the release gate).
- Read only. It never edits the checklist.

## Rules
- The checklist is revisited after every module, not only at the end.
- Never mark a module Complete by hand while a dependency row is open.
- A new module always adds its dependency rows and standby files before its first sprint.
- (v1.3) A module with an open S1 or S2 defect is never marked Complete, and its regression or UAT is not started until the defect is Verified, deferred by the owner with a reason, or planned in a defect sprint the owner has accepted. Standby MCT and regression files written before v1.3 get the security and defect lines added when they are triggered; they are not rewritten now.
- (v1.3) The checklist's Modules table may carry an optional column **Open S1/S2** next to "Open re-tests", filled from `trigger_check.py --defects`; the script finds columns by name, so adding it does not break older rows.
- Regression releases are not skipped and not merged into a feature release.
- Never call a suggestion a "proposal" if the project uses Proposal as a business object; use "Suggested".
- Keep the skill client-agnostic; names and IDs come from the project.

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.

## UX completion run (added 26 Nov 2026, v1.1)
The completion testing release of a module (MCT) and every regression release include the **UX suite of all screens built so far** (`check-hf-fidelity`). A module cannot reach "Completion-tested" while a screen has a failing UX test or an accepted difference that has no recorded decision. The module checklist shows the UX result (screens, passing, accepted) next to the functional result.

## Coming soon register (added 26 Nov 2026, v1.2)
The module checklist shows the number of open lines of each module's Coming soon register; a module cannot be "Complete" while a line of its own register is open, and a module whose register still points at a module not yet built stays "Completion-tested" at best.
