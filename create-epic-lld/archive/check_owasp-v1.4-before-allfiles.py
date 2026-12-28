#!/usr/bin/env python3
"""check_owasp.py - check the OWASP control table (section 7a) of an epic LLD. Prints RESULT: PASS or RESULT: FAIL.

Usage:
    python -I check_owasp.py --lld <LLD-....md> [--stories stories.json] [--pseudo <folder>] [--require]

The table sits under a heading that contains "OWASP control table" (the skill puts it in section 7a).
Columns, in this order:
    Code | Control (plain words) | Story or contract | Class.method | Sub-task | Epic criterion | Reuse or new  (or the reason when N/A)

Checks
  1. the table exists and each of A01..A10 has at least one row; a row is either a control or "N/A" with a reason
  2. a control row names a Class.method, a reserved sub-task ID (ST-...), an epic security criterion (AC-SEC-...)
     and says "Reuse" or "New"
  3. the class and the sub-task ID also appear in the LLD outside the table (so the control is in a slice)
  4. with --stories: every AC-SEC-... criterion used by a story appears in the table, and every AC-SEC-... in the
     table is used by a story
  5. with --pseudo: every control class has a pseudo-code file with an @owasp tag that holds its code; every
     @owasp tag holds valid codes (A01..A10). Rows whose last column starts with 'Reuse' (the class exists in code
     of another LLD) or says 'no pseudo-code' (a document) are skipped
Without --require, a missing table is reported as NOT APPLICABLE and the result is PASS (LLDs written before v1.2).
With --require (use it for every LLD written from v1.2 on), a missing table fails.
Client-agnostic: no project names inside.
"""
import argparse
import json
import re
import sys
from pathlib import Path

CODES = [f"A{n:02d}" for n in range(1, 11)]
ST = re.compile(r"ST-[A-Z0-9]+-\d{3}-[A-Z]{2}-\d{2}")
AC = re.compile(r"AC-SEC-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{2}")
CM = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\.[A-Za-z_][A-Za-z0-9_]*$")


def strip(c):
    c = re.sub(r"<[^>]+>", "", c)
    c = c.replace("{blue}", "").replace("`", "").replace("**", "")
    return c.strip()


def table_rows(lines):
    rows = []
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [strip(c) for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return rows[1:] if rows else []  # drop the header row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lld", required=True)
    ap.add_argument("--stories")
    ap.add_argument("--pseudo")
    ap.add_argument("--require", action="store_true")
    a = ap.parse_args()
    text = Path(a.lld).read_text(encoding="utf-8")
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if re.match(r"^#{2,3}\s+.*OWASP control table", ln)), None)
    if start is None:
        if a.require:
            print("PROBLEM: no 'OWASP control table' section in", Path(a.lld).name)
            print("RESULT: FAIL")
            return 1
        print("OWASP control table: not applicable (LLD written before v1.2; use --require for v1.2 LLDs)")
        print("RESULT: PASS")
        return 0
    level = len(re.match(r"^(#+)", lines[start]).group(1))
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"^#{1,%d}\s" % level, lines[j])), len(lines))
    rows = table_rows(lines[start + 1:end])
    outside = "\n".join(lines[:start] + lines[end:])
    problems, seen, controls, criteria = [], set(), [], set()
    for r in rows:
        r = (r + [""] * 7)[:7]
        code, control, where, cm, st, ac, last = r
        if code not in CODES:
            problems.append(f"row '{code}': first column must be one of A01..A10")
            continue
        seen.add(code)
        if cm.upper().startswith("N/A"):
            reason = last if last.upper() != "N/A" else ""
            if len(reason) < 8:
                problems.append(f"{code}: N/A needs a reason in the last column")
            continue
        if not CM.match(cm):
            problems.append(f"{code}: '{cm}' is not Class.method")
        else:
            controls.append((code, cm.split(".")[0], last))
            if not re.search(r"\b" + re.escape(cm.split(".")[0]) + r"\b", outside):
                problems.append(f"{code}: class {cm.split('.')[0]} is not in any slice of the LLD")
        if not ST.fullmatch(st):
            problems.append(f"{code}: '{st}' is not a reserved sub-task ID")
        elif st not in outside:
            problems.append(f"{code}: sub-task {st} is not in any slice of the LLD")
        if not AC.fullmatch(ac):
            problems.append(f"{code}: '{ac}' is not an epic security criterion (AC-SEC-...)")
        else:
            criteria.add(ac)
        if not re.match(r"(?i)(reuse|new)", last):
            problems.append(f"{code}: last column must start with Reuse or New")
    for c in CODES:
        if c not in seen:
            problems.append(f"{c} has no row (write a control or N/A with a reason)")
    if a.stories:
        st = json.load(open(a.stories, encoding="utf-8"))
        used = {x[1] for s in st["stories"] for x in s["ac"] if str(x[1]).startswith("AC-SEC-")}
        for c in sorted(used - criteria):
            problems.append(f"story criterion {c} is not in the control table")
        for c in sorted(criteria - used):
            problems.append(f"control table names {c}, which no story uses")
    if a.pseudo:
        files = [p for p in Path(a.pseudo).rglob("*") if p.suffix in (".ts", ".tsx", ".py")]
        texts = {p: p.read_text(encoding="utf-8") for p in files}
        for p, t in texts.items():
            for tag in re.findall(r"@owasp\s+([^\n*]+)", t):
                bad = [c for c in re.findall(r"\bA\d{2}\b", tag) if c not in CODES]
                if bad:
                    problems.append(f"{p.name}: invalid @owasp code {bad}")
        for code, cls, last in controls:
            if last.lower().startswith("reuse") or "no pseudo-code" in last.lower():
                continue  # the class lives in another LLD's code, or the control is a document
            hit = [t for t in texts.values() if re.search(r"\bclass\s+" + re.escape(cls) + r"\b", t)]
            if not hit:
                problems.append(f"{code}: no pseudo-code file for class {cls}")
            elif not any(re.search(r"@owasp[^\n]*\b" + code + r"\b", t) for t in hit):
                problems.append(f"{code}: class {cls} has no @owasp {code} tag")
    na = sum(1 for r in rows if (r + [""] * 4)[3].upper().startswith("N/A"))
    print(f"OWASP table: {len(rows)} rows · codes covered {len(seen)}/10 · controls {len(rows) - na} · N/A {na}")
    for p in problems:
        print("PROBLEM:", p)
    print("RESULT:", "PASS" if not problems else "FAIL")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
