# Defect severity, record and fix loop — reusable for any project (v0.1)

Version 0.1 · 27 Nov 2026 · severity names and gate rules accepted by Saurabh on 27 Nov 2026. Items marked **[S]** are Deepmindz suggestions that become rules when this document is accepted. It is read by `run-tests`, `dev-from-lld`, `maintain-rtm` and `plan-module-completion`. No other skill defines severity again. A project may override the examples and the numbers in its foundation document; it may not rename the four levels.

[TOC]

## 1. Severity and priority are different things

| | Severity | Priority |
|---|---|---|
| Question it answers | How bad is it? | How soon do we fix it? |
| Values | S1 Critical, S2 High, S3 Medium, S4 Low | P0, P1, P2 (the labels already used in task files) |
| Who sets it | The tester proposes; the owner confirms | The owner |
| Changes when | The facts of the defect change | The plan changes |

A defect always has both. Severity drives the release gate (section 4). Priority orders the work inside a sprint.

## 2. Severity levels

| Level | Name | Meaning | Examples (generic) | Effect on release |
|---|---|---|---|---|
| **S1** | Critical | The system or a core process is unusable, or data or security is at risk, and there is no workaround | A core approval or business flow cannot finish. A user without the right role can perform a restricted action. Data is lost or corrupted. A confirmed injection or broken access control. A crash at sign-in | **Blocks** sprint close, release gate, UAT and go-live |
| **S2** | High | A main function is broken or wrong but a workaround exists, or a security weakness is real but hard to exploit | A wrong amount or status is shown. A timer or SLA is calculated wrongly. A required role screen is missing. A weak session setting. A performance miss of more than 2× the threshold | **Blocks** a release gate and go-live. Fixed in the same release, or the owner records a decision |
| **S3** | Medium | A function works with a limited effect, or a rare case fails | A wrong validation message. A wrong sort order. A report column is misplaced. A performance miss of up to 2× the threshold. A visible difference from the high-fidelity (HF) screen | Does not block. Fixed within the sprints the owner agrees |
| **S4** | Low | Cosmetic or minor, no effect on the work | A typo. A small spacing difference. A help-text issue | Does not block. Fixed when convenient |

## 3. Rules that set or change the level

1. **Security floor.** A confirmed issue in the OWASP classes A01 (broken access control), A02 (cryptographic failures), A03 (injection), A07 (identification and authentication failures) is at least **S2**. It is **S1** when it can be used without signing in, or when it exposes data of other users.
2. **Performance rule.** Thresholds come from the project's NFR section, not from this file. A miss up to 2× is **S3**; more than 2× is **S2**; a breach of the availability target is **S1**. Results from an environment smaller than production are marked "indicative", and the level is proposed, not final.
3. **HF difference.** A difference from the HF page is **S3** by default and **S4** when cosmetic. A difference the owner has accepted (`check-hf-fidelity`) is not a defect.
4. **Workaround.** If the user can finish the task another way, the level drops by one. A security defect never drops below S2 because of a workaround.
5. **Data rule.** Anything that can lose, change or leak business data without the user's intent is at least S2.
6. **Tester proposes, owner confirms.** Until confirmed, the level is shown in blue as "Suggested".
7. **No downgrading to pass a gate.** A level is changed only when a fact changes, with a reason and a date in the history.

## 4. Release gate rules

| Gate | Rule |
|---|---|
| Sprint close | 0 open S1 and 0 open S2 |
| Release gate and UAT entry | 0 open S1 and S2. Open S3 each has a plan (a sprint or a date). S4 allowed |
| Module completion testing | Same as release gate, plus 0 open S3 raised by a security or workflow test |
| Go-live | 0 open S1 and S2. Every open S3 is listed and accepted by the owner |

The counts allowed for S3 and S4 are set by the project; this file does not fix them. A gate that fails is reported by `run-tests` as **NO-GO** with the list of defects that caused it.

## 5. The defect register

One register per project: `docs/defects/DEFECT-REGISTER.md`, with `.csv` (for Excel) and `.html` (left menu, built with the skill renderer). A defect lives longer than a test run, so it is never kept inside a run folder; the run folder only links to it. The register is a living file: copy the old version to `docs/defects/archive/` before an edit. A row is never deleted; a wrong row is set to Rejected with a reason.

### 5.1 Columns

| Group | Column | Notes |
|---|---|---|
| Identity | **ID** | `DEF-<MODULE>-nnn`, permanent |
| | Title | One line, what is wrong |
| | Found on | Date, build or commit, environment, run folder |
| Trace | Test case, story, sub-task, FRD ID, workflow step | Taken from the failed test; the RTM shows the same |
| Rating | **Severity** | S1 to S4 (blue until confirmed) |
| | Priority | P0 to P2 |
| Evidence | Steps, expected, actual, evidence path | Screenshots and traces from the run folder |
| **Cause** | **RCA: category** | One of the categories in section 6 |
| | **RCA: why it happened** | Two or three plain sentences: the cause, not the symptom |
| | **Escaped from** | The step that should have caught it: requirement, story, LLD, sub-task, code review, unit test, regression |
| | **Prevention** | What changes so it does not come back (a rule, a test, a check) |
| **Fix** | **Recommended fix** | A short text plus a link to the detail (section 7) |
| | **Fix detail link** | The LLD section, pseudo-code file or sub-task where the fix is shown |
| | Impact | Other stories, contracts, screens or modules that the fix touches |
| **Agreement** | **Developer decision** | `Pending`, `Agreed` or `Disagreed` (section 8) |
| | Decision by, date, note | Who agreed, when; a reason if Disagreed |
| **Plan** | **Defect sprint** | The sprint planned for the fix (section 9) |
| | Fix commit, retest result | Filled when fixed and retested |
| Life | **Status** | Open, Analysed, Agreed, Planned, In fix, Fixed, Verified, Closed, Deferred, Rejected |
| | Owner, closed date | |

### 5.2 Status flow

`Open` (tester logs it with evidence) → `Analysed` (RCA and recommended fix written) → `Agreed` (developer decision is Agreed) → `Planned` (given a defect sprint) → `In fix` → `Fixed` → `Verified` (the failing test passes and the regression is green) → `Closed`.

Side exits: `Deferred` (owner's decision, with a reason and a date; S1 and S2 cannot be deferred past a gate), `Rejected` (not a defect; the reason is recorded, for example a test error or an accepted difference).

## 6. RCA categories

Every defect gets exactly one main category and may name a second. The category lets the project see where defects come from.

| Category | Meaning |
|---|---|
| Requirement | The need was missing, unclear or changed |
| Design | The story, contract or LLD was wrong or incomplete |
| Coding | The code did not do what the design said |
| Test gap | A test was missing or too weak to catch it |
| Data or configuration | Wrong seed data, setting or environment value |
| Integration | A hand-over between modules or with an outside system failed |
| Security control | A control from the secure coding baseline was missing or wrong |
| Performance or sizing | The design or the environment cannot meet the NFR |
| UX or HF | The screen differs from the HF page |
| Third party | A library or service behaved differently from its documentation |

At each release gate, `run-tests` prints a count by category and by "escaped from", so the team can see which step lets the most defects through.

## 7. Recommended fix and how it is shown

The recommended fix is written so that the developer sees **exactly where** to change, before touching code.

1. **Short text in the register.** What to change and why, in two or three sentences.
2. **A fix detail link** to the place that holds the detail. Use, in this order: (a) the LLD section and the pseudo-code file of the story, (b) the sub-task card, (c) a small separate fix note `docs/defects/fixes/DEF-<MODULE>-nnn.md` when the fix needs more than the LLD shows.
3. **Highlighting.** **[S]** In the LLD copy that carries the fix, the changed parts are marked with a **yellow background**: in Markdown use `<mark class="fix">text</mark>`; the HTML shows it with a yellow background (the browser's default for `mark`; add a `mark.fix` style to the renderer if a stronger colour is wanted). A change in a table cell marks the cell text. In a pseudo-code file the changed steps carry the tag `@fix DEF-<MODULE>-nnn` on the method, so a search finds every fix. The mark is removed in the next LLD version, after the defect is Closed.
4. **A fix to the LLD is a new LLD version.** The current LLD rules hold: the old version moves to `archive/`, `@lld-synced` is updated and `check_pseudo.py` must pass. The fix mark belongs only to the new version.
5. **Impact line.** If the fix changes a contract, a data entity or a screen, the register says so, and the owner of that contract is told (the existing contract rule).

## 8. Developer agreement

- The developer reads the RCA and the recommended fix and sets **Developer decision**: `Agreed` means "I will fix it as recommended".
- `Disagreed` needs a note with another cause or another fix. The owner decides. If the owner accepts the other fix, the recommended fix is rewritten and the decision is asked again.
- A defect moves to `Planned` only after `Agreed`.
- If the code differs from the recommended fix at the time of the fix, the LLD and the register are updated first, as for any LLD change.

## 9. Defect release and defect sprint

- **Collect.** After a test run or a release gate, all defects that are `Agreed` and not yet planned are grouped. S1 and S2 go first.
- **Plan.** A **defect release** is planned as one or more sprints through the normal `/prd` step: the sprint's `TASKS.md` has one task per defect (or per small group of related defects), each task naming the defect ID, the sub-task, the failing test and the recommended fix.
- **Sprint rules.** The defect sprint follows `/dev` (tests first: the failing test is the first test; regression baseline and closing; security scan). The fix is Verified only when the failing test passes and the closing regression is green with none lost.
- **Capacity.** The share of a sprint used for defects is set at sprint planning; this file does not fix it. **[S]** S1 defects interrupt the current sprint and are fixed at once.
- **Link to the estimate.** In a fixed-bid project, defects found against the agreed scope are fixed within the fixed-bid buffer; a new or changed need is a Change Request, not a defect. The RCA category **Requirement** is how the two are told apart.

## 10. How other skills use this file

| Skill | Use |
|---|---|
| `run-tests` | Logs a defect for each failure, proposes the severity from this file, applies the gate rules and prints GO or NO-GO |
| `dev-from-lld` | Reads the defect tasks of a defect sprint; closes a defect only when Verified |
| `maintain-rtm` | Shows open defects by severity per story; a story with an open S1 or S2 is not Done |
| `plan-module-completion` | Uses section 4 for the module completion testing release and regression releases |
| `create-test-cases-*` | A test case names the severity it would carry if it fails, as a hint to the tester |

## 11. Open points

| # | Point | Suggested answer (blue until confirmed) |
|---|---|---|
| 1 | How many open S3 are allowed at go-live | The project sets the number in its foundation document |
| 2 | Share of a defect sprint for defects | Set at sprint planning |
| 3 | Time limit to fix by severity (for example S1 within 2 days) | The project sets it in its plan; not fixed here |

## 12. Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | 27 Nov 2026 | First version. Four severity levels and gate rules accepted by Saurabh; register columns include RCA, recommended fix, developer decision and defect sprint |
