#!/usr/bin/env python3
"""setup_docs.py - make (or complete) the standard `docs/` folder tree of a project.

Usage (v1.2; the project root holds docs/, ToDo/ and source-code/, as in the reference project IPL):
    python setup_docs.py --docs <project>/docs --project "<name>" [--modules SEC,LGN,PLT] [--dry-run]

It only ADDS what is missing: a folder, or a README.md in an empty-of-README folder. It never overwrites or
deletes a file. It prints one line per thing it made and RESULT: PASS (or REVIEW when a path exists as a file where a
folder is expected).

The tree is the one of the reference project (IPL), see reference/layout.md.
"""
import argparse
import sys
from datetime import date
from pathlib import Path

TOP = {
    'foundation': 'Project foundation papers: decisions, security baseline, project foundation. One file per version; older versions go to `archive/`.',
    'standards': 'Coding and documentation standard, back-end and front-end structure standards, defect severity reference, dependency update schedule, structure review checklist.',
    'modules': 'One folder per module code (for example `SEC`, `LGN`): epics, stories, lld, subtasks, testcases, rtm, coverage, ux, test-results-index and MODULE-HOME.md.',
    'releases': 'Releases and sprints. See the README in this folder for the rules (2 sprints a release, at most 10 tasks a sprint).',
    'defects': 'DEFECT-REGISTER (csv, md, html), reopen log, defect prevention approach, `fixes/DEF-<MODULE>-nnn/` fix copies, `archive/`.',
    'reports': 'Readable reports that are not part of one release paper: `defects/` (trend), `security/` (security defect report, OWASP probes), `status/`, `csp/`.',
    'rtm': 'Master requirements traceability matrix (csv, md, html).',
    'test-data': 'Test data index and the rules for synthetic data (no real personal data).',
    'change-requests': 'Internal change register and customer change requests, one file per version, `archive/` for older ones.',
    'module-checklist': 'MODULE-CHECKLIST: one row per module with its pipeline state.',
    'openapi': 'Exported OpenAPI files and the static Swagger page of the APIs (never served by the production app).',
    'publish-site': 'The scripts that copy the papers to the review site (`publish_releases.py` and its README).',
    'TestResults': 'Pointer folder: test results live with each sprint under `releases/R<n>/sprints/S<nn>/test-results/`.',
    'archive': 'Earlier versions of project-wide papers (the master index, READMEs).',
    'FRD': 'Functional requirements document: master JSON, HTML pages, Word file, customer queries (skill `frd-from-transcript-v2`). Final Word FRD is made last.',
    'HLD': 'High-level design: Markdown master, Word, HTML site and diagrams, one file per version (skill `create-hld`).',
    'Estimation': 'Fixed-bid estimate workbook, budgetary workbook, team ramp-up and the queries behind them (skill `estimation`).',
    'HF-Mockups': 'Wireframe re-render, high-fidelity mock-ups per Information Architecture, review documents and team feedback (skills `screen-mockups`, `create-high-fidelity-mockups`).',
    'SystemDesign': 'The project system guide (design system): visual style guide, brand tokens, Storybook sources (skill `create-system-design`; default in `reference/default-system-guide`).',
    'ProjectStructure': 'Project structure document and the structure profile (skill `create-project-structure`).',
    'runbook': 'Runbooks: run locally, deploy, operate, recover (skill `create-runbook`).',
    'Pipeline': 'Skill pipeline: tracker (`pipeline-state.json`, xlsx, md), run files in `runs/` and PIPELINE-STATUS (skills `create-pipeline`, `master-skill-execution`).',
}
SUB = {
    'reports': ['defects', 'security', 'status', 'csp'],
    'Pipeline': ['runs'],
    'ProjectStructure': ['archive'],
    'releases': ['planned'],
    'defects': ['fixes', 'archive'],
    'foundation': ['archive'],
    'standards': ['archive'],
    'change-requests': ['archive'],
    'module-checklist': ['archive'],
}
MODULE_SUB = ['epics', 'stories', 'lld', 'subtasks', 'testcases', 'rtm', 'coverage', 'ux', 'test-results-index']
RELEASES_README = """# Releases and sprints

Made and filled by `/prd` (skill `prd-from-lld`).

```
docs/releases/
  R1/
    RELEASE.md                 scope (stories and sub-tasks), its sprints, client UAT, go / no-go
    sprints/
      S01/  PRD.md  TASKS.md  WALKTHROUGH.md  test-results/
      S02/  PRD.md  TASKS.md  WALKTHROUGH.md  test-results/
    test-results/              release journeys and the release regression
  R2/ ... (S03, S04)
  planned/                     plans for work not yet in a release
  archive/                     papers replaced by a re-cut or a rewrite
```

| Rule | Detail |
|---|---|
| Sprint numbers | Run on across the project: S01, S02, S03 ... |
| Release size | 2 sprints, then one week of client UAT (when the release has a screen). Changed only when the owner says so. |
| Sprint size | At most 10 tasks in a sprint, counting the baseline task, the closing regression task and (in the second sprint of a release) the release gate task. |
| Who makes the folders | `/prd`. It states which release and sprint it chose and why. |
| Dates | Filled at sprint planning, never guessed. |
| Test results | With the sprint: `sprints/S<nn>/test-results/`; release level in `R<n>/test-results/`. Map: `modules/<MODULE>/test-results-index/INDEX.md`. |
| Check | `python check_docs.py --docs <project>/docs` (skill `setup-project-docs`). |
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--docs', required=True)
    ap.add_argument('--project', required=True)
    ap.add_argument('--modules', default='')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    docs = Path(a.docs)
    made, bad = [], []

    def mkdir(p):
        if p.exists() and not p.is_dir():
            bad.append(str(p))
            return
        if not p.exists():
            made.append('folder  ' + str(p))
            if not a.dry_run:
                p.mkdir(parents=True)

    def write(p, text):
        if p.exists():
            return
        made.append('file    ' + str(p))
        if not a.dry_run:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding='utf-8')

    if docs.name != 'docs':
        print('REVIEW   the folder must be called docs (lower case; Linux is case sensitive):', docs)
        return 1
    mkdir(docs)
    mkdir(docs.parent / 'ToDo')
    mkdir(docs.parent / 'ToDo' / 'archive')
    for name, what in TOP.items():
        d = docs / name
        mkdir(d)
        if name == 'releases':
            write(d / 'README.md', RELEASES_README)
        elif not (d / 'README.md').exists() and not (d / 'README.html').exists():
            write(d / 'README.md', f'# {name}\n\n{what}\n')
        for s in SUB.get(name, []):
            mkdir(d / s)
    for m in [x.strip() for x in a.modules.split(',') if x.strip()]:
        md = docs / 'modules' / m
        mkdir(md)
        for s in MODULE_SUB:
            mkdir(md / s)
        write(md / 'MODULE-HOME.md', f'# Module {m} - home\n\nProject: {a.project}. Created {date.today().isoformat()}. Lists the epics, stories, LLD, sub-tasks, test cases and results of this module.\n')
    write(docs / 'MASTER-INDEX.md', f'# Master index - {a.project}\n\nEvery document and skill output of the project is listed here with its path, the step that made it and its status.\n\n| Document | Path | Made by | Status |\n|---|---|---|---|\n')
    write(docs.parent / 'ToDo' / 'MASTER-TODO.md', f'# Master to-do - {a.project}\n\n| Item | Owner | Since | Status |\n|---|---|---|---|\n')
    todo = docs.parent / 'ToDo'
    write(todo / 'TODO.md', f'# Running to-do - {a.project}\n\nOlder and small items, numbered K-1, K-2 ... Mark done with the date; never delete an item.\n')
    write(todo / 'DECISIONS-TAKEN.md', f'# Decisions taken - {a.project}\n\n| ID | Decision | By | Date | Affects |\n|---|---|---|---|---|\n')
    write(todo / 'DECISIONS-PENDING.md', f'# Decisions pending - {a.project}\n\n| ID | Question | Suggested answer (marked as suggested) | Owner | Needed by |\n|---|---|---|---|---|\n')
    write(docs / 'rtm' / 'RTM-MASTER-v0.1.md', f'# RTM master - {a.project}\n\nFilled by the `maintain-rtm` skill.\n')
    write(docs / 'defects' / 'DEFECT-REGISTER.csv', 'ID,Severity,Status,Story,Title,Found in release,Found in sprint,Reopen count\n')
    if not a.dry_run:                                   # v1.2: each .md made in ToDo/ gets its .html twin
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from md2html import md_to_html_file
        for md in sorted((docs.parent / 'ToDo').glob('*.md')):
            if not md.with_suffix('.html').exists():
                md_to_html_file(md)
                made.append('file    ' + str(md.with_suffix('.html')))
    for line in made:
        print(line)
    for b in bad:
        print('REVIEW   a file exists where a folder is expected:', b)
    print(f'{len(made)} made' + (' (dry run)' if a.dry_run else ''))
    print('RESULT: ' + ('REVIEW' if bad else 'PASS'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
