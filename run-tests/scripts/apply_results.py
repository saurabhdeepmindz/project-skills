#!/usr/bin/env python3
"""
apply_results.py - puts the result of a test run into the trace of an epic.

In plain words: reads JUnit XML files (pytest --junitxml, vitest --reporter=junit, playwright --reporter=junit),
finds the test-case ID in each test name or class name (for example test_tc_lgn01_001_p01 or "TC-LGN01-001-P01 ..."),
and writes RESULTS-<EPIC>-<RUN>.csv: one row per trace row with Pass, Fail, Skipped or Not run.
It also prints the failed cases, which become defects in the register.

Usage:
  python apply_results.py --trace <TRACE csv> --junit <file.xml> [--junit ...] --run <RUN ID> --out <folder>
"""
import argparse, csv, io, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ID = re.compile(r"tc[_-]([a-z0-9]+)[_-](\d+)[_-]([pevjsc]\d+x?)", re.I)


def norm(m):
    return f"TC-{m.group(1).upper()}-{m.group(2)}-{m.group(3).upper()}"


EXTRAS = {}  # first case ID of a test -> the other case IDs the same test carries (several @tc tags in one comment or docstring)


def _extra(first, other):
    if other != first and other not in EXTRAS.setdefault(first, []):
        EXTRAS[first].append(other)


DEF = re.compile(r"^\s*(?:async\s+)?def\s+(test\w*)\s*\(", re.M)
TAG = re.compile(r"@tc\s+(TC-[A-Z0-9]+-\d+-[A-Z]\d+x?)")


def python_map(dirs):
    """(file stem, test function) -> TC ID, from the @tc tag in the docstring of each pytest function."""
    m = {}
    for d in dirs or []:
        for p in Path(d).rglob("*.py"):
            if "__pycache__" in p.parts:
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            defs = list(DEF.finditer(text))
            for i, df in enumerate(defs):
                end = defs[i + 1].start() if i + 1 < len(defs) else len(text)
                tags = TAG.findall(text[df.end(): min(end, df.end() + 900)])
                if tags:
                    m[(p.stem, df.group(1))] = tags[0]
                    for other in tags[1:]:
                        _extra(tags[0], other)
    return m


TS_TITLE = re.compile(r"""(?:it|test)(?:\.\w+)?\(\s*(['"`])(.+?)\1""", re.S)
TS_EXT = {".ts", ".tsx", ".mjs", ".js"}


def title_map(dirs):
    """test title -> TC ID, from the @tc comment placed before an it(...) or test(...) call of a TypeScript test."""
    m = {}
    for d in dirs or []:
        for p in Path(d).rglob("*"):
            if p.suffix not in TS_EXT or "node_modules" in p.parts:
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            for tg in TAG.finditer(text):
                nxt = TS_TITLE.search(text, tg.end(), tg.end() + 600)
                if nxt:
                    first = m.setdefault((p.name, nxt.group(2)), tg.group(1))
                    m.setdefault(nxt.group(2), tg.group(1))
                    _extra(first, tg.group(1))
    return m


def read_jest_json(files, tmap):
    """Jest --json output: assertionResults with title and status."""
    import json
    res = {}
    for f in files:
        for tr in json.load(open(f, encoding="utf-8")).get("testResults", []):
            for a in tr.get("assertionResults", []):
                tc = tmap.get(a.get("title"))
                if not tc:
                    mm = ID.search(a.get("fullName", ""))
                    tc = norm(mm) if mm else None
                if not tc:
                    continue
                state = {"passed": "Pass", "failed": "Fail"}.get(a.get("status"), "Skipped")
                order = {"Fail": 3, "Skipped": 2, "Pass": 1}
                if tc not in res or order[state] > order[res[tc]]:
                    res[tc] = state
    return res


def read_junit(files, pymap=None, tmap=None):
    res = {}
    pymap = pymap or {}
    tmap = tmap or {}
    for f in files:
        for case in ET.parse(f).getroot().iter("testcase"):
            name = f"{case.get('classname','')} {case.get('name','')}"
            m = ID.search(name)
            if m:
                tc = norm(m)
            else:
                stem = (case.get("classname") or "").split(".")
                stems = [s for s in stem if s.startswith("test_")]
                fn = re.sub(r"\[.*$", "", case.get("name") or "")
                tc = next((pymap[(s, fn)] for s in stems if (s, fn) in pymap), None)
                if not tc:
                    base = re.split(r" (?:>|›) ", case.get("name") or "")[-1].strip()
                    fname = re.split(r"[\\/]", case.get("classname") or "")[-1]
                    tc = tmap.get((fname, base)) or tmap.get(base) or tmap.get(case.get("name"))
                if not tc:
                    continue
            if case.find("failure") is not None or case.find("error") is not None:
                state = "Fail"
            elif case.find("skipped") is not None:
                state = "Skipped"
            else:
                state = "Pass"
            old = res.get(tc)
            # worst state wins: Fail > Skipped > Pass
            order = {"Fail": 3, "Skipped": 2, "Pass": 1}
            if old is None or order[state] > order[old]:
                res[tc] = state
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace", required=True)
    ap.add_argument("--junit", action="append", default=[])
    ap.add_argument("--rerun-junit", action="append", default=[], help="JUnit file of a repeat run of single tests; its result replaces the earlier one for those cases (both runs are kept as files)")
    ap.add_argument("--jest-json", action="append", default=[], help="Jest --json output file")
    ap.add_argument("--ts-tests", action="append", help="folders of TypeScript tests whose @tc comment precedes the it()/test() call")
    ap.add_argument("--tests", action="append", help="folders of pytest files whose docstrings carry @tc (optional)")
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    tmap = title_map(a.ts_tests)
    res = read_junit(a.junit, python_map(a.tests), tmap)
    order = {"Fail": 3, "Skipped": 2, "Pass": 1}
    for tc, st in read_jest_json(a.jest_json, tmap).items():
        if tc not in res or order[st] > order[res[tc]]:
            res[tc] = st
    for tc, st in read_junit(a.rerun_junit, python_map(a.tests), tmap).items():
        res[tc] = st
    for first, others in EXTRAS.items():  # a test that carries several case IDs gives its result to each of them
        if first in res:
            for other in others:
                if other not in res or order[res[first]] > order[res[other]]:
                    res[other] = res[first]
    rows = list(csv.DictReader(open(a.trace, encoding="utf-8-sig", newline="")))
    counts = {"Pass": 0, "Fail": 0, "Skipped": 0, "Not run": 0}
    out = []
    for r in rows:
        st = res.get(r["Test case"], "Not run")
        counts[st] += 1
        out.append([r["Epic"], r["Story"], r["AC"], r["Test case"], r["State"], st, a.run])
    epic = rows[0]["Epic"] if rows else "EPIC"
    folder = Path(a.out)
    folder.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(["Epic", "Story", "AC", "Test case", "Trace state", "Result", "Run"])
    w.writerows(out)
    (folder / f"RESULTS-{epic}-{a.run}.csv").write_text(buf.getvalue(), encoding="utf-8-sig", newline="")
    print(f"{epic} {a.run}: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    for r in out:
        if r[5] == "Fail":
            print("FAILED", r[3], r[2])
    sys.exit(1 if counts["Fail"] else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
