---
description: Story-driven /test for this project. Usage /test <MODULE or EPIC> [--layer api|ui|journey|security|all]. Seeds the test data, runs the planned test cases, writes the results into the trace, files defects and writes the run record.
---

Read the one line in `.claude/skills-path` (the skills folder), then follow this skill file exactly:

`<skills folder>/run-tests/SKILL.md`

Project folders: test cases are in `docs/modules/<MODULE>/testcases`, test data in `docs/test-data` (or `tests/data`), the defect register in `docs/defects`, the severity rules in the latest `docs/standards/DEFECT-SEVERITY-v*.md`. Print the checkpoint banners listed in the skill file. Run only against the test or staging environment, never production.
