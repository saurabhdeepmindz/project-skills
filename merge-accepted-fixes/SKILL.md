---
name: merge-accepted-fixes
description: Merge defect fixes that have been reviewed and accepted (register status "Fix accepted") into the main line, one defect at a time from an owner-approved merge list. Applies the accepted LLD and pseudo-code fix as a new LLD version, elaborates the code from it on a branch, runs the failing test first, then regression and the security scan, removes the yellow fix marks, records the commit in the defect register and sets Merged. Holds a defect that fails without touching main. Handles partial batches and linked defects. Generic for any <CLIENT> project that uses the defect reference and the pipeline FRD -> EPICS -> STORIES -> LLD -> SUB-TASKS. Version 1.0 (27 Nov 2026).
---

# merge-accepted-fixes (v1.1)

Use as `/merge-fix`. Reads the reference `reference/DEFECT-SEVERITY-v0.2.md` (severity, statuses, section 9 and 9a) and the project's `docs/defects/DEFECT-REGISTER.csv`. It never decides what is a defect, what the fix is, or whether a fix is acceptable: those are done by the tester, the developer and the reviewer **before** this skill runs. It only applies what was accepted, and proves it.

Position in the loop: `Open -> Analysed -> Agreed -> Planned -> Fix proposed -> Fix accepted -> **Merged** -> Verified -> Closed`. This skill moves a defect from `Fix accepted` to `Merged`. `run-tests` (the retest and closing regression) moves it to `Verified` or `Reopened`.

## Inputs (read only until the merge starts)
1. The **merge list**: written by the owner, naming the defect IDs to merge now, in order, and any **linked groups**. Nothing outside the list is touched. If the user types `/merge-fix` with no list, propose one (every `Fix accepted` defect, S1 and S2 first, linked defects grouped) and **wait for the owner's go**.
2. The register row of each defect: status must be `Fix accepted`, review decision `Accepted`, developer decision `Agreed`.
3. The **fix copy** of each defect: `docs/defects/fixes/DEF-<MODULE>-nnn/` holding the LLD copy and pseudo-code copy with the yellow marks (`<mark class="fix">`, tag `@fix DEF-<MODULE>-nnn`) and a `FIX-HEADER.md` that names the base LLD version, the base commit of each code repository (the commit the fix was reviewed against) and the failing test ID.
4. The accepted LLD, the sub-task card, the failing test, the project foundation and the Coding and Documentation Standard (same inputs as `dev-from-lld`).

## Console checkpoints (mandatory, same form as `/dev`)
`/merge-fix checkpoint: MERGE LIST CONFIRMED (n defects)`, `DEF-... PRE-CHECKS PASSED`, `DEF-... LLD IN STEP (version)`, `DEF-... FAILING TEST NOW PASSING`, `DEF-... REGRESSION GREEN (counts, none lost)`, `DEF-... SECURITY SCAN PASSED`, `DEF-... MERGED (commit)`, `DEF-... HELD (reason)`, `MERGE LIST DONE (merged n, held m)`.

## Steps, per defect (one defect at a time, or one linked group)

### 0. Confirm the list
Print the list as a table: ID, severity, title, story, files touched, linked group, base commit. The owner says go. Without the go, write nothing.

### 1. Pre-checks (any failure: HOLD the defect, change nothing)
| Check | Why |
|---|---|
| Status is `Fix accepted` and review decision is `Accepted` | Only reviewed fixes merge |
| Developer decision is `Agreed` | The developer owns the fix |
| The fix copy exists and its yellow marks are the only differences from the base LLD (compare with the base version) | Nothing unreviewed rides along |
| **Main has not moved** on the files the fix touches since the base commit; if it has, the fix is re-based: show the difference and send it back to review | Accepted text must be what is merged |
| The accepted code intent in the pseudo-code equals the recommended fix in the register | "Fix not as agreed" is a reopen category |
| The failing test exists and **fails** on main today, for the reason in the defect | A fix with no failing test proves nothing |
| The working tree of the code repository is clean and the baseline regression is green | A red baseline hides new faults |

### 2. LLD and pseudo-code (documents first)
1. Copy the LLD file to `archive/`, write the accepted version as the **next LLD version**, remove the yellow marks and the `@fix` tags only after step 4 passes (until then they stay, so a failed merge leaves a clear trail).
2. Update the pseudo-code files and `@lld-synced` to the new version in every file of the story.
3. Run `create-epic-lld/scripts/check_pseudo.py` and `create-subtasks/scripts/check_subtasks.py`; both must print RESULT: PASS (use the full paths under `D:\Saurabh Verma\NewPresales\Skills\Project-Skills\`).

### 3. Code on a branch
1. Create `fix/DEF-<MODULE>-nnn` in each code repository the fix touches.
2. Elaborate the code from the accepted pseudo-code, following `dev-from-lld` step 3 (limits, tags, no secrets). Set `@status elaborated`, then `built` when the tests pass.
3. Add a regression test for the defect if the failing test is not already one; its header carries `@tc @story @ac @subtask` and `@defect DEF-<MODULE>-nnn`.

### 4. Prove it
1. Run the **failing test**: it must now pass.
2. Run the **regression**: baseline versus closing, by counts and test-case IDs; earlier cases must all pass and none may be newly skipped (same rule as `dev-from-lld`).
3. Run the **security scan** (static analysis and dependency audit). A fix for a security defect also runs its OWASP test cases.
4. Save the results under the fix sprint: `docs/releases/R<n>/sprints/S<nn>/test-results/<layer>/<YYYY-MM-DD>_fix-DEF-<MODULE>-nnn/`. Never overwrite or delete an earlier run.
5. Any failure: **HOLD** (step 7). Do not edit a test to make it pass. Do not widen the fix beyond what was accepted.

### 5. Merge
1. All of step 4 green: remove the yellow marks and `@fix` tags (new LLD version is final), set the pseudo-code `@status built`.
2. Merge the branch into main with a merge commit message `fix(<scope>): <what> [DEF-<MODULE>-nnn][US-...][ST-...]` with the test counts and the scan result. Never force-push, never skip hooks.
3. Do not push to a remote unless the owner has said so for this run.

### 6. Update the register (it is the record)
Copy `DEFECT-REGISTER.md/.csv` to `docs/defects/archive/` first. Then set: `Merged to main` (commit and date), `Fix proposed in` (final LLD version), `Retest result` (counts and folder), `Status = Merged`. Add the line to the card. Run `maintain-rtm` so the RTM shows the defect, the commit and the test. Re-render the register HTML with `create-epic-lld/scripts/render_md.py` and check links (0 broken).

### 7. When a defect is held
Leave main as it was; delete the branch only if it holds no work worth keeping (otherwise rename it `held/DEF-...`). The defect stays `Fix accepted`. Write in the card: which pre-check or test failed, the output, the date. Tell the owner. The owner decides: send back to review (`Changes needed`), re-plan (carry-over count +1, new fix release and sprint), or reject.

## Partial batches and linked defects (reference section 9a)
- Defects not on the list are never touched; defects on the list merge **independently**: one held defect does not stop the next.
- A **linked group** (same LLD file, class, contract or screen) merges in the order given. After the first merges, the rest are re-checked against it: if the overlap changes the meaning of a later fix, hold it and send it back to review. If any one of the group fails, **hold the whole group and restore main to its state before the group** (the branch is not merged).
- A defect carried over to the next sprint keeps status `Fix accepted`, gets a new fix release and sprint, and the carry-over count is raised by one.
- S1 and S2 cannot be carried past a gate. If one is held, say so first in the summary.

## Summary at the end (always)
A table: merged (ID, commit, tests, scan), held (ID, reason, next step), not on the list (ID, status). The count line: "merge list 6: 4 merged, 1 held, 1 carried over". State which defects now wait for `Verified` (the retest in `run-tests`) and which gate rules are affected. Tell the owner which links work only after the site is published.

## Rules that always hold
- Only `Fix accepted` defects, only from the owner's merge list.
- Documents before code: the LLD and pseudo-code are in step before a line of code changes.
- Main is never left half-changed. A failure leaves main exactly as it was.
- Never edit a test to pass, never delete evidence, never overwrite an earlier version (versions go to `archive/`).
- Never change the recommended fix. A different idea is a new review, not a merge.
- A new class is never added without a line in the LLD.
- Keep the skill client-agnostic: names, paths and IDs come from the project.
- Plain language, short sentences, tables, explicit counts. Blue text is "Suggested - to confirm".

## Folder and page rules (project standard)
- One folder per module under `docs/modules/<MODULE-CODE>/`; the defect register and fix copies are project-wide under `docs/defects/`.
- Every HTML page has a left menu (use the skill renderer); earlier versions go to `archive/`; a new document or skill is added to `docs/MASTER-INDEX.md`.

## Related skills
`dev-from-lld` (same tests-first and regression rules), `create-epic-lld` (LLD versions, `check_pseudo.py`), `create-subtasks` (`check_subtasks.py`), `maintain-rtm` (traceability), `run-tests` (retest, `Verified` or `Reopened`; planned), `plan-module-completion` (gates).

## Version history
| Version | Date | Change |
|---|---|---|
| 1.0 | 27 Nov 2026 | First version, from the defect reference v0.2 (fix review, merge, reopen, partial batches) |

## Prevention before Verified (added 30 Nov 2026, v1.1)
In step 6 also set the register columns of the prevention practice: **Prevention status** (Built when the prevention action was merged with the fix, otherwise the sprint and tasks that build it), **Artifacts to update** (each LLD or other file that changed, with the new version). The defect may be set to `Verified` only when its prevention action is at least Planned in a named sprint (skill `analyse-defect-trends`, rule 3); otherwise it stays `Merged` and the owner is told.
