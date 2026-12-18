# master-skill-execution

Scope a run of the master skill list (all, or some), see the impact, confirm, and get a run file (`.md` and `.html`).

```
python scripts/master_run.py preflight --project-dir <project> [--scan-refs]
python scripts/master_run.py list
python scripts/master_run.py impact --include all --profile api,sdk --defer S06,S07,S08
python scripts/master_run.py write --project DEMO --out-dir Docs/Pipeline/runs --include all --profile api,sdk --modules LGN,PLT,TEN,API,SEC --defer S06,S07,S08 --reason "Commercials later" --confirmed-by "User, 2026-12-09"
```

`--include` takes `all`, phase letters (`0,A,D,E`) or step ids. `--profile` says what the project delivers (`ui`, `api`, `sdk`).
Install by placing this folder beside `create-pipeline` in the skills root. See `SKILL.md`.
