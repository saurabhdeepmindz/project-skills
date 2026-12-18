---
name: create-test-cases-workflow
description: Rules for workflow (journey) and integration test cases (letter W, v1.1) on top of create-test-cases-core. One journey per IA workflow, steps taken from the workflow document, roles from the demo accounts, cross-module checks (DEP rows). Generic. Version 1.1 (11 Dec 2026: journey letter W, because J now means Jest in the story test plan). Earlier 1.0 (30 Nov 2026).
---

# create-test-cases-workflow (v1.1)

Run `create-test-cases-core` with `--kinds functional,workflow`. A journey is a browser test (Playwright) that walks a workflow from the first screen to the last and checks the audit trail.

## Rules
1. One journey per workflow row of the IA (for example UF-01, AD-02); its ID is `TC-<MODULE><EPIC>-<STORY>-W<NN>` of the story that owns the workflow step.
2. Steps come from the workflow document; every step names a screen and a role. A step that has no screen yet is marked "Coming soon" and the journey checks the coming-soon page (never skipped silently).
3. The role is a demo account from the test data (not a made-up user). Role-by-role refusal (RBAC) cases are listed in the journey as negative steps.
4. After the last step the journey checks the result in the other module (the dependency): the DEP rows of `MODULE-CHECKLIST.md` are integration cases, for example "a user created in Admin can sign in at Login".
5. A journey has its own data set (`create-test-data`) and cleans up after itself or runs on a fresh seed.
6. Screenshots and video are kept (the project rule on test artifacts); a journey that cannot run in the environment is a named skip with an owner, never a silent pass.
