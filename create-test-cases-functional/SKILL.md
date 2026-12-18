---
name: create-test-cases-functional
description: Rules for functional test cases (letters J, P, E, C per criterion; V, N extra; v1.1) of a story, on top of create-test-cases-core. One positive case per acceptance criterion, error and edge cases from the alternative flows, validation cases from the field table, contract cases from the API contract. Generic. Version 1.1 (11 Dec 2026: letters aligned with the story test plan). Earlier 1.0 (30 Nov 2026).
---

# create-test-cases-functional (v1.1)

Run `create-test-cases-core` first (it builds the document and the trace). This skill says what a good functional case is and how a gap is closed.

## Case types
| Letter | Source in stories.json | What the case proves |
|---|---|---|
| J, P, E | `ac` (one per criterion and layer, IDs from the story test plan) | Given / when / then of the criterion, with the exact status code, message or screen state (J unit, P API, E browser) |
| N | `alt`, `errors` | Each alternative flow and each named error (status code, reference shown, attempt counts) |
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

## Dialogs and the keyboard (added 30 Nov 2026)
For every dialog, drawer or pop-up window of the product write a keyboard case with the story that adds it, and keep one row per dialog in a dialog keyboard matrix. The four rules: (1) the first focus is inside the dialog; (2) Tab and Shift+Tab never leave it; (3) Escape does what the screen says (closes it, or is off on purpose); (4) when it closes the focus goes back to the control that opened it, never to the page body. Test the shared dialog component once with a parametrised unit test over its variants, and open at least one dialog of each kind in a real browser, because a browser shows what a simulated one does not (focus order, focus lost when the opener is removed). If a case fails it is a defect, never an edited test. Reason: in one project a modal had no focus trap for the whole build because no case existed.
