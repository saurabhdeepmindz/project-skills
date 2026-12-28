#!/usr/bin/env python3
"""check_docs.py - check that the `docs/` tree follows the standard layout and the sprint rules.

Usage:
    python check_docs.py --docs <project>/docs [--max-tasks 10] [--sprints-per-release 2]

Checks
  L1  the standard top folders exist (see setup_docs.py)
  L2  every module folder has the standard sub-folders and MODULE-HOME.md
  R1  release folders are R<n> with RELEASE.md and a sprints/ folder; numbers have no gap
  R2  sprint folders are S<nn> (two digits), numbers run on across the project without gap or repeat
  R3  every sprint has PRD.md and TASKS.md
  R4  a sprint has at most --max-tasks tasks (lines '- [ ] Task' or '- [x] Task')
  R5  a release has at most --sprints-per-release sprints (a larger number is listed as a note when RELEASE.md says
      'changed by the owner')
  P1  the folder is called `docs` (lower case) and sits beside `source-code/` and `ToDo/` (v1.1)
  P2  `source-code/` has no docs folder of its own except backend/docs and frontend/docs (copy logs only)
  P3  `docs/openapi/` exists; `docs/security/` and `docs/ToDo/` do not (they live in modules/SEC and at the project root)
  R6  every built sprint ('[x]' on every task) has a test-results folder, or a Result line naming where the results are
Prints RESULT: PASS or RESULT: FAIL.
"""
import argparse
import re
import sys
from pathlib import Path

TOP = ['foundation', 'standards', 'modules', 'releases', 'defects', 'reports', 'rtm', 'test-data', 'change-requests',
       'module-checklist', 'openapi', 'archive', 'FRD', 'HLD', 'Estimation', 'HF-Mockups', 'SystemDesign', 'ProjectStructure', 'runbook', 'Pipeline']
MODULE_SUB = ['epics', 'stories', 'lld', 'subtasks', 'testcases', 'rtm', 'coverage', 'test-results-index']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--docs', required=True)
    ap.add_argument('--max-tasks', type=int, default=10)
    ap.add_argument('--sprints-per-release', type=int, default=2)
    a = ap.parse_args()
    docs = Path(a.docs)
    bad, notes = [], []
    root = docs.resolve().parent
    if docs.name != 'docs' or 'docs' not in [p.name for p in root.iterdir()]:
        bad.append(f'P1  the folder must be called docs in lower case, found {docs.resolve().name}')
    if not (root / 'ToDo').is_dir():
        bad.append('P1  missing ToDo/ at the project root (beside docs/)')
    sc = root / 'source-code'
    if sc.is_dir():
        if (sc / 'docs').exists():
            bad.append('P2  source-code/docs must not exist: the documents live in the project docs folder')
        for part in ('backend', 'frontend'):
            d = sc / part / 'docs'
            if d.is_dir() and [x.name for x in d.iterdir() if x.name != 'pseudo-copy-log.csv']:
                bad.append(f'P2  source-code/{part}/docs may hold only pseudo-copy-log.csv')
    for name in ('security', 'ToDo'):
        if (docs / name).exists():
            bad.append(f'P3  docs/{name}/ must not exist (see the layout)')
    if not (docs / 'openapi').is_dir():
        bad.append('P3  missing docs/openapi/')
    for t in TOP:
        if not (docs / t).is_dir():
            bad.append(f'L1  missing folder {t}/')
    if (docs / 'modules').is_dir():
        for m in sorted(p for p in (docs / 'modules').iterdir() if p.is_dir()):
            for s in MODULE_SUB:
                if not (m / s).is_dir():
                    bad.append(f'L2  {m.name}: missing {s}/')
            if not (m / 'MODULE-HOME.md').exists():
                bad.append(f'L2  {m.name}: missing MODULE-HOME.md')
    rel = docs / 'releases'
    rels = sorted((p for p in rel.iterdir() if p.is_dir() and re.fullmatch(r'R\d+', p.name)), key=lambda p: int(p.name[1:])) if rel.is_dir() else []
    nums = [int(p.name[1:]) for p in rels]
    if nums and nums != list(range(1, len(nums) + 1)):
        bad.append(f'R1  release numbers have a gap: {nums}')
    seen = []
    nsprints = 0
    for r in rels:
        if not (r / 'RELEASE.md').exists():
            bad.append(f'R1  {r.name}: missing RELEASE.md')
        sp = r / 'sprints'
        ss = sorted((p for p in sp.iterdir() if p.is_dir()), key=lambda p: p.name) if sp.is_dir() else []
        if not ss:
            bad.append(f'R1  {r.name}: no sprints/ folder or it is empty')
        if len(ss) > a.sprints_per_release:
            txt = (r / 'RELEASE.md').read_text(encoding='utf-8') if (r / 'RELEASE.md').exists() else ''
            (notes if 'changed by the owner' in txt else bad).append(f'R5  {r.name}: {len(ss)} sprints (rule {a.sprints_per_release})')
        for s in ss:
            if not re.fullmatch(r'S\d{2,}(\.\d+)?', s.name):
                bad.append(f'R2  {r.name}/{s.name}: sprint folder must be S<nn>')
                continue
            seen.append(int(s.name[1:]))
            nsprints += 1
            for f in ('PRD.md', 'TASKS.md'):
                if not (s / f).exists():
                    bad.append(f'R3  {r.name}/{s.name}: missing {f}')
            tf = s / 'TASKS.md'
            if tf.exists():
                lines = tf.read_text(encoding='utf-8').split('\n')
                tasks = [l for l in lines if re.match(r'- \[[ x]\] Task', l)]
                if len(tasks) > a.max_tasks:
                    bad.append(f'R4  {r.name}/{s.name}: {len(tasks)} tasks (limit {a.max_tasks})')
                if tasks and all(l.startswith('- [x]') for l in tasks):
                    has_res = (s / 'test-results').is_dir() or any('Result' in l and 'results' in l for l in lines)
                    if not has_res:
                        bad.append(f'R6  {r.name}/{s.name}: built but no test-results folder or Result line')
    if seen != sorted(seen) or (seen and sorted(seen) != list(range(1, len(seen) + 1))):
        bad.append(f'R2  sprint numbers do not run on without a gap or repeat: {sorted(seen)}')
    for n in notes:
        print('NOTE', n)
    for b in bad:
        print('FAIL', b)
    print(f'{len(rels)} releases, {nsprints} sprints checked, {len(bad)} problem(s)')
    print('RESULT: ' + ('FAIL' if bad else 'PASS'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
