---
name: create-project-wiring
description: Wire a project so a Claude Code session follows the skills. Writes the project commands (/prd, /dev, /test, /merge-fix) that point to the skills, a skills-folder setting, the document gate (make docs-check), the CLAUDE.md section, and a check that the wiring still points to existing files. Generic for any web project. Version 1.0.
---

# create-project-wiring (v1.0)

Registered as step S41 in the master list. Pipeline position: after `create-project-structure` (which makes `Makefile`, `scripts/check.sh`, the `CLAUDE.md` template and `.env.example`), before the first sprint (`/prd`, `/dev`).

## What it gives the project
| File | Purpose |
|---|---|
| `.claude/commands/prd.md`, `dev.md`, `test.md`, `merge-fix.md` | Project commands that replace the generic ones and point to `prd-from-lld`, `dev-from-lld`, `run-tests`, `merge-accepted-fixes`. Each names the project folders, the standard and the checkpoint banners |
| `.claude/skills-path` | One line: the skills folder. Commands read it, so a moved skills folder is a one-line change; a relative path counts from the project root |
| `scripts/docs-check.sh` and `make docs-check` | The document gate: `scripts/docs_check.py` runs `check_stories`, `check_subtasks` (every story), `check_owasp` and `check_pseudo` (every epic), `build_rtm --check`, `check_perf` and `trigger_check` over the whole project |
| `CLAUDE.md` section | The commands and the two gates, appended once; the file stays short (limit 40 lines) |

`make check` (code: structure, lint, types, tests, headers, test data, secret scan) is not changed. The document gate is separate on purpose: it is slower (about a minute for 27 epics).

## Run
```
python -I <skills>/create-project-wiring/scripts/init_wiring.py --project <root> [--skills <skills folder>] [--force]
python -I <skills>/create-project-wiring/scripts/check_wiring.py --project <root>
bash scripts/docs-check.sh
```
`init_wiring.py` never overwrites without `--force` and never touches the global `~/.claude`. Then review `CLAUDE.md` by hand: the service map, rules and contract files are the project's own text.

## Checks
`check_wiring.py` fails when: `.claude/skills-path` is missing or points to a missing folder; a command is missing, does not name its skill file, does not read `skills-path`, or its skill file does not exist; `CLAUDE.md` is missing, over 40 lines, or does not mention `make check`, `docs-check`, `/prd` and the standard; the Makefile lacks `check` or `docs-check`; `scripts/check.sh` or `scripts/docs-check.sh` is missing. A missing git repository is a note, not a failure.

`docs_check.py` fails when any of its checks fails. A check whose script is missing from the skills folder is printed as SKIPPED, never as passed. The RTM notes "no sprint, result" and "no workflow test" are expected before code exists and do not fail the gate.

## Rules
1. Client-agnostic: no client, project or person names; the skills folder is a setting.
2. No secret in any file written by this skill.
3. A command never calls the generic skill it replaces.
4. Re-run `check_wiring.py` after the skills folder moves or a skill is renamed ("keep it true").
5. `make` is needed for the `make` targets; where it is not installed (for example a plain Windows shell) run the scripts with `bash`.

## Related skills
`create-project-structure` (scaffold, gate), `publish-releases-site` (documents site and `StartStopScripts`; list the deploy command in `CLAUDE.md`), `dev-from-lld`, `prd-from-lld`, `run-tests`, `merge-accepted-fixes`, `create-ci-cd` (placeholder S42: will run both gates in the pipeline).

## Version history
| Version | Date | Change |
|---|---|---|
| 0.1 | 9 Dec 2026 | Placeholder (text in `archive/v0.1/`) |
| 1.0 | 12 Dec 2026 | First real version: four command templates, skills-path setting, document gate script, `init_wiring.py`, `check_wiring.py` |
