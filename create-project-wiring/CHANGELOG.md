# Changelog

## 1.0 - 2026-12-12
- First real version (step S41). Templates for `/prd`, `/dev`, `/test`, `/merge-fix`; `.claude/skills-path`; `scripts/docs_check.py` (document gate); `init_wiring.py`; `check_wiring.py`.
- Decisions of the owner: one skills-folder setting file; document gate kept apart from `make check`; four commands; a missing git repository is a note only.
- Tried on a project with 27 epics: all document checks pass; `check_wiring.py` fails when the skills folder is wrong.

## 0.1 - 2026-12-09
- Placeholder created, no workflow yet. Registered as step S41 in `create-pipeline` registry 1.2.
