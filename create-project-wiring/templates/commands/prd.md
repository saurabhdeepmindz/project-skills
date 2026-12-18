---
description: Story-driven /prd for this project. Usage /prd <STORY-ID>. Copies the story's pseudo-code from the LLD into the source repository and writes the sprint PRD and TASKS from the sub-task document.
---

This project replaces the generic `/prd`. Read the one line in `.claude/skills-path` (the skills folder; a relative path counts from the project root), then follow this skill file exactly:

`<skills folder>/prd-from-lld/SKILL.md`

Argument: the story ID, for example `US-XXX01-001`.

Project folders: documents are in `docs/modules/<MODULE>` (stories, LLD, sub-tasks; the module code is in `docs/module-checklist/MODULE-CHECKLIST.md`). The standard is the latest `docs/standards/CODING-AND-DOCUMENTATION-STANDARD-v*.md`; the baseline is the latest `docs/foundation/SECURITY-BASELINE-v*.md`.

Show a visible console checkpoint at three points: after the pseudo-code copy ("/prd checkpoint: PSEUDO-CODE COPIED INTO THE SOURCE REPOSITORY", printed by the script), after the sprint files are written, and at hand-over. Do not call the generic `prd` skill.
