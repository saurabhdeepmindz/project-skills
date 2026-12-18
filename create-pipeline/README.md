# create-pipeline

Master list of the skills a project runs, in order, with status, the version each step ran with, the latest version, and the
location of each skill file. The user agrees the sequence, confirms, and the skills then run one at a time with a pause after each.

See `SKILL.md` for the workflow and rules. Quick start:

```
python scripts/pipeline.py init --state <project>/Docs/Pipeline/pipeline-state.json --project <NAME>
python scripts/pipeline.py show --state <project>/Docs/Pipeline/pipeline-state.json
```

Needs Python 3 and `openpyxl`. The tracker (`<NAME>_Skill-Pipeline-Tracker.xlsx` and `.md`) is rewritten after every change.

## Sharing the skills with a team
This skill expects the other skills to sit beside it in one folder (the skills root, default: the folder above this one).
To use the whole set, copy that folder, or link it, into `~/.claude/skills` (each skill folder directly under it). Skills
that are not installed that way can still be run: the pipeline reads the `SKILL.md` at the location shown in the tracker.
