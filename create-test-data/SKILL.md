---
name: create-test-data
description: Create and keep the test data of a project: named data sets (demo accounts by actor, tenants or companies, states, masters, sample files, volumes), a contract-driven seed script that builds them on an empty test environment, a reset script, a check, and a data-set index that every test case names in its "Data:" line. Generic for any project; works for ERP-style and for document or API products. Version 1.1 (11 Dec 2026).
---

# create-test-data (v1.1)

Pipeline: `TEST CASES -> TEST DATA (this skill) -> /test`. A test case names its data set; the data set is built by a script, never by hand. The sets can be planned before the test cases and the system exist (`--phase planning`); the `usedBy` lists are filled when the test cases are written.

## Output
| File | What |
|---|---|
| `docs/test-data/TEST-DATA-INDEX-vX.Y.md` + `.html` | One row per data set: name, purpose, owner, test cases that use it, how to build and reset it, accounts, open points (template: `references/index-template.md`) |
| `<tests>/data/datasets.json` | The sets as data (template: `references/datasets-template.json`) |
| `<tests>/data/` scripts | `seed_test_data.py`, `reset_test_data.py`, `testdata_lib.py`, `check_test_data.py` (copied from `scripts/`) and, for a document product, `make_sample_pdfs.py` |
| `<tests>/data/samples/` | Generated sample files and `manifest.json` |
| `docs/test-data/archive/` | Earlier versions of the index |

## Data sets (use the ones that fit; name them with the project's own words)
1. **Masters**: platform-wide lists the others need (plans, providers, price tables); built first (`runOrder`).
2. **Units**: at least two separate units (tenants, companies) so that separation can be tested, each with its small tree (workspaces, departments).
3. **Accounts**: one demo account per kind of user (actor or role), with fixed names, test-only passwords (`TEST-` prefix) and e-mail addresses on a reserved domain (`example.test`). Where users are created by sign-in through an identity service, the account is listed here and set in a test identity file; the script builds what the API can build (for example an application key).
4. **States**: the unusual cases: a locked user, a deactivated user, a user in two units, a user with no unit, a role that starts in the future, a unit that is suspended, being deleted or over its quota, an expired key. A state the API refuses to create is listed with a note on how it is set (for example by changing the test database).
5. **Samples** (document products): synthetic files: text, table, form, scanned, password-protected, corrupt, wrong type, large (built on demand, never committed) and an anti-virus test string (only on request; antivirus tools may remove it). `make_sample_pdfs.py` writes them and a `manifest.json` (kind, pages, size, text characters, expected outcome). The files carry a random id, so no hash is kept.
6. **Volumes**: larger sets for list, search, paging and load cases; `onRequestOnly`.

## How seeding works
`datasets.json` names every entity with a contract operation ID (`x-contract-id` of the OpenAPI file). `seed_test_data.py` looks the method and path up in the contract, finds an existing item with the `find` operation (so a second run creates nothing new), creates it with `operation`, and runs the `after` calls (for example suspend a tenant). `ref:<key>` in a body or path parameter is replaced by the id built earlier in the run. `as` names a different token variable for an entity (for example a tenant administrator). `reset_test_data.py` removes in reverse order with each entity's `remove` operation. `--dry-run` prints the plan and checks every operation against the contract, and needs no server: use it as soon as the contract exists. Bodies follow the contract; when an operation's fields are written in detail, re-check the bodies.

## Rules
1. Test data lives only in the test and staging environments. Both scripts refuse to run unless the guard variable (`environmentGuard`) names an allowed environment; `check_test_data.py` fails if production is allowed.
2. Passwords of test accounts start with `TEST-`, are used nowhere else and never appear in production seeds. No e-mail address of a real mail provider.
3. A script is repeatable: running it twice gives the same state, and reset returns to the empty state. It prints the counts after a seed, so the run record can quote them.
4. No personal data of real people and no document of a real customer; names and files are made up. Keys are stable so that test cases can name them.
5. Every data set has an owner and the list of test cases that use it; a set that no case uses is removed at the next review (warning while planning, error when ready).
6. Calls that cannot be made by the API (identity users, a past expiry date) are listed as notes, never silently skipped.

## Check
`python check_test_data.py --data datasets.json --index <index.md> --samples <folder> [--min-units 2] [--phase planning|ready]` — rules D1 guard, D2 set fields, D3 duplicate set, D4 test cases named, D5 duplicate key, D6 contract operation exists, D7 test-password prefix, D8 real-looking e-mail, D9 minimum units, D10 index lists every set, D11 sample files match the manifest. Prints `RESULT: PASS` or `FAIL`.

## Tests
`python -I scripts/test_skill.py` (7 cases: no client or project name inside the skill; the guard refuses outside test and when production is allowed; dry run plans every item without a server; a missing contract operation is named; the check passes good data and names D1, D4, D7, D8; D9; the sample generator writes a manifest). Checked once against a throw-away fake API for a real seed, a second seed and a reset.

## Versions
v1.1 (11 Dec 2026): wording for tenants and actors besides companies; sample-files set and generator; seeding through the OpenAPI contract with dry run; `runOrder`, `as`, `after`; check script; `--phase planning`; templates; tests. v1.0 is in `archive/v1.0/`.
v1.0 (30 Nov 2026): first version (accounts, companies and years, states, masters, volumes; seed and reset scripts).
| 1.2 | 27 Dec 2026 | Several contract files: merge first (`create-openapi-contract/scripts/merge_contracts.py`); items the API cannot create go into the set's `notes` and show as not seedable in the index |
