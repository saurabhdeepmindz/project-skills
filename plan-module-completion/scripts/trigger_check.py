#!/usr/bin/env python3
"""trigger_check.py - read the master module checklist and say what is due.

Usage:
    python -I trigger_check.py <MODULE-CHECKLIST.md> [--completed CODE] [--check] [--defects <DEFECT-REGISTER.csv>]

Reads three markdown tables (found by their header cells):
  Modules      : Code | Module | State | Built | Completion tested | Complete | Open re-tests
  Dependencies : ID | Needs | Gives | Hand-overs | IT journeys | Standby sprint | Status
  Regression   : ID | After module | Scope | Standby file | Status
Prints verdicts. Never edits the file. --check exits 1 when something is READY or DUE.

--defects (v1.3): also read the project's defect register (docs/defects/DEFECT-REGISTER.csv) and print the open defects per
module (module code = the part of the defect ID between 'DEF-' and the last '-nnn'; open = not Verified, Closed or Rejected).
A module that is Built or later and has an open S1 or S2 defect is BLOCKED: it is not offered as 'can be marked Complete',
and --check exits 1. Open S3 and S4 are listed and do not block here (the owner accepts or plans them at the gate).
Without --defects the output is the same as v1.2.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ORDER = ["not started", "mapped", "built", "completion-tested", "complete"]
CLOSED_DEFECT = {"verified", "closed", "rejected"}


def open_defects(path):
    """{module: {'S1': n, 'S2': n, 'S3': n, 'S4': n, 'reopened2': [ids]}} for defects that are not closed."""
    out = {}
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            did = (r.get("ID") or "").strip()
            m = re.match(r"^DEF-(.+)-\d{3}$", did)
            if not m or (r.get("Status") or "").strip().lower() in CLOSED_DEFECT:
                continue
            sev = (r.get("Severity") or "").strip()[:2].upper()
            d = out.setdefault(m.group(1), {"S1": 0, "S2": 0, "S3": 0, "S4": 0, "reopened2": []})
            if sev in d:
                d[sev] += 1
            try:
                if int((r.get("Reopen count") or "0").strip() or 0) >= 2:
                    d["reopened2"].append(did)
            except ValueError:
                pass
    return out


def tables(text):
    out, cur = [], None
    for line in text.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cur is None:
                cur = {"head": [c.lower() for c in cells], "rows": []}
            elif not re.match(r"^[\s:|-]+$", line):
                cur["rows"].append(cells)
        else:
            if cur:
                out.append(cur)
            cur = None
    if cur:
        out.append(cur)
    return out


def rank(state):
    s = re.sub(r"\*", "", state).strip().lower()
    for i, name in enumerate(ORDER):
        if s.startswith(name):
            return i
    return 0


def find(tabs, first, second):
    for t in tabs:
        if t["head"][:1] == [first] and second in t["head"]:
            return t
    sys.exit(f"table with columns '{first}' ... '{second}' not found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--completed")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--defects", help="defect register csv (v1.3)")
    a = ap.parse_args()
    tabs = tables(Path(a.file).read_text(encoding="utf-8"))
    mods = find(tabs, "code", "state")
    deps = find(tabs, "id", "standby sprint")
    regs = find(tabs, "id", "after module")
    h = mods["head"]
    ci, si = h.index("code"), h.index("state")
    state = {r[ci]: rank(r[si]) for r in mods["rows"]}
    name = {r[ci]: ORDER[state[r[ci]]] for r in mods["rows"]}
    print("MODULES")
    for c, v in state.items():
        print(f"  {c:8} {name[c]}")
    flag = 0
    print("\nDEPENDENCIES")
    d = deps["head"]
    for r in deps["rows"]:
        rid, needs, gives, status = r[d.index("id")], r[d.index("needs")], r[d.index("gives")], r[d.index("status")].lower()
        if a.completed and a.completed not in (needs, gives):
            continue
        if status in ("done", "accepted-open", "triggered"):
            print(f"  {rid}: {needs} <-> {gives}: {status}")
            continue
        lacking = [m for m in (needs, gives) if state.get(m, 0) < 2]
        if lacking:
            print(f"  {rid}: {needs} <-> {gives}: waits for {', '.join(lacking)} to be Built")
        else:
            flag += 1
            print(f"  {rid}: {needs} <-> {gives}: READY -> trigger {r[d.index('standby sprint')]}")
    print("\nREGRESSION RELEASES")
    done_after = set()
    g = regs["head"]
    for r in regs["rows"]:
        if r[g.index("status")].lower() in ("triggered", "done"):
            done_after.add(r[g.index("after module")])
    tested = [c for c, v in state.items() if v >= 3]
    for r in regs["rows"]:
        rid, after, st = r[g.index("id")], r[g.index("after module")], r[g.index("status")].lower()
        if st in ("triggered", "done"):
            print(f"  {rid} (after {after}): {st}")
        elif state.get(after, 0) >= 3:
            flag += 1
            print(f"  {rid} (after {after}): DUE -> trigger {r[g.index('standby file')]}")
        else:
            print(f"  {rid} (after {after}): standby, module not yet Completion-tested")
    missing = [c for c in tested if c not in done_after and len(tested) >= 2 and c != tested[0]]
    for c in missing:
        if not any(r[g.index("after module")] == c for r in regs["rows"]):
            flag += 1
            print(f"  NO REGRESSION ROW for {c}: add one (rule: a regression release after every module from the second)")
    blocked = set()
    if a.defects:
        dfs = open_defects(a.defects)
        print("\nOPEN DEFECTS (by module)")
        if not dfs:
            print("  none")
        for c, v in sorted(dfs.items()):
            line = f"  {c:8} S1 {v['S1']} · S2 {v['S2']} · S3 {v['S3']} · S4 {v['S4']}"
            if v["reopened2"]:
                line += f" · reopened twice or more: {', '.join(v['reopened2'])}"
            if (v["S1"] or v["S2"]) and state.get(c, 0) >= 2:
                blocked.add(c)
                flag += 1
                line += "  -> BLOCKED (open S1/S2: not Complete, release gate fails)"
            print(line)
    print("\nCAN BE MARKED COMPLETE")
    any_done = False
    for c, v in state.items():
        if v != 3:
            continue
        open_rows = [r for r in deps["rows"] if c in (r[d.index("needs")], r[d.index("gives")]) and r[d.index("status")].lower() not in ("done", "accepted-open")]
        if c in blocked:
            print(f"  {c}: not offered, open S1/S2 defect")
            continue
        if not open_rows:
            any_done = True
            print(f"  {c}: no open dependency row")
    if not any_done:
        print("  none")
    if a.check and flag:
        sys.exit(1)


if __name__ == "__main__":
    main()
