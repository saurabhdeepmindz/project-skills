#!/usr/bin/env python3
"""check_baseline.py - start and check a project's secure coding baseline document. Client-agnostic.

Usage:
    python -I check_baseline.py --init <SECURITY-BASELINE-v0.1.md> [--catalogue <control-catalogue.md>] [--project "<name>"]
    python -I check_baseline.py --baseline <SECURITY-BASELINE-vX.Y.md> [--catalogue <control-catalogue.md>] [--epic <epic.json>]

--init   writes a new baseline document with every catalogue control already listed (Applies = TBD) and empty
         decision sections. It refuses to overwrite a file that exists.
--baseline  checks a filled document. Prints RESULT: PASS or RESULT: FAIL.

The control table sits under a heading that contains "Baseline controls". Columns, in this order:
    Control | Code | Applies | Behaviour to prove | Project component | Criterion | Test | Evidence or tool | Scope

Checks
  1. every control of the catalogue has a row (none dropped); project-added controls are SC-A<code>-P<nn>
  2. Applies is 'Yes' or 'N/A - <reason of at least 8 characters>' (TBD fails)
  3. a 'Yes' row names a project component, an epic criterion AC-SEC-PLT-<nn> (unique), a test kind
     (API, Browser, Static, Config, Process), evidence or tool, and a scope (In scope, CR-baseline, Out)
  4. every code A01 to A10 has at least one row
  5. a section with a heading that contains "Security tooling" names static analysis, dependency audit and secrets scan
  6. with --epic: the AC-SEC-PLT criteria of the table are all in the Security Baseline epic (epic.json) and the epic has none
     that the table lacks
  7. the document states its scope decision (heading that contains "Scope decision" is not empty)
Prints counts: controls, applies, N/A, by scope. CR-baseline rows are the work built ahead of a change request.
"""
import argparse
import json
import re
import sys
from pathlib import Path

CODES = [f"A{n:02d}" for n in range(1, 11)]
TESTS = {"API", "Browser", "Static", "Config", "Process"}
SCOPES = {"In scope", "CR-baseline", "Out"}
HERE = Path(__file__).resolve().parent
DEFAULT_CAT = HERE.parent / "references" / "control-catalogue.md"
AC = re.compile(r"AC-SEC-PLT-\d{2}")


def strip(c):
    return re.sub(r"<[^>]+>", "", c).replace("{blue}", "").replace("{/blue}", "").replace("`", "").replace("**", "").strip()


def table_after(lines, start):
    level = len(re.match(r"^(#+)", lines[start]).group(1))
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"^#{1,%d}\s" % level, lines[j])), len(lines))
    rows = []
    for ln in lines[start + 1:end]:
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cells = [strip(c) for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return rows[1:] if rows else [], "\n".join(lines[start + 1:end])


def heading(lines, pattern):
    return next((i for i, ln in enumerate(lines) if re.match(r"^#{2,4}\s+.*" + pattern, ln, re.I)), None)


def catalogue(path):
    """[(id, control, behaviour, test, evidence)] from the catalogue tables."""
    out = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(SC-A(?:0[1-9]|10)-\d{2})\s*\|", ln)
        if m:
            c = [strip(x) for x in ln.strip().strip("|").split("|")]
            if len(c) >= 6:
                out.append((c[0], c[1], c[2], c[3], c[5]))
    return out


SKELETON = """# Secure coding baseline · {project} (v0.1)

Version 0.1 · {date} · built with the skill `create-secure-coding-baseline`. Plain words, short sentences, tables. Blue text is "Suggested - to confirm".

[TOC]

## 1. Purpose and status

What this document decides, who confirmed it and when. (The baseline is the set of security controls built into the application during development. It is **not** an OWASP compliance claim, a certification or a penetration test.)

## 2. Scope decision

State, in one table, what the contract says about security work and what the team has decided. Name the document and clause for each line (contract, HLD, estimate, addendum). The same position must be written in the HLD, the estimate and every customer document.

| Item | Contract position | Decision for this project | Decided by and date |
|---|---|---|---|
| Role-based access testing | | | |
| Building the controls below | | | |
| Independent verification, OWASP testing, penetration testing, certification | | | |

## 3. Facts the applicability depends on

| Fact | Answer |
|---|---|
| Stack (front end, back end, data store) | |
| Sign-in (single sign-on, local, both) | |
| Roles and data scope | |
| Sensitive data classes | |
| File upload or download | |
| Calls to or from other systems | |
| Document signing | |
| Hosting and environments | |
| Non-functional numbers (users, load, thresholds) | |

## 4. Baseline controls (control table)

One row per catalogue control. Decide **Applies**: `Yes`, or `N/A - <reason>`. For `Yes` name the project component (class, library or setting), the criterion `AC-SEC-PLT-nn` of the Security Baseline epic, the test kind, the evidence or tool, and the scope (`In scope`, `CR-baseline` for work built ahead of a change request, or `Out`).

| Control | Code | Applies | Behaviour to prove | Project component | Criterion | Test | Evidence or tool | Scope |
|---|---|---|---|---|---|---|---|---|
{rows}

## 5. Security tooling

| Category | Tool chosen | Runs where | Owner |
|---|---|---|---|
| Static analysis | | `/dev` security gate, pipeline | |
| Dependency audit | | `/dev` security gate, pipeline | |
| Secrets scan | | `/dev` security gate, pipeline | |
| Dynamic scan (optional) | | `run-tests` security mode | |
| Configuration check | | pipeline, release gate | |

## 6. Shared platform components

The components that every module reuses (name, library or folder, what it does, which controls it carries). The platform security LLD describes them once.

| Component | Where | Controls it carries |
|---|---|---|
| | | |

## 7. Public routes, sensitive data and numbers

The written list of public routes; the sensitive fields; the numbers used by the tests (lock-out count and time, session times, password rules, limits).

## 8. Gaps and open points

Controls that the existing design documents do not yet cover, each with a suggested answer. The owner decides.

| # | Gap or point | Suggested answer | Decision |
|---|---|---|---|
| | | | |

## 9. How this baseline reaches the build

The Security Baseline epic (`create-epics`), its stories (`create-user-stories`, `platform: true`), its LLD with section 7a (`create-epic-lld`), its sub-tasks (`create-subtasks`), then `/prd` and `/dev`. Modules reuse the components and write only their own security criteria.

## 10. Version history

| Version | Date | Change |
|---|---|---|
| 0.1 | {date} | First version from the catalogue |
"""


def init(out, cat, project):
    p = Path(out)
    if p.exists():
        print("REFUSED: file exists:", p)
        return 1
    import datetime
    rows = "\n".join(f"| {i} | {i[3:6]} | TBD | {b} | | | {t} | {e} | |" for i, _c, b, t, e in cat)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(SKELETON.format(project=project, date=datetime.date.today().strftime("%d %b %Y"), rows=rows), encoding="utf-8")
    print(f"WROTE {p} with {len(cat)} controls (Applies = TBD). Fill the decisions, then run --baseline.")
    return 0


def check(path, cat, epic):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    problems = []
    h = heading(lines, r"Baseline controls")
    if h is None:
        print("PROBLEM: no 'Baseline controls' section")
        print("RESULT: FAIL")
        return 1
    rows, _ = table_after(lines, h)
    ids = {}
    criteria, seen_codes = [], set()
    n_yes = n_na = 0
    scope_n = {}
    for r in rows:
        r = (r + [""] * 9)[:9]
        cid, code, applies, beh, comp, crit, test, ev, scope = r
        if not re.fullmatch(r"SC-A(?:0[1-9]|10)-(?:P)?\d{2}", cid):
            problems.append(f"'{cid}': control ID must look like SC-A03-02 (project additions SC-A03-P01)")
            continue
        ids[cid] = r
        if code not in CODES:
            problems.append(f"{cid}: code column must be one of A01..A10")
        else:
            seen_codes.add(code)
            if cid[3:6] != code:
                problems.append(f"{cid}: code {code} does not match the ID")
        if applies.lower().startswith("yes"):
            n_yes += 1
            for name, val in (("project component", comp), ("evidence or tool", ev)):
                if len(val) < 3:
                    problems.append(f"{cid}: {name} is empty")
            if not AC.fullmatch(crit):
                problems.append(f"{cid}: criterion must be AC-SEC-PLT-nn (got '{crit}')")
            else:
                criteria.append(crit)
            if test not in TESTS:
                problems.append(f"{cid}: test must be one of {sorted(TESTS)} (got '{test}')")
            if scope not in SCOPES:
                problems.append(f"{cid}: scope must be one of {sorted(SCOPES)} (got '{scope}')")
            else:
                scope_n[scope] = scope_n.get(scope, 0) + 1
        elif applies.upper().startswith("N/A"):
            n_na += 1
            reason = re.sub(r"^N/A\s*[-:]?\s*", "", applies, flags=re.I)
            if len(reason) < 8:
                problems.append(f"{cid}: N/A needs a reason of at least 8 characters")
        else:
            problems.append(f"{cid}: Applies must be 'Yes' or 'N/A - reason' (got '{applies or 'empty'}')")
    for cid, *_ in cat:
        if cid not in ids:
            problems.append(f"catalogue control {cid} has no row (decide Yes or N/A with a reason)")
    for c in CODES:
        if c not in seen_codes:
            problems.append(f"{c} has no row")
    dup = {c for c in criteria if criteria.count(c) > 1}
    for c in sorted(dup):
        problems.append(f"criterion {c} is used by more than one control (one criterion per control)")
    t = heading(lines, r"Security tooling")
    if t is None:
        problems.append("no 'Security tooling' section")
    else:
        trows, _ = table_after(lines, t)
        text = " ".join(" ".join(r) for r in trows).lower()
        for key, label in (("static", "static analysis"), ("dependency", "dependency audit"), ("secret", "secrets scan")):
            row = next((r for r in trows if r and key in r[0].lower()), None)
            if not row or len(row) < 2 or len(row[1]) < 2:
                problems.append(f"security tooling: no tool named for {label}")
    s = heading(lines, r"Scope decision")
    if s is None:
        problems.append("no 'Scope decision' section")
    else:
        srows, body = table_after(lines, s)
        filled = [r for r in srows if len(r) >= 3 and r[1] and r[2]]
        if not filled:
            problems.append("scope decision: the table has no filled row (contract position and decision)")
    if epic:
        ej = json.dumps(json.load(open(epic, encoding="utf-8")), ensure_ascii=False)
        in_epic = set(AC.findall(ej))
        for c in sorted(set(criteria) - in_epic):
            problems.append(f"criterion {c} is in the table but not in the Security Baseline epic")
        for c in sorted(in_epic - set(criteria)):
            problems.append(f"epic criterion {c} is not in the control table")
    print(f"Controls {len(ids)} (catalogue {len(cat)}) · applies {n_yes} · N/A {n_na} · scope: "
          + (", ".join(f"{k} {v}" for k, v in sorted(scope_n.items())) or "none yet"))
    for p in problems:
        print("PROBLEM:", p)
    print("RESULT:", "PASS" if not problems else "FAIL")
    return 0 if not problems else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init")
    ap.add_argument("--baseline")
    ap.add_argument("--catalogue", default=str(DEFAULT_CAT))
    ap.add_argument("--epic")
    ap.add_argument("--project", default="<PROJECT>")
    a = ap.parse_args()
    cat = catalogue(a.catalogue)
    if not cat:
        sys.exit("catalogue not found or empty: " + a.catalogue)
    if a.init:
        return init(a.init, cat, a.project)
    if a.baseline:
        return check(a.baseline, cat, a.epic)
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
