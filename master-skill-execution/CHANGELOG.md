# Changelog

## 1.2 - 2026-12-09

- `status` command: `PIPELINE-STATUS.md` and `.html`, a table of every step against the skill, version, status and each run (read from the run files), with ticks for done steps, next step highlighted, placeholder skills tagged.

## 1.1 - 2026-12-09

- `preflight` command (read-only docs-folder checks: spelling, git spelling, mirror copies, mixed references).
- `--profile ui,api,sdk`: steps tagged for a kind the project does not deliver are left out as not applicable (registry field `applies_to`).
- `--modules`: step-by-module grid for repeated steps.
- Provisional-steps section with re-check triggers, covered-steps section from the tracker, one run-log row per pass (registry field `passes`).
- Placeholder skills are reported as one Medium line instead of one High line each.

## 1.0 - 2026-12-09

- First version: `master_run.py` (list, impact, write), scope by all / phase / step id, defer and skip, impact levels, safeguards for repeated skills, placeholder-skill flag, run file in Markdown and HTML with sequence, run log and hand-off command for `create-pipeline`.
