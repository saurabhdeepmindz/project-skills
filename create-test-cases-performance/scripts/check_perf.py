#!/usr/bin/env python3
"""check_perf.py - check performance test-case documents.

Usage: python -I check_perf.py --root <folder> [--require-targets]

Reads every TESTCASES-PERFORMANCE-*.md under --root. Each scenario row of a table whose first cell is an ID
`TC-<...>-F<nn>` or `TC-PERF-SYS-F<nn>` must have: target, story or owner, workload, data, tool, environment (staging),
threshold (a number with a unit) and a run status with an owner. IDs are unique across all files.
Prints RESULT: PASS or RESULT: FAIL. Never edits a file.
"""
import argparse
import re
import sys
from pathlib import Path

ID = re.compile(r"^TC-[A-Z0-9]+-(?:\d{3}-)?F\d{2}$|^TC-PERF-SYS-F\d{2}$")
NUM = re.compile(r"\d+(?:[.,]\d+)?\s*(?:ms|s|sec|seconds|minutes|min|h|hours|%|percent|req/s|docs?|pages?|x)\b", re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--require-targets", action="store_true")
    a = ap.parse_args()
    files = sorted(Path(a.root).rglob("TESTCASES-PERFORMANCE-*.md"))
    seen = {}
    problems = []
    n = 0
    for f in files:
        head = None
        for ln in f.read_text(encoding="utf-8").splitlines():
            if not ln.startswith("|"):
                continue
            c = [x.strip() for x in ln.strip().strip("|").split("|")]
            if c and c[0].lower() in ("scenario", "case", "id") and len(c) >= 8:
                head = [x.lower() for x in c]
                continue
            if head and len(c) == len(head) and ID.match(c[0]):
                n += 1
                if c[0] in seen:
                    problems.append(f"{c[0]}: duplicate (also in {seen[c[0]]})")
                seen[c[0]] = f.name
                row = dict(zip(head, c))
                for k in ("target", "workload", "data", "tool", "environment", "threshold", "run status"):
                    if k not in row or not row[k] or row[k] in ("-", "none"):
                        problems.append(f"{c[0]}: field '{k}' is empty or missing")
                if "threshold" in row and not NUM.search(row["threshold"]):
                    problems.append(f"{c[0]}: threshold has no number with a unit")
                if "environment" in row and "staging" not in row["environment"].lower():
                    problems.append(f"{c[0]}: environment is not staging")
                if "run status" in row and "owner" not in row["run status"].lower():
                    problems.append(f"{c[0]}: run status names no owner")
    print(f"Checked {len(files)} files, {n} scenarios")
    for p in problems:
        print("  -", p)
    if a.require_targets and n == 0:
        problems.append("no scenario found")
    print("RESULT:", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
