#!/usr/bin/env python3
"""trigger_check.py - read the master module checklist and say what is due.

Usage:
    python -I trigger_check.py <MODULE-CHECKLIST.md> [--completed CODE] [--check]

Reads three markdown tables (found by their header cells):
  Modules      : Code | Module | State | Built | Completion tested | Complete | Open re-tests
  Dependencies : ID | Needs | Gives | Hand-overs | IT journeys | Standby sprint | Status
  Regression   : ID | After module | Scope | Standby file | Status
Prints verdicts. Never edits the file. --check exits 1 when something is READY or DUE.
"""
import argparse
import re
import sys
from pathlib import Path

ORDER = ["not started", "mapped", "built", "completion-tested", "complete"]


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
    print("\nCAN BE MARKED COMPLETE")
    any_done = False
    for c, v in state.items():
        if v != 3:
            continue
        open_rows = [r for r in deps["rows"] if c in (r[d.index("needs")], r[d.index("gives")]) and r[d.index("status")].lower() not in ("done", "accepted-open")]
        if not open_rows:
            any_done = True
            print(f"  {c}: no open dependency row")
    if not any_done:
        print("  none")
    if a.check and flag:
        sys.exit(1)


if __name__ == "__main__":
    main()
