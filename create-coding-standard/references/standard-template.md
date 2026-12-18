# Coding and Documentation Standard

<!--
TEMPLATE of the skill create-coding-standard v1.1. Generic: no project names.
How to use: copy to docs/standards/CODING-AND-DOCUMENTATION-STANDARD-v0.1.md.
1. Replace every {{placeholder}}.
2. Where you see <!-- CHOOSE-BEGIN slot:option --> ... <!-- CHOOSE-END -->, keep ONE option per slot: delete the other options and
   delete the CHOOSE lines of the one you keep.
3. A section that does not apply keeps its heading and says "Not applicable - <reason>".
4. Delete this comment. check_standard.py fails while any {{ }} or CHOOSE marker is left.
-->

[TOC]

## 1. Purpose and status

This standard says how every source file of {{project}} is written and documented, so that **any line of code can be traced back to a requirement** and any developer can understand a method without reading its body. Folders and layers are in {{structure document}}; security controls are in {{security baseline}}; colours, fonts and sizes are in {{system design}}. This standard does not repeat them.

| Item | Value |
|---|---|
| Built from | {{HLD version and sections}} · {{structure document version}} · {{team guideline, if any}} |
| Applies to | {{languages and tools: back end, data layer, Python services, front end, tests, pseudo-code in the LLD}} |
| Status | {{Draft or Accepted, by whom, date}}. Items marked [S] are suggestions to confirm |

**Golden rule:** documentation is written before the code is merged. A file that does not pass the checklist in section 13 is not merged.

## 2. Hard limits

| Limit | Back end | Front end | If exceeded |
|---|---|---|---|
| Class or component length | 250 lines (without imports) | 200 lines | Split: read and write services, a mapper, a validator; for a screen, smaller components |
| Method or function length | 30 lines | 30 lines | Extract a private helper; guard clauses at the top |
| Parameters | 4 | 4 (props: 7) | Use a DTO or a props object |
| Nesting depth | 3 | 3 | Return early; extract |
| Exported classes per file | 1 | 1 component per file | Related small types (under 40 lines) may share a file |

Enforced by: {{lint rule or script name}}. Python services use the same numbers with `ruff` complexity and length rules.

## 3. File header

Every source file starts with a header before the first import (TypeScript: a `/** */` block; Python: the module docstring). It names the file, its module and its purpose in plain words.

```ts
/**
 * @file    {{example-file.service.ts}}
 * @module  {{ExampleModule}}
 *
 * @description
 * {{One line of what it is.}} In plain words: {{what happens for the user.}}
 *
 * @author  {{team name}}
 * @version 1.0.0
 * @since   {{YYYY-MM-DD}}
 */
```

- `@author` is the team, not a person's e-mail.
- A file with no class or method (an `index.ts`, interfaces, constants, a decorator file, a Python `conftest.py`) carries `@story` and `@subtask` in its header.
- A file that is generated, or copied from a vendor, is listed in the allow-list and carries `@generated` or `@vendor`.
- Pseudo-code files in the LLD add `@lld`, `@lld-file`, `@pseudo-source`, `@lld-synced` and `@status` (section 10).

## 4. Trace tags

The tags sit in the doc block **above every class and every public method** (and above every React component, hook and page). A private helper needs only `@story`.

| Tag | Meaning | ID pattern | Made by | Required |
|---|---|---|---|---|
| `@story` | The user story or stories | `{{US-...}}` | `create-user-stories` | Every public method, class and no-class file |
| `@subtask` | The sub-task that builds it (the LLD reserves the ID) | `{{ST-...}}` | `create-epic-lld`, `create-subtasks` | Every public method |
| `@contract` | The API contract used or owned, or `none` | `{{API-...}}` | `create-epics`, `create-openapi-contract` | Every route, service method that serves one, and API client |
| `@ac` | Acceptance criteria the method satisfies | `{{AC-...}}` | `create-user-stories` | Every public method |
| `@epic`, `@frd`, `@workflow`, `@screen` | Epic, FRD requirement, workflow, screen | {{patterns}} | FRD, IA, `create-epics` | Optional on methods; filled in the class block |
| `@owasp` | Security control the class carries, with its criterion | `A01..A10 AC-SEC-...` | `create-secure-coding-baseline` | Classes that carry a control |
| `@tc` | Test case the test proves | {{TC-...}} | test-case skills | Every test |
| `@rtm` | Class block listing epics, stories, workflows, FRD, contracts | generated | script `{{rtm script}}` | Every class (written by the script, never by hand) |
| `@dependencies` | `Class.method` calls | free | author | Service methods only |

Rules:
1. Only IDs that exist in the epic, the stories or the LLD may be written. An unknown ID fails the check.
2. A method that serves several stories lists all of them.
3. A change of requirement changes the tag in the same commit.
4. A tag not made by any step in the table is not allowed.

### 4.1 Plain words and documentation of a method

Every class and public method has: a one-line summary; **"In plain words:"** one or two sentences a business reader understands (no framework words); the tags of section 4; `@param`, `@returns`, `@throws` that do not repeat the type; and `@example` where it helps (examples must compile).

```ts
/**
 * {{Creates a user with the roles given on the form.}}
 *
 * In plain words: {{the administrator fills in the form and presses Save; this saves the person.}}
 *
 * @story    {{US-...}}
 * @subtask  {{ST-...}}
 * @contract {{API-...}}
 * @ac       {{AC-...}}
 *
 * @dependencies {{UserRepository.create, AuditService.record}}
 *
 * @async
 * @param dto - {{What the form sent}}
 * @returns {{The saved user}}
 * @throws {DuplicateException} {{Already used (HTTP 409)}}
 */
```

## 5. Back end

<!-- CHOOSE-BEGIN backend:nestjs -->
### 5.1 Layers and files (NestJS)

| Layer | Rule |
|---|---|
| Controller | Thin: route, guards, pipes, call one service method. No business rule |
| DTO | Validation with `class-validator` (or the shared schema library); one exported class per file; every field commented |
| Service | The business rules. Described by an interface (`I...Service`) and injected by token; consumers never import the concrete class |
| Repository | Contract plus implementation (section 6) |
| Policy | "Who may do what" checks |
| Exception | Documented with its HTTP code and an example: `class XNotFoundException extends NotFoundException` |

Folder names and layer order are in {{structure document}}. Interface first; `{@inheritDoc}` on the implementation; `@private` helpers get a short block comment.

### 5.2 Logging and errors

| Level | Use |
|---|---|
| `debug` | Method entry and exit (development only) |
| `log` | A significant business event, for example "tenant suspended" |
| `warn` | A recoverable problem |
| `error` | An exception, always with the stack |

Never swallow an unknown error: wrap it in a typed exception that keeps the cause. Never log a password, token, key or document text. Every log line carries the request and tenant identifiers where they exist.

### 5.3 API documentation

Every route has an OpenAPI summary, its parameters and responses, and names its contract ID (`@contract`). The OpenAPI document is {{generated or hand-kept}} and checked by {{contract test}}.
<!-- CHOOSE-END -->
<!-- CHOOSE-BEGIN backend:other -->
Write the equivalent rules for {{framework}}: layers, injection, validation, exceptions, logging, API documentation. Keep the limits of section 2.
<!-- CHOOSE-END -->

### 5.4 Settings and start-up checks

- Every timeout, threshold, lock-out rule, token life and cookie attribute is declared once in the configuration layer and read through the typed configuration service. A service or controller never holds such a number or flag as a literal (catalogue control SC-A05-07).
- Every application and command-line tool checks its required settings when it starts and refuses to start, naming the missing setting. The check covers database, cache, security, identity-service and other integration settings. A setting read by code is also declared in the configuration layer and in the example environment file; no undocumented reads.
- The checking schema lives beside the configuration, not in each application, so that a new entry point cannot skip it.

### 5.5 Effects after commit

- A database transaction holds only database and audit writes. Cache clears, session revokes, queue messages and mail happen after the commit succeeds (SC-A04-07).
- When delivery must not be lost, write an outbox record in the same transaction and let a relay publish it.
- A read between the write and the commit must not be able to refill a cache with the old value.

### 5.6 Sessions and refresh tokens

- A refresh token is checked and marked used in one atomic step (one conditional update, one script), never as a separate read and write (SC-A07-09). Two simultaneous requests with the same token give one success and one refusal.
- Every way a session can end (sign-out, time-out, token reuse, lock, role removal, administrator action) calls one shared session-end function that revokes the session, removes it from the user's active list and writes the audit entry (SC-A07-10).

## 6. Data layer

<!-- CHOOSE-BEGIN data:mongoose -->
### 6.1 Mongoose (ODM)

| Item | Rule |
|---|---|
| Schema file | One schema per file; class or schema constant named `<Entity>Schema`; collection name plural snake_case through the `collection` option |
| Fields | camelCase; every field has a doc comment and a validator where the contract has a rule |
| Tenant | Every tenant-owned collection has a `tenantId` field, and every index starts with it |
| Timestamps | `timestamps: true`; the actor of a change goes to the audit log, not into extra fields |
| Access | Services use the repository contract; only repository implementations import Mongoose models |
| Filter | The tenant filter is applied once, by the base repository; raw model access is for seeds, jobs and tests only |
| Queries | No string-built filters; operators come from an allow-list; `lean()` for reads that return DTOs |
| Migrations | A change to a shared structure is a numbered script with the epic and story in its header; a script that has run in a shared environment is never edited |
| Seeds | In one seed folder, documented like any file |

### 6.2 Repository: contract plus implementation

```
repositories/<entity>/
  contract.ts    I<Entity>Repository and its token
  mongo.ts       the only file that imports the Mongoose model
  index.ts       exports
```
Services depend on the token, never on Mongoose. A repository method returns a domain type or a DTO. Each method has the standard block and `@dependencies <model>.<operation>`.
<!-- CHOOSE-END -->
<!-- CHOOSE-BEGIN data:prisma -->
### 6.1 Prisma (ORM)

| Item | Rule |
|---|---|
| Model | PascalCase singular; table snake_case plural through `@@map`; fields camelCase with `@map` |
| Comments | `///` on every model and field, with the stories that use it |
| Tenant or company | A column on every owned table, first in every index; the filter is applied once by a client extension |
| Timestamps | `@default(now())`, `@updatedAt`; the actor goes to the audit log |
| Version | Pinned; generated client folder is not committed and is skipped by lint |
| Migrations | `prisma migrate dev --name <story-or-topic>`; never edited after a shared run |
| Access | Only repository implementations import the client |
<!-- CHOOSE-END -->
<!-- CHOOSE-BEGIN data:other -->
Write the equivalent rules for {{data layer}}: names, comments, tenant column and index, timestamps, migrations, who may import the client.
<!-- CHOOSE-END -->

## 7. Python services

<!-- CHOOSE-BEGIN python:fastapi -->
| Item | Rule |
|---|---|
| Version and tools | {{Python version}}; dependencies in `pyproject.toml` with a lock file; `ruff` (lint and format), `mypy` strict on libs, `pytest` |
| Names | snake_case files, functions and variables; PascalCase classes; folders as in {{structure document}} |
| Header | Module docstring with `@file`, `@module`, `@description` (the same tags as section 3) |
| Methods | A docstring with a one-line summary, "In plain words:", the trace tags of section 4, `Args`, `Returns`, `Raises` |
| Routers | Thin: validate with Pydantic, call one service, return; no database access |
| Schemas | Pydantic models, one per request and response, every field described; shared with the OpenAPI file |
| Errors | Typed exceptions with a code; one handler produces the standard error body; no stack or library names to the caller |
| Outside calls | One client with timeout, back-off and a breaker; model and queue access behind a port with a fake for tests |
| Logging | Structured; tenant and request identifiers; never document text, keys or tokens |
| Tests | `pytest`; fixtures create and remove their own data; model calls use recorded or fake responses |
<!-- CHOOSE-END -->
<!-- CHOOSE-BEGIN python:none -->
Not applicable - {{reason, for example "the project has no Python services"}}.
<!-- CHOOSE-END -->

## 8. Front end

<!-- CHOOSE-BEGIN frontend:next -->
### 8.1 Styling order (the most important rule)

| Step | Use | Do not |
|---|---|---|
| 1 | A component of {{component library or system design}} through the typed wrappers in the shared UI folder | Build your own modal, tabs, button, card or table when one exists |
| 2 | Design tokens as CSS variables | Write a colour, font or size value by hand in a component |
| 3 | {{Utility CSS}} for layout gaps only (spacing, flex, grid, responsive) | Use it for colours, borders or component looks |
| 4 | A feature style module, only when nothing exists, and only with tokens | Add a new global style file |
| 5 | Inline `style` only for a value known at run time | Use inline style for a fixed value |

Tokens: only {{the token source file}} is edited by hand; the CSS file is generated. A new colour, font or size is added to the tokens first.

### 8.2 Components, hooks and forms

| Item | Rule |
|---|---|
| Page | Tags of section 4 and the route; composes feature components; no data logic |
| Component | Tags, a plain-words line, a props interface with a comment on every prop, one component per file, 200 lines at most |
| Hook | Tags, what it returns, the query key it uses |
| Query keys | One place per feature |
| Forms | {{form library}} with a schema beside the form; field names equal the contract's |
| API client | Generated from the OpenAPI file, or one function per contract; the block names the contract and the error codes handled |
| State | Server data in the query library; screen state local; shared state (session, tenant) in the store; no mock data stands in for an API once the contract exists |
| Test ids | `data-testid="<feature>-<element>"` |
| Features | A feature imports another feature only through its `index.ts` |

### 8.3 Sign-in tokens and security
- The refresh token is held only in an HTTP-only, same-site cookie set by the back end; the front end never reads or stores it.
- The access token is kept in memory only; never in `localStorage` or `sessionStorage`.
- No secret in code. Environment values go through a typed loader; only the public prefix reaches the browser.
- User text is never rendered as raw HTML.

### 8.4 Accessibility and dialogs
- WCAG 2.1 AA. Every control has a label. Status is never shown by colour alone.
- A visible focus ring on every focusable element; never `outline: none` without a replacement.
- Every dialog and drawer uses one shared component with a focus trap; first focus on the first field or the safe button; focus returns to the opener; Escape closes unless the screen says otherwise. Each dialog has a keyboard test.

### 8.4a Field help and errors
- Each field has a stable id for its help text and its error text. The control points to them with `aria-describedby`, sets `aria-invalid` when it is invalid, and every field has a place for its own error (including select lists).
- A form error that appears after a failed save is cleared when the user changes a field that took part in the request.

### 8.5 Storybook
Every shared component has a story with its states (default, loading, empty, error, disabled, dark where it applies). Stories use the real component and tokens. Behaviour is a `play` function that also runs as a test.
<!-- CHOOSE-END -->
<!-- CHOOSE-BEGIN frontend:other -->
Write the equivalent rules for {{front end}}: styling order, tokens, components, hooks, forms, token handling, accessibility, component documentation.
<!-- CHOOSE-END -->

### 8.6 Query-driven screens

Applies when the project has a front end that reads server data.

| Rule | What it means |
|---|---|
| Three states | A screen that waits for data shows pending (an accessible status message), error (an alert with a retry action) and ready. It never renders an empty area while data is undefined. |
| Check again on submit | A selection (for example company, year, owner) is checked against the latest data both before the form is usable and again on submit. Choose a valid default or block the submit with a clear message. |
| Search | Trim and debounce typed search by about 250 to 300 ms. Reset the page to 1 when a filter changes. |
| Retry | Retry only network failures and transient answers (5xx, 408, 429). An ordinary 4xx answer is not retried. |
| Large lists | A list that can pass one page (users, managers, documents) uses server-side search, not a first-page dropdown. In edit mode the saved value stays in the list even when it is outside the current results. |
| One key per resource | One shared hook and one query key for the same resource. No inline key that differs from the shared one. |
| Review then save | When a person reviews changes before saving, capture the edits and the version they reviewed together, and send exactly that pair. A background refresh must not swap in a newer version. |
| Effects | Keep `useEffect` for outside systems (timers, storage, events, redirects). Derive display values during render. |

## 9. Tests

Test first: the test is written before the code, from the story's test plan.

| Layer | Tool | Where | Result folder |
|---|---|---|---|
| Back-end unit | {{Jest}} | beside the code: `*.spec.ts` | {{docs/modules/<MODULE>/test-results-index/...}} |
| Front-end unit and component | {{Vitest and Testing Library}} | beside the code | {{...}} |
| Python unit | {{pytest}} | `tests/` of the service | {{...}} |
| API and contract | {{Supertest or pytest}} | `tests/api/` | {{...}} |
| End to end | {{Playwright}} | `tests/e2e/` | {{...}} (report, screenshots, traces) |

Every test has a header with its test-case ID:
```ts
/**
 * @tc       {{TC-...}}
 * @story    {{US-...}}
 * @ac       {{AC-...}}
 * @contract {{API-...}}
 * In plain words: {{what the test proves.}}
 */
```
1. **No empty test.** A test not written yet is `it.todo('...')` (Python: `pytest.skip` with a reason). Every test is seen failing for the right reason before the code is written.
2. Names read as a sentence; arrange, act, assert in that order.
3. Tests make and remove their own data; they never change seeded rows.
4. Each run is saved in a dated folder and never overwrites an earlier run; a one-line summary lists the stories covered and the counts.
5. A **contract test** exists for every contract.
6. A spec file has the same 250-line limit; shared fakes go in `<name>.fakes.ts`.
7. Coverage target: {{percent from the HLD}}, measured by {{tool}}; it is a floor, not the goal.
8. Test data is synthetic and comes from {{the test-data step}}.

## 10. Pseudo-code and the living LLD

The LLD of each epic comes with pseudo-code files in the same tree as the real repository.

1. A pseudo-code file has the full header, class block and method blocks of this standard. Its header adds `@lld`, `@lld-file`, `@pseudo-source`, `@lld-synced` and `@status pseudo`. Bodies are `// TODO:` steps, one per step of the algorithm.
2. `prd-from-lld` copies the files of the stories in the sprint into the real source folder and never overwrites an existing file. `@status` goes `pseudo`, then `elaborated` when written, then `built` when tested and merged.
3. When the code changes on the ground, the pseudo-code in the LLD is updated in the same piece of work and the LLD version is raised. A class is never added to the code without a line in the LLD.
4. `check_pseudo.py` (skill `create-epic-lld`) runs before a commit and in the build.

## 11. Commits, format and hooks

| Item | Rule |
|---|---|
| Commit message | Conventional: `type(scope): subject`, lower case, no full stop, header at most 100 characters; types `feat fix docs style refactor perf test build ci chore revert` |
| Reference | The body or footer names the story and sub-task: `Refs: {{US-...}} {{ST-...}}` |
| Format | {{Prettier: print width, quotes, trailing commas}}; Python: `ruff format` |
| Hooks | Before a commit: format and lint on the changed files. Before a push: tests of the changed area. A hook is never skipped to merge |
| Branches | {{branch naming and the protected main line from the secure-coding baseline}} |

## 12. Security rules in code

The controls are in {{security baseline}}. In code:
1. A class that carries a control has `@owasp <code> <AC-SEC-...>` in its class block.
2. No secret, key, token or document text in code, logs, fixtures or error bodies.
3. Every cache key and index alias carries the tenant.
4. A security check fails closed: an error inside it refuses the call.
5. No shell command from input; no string-built query; no raw HTML from user text.
6. A dependency is added only through the lock file and passes the dependency audit.
7. A refresh token is used in one atomic step, and every session end goes through the one shared function (section 5.6).
8. Cache, session and mail effects follow the commit (section 5.5); settings are read from central configuration and checked at start (section 5.4).

## 13. Reviewer checklist and automatic checks

For every changed file the reviewer checks:

- [ ] File header present; one exported class per file; limits respected (section 2)
- [ ] Class has the generated `@rtm` block; every public method has the required tags of section 4 with known IDs
- [ ] "In plain words" line present; `@dependencies` present on service methods
- [ ] `@param`, `@returns`, `@throws` match the signature
- [ ] No data-client import outside repository implementations; no `any` without a reason
- [ ] The test for the method exists, has a test-case ID, and its result is saved
- [ ] No secret, password, token or document text in code or logs
- [ ] `@owasp` present where a control is carried
- [ ] No timeout, threshold or cookie flag written as a literal; a new setting is in the configuration layer and the example environment file; the application checks its settings at start
- [ ] No cache clear, session revoke or mail inside an open transaction
- [ ] Refresh-token use is atomic; session ends use the shared function
- [ ] A query-driven screen handles pending, error with retry, and ready; selections are checked again on submit
- [ ] Search is debounced; retry is limited to transient errors; filter changes reset the page
- [ ] A large list has server-side search and keeps the saved value in edit mode; one shared hook and query key per resource
- [ ] A review-then-save screen sends the edits with the version reviewed
- [ ] Field help and errors are linked with `aria-describedby` and `aria-invalid`

Automatic checks: `{{check_headers.py}}` (header, tags, ID patterns, length), {{lint tool}} with the documentation plugin, the structure checker, the dependency audit and the secrets scan of the security baseline. Anything marked "by review" is not enforced by a script.

## 14. Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | {{date}} | First draft from template v1.0 |
