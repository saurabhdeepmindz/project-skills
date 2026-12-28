# Changelog

## 1.1 - 2026-12-27

- `scripts/merge_contracts.py`; notes on several base paths, health probes outside the base path, Git Bash path rewriting and generator scripts (see the version table in SKILL.md).

## 1.0 - 2026-12-11

- First real version of the skill (step S40). Contract-first workflow in 6 steps: read, decide operations, write the draft, check, publish for review, keep it true (owner first, breaking-change diff, drift test after build).
- Contract ID per operation `API-<AREA>-nn`, permanent; internal interface in its own non-public file.
- `references/contract-conventions-template.md` and `references/api-rules-template.md`.
- `scripts/check_contract.py` (structure, IDs, security, error responses, idempotency, pagination, async, webhooks, placeholders, register writer, reference check, drift check), `scripts/diff_contract.py` (breaking changes between two versions), `scripts/render_openapi_page.py` (offline Swagger page).
- `render_openapi_page.py` shows the contract's `{blue}` marker as a bold [S] on the page.
- `assets/swagger-ui/`: swagger-ui-dist 5.36.0 (Apache-2.0), unchanged, with LICENSE and NOTICE.

## 0.1 - 2026-12-09

- Placeholder created, no workflow yet. Registered as step S40 in `create-pipeline` registry 1.2.
