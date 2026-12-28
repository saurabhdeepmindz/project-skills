---
name: create-openapi-contract
description: Create and keep the API contract of an API or SDK platform - one OpenAPI 3.1 file (operations with permanent contract IDs, shared conventions, webhooks), an optional internal-interface file, a contract register, the API rules (versioning, breaking changes, deprecation) and an offline Swagger page - before the epics and stories name their calls; later compare the contract with the code. Generic for any project that delivers an API or an SDK; paths, groups, numbers and ID areas come from the HLD. Includes references/contract-conventions-template.md, references/api-rules-template.md, assets/swagger-ui (Apache-2.0), scripts/check_contract.py, scripts/diff_contract.py and scripts/render_openapi_page.py. Version 1.0 (11 Dec 2026).
---

# create-openapi-contract (v1.0)

The contract is the one place that says what the API accepts and returns. The stories, the LLD, the test cases, the code and the SDK all point at it by **contract ID** and never copy it. It is written **before the code** (contract-first) and, once the code exists, **checked against the code** so that the two cannot drift apart.

Pipeline position: after the HLD (API groups and conventions), the FRD (features) and the coding standard (`@contract` tag); before `create-epics` and `create-user-stories`, which read the register. Later: `create-epic-lld` (contract ownership), `create-test-cases-functional` (type C), `dev-from-lld`, `create-sdk`.

## Inputs (read only)
1. The HLD: the API section (style, versioning, envelope, pagination, idempotency, rate limits, auth, async work, API groups with base paths and main consumers, webhooks), the security section, the non-functional numbers.
2. The FRD: features per module and the screen or wireframe each API call serves.
3. The secure-coding baseline: the standard failure body, headers, public-route list, rate-limit and size rules.
4. The coding standard: ID patterns and the `@contract` tag.
5. `references/contract-conventions-template.md` and `references/api-rules-template.md` (reusable assets; do not edit for one project).

## Outputs
| File | Where |
|---|---|
| `<api>.v1.json`: the public and console contract (OpenAPI 3.1, with webhooks) | `docs/openapi/` |
| `internal-<name>.json`: an internal interface, not for outside callers (only if the HLD has one) | `docs/openapi/` |
| `CONTRACT-REGISTER.md` and `.html` (ID, operation, group, owner story, consumers, status) | `docs/openapi/` |
| `API-RULES-v<N>.md` and `.html` | `docs/openapi/` |
| `index.html` with `vendor/` (offline Swagger page of the public file) | `docs/openapi/` |
| Entry in `docs/MASTER-INDEX.md` | |

## Steps

### 1. Read and list the facts
Table of facts with the HLD section for each: base path and version prefix, envelope, error body, auth methods, pagination, idempotency header, rate-limit headers, async rule, webhook signing, support window for old versions, API groups (name, base path, consumers). A fact nobody stated is written in blue as "Suggested - to confirm". If the HLD and the security baseline disagree (for example two error bodies), **stop and show the owner both statements**.

### 2. Decide the operations (one at a time with the owner when open)
- One operation per user-visible action. Each gets a permanent **contract ID** `API-<AREA>-nn`: the area is a short code of its API group (for example `DOC` for documents); `nn` counts up inside the area and is **never reused or renumbered**. A removed operation keeps its ID as `x-status: removed`.
- Each operation records: method, path under the version prefix, tag (group), the FRD features it serves (`x-frd`), the screens (`x-screens`), and who calls it.
- Internal interfaces (for example between services) go in their own file and are never published on the page or in the SDK.

### 3. Write the contract (draft)
Start from the conventions template: shared components (envelope, error body, parameters for pagination and idempotency, rate-limit headers, security schemes, standard error responses). Then add every operation with `x-contract-id`, `x-frd`, `x-status: draft` and the standard error responses. Request and response detail is filled **only** for operations the next epics need; the rest stay `draft` and are completed by their stories (`x-status: detailed`) and, when built, set to `built`. Never invent a field: a field nobody stated is `{blue}` in the description and listed as a query.

### 4. Check
```
python -I scripts/check_contract.py --contract docs/openapi/<api>.v1.json --base /api/v1 [--write-register docs/openapi/CONTRACT-REGISTER.md] [--refs docs/modules]
```
Must print RESULT: PASS (rules in the script header).

### 5. Publish for review
```
python -I scripts/render_openapi_page.py --folder docs/openapi --files <api>.v1.json --title "<product> API"
```
Writes `index.html` and copies `vendor/`. The page opens offline and sends nothing out. Production servers never serve the page or the file (docs profile test in the security baseline). Open the page and say what you saw.

### 6. Keep it true
- **Owner first.** A contract changes in its owner story first; every consumer story is told. The register's status column follows `draft` → `detailed` → `built`.
- **Breaking changes.** Before a new version of the file replaces the old, run `scripts/diff_contract.py old.json new.json`. Any breaking change means a **new version prefix** and a deprecation notice (rules paper). Archive the old file.
- **After build: drift test.** Export the OpenAPI file from the running code (framework tool) into a temporary file and compare: `check_contract.py --contract <contract> --against <export>`. A route in the code and not in the contract, or the reverse, fails the build. The test template is in the rules paper (section "Contract test").
- **SDK.** The SDK version tracks the contract version (rules paper).

## Rules that always hold
- The contract is the source: code is changed to match it, not the reverse, unless the owner changes the contract first.
- Contract IDs are permanent. One ID per operation, one owner story.
- Every operation has the standard error responses and a security entry; a public operation says why.
- No example data from a real customer; examples are synthetic.
- The skill stays client-agnostic: names, paths, numbers and areas come from the project files.
- A number from the HLD marked suggested stays marked `{blue}` in the contract and in the rules paper.

## Related skills and files
`create-hld` (API section), `create-secure-coding-baseline` (error body, public routes), `create-coding-standard` (`@contract`), `create-user-stories` (contract register and ownership), `create-epic-lld` (contract ownership section), `create-test-cases-functional` (C cases), `dev-from-lld`, `create-sdk`, `maintain-rtm`.

## Version history
| Version | Date | Change |
|---|---|---|
| 0.1 | 9 Dec 2026 | Placeholder |
| 1.0 | 11 Dec 2026 | First real version: contract-first workflow, conventions and API-rules templates, `check_contract.py`, `diff_contract.py`, `render_openapi_page.py`, offline Swagger assets (swagger-ui-dist 5.36.0, Apache-2.0) |
| 1.1 | 27 Dec 2026 | From a second project: one file per base path (a project with `/api/customer/v1`, `/api/admin/v1`, `/api/public/v1` has three files, one generator); health probes sit outside the base path (mark them absolute and run `check_contract.py --allow-path /health/live /health/ready`, values separated by spaces); `scripts/merge_contracts.py` joins the files for tools that read one contract (the test-data seed script); on Windows Git Bash set `MSYS_NO_PATHCONV=1` when passing `/api/...` arguments or the shell rewrites them; keep a generator script (a Python file that writes the three files) when the contract has more than about 50 operations, and name Python keywords by another keyword argument (`asyn`, not `async`) |
