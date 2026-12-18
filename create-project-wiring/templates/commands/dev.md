---
description: Story-driven /dev for this project. Picks the next task from docs/releases/R<n>/sprints/S<nn>/TASKS.md and works test first, with results saved under the sprint's test-results folder and the LLD kept in step with the code.
---

This project replaces the generic `/dev`. Read the one line in `.claude/skills-path` (the skills folder), then follow this skill file exactly:

`<skills folder>/dev-from-lld/SKILL.md`

The standard is the latest `docs/standards/CODING-AND-DOCUMENTATION-STANDARD-v*.md`. Run `make check` before saying a task is done.

Print the /dev checkpoint banners listed in the skill file; never print a banner for a check that was not run. Do not call the generic `dev` skill.
