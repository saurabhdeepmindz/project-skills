---
name: create-test-cases-functional
description: Rules for functional test cases (letters P, E, V, C) of a story, on top of create-test-cases-core. One positive case per acceptance criterion, error and edge cases from the alternative flows, validation cases from the field table, contract cases from the API contract. Generic. Version 1.0 (30 Nov 2026).
---

# create-test-cases-functional (v1.0)

Run `create-test-cases-core` first (it builds the document and the trace). This skill says what a good functional case is and how a gap is closed.

## Case types
| Letter | Source in stories.json | What the case proves |
|---|---|---|
| P | `ac` (one per criterion) | Given / when / then of the criterion, with the exact status code, message or screen state |
| E | `alt`, `errors` | Each alternative flow and each named error (status code, reference shown, attempt counts) |
| V | `vals` | One case per field rule: the boundary (limit, limit+1), empty, wrong type, too long |
| C | `contracts` | Request and response shape of the API (fields, types, codes); refused extra fields |

## Layer
Back-end API cases run as pytest (`backend/tests/api`) against the test-mode API; units as Jest; screens as Vitest (component) and Playwright (browser). One case = one layer; a criterion that spans two layers has one case per layer, with the same `@ac`.

## Writing a case (also the test docblock)
```
@tc TC-<ID> @story <STORY> @ac <AC ID> @subtask <ST id>
In plain words: <one sentence>
Data: <test-data set name from create-test-data>
```
Steps are Given / When / Then. The expected result names the visible outcome and the audit record when the story writes one.

## Closing a gap
A criterion with only a Proposed case becomes a task in the next sprint (`/prd`) with the case written first; the trace is rebuilt and the state turns Automated.
