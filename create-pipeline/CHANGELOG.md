# Changelog

## 1.7 - 2026-12-29
- Registry 1.7: done-checks of S04, S14, S18, S28 and S29 require the HLD stack check (`create-epic-lld/scripts/check_stack.py`) and, for data work, a real database and startable apps.
- `SKILL.md` v1.4: new section "When to call the stack check".

## 1.6 - 2026-12-28
- `SKILL.md`: new section "Delivery status page": rebuilt during sprints and after every push; story tables show Code on GitHub (Yes/No) from git (`create-delivery-status` 1.6).

## 1.5 - 2026-12-28
- Registry 1.6: S37 builds Storybook with or without a front end (no deferral); S14 done-check includes the Storybook build. `SKILL.md`: a step with a deferred part is not Done.

## 1.4 - 2026-12-17

- Registry 1.4 (50 steps, no new step): S50 now sets up `site-menu.json` (the left-menu landing page of `publish-releases-site` v1.4) and its done-check requires the owner's audience answer for every internal item and a left menu that lists the sets that exist. S34 is described as a menu item of the same site. `SKILL.md`: the "Documents site (step S50)" section names the required sets and adds the audience check.

## 1.3.1 - 2026-12-27
- Registry 1.5: S40 (API contract, OpenAPI / Swagger) now sits in phase D, needs S03 and S13 (the security baseline gives the error body and public routes), and S16 (epics) needs S40, because the contract register is read by the epics and stories. Skip S40 for a project with no API. Older registry in archive/registry-1.4/.

## 1.3 - 2026-12-15

- Registry 1.3 (50 steps): new S50 (phase 0, after S38) sets up the documents site on Vercel (SOW-HTML, StartStopScript, site-sections.json) with skill publish-releases-site. Rule added: every later document-making step ends with a redeploy (`start-vercel.bat rebuild`).
## 1.2 - 2026-12-15

- `pipeline.py export` (run after every change) now also writes `<CODE>-pipeline.html` (project short code from the outputs prefix, e.g. `DLMS-pipeline.html`), a readable HTML view of the tracker: phase groups, status cards, agreed sequence, needs, done-check, notes. No separate request needed for new projects.

## 1.1.3 - 2026-12-09

- Step S37 `create-system-design` is now the system guide (design system) adoption step (skill v0.5, draft); done-check written.

## 1.1.2 - 2026-12-09

- Registry 1.2 (49 steps): phase 0 "Project setup" with S38 `setup-project-docs`; new steps S39 to S49 for the placeholder skills create-coding-standard, create-openapi-contract, create-project-wiring, create-ci-cd, create-test-cases-performance, create-sdk, create-runbook, create-status-report, maintain-decision-register, manage-change-requests, maintain-master-index. New step fields `applies_to` (ui, api, sdk) and `passes`; ignored by `pipeline.py`, read by `master-skill-execution`.

## 1.1.1 - 2026-12-09

- Registry 1.1: new step S37 `create-system-design` (placeholder skill, phase C) placed before S10; S10 now needs S09 and S37. Step ids are not renumbered. The list order is the order in the registry.

## 1.1 - 2026-12-05

- New command `covered ID --by Sxx --version X --evidence TEXT`: marks a Done step as covered by a later step that did what a re-run would add. The version the step ran with is not changed (rule 4); the version check shows "Current (covered by Sxx, vX)" instead of "Re-run advised".

## 1.0 - 2026-12-05

- First version: generic registry of 36 steps (32 skill steps, one of them an on-demand utility, and 4 manual gates), `scripts/pipeline.py` (init, show, plan, confirm, next, start, wait, defer, skip, done, reopen, refresh, export), xlsx and markdown tracker with status, version the step ran with, latest version, version check and the location of each skill file.

## Delivery status from the start of a project (28 Dec 2026)
`init` writes `delivery-status.json` next to the state file when it is missing, so every new project gets DELIVERY-STATUS.md/.html without a manual step. Set `order` (module codes in build order) in that file once the modules are known. Backup: archive/pipeline-before-delivery-status-init.py.

## Delivery-status hook (27 Dec 2026)
`pipeline.py` now rebuilds DELIVERY-STATUS.md/.html after every change of the tracker (start, done, defer, wait, skip ...) when `docs/Pipeline/delivery-status.json` exists next to the state file (keys: order, title, audience). No config = no change. Backup: archive/pipeline-before-delivery-status-hook.py.
