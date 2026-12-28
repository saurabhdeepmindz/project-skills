---
name: create-secure-coding-baseline
description: Create the secure coding baseline of a web project - one decision document (scope position, applicability of each control, project component per control, tools), the HLD security section where it is missing, and the inputs for the Security Baseline epic, its stories, platform security LLD and sub-tasks - from a reusable catalogue of 63 controls mapped to the OWASP Top 10 list. Controls are written as testable behaviour, built during /dev and proved by security tests. Generic for any <CLIENT> web project; makes no compliance, certification or penetration-test claim. Includes references/control-catalogue.md and scripts/check_baseline.py. Version 1.0 (27 Nov 2026).
---

# create-secure-coding-baseline (v1.2)

Security is decided **once** per project and then reused by every module. This skill makes that decision, writes it down, and feeds it into the normal pipeline so that the controls are designed in the LLD, built in `/dev` and proved by security tests, with no separate backlog.

Pipeline position: `FRD -> HLD -> **SECURITY BASELINE** -> Security Baseline epic -> stories -> LLD (7a) -> sub-tasks -> /prd -> /dev`, written **before the first module's epics**, so every epic can reuse it (`create-epics` v1.1 input 7).

**Wording rule.** Call it the **secure coding baseline**. The A-codes (A01 to A10) are an internal tag taken from the OWASP Top 10 **2021** list and are the permanent spine of the control IDs; the catalogue ends with a **crosswalk to the 2025 list**, so a project can name the 2021 or the 2025 code in its reports. Say in the baseline document which list the project's contract names. Never write "OWASP compliance", "certified", "penetration tested" or "VAPT" in a customer document unless a contract line says so. Independent verification, penetration testing, certification and compliance programmes are separate scope.

## Inputs (read only)
1. The HLD: its security and authentication sections, integrations, deployment and non-functional numbers. If there is no security section, this skill writes one (step 6).
2. The contract, the estimate and any addenda: **what the contract says about security work**. Read the actual clauses.
3. The project foundation (stack, decisions already taken, reuse register, standards).
4. The FRD and the role list (who may do what), the data dictionary (sensitive fields), the integration list.
5. `references/control-catalogue.md` (63 controls A01 to A10, cross-cutting records, tooling categories, 2025 crosswalk). This is the reusable asset; do not edit it for one project: add project controls as `SC-A<code>-P<nn>` in the project baseline.

## Outputs
| File | Where |
|---|---|
| `SECURITY-BASELINE-vX.Y.md` and `.html` | `docs/foundation/` (project-wide). Earlier versions go to `archive/`; a new version is a new file |
| HLD security section (only if missing) | in the HLD, through `create-hld`, as a new HLD version |
| Input for the Security Baseline epic | the criteria list of the baseline document; the epic itself is written with `create-epics` |

## Steps

### 1. Scope decision (before anything else)
Write the **scope decision** table of the baseline document: for each item, the contract position (with document and clause), the decision for the project, and who decided and when. The three items are: role-based access testing; building the controls; independent verification, OWASP-style testing, penetration testing and certification.
- **Consistency check (mandatory).** Read the HLD, the estimate, the addenda and every customer-facing paper that mentions security. Every one must state the same position. If two documents disagree (for example one says the controls are built at no charge and another says they will be invoiced after approval of a change request), **stop and show the owner the two statements and their locations**. Do not choose. Record the decision in the baseline and list the documents to change.
- Each control gets a scope value: `In scope` (inside the contract), `CR-baseline` (built ahead of a change request that is not yet approved; tracked by `maintain-rtm` so it can be listed later) or `Out` (not built).

### 2. Facts the applicability depends on
Fill the "Facts" table: stack, sign-in model, roles and data scope, sensitive data classes, uploads, outside calls, document signing, hosting and environments, non-functional numbers. The answers decide which controls apply.

### 3. Start the baseline document
```
python -I scripts/check_baseline.py --init docs/foundation/SECURITY-BASELINE-v0.1.md --project "<name>"
```
It writes the document with all catalogue controls listed (`Applies = TBD`) and empty decision sections. It refuses to overwrite a file.

### 4. Decide every control
For each row of the control table:
- **Applies**: `Yes`, or `N/A - <reason>` (at least 8 characters; for example "no file upload in this product"). Never delete a row and never leave TBD.
- For `Yes`: the **project component** (class, library, folder or setting that builds it; reuse names the HLD or the starter already has before inventing), the **criterion** `AC-SEC-PLT-nn` (one per control, numbered in table order), the **test** kind (API, Browser, Static, Config, Process), the **evidence or tool**, and the **scope**.
- Put project numbers in the behaviour text or in section 7 (lock-out count and time, session times, password rules, limits). Take them from the contract or HLD; a number nobody stated is written in blue as "Suggested - to confirm".
- Controls the project needs that the catalogue lacks are added as `SC-A<code>-P<nn>`; tell the owner so the catalogue can be improved.

### 5. Choose the tools
Fill the **Security tooling** table: static analysis, dependency audit, secrets scan (required), dynamic scan and configuration check (optional). The tool names are the project's choice; they are what `/dev` and `run-tests` run. If a category has no tool yet, say so; `/dev` will not print a security banner for a check that was not run.

### 6. Write the HLD security section if it is missing
If the HLD has no security design, add a section (new HLD version through `create-hld`) with: identity sources, token and session rules, password policy, role and data-scope model, the control table (A01 to A10: control, where it lives), sensitive-data rules, and a statement of what is outside scope. If the HLD already has it, **do not rewrite it**: map each HLD row to catalogue controls and list what the catalogue has that the HLD lacks in the baseline's "Gaps and open points" table, each with a suggested answer.

### 7. Shared platform components
Fill section 6 of the baseline: the components every module will reuse (access guards, record-scope filters, validation, output encoding, audit writer, rate limiter, security headers, file checks, outside-call client) with their folder and the controls they carry. These are what the platform security LLD describes once.

### 8. Check
```
python -I scripts/check_baseline.py --baseline docs/foundation/SECURITY-BASELINE-vX.Y.md [--epic <Security Baseline epic.json>]
```
Must print RESULT: PASS: every catalogue control has a row, every `Yes` row is complete, every code A01 to A10 is covered, the tooling table names the three required tools, the scope decision is filled, and (with `--epic`) the criteria of the table and of the epic are the same set.

### 9. Feed the pipeline (one thing at a time, with the owner's go-ahead)
1. **Epic.** `create-epics` writes the **Security Baseline epic**: one criterion `AC-SEC-PLT-nn` per applicable control, grouped by the content groups of that skill. Re-run step 8 with `--epic`.
2. **Stories.** `create-user-stories`: Backend stories with `platform: true`; each carries the criteria it makes true, with the `owasp` field (the code of each control) and its `S` tests.
3. **LLD.** `create-epic-lld` for the Security Baseline epic: section 7a lists every control as **New** with its class and method; all other epics later write `Reuse <platform class>`.
4. **Sub-tasks.** `create-subtasks`: cards with the OWASP row; foundation cards (story 000) for shared components.
5. **Sprint 1.** `/prd` and `/dev` build it first. Until it is built, other epics name their reuse as TBD-Future with an assumed interface and a stand-in; the stand-in is removed when the platform class exists.
6. **Module profile.** From then on a module adds only what is specific to its screens: security criteria per screen (`create-epics` prompt table), stories with `owasp`, and LLD rows that say Reuse.

## After the build: keep it true
- **Defects feed back.** A defect with RCA category **Security control** (`reference/DEFECT-SEVERITY-v0.2.md`) is a hole in the baseline or in its use. After the fix, ask: is the control missing from the catalogue, wrongly marked N/A, or just built wrongly? Change the baseline (a new version) or the catalogue (new version, never renumber) and record it in the version history.
- **Changes in the product.** A new upload, a new integration, a new sign-in method or a new data class changes the "Facts" and may turn an N/A into Yes. Revisit the table, then raise criteria through a change to the Security Baseline epic.
- **Scope changes.** When a change request is approved or refused, update the scope column and the scope decision table. `maintain-rtm` lists the CR-baseline work for the invoice.
- **Testing skills.** The security and OWASP test-case skills take the **Behaviour to prove**, the **Test** kind and the **Floor** severity from this table and the catalogue; do not restate them elsewhere.

## Rules that always hold
- Controls are written as **behaviour a test can check**, not as techniques.
- One criterion per control; the criterion ID is the same in the baseline, the epic, the stories, the LLD (7a), the sub-task card and the test.
- Never drop a catalogue row: decide Yes or N/A with a reason.
- Never choose between two disagreeing documents about scope: show the owner both.
- Never claim compliance, certification or testing that was not done. A confirmed gap is reported with the severity floor of the catalogue.
- Keep the skill client-agnostic: names, numbers and tools come from the project files.
- Plain language, tables, explicit counts ("59 controls: 57 Yes, 2 N/A; 43 CR-baseline"). Blue text is "Suggested - to confirm".

## Folder and page rules (project standard)
- Project-wide papers live in `docs/foundation/`; the epic, stories, LLD and sub-tasks of the Security Baseline epic live in a module folder of their own (for example `docs/modules/SEC/`).
- Every HTML page has a left menu: render with `create-epic-lld/scripts/render_md.py`. Earlier versions go to `archive/`. A new document or skill is added to `docs/MASTER-INDEX.md`.

## Related skills and files
`create-epics` (Security Baseline epic, security criteria), `create-user-stories` (`owasp`, `S` tests), `create-epic-lld` (section 7a, `check_owasp.py`), `create-subtasks` (OWASP row), `dev-from-lld` (security gate, tools), `prd-from-lld`, `maintain-rtm` (CR-baseline list), `run-tests` and the test-case skills (planned), `reference/DEFECT-SEVERITY-v0.2.md` (severity floors, RCA category).

## Version history
| Version | Date | Change |
|---|---|---|
| 1.0 | 27 Nov 2026 | First version: 41-control catalogue, baseline document template, `check_baseline.py` (`--init`, `--baseline`, `--epic`) |
| 1.1 | 29 Nov 2026 | Catalogue v0.2: 59 controls (18 added from the OWASP Top 10 2025 guide; SC-A06-03 now required), crosswalk to the 2025 list; older files in `references/archive/` |
| 1.2 | 12 Dec 2026 | Catalogue v0.3: 63 controls (4 added: SC-A04-07, SC-A05-07, SC-A07-09, SC-A07-10, from the review findings of a delivered project); older files in `references/archive/` |
| 1.2.1 | 27 Dec 2026 | Note only (catalogue not renumbered): a project with an AI assistant should record a candidate control for prompt-injection and unsafe-output handling (user text and retrieved content are data, not instructions; the model's output is checked before it is shown or acted on), and list it as an open point in the baseline until the catalogue gets it (catalogue v0.4). Found in a project with a learner-facing assistant |
