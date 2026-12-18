---
name: create-epics
description: Create EPICs (Word + HTML, with screen pictures and a traceability table) from an FRD, high-fidelity screens, IA workflows and an HLD. One epic per task or screen group inside one IA (role). Generic - works for any <CLIENT> project that has those four artifacts. Version 1.1 (27 Nov 2026: security acceptance criteria per screen, security NFR rows, security class marks, Security Baseline epic template; v1.0 in archive/).
---

# create-epics (v1.1)

Builds one EPIC at a time from four artifacts, keeps the FRD ID as the spine, puts a picture of every screen in the epic, and fills the first columns of the traceability matrix (RTM). It replaces `FINAL-SKILL-02-S-create-epics-from-screens.md` for projects that have an FRD, high-fidelity screens, IA workflows and an HLD. The old file stays as it is.

Pipeline position: `FRD -> EPICS -> USER STORIES -> LLD (+pseudo-code) -> SUB-TASKS -> sprint plan`.
Next skill: user stories (written from the screen-wise acceptance criteria of the epic).

## Inputs (read only - never change them)
| # | Artifact | What to take from it |
|---|---|---|
| 1 | FRD master (JSON or document) | Feature IDs and requirement IDs (the spine), black/blue status, field references per screen, open issues |
| 2 | High-fidelity screens + wireframes | Screen list per IA, states (list, form, details, dialogs), live-page links, pictures |
| 3 | IA workflows | Steps, actors, decisions, "what changed" notes, screen per step |
| 4 | HLD | Package and library names, API paths, security rules, integrations, project structure, NFRs |
| 5 | Addenda / change log (if any) | Changes after the contract; they override the FRD where they differ |
| 6 | Coding guidelines (if any) | Naming, class and method documentation rules used in the class inventory |
| 7 | Secure coding baseline (if any): the HLD security section and the platform security LLD (`create-secure-coding-baseline`) | The shared controls the epic reuses, and the control names the security criteria cite. If none exists yet, use the table in "Security acceptance criteria" below and flag the gap in Appendix B |

## Grouping rule
- One epic = one job a user does inside one IA, covering one screen or a tight group of screens.
- Every screen is listed in exactly one epic and carries its own picture and acceptance criteria.
- Every FRD requirement is assigned to exactly one epic. Unassigned list must be empty.
- A requirement of another IA that the epic depends on is listed as a dependency, never copied.
- Expect roughly 25-40 epics for a project of about 50 screens; if more than 40, merge; if an epic has more than 8 screens, split.

## Steps
1. **Scan (read-only).** List FRD sections and requirement IDs for the IA, the screens (HF and wireframe), the IA workflows, the HLD sections. Report counts. Also list the **security-relevant features** of each screen: sign-in or session use, role-restricted actions, data entry (forms), file upload or download, search, outside-system calls, personal or financial data, audit-worthy actions. Report the count per kind.
2. **Assignment map.** Table: epic -> FRD IDs -> screens -> workflows. Show it and wait for approval. No epic is written before the map has zero unassigned IDs.
3. **Screenshots.** Write `shots.json` and run `scripts/shoot_screens.py` (headless Chrome or Edge). One picture per state: list, form, details. Pages that switch state by URL hash are captured per hash. Look at every picture before using it.
4. **Write `epic.json`** (see structure below). Colour rule: text starting with `{blue}` is a suggestion that the client must confirm; everything else is stated or agreed.
5. **Render** with `scripts/render_epic.py epic.json --out-dir <folder>` -> Word + HTML.
6. **Check** (all must pass): every image in the HTML exists; requirement count in the epic = FRD count; every screen appears once; every acceptance criterion has an ID and an FRD ID; every integration is classified; Word has the same number of tables and pictures as expected; **every screen has its security criteria or a stated "none, because ..."; every security criterion has an ID of the form `AC-SEC-<SCREEN>-nn` and an OWASP tag; the security NFR rows (section 13) have a source or are flagged `Requires Customer Input`.**
7. **Publish** two copies: the engineering copy `<repo>/docs/modules/<MODULE>/epics/<epic-folder>/` and the site copy `<site>/Epics/<epic-folder>/` with an index page. Never change an earlier version; a new version is a new file.
8. **Share** what was created and the open points. Wait for the go-ahead before the next skill.

## Epic content - fixed structure (do not rename headings)
Header table - FRD Feature IDs section (with requirement table and counts) - **Screens in this EPIC** (picture, live link, key elements per screen) - Section 1 EPIC Name - 2 Initiative Reference - 3 Summary - 4 Business Context (cites screens as `ID — Name`) - 5 Key Actors - 6 High-Level Flow - 7 Pre-requisites - 8 Trigger - 9 Scope (9a module, 9b features, **9c class and component inventory**, 9d edge cases) - 10 Module / Package Name - 11 Integration Domains - 12 Acceptance Criteria (per screen) - 13 NFRs - 14 Business Value - 15 Integration with Other EPICs - 16 Out of Scope - 17 Risks - Appendix A Traceability (RTM rows) - Appendix B Open Points.

Rules for the sections:
- **Section 9c** lists backend classes, frontend components and integration classes with plain-words purpose, location (from the HLD project structure) and state (existing / new). Names are suggestions; the LLD fixes them. Every class must later trace to a sub-task. Mark each class that carries a security control with the tag `[security]` and name the shared platform class it reuses (for example the access guard or the input validator) instead of inventing a new one.
- **Section 11**: every integration gets one status: INTERNAL-CONFIRMED, INTERNAL-TBD-Future, EXTERNAL-CONFIRMED. A TBD-Future one needs the other epic, an assumed interface and a resolution trigger. TBD-Future never blocks an epic.
- **Section 12**: Given / When / Then, one block per screen, ID `AC-<SCREEN>-nn`, each mapped to an FRD requirement. These become user stories and test cases. Under each screen, a second block **Security acceptance criteria**, ID `AC-SEC-<SCREEN>-nn` (see "Security acceptance criteria" below). Do not rename the section headings; the security block is a sub-heading inside section 12.
- **Section 13**: say where each NFR comes from; anything without a source is flagged `Requires Customer Input`. Add the security rows described below.
- **Appendix A** columns: FRD ID | Source | IA workflow | Screen | EPIC | HLD ref | Acceptance criteria | **OWASP** | User story | LLD file | Sub-task | Test case | Sprint. The OWASP column holds the codes (A01 ... A10) of the security criteria of the row, or `-`. The last five stay empty until their step.
- **Appendix B**: every conflict or gap found between FRD, screens, workflows and HLD, with a suggested decision, **including security gaps** (a control the baseline does not yet name, a role rule that is not stated). Do not decide; the owner decides. These feed the project gap register.

## Security acceptance criteria (added v1.1)

Security is part of the epic, not a separate backlog. Each screen gets security criteria next to its functional ones; the stories, the LLD control table, the sub-tasks and the tests then pick them up. The shared controls are built once in the Security Baseline epic (below) and only **reused** here.

**Wording.** Call the work the **secure coding baseline**. Do not write "OWASP compliance", "certified" or "VAPT" in a customer document; the OWASP code is an internal tag in the OWASP column and in the criterion ID line. If the contract treats formal security testing or compliance as a change request, say in Appendix B that the baseline is built ahead of that decision and mark the criteria `{blue}CR-baseline`, so the later invoice can list exactly what was built.

**Form.** Given / When / Then, the same as functional criteria, plus the tag line `OWASP: A01` (one or more codes) and the FRD requirement it serves (a role rule or the NFR). Example (generic): *Given a user without the approver role, when they call the approve action for a request, then the server refuses with the standard error and writes an audit entry.* `OWASP: A01, A09`.

**Prompts by screen feature** (use the Scan list from step 1; write a criterion for every prompt that applies, or write "none, because ..."):

| Feature on the screen or API | Ask | OWASP |
|---|---|---|
| Role-restricted action or data | Who may do this? What happens to others (server refusal, not only a hidden button)? Can one user reach another user's record by changing an ID? | A01 |
| Sign-in, session, password, SSO | Lock-out, session timeout, one session rule, reset flow, local-login fallback, no sign-in detail in errors | A07 |
| Form or free-text field | Server-side validation of type, length and format; safe display of what was typed; safe use in queries and searches | A03 |
| File upload or download | Allowed types and size, content check, storage outside the web path, who may download | A03, A04, A08 |
| Money, status or approval change | Is it done once only (repeat or double-click), in the right order, by the right role, and logged? | A04, A01 |
| Personal or sensitive data | What is shown, masked or stored; protected in transit and at rest | A02 |
| Call to or from another system | Is the caller known; are timeouts and failures handled; can the address be set by the user | A10, A05 |
| Audit-worthy action | Who, what, when are logged; is the log tamper-evident; are failures logged | A09 |
| Libraries and configuration of the epic | Any new library; any new setting or header that changes a default | A06, A05 |

**Rule.** A criterion states **behaviour that a test can check**, never a control technique ("use bcrypt" belongs in the HLD or the LLD, not here). Each criterion maps to an FRD requirement or to a security NFR row; if it maps to neither, it is a suggestion and is written in blue.

**Section 13 security rows.** Add, with their source and `{blue}CR-baseline` where the contract treats them as a change request: access control (server-enforced, role-based), authentication and session rules, input validation, protection of sensitive data, audit logging, secure configuration and dependency checks. Source = the secure coding baseline (HLD security section) or the contract; no source = `Requires Customer Input`.

## Security Baseline epic (platform epic, one per project)

The shared controls are one epic, written first and built in the first sprint, so that every module reuses them. Use this skill with these fixed contents (names are suggestions; the platform security LLD fixes them):

| Group | Typical content |
|---|---|
| Access control | Authentication guard, role and permission guard, record-level (owner) check, standard refusal response |
| Input handling | Request validation pipe, output encoding, safe query helpers, file-upload checks |
| Session and credentials | Session or token handling, lock-out, password policy, SSO and local-login fallback |
| Audit and logging | Audit interceptor, security event log, no secrets in logs |
| Configuration and delivery | Security headers, rate limiting, secret handling, dependency and static scan in the build |
| Error handling | One failure body, no internal detail leaked |

Its acceptance criteria are `AC-SEC-PLT-nn`, one per control above, written like any other criterion (testable behaviour). Its screens list is empty; say so. Every other epic lists it under section 15 (Integration with other EPICs) as `INTERNAL-CONFIRMED` once it exists, or `INTERNAL-TBD-Future` with an assumed interface before. It never blocks an epic.

## epic.json structure
```
{ "meta": {"file_stem","title","subtitle","colour_note"},
  "header": [[label, value], ...],
  "blocks": [ {"t":"h2|h3|h4|h5|p|note|ul|ol|table|img|code|pagebreak", ...} ] }
```
`table`: `headers`, `rows`, optional `widths` (percent). `img`: `file` (relative to epic.json), `caption`, `link`. Inline `**bold**`, `` `code` `` and plain URLs are honoured. Prefix `{blue}` marks a suggested cell, row label or paragraph (only at the start of the text).

## Rules that must always hold
- Never write an epic before the assignment map is approved.
- Never leave a requirement or a screen unassigned or in two epics.
- Never invent business context; cite the screen, workflow or FRD ID.
- Never mark an NFR as confirmed without a source.
- Never leave a screen without security criteria or a written reason; never state a security criterion as a technique.
- Never describe the secure coding baseline as OWASP compliance, certification or testing in a customer document.
- Never call a suggestion a "proposal" if the project uses Proposal as a business object; use "Suggested".
- Keep the skill client-agnostic: client names, colours and URLs come from the project, not from this file.
- The pictures are snapshots; the live page is the master. Re-run step 3 after any screen change.

## Needs on the machine
Python 3 with `python-docx` (`python -m pip install python-docx`) and Chrome or Edge for the pictures. If no browser exists, take the pictures where one exists and copy the PNGs back.

## Lessons from the pilot (EPIC-ADM-01, Users, Roles and Permissions)
- Reading the FRD, three screens and two workflows already exposed 10 open points (rule conflicts between FRD, screens and HLD). Expect this; list them, do not hide them.
- Modal dialogs are not captured by URL hash; describe them in text or capture them with a scripted click in a later version of `shoot_screens.py`.
- Update this section after each epic.

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.
