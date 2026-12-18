#!/usr/bin/env python3
"""
check_testcases.py - checks a TRACE-<EPIC>-vX.Y.csv written by build_cases.py.

Rules (exit 1 when one fails):
  1. every acceptance criterion of the story file has at least one row (Automated or Proposed);
  2. no test-case ID is used for two different stories;
  3. every ID has the form TC-<MODULE><EPIC NO>-<STORY NO>-<LETTER><NN> (letters J P E C S per criterion; V N W K extra, v1.1);
  4. with --require-automated: no criterion is left with only a Proposed case.
Usage: python check_testcases.py --stories <stories.json> --trace <csv> [--require-automated]
"""
import argparse, csv, json, re, sys
from pathlib import Path

ID = re.compile(r"^TC-[A-Z0-9]+-\d+-[PEVJSCKNW]\d+x?$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stories", required=True)
    ap.add_argument("--trace", required=True)
    ap.add_argument("--require-automated", action="store_true")
    a = ap.parse_args()
    stories = json.loads(Path(a.stories).read_text(encoding="utf-8"))["stories"]
    rows = list(csv.DictReader(open(a.trace, encoding="utf-8-sig", newline="")))
    errors = []
    by_ac = {}
    owner = {}
    for r in rows:
        if not ID.match(r["Test case"]):
            errors.append(f"bad test-case ID {r['Test case']}")
        if owner.setdefault(r["Test case"], r["Story"]) != r["Story"]:
            errors.append(f"{r['Test case']} used for two stories")
        if r["AC"]:
            by_ac.setdefault(r["AC"], []).append(r["State"])
    for s in stories:
        for x in s.get("ac", []):
            x = [re.sub(r"{/?(blue|black)}", "", x[0])] + list(x[1:])
            states = by_ac.get(x[0])
            if not states:
                errors.append(f"{x[0]} has no test case")
            elif a.require_automated and not any(st.startswith("Automated") for st in states):
                errors.append(f"{x[0]} has only a proposed case")
    for e in errors:
        print("FAIL", e)
    print("RESULT:", "FAIL" if errors else "PASS", f"({len(rows)} rows, {len(by_ac)} criteria)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
