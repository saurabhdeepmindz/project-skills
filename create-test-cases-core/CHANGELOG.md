# create-test-cases-core changelog

## 1.1 (11 Dec 2026)
- ID letters aligned with the user-story test plan: J Jest/Vitest, P pytest, E Playwright, C contract, S security per criterion; extra cases V validation, N negative or error, W workflow journey, K keyboard. v1.0 letters P (positive), E (error) and J (journey) clashed with the story plan.
- build_cases.py lists the planned IDs for every criterion (Proposed until a tagged test exists), adds contract cases, and numbers extra cases per letter; check_testcases.py accepts N and W.
- Kind skills functional and workflow updated to the new letters (v1.1). v1.0 files are in archive/v1.0/.
