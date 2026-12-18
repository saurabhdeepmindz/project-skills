---
name: create-test-data
description: Create and keep the test data of a project: named data sets (demo accounts by role, companies, masters), a seed script that builds them on an empty test database, a reset script, and a data-set index that every test case names in its "Data:" line. Generic for any <CLIENT> project. Version 1.0 (30 Nov 2026).
---

# create-test-data (v1.0)

Pipeline: `TEST CASES -> TEST DATA (this skill) -> /test`. A test case names its data set; the data set is built by a script, never by hand.

## Output
| File | What |
|---|---|
| `docs/test-data/TEST-DATA-INDEX-vX.Y.md` + `.html` | One row per data set: name, purpose, who uses it (test-case IDs), accounts, how to build it, how to reset it |
| `<repo>/backend/tests/data/` (or the project's equivalent) | `datasets.json` (the sets as data) and `seed_test_data.py` (builds a set through the API or the database), `reset_test_data.py` |
| `docs/test-data/archive/` | Earlier versions of the index |

## Data sets (minimum)
1. **accounts**: one demo account per role of the module (Administrator, Initiator, Processor, ...), with a fixed employee code, a known test password, and the companies and roles it holds. The accounts of the sign-in screen demo list are kept.
2. **companies and years**: at least two companies, so that company separation can be tested, and one financial year each.
3. **states**: a locked user, a deactivated user, a user with a temporary password, a user whose role starts in the future, a user with two roles in two companies, a user without any company.
4. **masters**: the lists the module reads (departments, locations, vendors) in small numbers.
5. **volumes**: a larger set (for example 200 users) for list, search and paging cases; built only when asked.

## Rules
1. Test data lives only in the test and staging databases. A script refuses to run when the environment variable that names the environment is not `test` or `staging` (check it first in the script).
2. Passwords of test accounts are test-only values in the data file; they are never used in any other environment and never appear in production seeds.
3. A script is repeatable: running it twice gives the same state (create or update by key), and `reset` returns to the empty state.
4. Personal data of real people is never used; names are made up. IDs are stable so that test cases can name them.
5. Every data set has an owner and the list of test cases that use it; a set that no case uses is removed at the next review.
6. After a seed, the script prints the counts (accounts, companies, roles, masters) so the run record can quote them.
