---
name: create-epic-lld
description: Create the Low-Level Design (LLD) of one EPIC as one HTML-first document (Markdown source) with slices per story, class and method inventory, sub-task ID reservation, contract ownership, an Integration and Dependencies section, build order and test plan, and later the pseudo-code files. Works for any <CLIENT> project that went through create-epics and create-user-stories. Version 1.2 (27 Nov 2026: OWASP control table per epic (section 7a), reuse of the platform security classes, `@owasp` tag in pseudo-code, test plan by type, `check_owasp.py`, defect-fix marks; v1.1 in archive/). Earlier: 1.0 pilot 24 Nov 2026; 1.1 high-fidelity design 26 Nov 2026.
---

# create-epic-lld (v1.7)

Pipeline: `FRD -> EPICS -> USER STORIES -> LLD (+ pseudo-code) -> SUB-TASKS -> sprint plan`.
This skill does **not** replace `/create-lld` or `FINAL-SKILL-06`; it borrows their slice idea and diagrams and adds the epic-level rules below. Do not edit those files.

## Inputs (read only)
1. Epic JSON, stories JSON (`stories.json`: stories, contracts, entities, integrations, algorithm steps, class hints).
2. Project Foundation (conventions, data model, security, reuse register, environment list).
3. Coding and Documentation Standard (limits, trace tags, class RTM block, living-LLD rules).
4. HLD (project structure, security, data dictionary) and the existing source (starter back end, front end).
5. (v1.2) The epic's **security acceptance criteria** (`AC-SEC-...`), the stories' `owasp` fields, and the **LLD of the Security Baseline epic** (the platform security classes: access guard, validator, audit interceptor and so on). The platform security LLD is an ordinary epic LLD; later epics only reuse it.

## Output (one folder per epic: `docs/modules/<MODULE>/lld/<EPIC>/`)
| File | When |
|---|---|
| `LLD-<EPIC>-<title>-vX.Y.md` and `.html` | Pass 1. HTML is made with `scripts/render_md.py` (Mermaid diagrams, blue text) |
| `pseudo-code/` (same tree as the repository) | Pass 2, after the LLD is accepted |
| `archive/` | Earlier versions; never overwritten |

The Word file is made only when the user says the set is stable.

## Sections of the LLD (fixed order)
1. Purpose, scope, status (stories, contracts, screens, sources, version).
2. Approach in plain words (reuse first, thin controllers, small classes, one contract owner, assume never block).
3. Reuse and change register for the epic: platform vs domain, with the action for each item.
4. Architecture: back-end diagram, status diagram where there is a lifecycle, front-end folders.
5. Data: link to the foundation data model; a read/write table per story. Do not repeat the schema.
6. Slices, one per screen group and layer. Each has: a file table (file, class and methods, story, contract, **reserved sub-task ID**), a steps table for non-trivial methods (steps and `Class.method` dependencies), and a sequence diagram for key flows.
7. Contract ownership (owner story, user stories). Do not repeat the contract tables.
7a. **Security controls (OWASP control table)** (v1.2, see below). Placed after section 7 so that the existing section numbers do not change.
8. **Integration and Dependencies**: what the epic needs from others (status, where used, how reached, stand-in until it exists), what other epics need from it, risks.
9. Build order (by dependency, not by story number; sprint allocation comes at sprint planning).
10. Test plan summary (tool, count, result folder), **by test type**: unit (J), API (P), end-to-end (E), contract (C), **security (S)**, UX, and the workflow (`WF-`) and integration (`IT-`) journeys the epic takes part in. Say which are counted from the stories' test plans and which come from the OWASP table. The dedicated OWASP, negative-case and performance suites (letters O, N, F) are listed here by name once their skills exist.
11. Open points with a suggested answer (blue until confirmed).
12. Version history.

## Rules
- **Sub-task IDs** are reserved here: `ST-<EPIC short>-<story no>-<BE|FE|IN>-<nn>`. The sub-task step adds detail and never changes an ID.
- **Class limits** of the Standard hold at design time: split a service when it would pass 250 lines or 30 lines per method.
- **Ports for other epics.** Work owned by a later or parallel epic is reached through a named interface with a stand-in; mark it TBD-Future and never block on it.
- **Trace.** Every class and method named in the LLD carries the story and contract IDs it serves; the same IDs go into the tags of the code (R1), with "In plain words" and `@dependencies` (R2) and a class RTM block (R3).
- **Reuse first.** Read the existing source and say, per item, keep, extend, replace or remove. Do not design what exists.
- **Colours.** Black is stated or agreed; blue is "Suggested - to confirm". Never call a suggestion a "proposal" if Proposal is a business object in the project.
- **Plain language**: short sentences and tables; explicit counts.

## Security controls and the OWASP control table (added v1.2)

Security is designed here, once, and built during `/dev`. The platform-wide controls live in the LLD of the **Security Baseline epic**; every other epic **reuses** them and writes only what is specific to its screens and APIs.

**Section 7a, one table, columns in this order** (the checker reads them):

`Code | Control (plain words) | Story or contract | Class.method | Sub-task | Epic criterion | Reuse or new`

- **One row per control**, grouped under the codes A01 to A10. **Every code A01 to A10 appears at least once.** Where a code does not apply, the row says `N/A` in the Class.method column and gives the **reason** in the last column (for example "no file upload and no outside call in this epic"). Never leave a code out and never invent a control to fill a row.
- **Class.method** is the class and method of a slice of this LLD (or of the platform security LLD when the last column says Reuse; then name the platform class and state the LLD it comes from).
- **Sub-task** is the reserved ID of the slice's file-table row. **Epic criterion** is the `AC-SEC-...` it makes true; the same ID is in the story's `owasp` field.
- **Reuse or new.** `Reuse <platform class>` when the control already exists; `New` only when the epic needs something the platform does not give (then add it to the reuse register in section 3 with the action "add to platform" or "epic-specific", and say why).
- Colour: black for what is stated or agreed, blue `{blue}` for "Suggested - to confirm".

**Codes in plain words** (for the writer): A01 who may do what (server-enforced, record level) · A02 protection of sensitive data and secrets · A03 untrusted input (validation, safe queries, safe display) · A04 flaws in the flow itself (order of steps, repeat actions, limits) · A05 settings and defaults (headers, error detail, debug off) · A06 libraries and their versions · A07 sign-in, session, passwords · A08 integrity of files, updates and data in transit between parts · A09 audit and logging · A10 calls to other addresses made on a user's behalf.

**Wording.** Call it the **secure coding baseline**. The code letters are an internal tag; customer documents do not claim OWASP compliance or certification. Controls built ahead of a change request keep the `{blue}CR-baseline` mark from the epic.

**Pseudo-code tag.** The pseudo-code of a class that carries a control has the tag `@owasp A03 AC-SEC-<SCREEN>-nn` in the class block (codes A01 to A10, then the criterion). `/dev` reads it: the class is not "built" until the security test of that criterion (`S`) passes.

**Slices.** A slice's steps table names the control step inside the method it protects (for example "refuse when the caller does not hold the role; write the audit entry"), so the test and the code know what to prove. Do not describe a platform control again; name it and its LLD.

## Living LLD (rules passed to /prd and /dev)
1. The pseudo-code files carry the full header, class RTM block and method blocks, `@status pseudo` and `@lld <file> <version>`; bodies are `// TODO:` steps.
2. `/prd` copies the pseudo-code into the real source folder, then elaborates it; `@status` goes `pseudo -> elaborated -> built`.
3. When the code changes on the ground, update the LLD and its pseudo-code in the same piece of work and raise the version. The old version moves to `archive/`.
4. No class is added to the code without a line in the LLD; if needed, update the LLD first.

## Pseudo-code header (Standard v0.3)
Every pseudo-code file header carries `@lld`, `@lld-file`, `@pseudo-source`, `@lld-synced` and `@status pseudo`. A class that carries a security control also has `@owasp <code> <AC-SEC-id>` in its class block (v1.2; checked by `check_owasp.py --pseudo`, not by `check_pseudo.py`). Run `scripts/check_pseudo.py --root <project> --lld-dir docs/modules/<MODULE>/lld/<EPIC> --files <folder>`; it must print RESULT: PASS. Only `/prd` copies pseudo-code into the source folder, one story at a time.

## Checks before sharing
- Every story of the epic appears in at least one slice; every contract has an owner.
- Every sub-task ID is unique and follows the pattern.
- No class in a slice breaks the limits.
- Every TBD-Future dependency has a port and a stand-in.
- HTML opens; Mermaid diagrams draw (needs internet for the CDN); links are checked.
- (v1.2) `python -I scripts/check_owasp.py --lld <LLD md> --stories <stories.json> --require` prints RESULT: PASS: all of A01 to A10 present (control or N/A with a reason), every control names a class and a sub-task that are in a slice, every control cites an `AC-SEC-` criterion that a story uses (and no story criterion is missing from the table). After pseudo-code is written, add `--pseudo <pseudo-code folder>`: every control class has an `@owasp` tag with its code. LLDs written before v1.2 pass without `--require` (the check says "not applicable") and are not changed.

## Defect fixes in the LLD (added v1.2)
A defect fix is first shown in the LLD (documents before code). The copy that carries the fix marks the changed text with `<mark class="fix">...</mark>` (shown as a strong yellow by `scripts/render_md.py`) and the changed pseudo-code methods with `@fix DEF-<MODULE>-nnn`. The fix copy lives under `docs/defects/fixes/DEF-<MODULE>-nnn/` until the `merge-accepted-fixes` skill makes it the next LLD version (old version to `archive/`) and removes the marks. A fix that changes a control also updates section 7a. Rules: `reference/DEFECT-SEVERITY-v0.2.md`.

## Pilot lessons (24 Nov 2026)
- Starter code may name its API app differently from the design; the register records the rename.
- A key that can be edited by a business rule (for example an employee code editable until first sign-in) must not be the primary key.

Note (25 Nov 2026): `scripts/render_md.py` now adds a sticky left-hand menu built from the `##` and `###` headings (with 4 or more headings), highlights the section being read and shows a Menu button on a phone. Use it for every LLD, sub-task, story and PRD page.

## Folder and page rules (project standard, added 26 Nov 2026)
- **One folder per module.** Every artifact of a module lives under `docs/modules/<MODULE-CODE>/` (the code only, for example `ADM-A1`, because Windows stops at 260 characters in a path): `epics/<epic-folder>/`, `stories/<epic-folder>/`, `lld/<EPIC>/` (with `pseudo-code/`), `subtasks/<EPIC>/`, `coverage/`, `rtm/`, `test-results-index/INDEX.md`, and `MODULE-HOME.md`. Project-wide papers stay in `docs/` (foundation, standards, module-checklist, releases, master index). To find the module of an epic, look for the epic id under `docs/modules/*/` or read `docs/module-checklist/MODULE-CHECKLIST.md`.
- **Every HTML page has a left menu** (sticky on a wide screen, a Menu button on a phone, built from the headings). Use the skill's renderer, which adds it; never publish a hand-written page without it. A page with fewer than four headings gets more headings (for example "Related documents") rather than going without a menu.
- Earlier versions go to `archive/` inside the folder that holds the file; a new version is a new file.
- A new document or skill is added to `docs/MASTER-INDEX.md`; a new module gets a `MODULE-HOME.md`, a row in `docs/modules/README.md` and a row in the module checklist.

## High-fidelity design (added 26 Nov 2026, v1.1)
Each front-end slice lists its HF screens and states, the ported stylesheet it uses (`check-hf-fidelity`, step 2), and the component that draws each HF block (frame, header, card, alert, contact box). The foundation list (section 6.0) holds the stylesheet port and the shared frame component once per IA. The pseudo-code header of a front-end file carries `@hf <screen id>`. The test plan section lists the `UX-*` test cases (one per screen and state) next to the unit and journey cases.

## Where copied pseudo-code goes (v1.3)
`scripts/copy_pseudo.py` has the option `--layout flat|nested`.
- `flat` (the default, unchanged): every file is written to the same relative path as the pseudo-code.
- `nested` (for a project whose structure rule is **one folder per component**): a component file `src/features/<f>/components/<Name>.tsx` or `src/components/<area>/<Name>.tsx` is written to `<Name>/<Name>.tsx` with an `index.ts` (`export * from './<Name>';`) that carries the same trace tags; imports change one level (`'./X'` becomes `'../X'`, `'../x'` becomes `'../../x'`); a file in a feature root (not `index.ts`) is refused. The `@pseudo-source` tag keeps pointing at the design file, so the pseudo-code and the LLDs do not move.
- Tests: `python -I scripts/test_copy_pseudo_layout.py` (3 cases; the flat layout is checked to be unchanged).
- Set the layout once per project in the project notes and pass it on every copy.
- (v1.4) **Controllers by module:** with `--layout nested`, a controller `apps/<app>/src/controllers/<name>.controller.ts` is written to `controllers/<module>/<name>.controller.ts` with its imports one level deeper. Give the module for each controller: `--controller-module <name>=<module>` (repeat the option). A controller with no mapping is refused, naming the rule; nothing is guessed. `--layout flat` leaves controllers where the pseudo-code has them. Tests: `scripts/test_copy_pseudo_layout.py` (6 cases).

## Notes added in v1.5 (from the 23-epic run)

- `scripts/check_owasp.py` and `scripts/check_pseudo.py` now read EVERY file under the pseudo-code folder (pipeline, infrastructure, SQL, Markdown and script items too), not only .ts/.tsx/.py. Older copies are in `archive/`.
- Pass 2 (pseudo-code) works from the LLD alone. Keep one small "notes" script per epic for the facts the LLD does not state (limits, retention); every guessed value goes to the decisions list as a suggestion.
- Read the screen references in every line form the LLD uses: a "HF screens and states" line, a "High-fidelity screens" line, or a table with Screen id / Screen / States to build. Take the real state keys from the HF page (`data-states`), so the UX ids match the pages.
- A security criterion proved in one story but built in another is written as "also proved here, built in another card" and cites the card; it is not repeated as new work.
- Thin steps (a step that only says "call the service") are a defect: each step names the check, the data it reads and the error it returns.

## Libraries of the HLD (added v1.6): never ask to be told
The technology stack of the HLD is binding on the LLD and on the pseudo-code, without any mention in the prompt.

1. **Read the stack first.** Before pass 1, read every row of the HLD technology stack (layer map and supporting libraries), for the presentation layer and the back end.
2. **Stack map.** If `docs/foundation/stack-map.json` does not exist, write it from the HLD (start from `templates/stack-map.example.json`, keep only what the HLD names, add a rule for every other library of the HLD that has a recognisable file). When the HLD changes, change the map in the same piece of work.
3. **LLD section "3a. Libraries from the HLD".** A table: concern, library and version, the classes or files of this epic that use it, and the foundation sub-task that installs and configures it if it is not yet in the project. A library of the HLD that this epic has no use for is listed as not used here. A wish to use something else is an open point for the owner; never substitute silently.
4. **Pseudo-code uses the library.** Each file carries the real `import` lines of its libraries and the library's own shape (for example a query or mutation hook, a state-library store, a form-library form with a schema, an ORM model), with `// TODO:` steps inside. A plain class with a hand-made listener list, loader or validator where the HLD names a library is a defect of the design.
5. **Check.** `python -I scripts/check_stack.py --root <project> --files docs/modules/<MODULE>/lld/<EPIC>/pseudo-code --lld <latest LLD md>` must print RESULT: PASS before the pseudo-code is shared. Read the per-rule file counts: a rule that should have matched and shows 0 means the map or the file layout is wrong.

## Data access, database and start-up (added v1.6): part of every epic that keeps data
Fakes are for unit tests. They are never the only implementation. The LLD of such an epic has, without being asked:
- the database engine, ORM or query builder and migration tool of the HLD, named in section 3a;
- per table: the **migration** (with a real timestamp name, up and down), the **model**, and the **repository with a database implementation** beside any in-memory fake;
- the **module wiring** that provides the database implementation at run time, and the **app start-up** (`main.ts` or equivalent) that boots it, with its settings and a health check. If the platform does not have a database connection or a startable app yet, these are the **first sub-tasks of the foundation list**;
- **integration tests on a real database engine** (a local container), including one that proves a tenant or owner cannot read another's rows where the data is scoped, and the seed data the tests and a local run need;
- a slice file table that lists all of the above with sub-task IDs, so that the sprint plan cannot leave them out.

## Schema design against the HLD data dictionary (added v1.7)
The HLD data dictionary is a **design suggestion**. The **migrations are the authority**. A difference is allowed; a difference that nobody recorded is a defect. These rules hold for any ORM and migration tool the HLD names (ObjectionJS on Knex, Prisma, or another).

### Before pass 1: read the dictionary table by table
Read the data dictionary appendix and the logical data model of the HLD, not only its security and data sections. Name them in "Sources read".

### Section "5a. Data dictionary reconciliation"
One row for every dictionary table the epic owns or writes, and one for every table the LLD adds:

`HLD table | LLD table | Columns missing, added or changed | Decision | Reason`

- **Decision** is one of `same`, `changed`, `later` (name the epic that adds it), `not needed`, `new (not in HLD)`, or `open` (blue, with a suggested answer).
- Compare **column by column**, including keys, unique rules, indexes, defaults and the retention rule of the table's note.
- A table of the dictionary that no epic claims is listed in the foundation document, so it cannot be lost.

### Schema quality checks (run over every table before pseudo-code)
1. **Table names** are the real names, spelled the same in the LLD, the pseudo-code and the migration or schema. A class or file suffix such as `_model` is never part of a table name.
2. **Tenant or owner scope**: the column, the data-layer filter and the database rule (for example row-level security). Say which tables are platform tables with no tenant column.
3. **Foreign keys** between tables, including the tenant column where rows are scoped. A missing key has a stated reason (for example an id that points at more than one table).
4. **Times**: `created_at` on every table; `updated_at` on every changeable table, and say what sets it.
5. **History**: a choice or state that must be proved later (consent, approval, price, permission) is kept insert-only, not overwritten.
6. **Retention**: every retention rule of the HLD has a named clean-up job, with the access it needs. Rows of unfinished flows that hold personal data have one too.
7. **Repeat safety**: a repeat-protection record keeps a hash of the request, so a reused key with another request is refused.
8. **One home for a secret**: passwords and tokens are stored in one place. Check that the tenant rules of that place let every kind of user use it.
9. **Links to other areas**: each role or record that is limited to a dealer, branch or unit holds that id, or the LLD says where it comes from.
10. **Languages**: a text shown to users has a place for every language the product offers.
11. **Failure facts**: queued work and jobs keep who asked, the state and the last error.

### How the rules look in the ORM of the project
Write the LLD and pseudo-code in the terms of the HLD's ORM. Do not copy another project's wording.

| Item | ObjectionJS on Knex | Prisma |
|---|---|---|
| Table definition | Knex migration file and a model class | `model` in `schema.prisma` (map the table name with `@@map`) and the SQL migration under `prisma/migrations/` |
| Partial or filtered unique index, row policy, trigger, grant, check | SQL in the Knex migration | Hand-written SQL added to the migration (`prisma migrate dev --create-only`, then edit) |
| Foreign key | `REFERENCES` in the migration; `relationMappings` in the model | `@relation` fields in the schema |
| `updated_at` | Database trigger or a model hook | `@updatedAt` is set by the Prisma client only; use a trigger if anything else writes |
| Changing a built table | New migration file | Change `schema.prisma` and add a new migration |

For another tool, add the same rows to the Project Foundation before the first LLD.

### Built tables
An applied migration is never edited. A correction is a new migration with its own sub-task ID, plus the changes to the model, repository and service that use the column.
