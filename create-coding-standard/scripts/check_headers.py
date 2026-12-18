#!/usr/bin/env python3
"""check_headers.py - check source files against the coding and documentation standard.

Usage:
    python -I check_headers.py --root <repo> --src backend/apps backend/libs frontend/src ai
        [--max-lines 250] [--phase scaffold|build] [--ids ids.json] [--allow allow.json]
        [--story-re "US-[A-Z0-9]+-\\d+"] [--subtask-re "ST-[A-Z0-9]+-\\d+-[A-Z]{2}-\\d+"]
        [--contract-re "API-[A-Z]+-\\d+"] [--ac-re "AC-[A-Z0-9-]+"]

Files checked: .ts .tsx .py (not .d.ts, generated, node_modules, dist, __pycache__, tests' fixtures).
Rules, per file:
  H1  a header comes first: a /** */ block (ts, tsx) or a module docstring (py) with @file, @module and @description
  L1  not longer than --max-lines (default 250), counting lines that are not import lines
  T1  (phase build) a file with public code has @story and @subtask in its header or in a doc block
  T2  (phase build) every ID written in a @story, @subtask, @contract or @ac tag matches its pattern
  T3  (phase build, with --ids) every ID exists in the ids file:
        {"stories": [...], "subtasks": [...], "contracts": [...], "acs": [...]}
Skipped by marker: a file with @generated, @vendor or @exception <rule> <reason> in its header. The marker must carry a
reason for @exception. An allow file lists known findings: {"allow": [{"file": "path", "rule": "L1", "owner": "x", "reason": "y"}]};
an entry without owner and reason is itself a finding.
Phase scaffold checks H1 and L1 only; phase build (default) checks all rules.
Prints RESULT: PASS or RESULT: FAIL. Client-agnostic: no project names inside.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKIP_DIRS = {"node_modules", "dist", "build", "coverage", "__pycache__", ".venv", "venv", ".next", "generated", ".git",
             "storybook-static", "test-results"}
EXTS = {".ts", ".tsx", ".py"}


def header_of(text, ext):
    t = text.lstrip()
    if ext == ".py":
        t = re.sub(r"^(#!.*\n|#.*coding.*\n)+", "", t)
        m = re.match(r'(\"\"\"|\'\'\')(.*?)\1', t, re.S)
        return m.group(2) if m else None
    if t.startswith("'use client'") or t.startswith('"use client"'):
        t = t.split("\n", 1)[1].lstrip() if "\n" in t else ""
    m = re.match(r"/\*\*(.*?)\*/", t, re.S)
    return m.group(1) if m else None


def has_public_code(text, ext):
    if ext == ".py":
        return bool(re.search(r"^(class |def |async def )[A-Za-z]", text, re.M))
    return bool(re.search(r"^export\s+(default\s+)?(abstract\s+)?(class|function|const|async function)\b", text, re.M)) \
        or bool(re.search(r"^\s+(public\s+)?(async\s+)?[a-z]\w*\(.*\).*\{$", text, re.M) and "class " in text)


def ids_in(text, tag):
    out = []
    for m in re.finditer(r"@" + tag + r"\b[ \t]*([^\n]*)", text):
        out += [x for x in re.split(r"[,\s]+", m.group(1).strip().strip("*").strip()) if x and x not in ("*", "none", "-")]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--src", nargs="+", required=True)
    ap.add_argument("--max-lines", type=int, default=250)
    ap.add_argument("--phase", choices=["scaffold", "build"], default="build")
    ap.add_argument("--ids")
    ap.add_argument("--allow")
    ap.add_argument("--story-re", default=r"US-[A-Z0-9]+-\d+")
    ap.add_argument("--subtask-re", default=r"ST-[A-Z0-9]+-\d+-[A-Z]{2}-\d+")
    ap.add_argument("--contract-re", default=r"API-[A-Z]+-\d+")
    ap.add_argument("--ac-re", default=r"AC-[A-Z0-9-]+")
    a = ap.parse_args()
    root = Path(a.root)
    ids = json.loads(Path(a.ids).read_text(encoding="utf-8")) if a.ids else None
    allow = []
    findings = []
    if a.allow:
        allow = json.loads(Path(a.allow).read_text(encoding="utf-8")).get("allow", [])
        for e in allow:
            if not e.get("owner") or len(e.get("reason", "")) < 8:
                findings.append(("allow-file", "A1", f"allow entry for {e.get('file')} has no owner or reason"))
    allowed = {(e.get("file", "").replace("\\", "/"), e.get("rule")) for e in allow}
    pats = {"story": a.story_re, "subtask": a.subtask_re, "contract": a.contract_re, "ac": a.ac_re}
    known = {"story": "stories", "subtask": "subtasks", "contract": "contracts", "ac": "acs"}
    checked = 0

    for src in a.src:
        base = root / src
        if not base.exists():
            continue
        for f in sorted(base.rglob("*")):
            if f.suffix not in EXTS or f.name.endswith(".d.ts") or not f.is_file():
                continue
            if any(p in SKIP_DIRS for p in f.relative_to(root).parts):
                continue
            rel = f.relative_to(root).as_posix()
            text = f.read_text(encoding="utf-8", errors="ignore")
            if not text.strip():
                continue
            hdr = header_of(text, f.suffix)
            if hdr and re.search(r"@(generated|vendor)\b", hdr):
                continue
            checked += 1
            def add(rule, msg):
                if (rel, rule) not in allowed:
                    findings.append((rel, rule, msg))
            if hdr is None or not all(t in hdr for t in ("@file", "@module", "@description")):
                add("H1", "no header with @file, @module and @description")
            n = sum(1 for ln in text.split("\n") if ln.strip() and not re.match(r"\s*(import|from)\b", ln))
            if n > a.max_lines and not (hdr and re.search(r"@exception\s+L1\s+\S{8,}", hdr)):
                add("L1", f"{n} lines, limit {a.max_lines}")
            if a.phase == "build" and hdr is not None:
                is_test = bool(re.search(r"\.(spec|test|e2e-spec)\.|/tests?/|test_", rel))
                alltext = text
                if has_public_code(text, f.suffix) and not is_test and not re.search(r"@exception\s+T1\s+\S{8,}", hdr):
                    if "@story" not in alltext or "@subtask" not in alltext:
                        add("T1", "public code without @story and @subtask")
                for tag, pat in pats.items():
                    for i in ids_in(alltext, tag):
                        if not re.fullmatch(pat, i):
                            add("T2", f"@{tag} '{i}' does not match {pat}")
                        elif ids is not None and i not in set(ids.get(known[tag], [])):
                            add("T3", f"@{tag} '{i}' is not in the ids file")

    for rel, rule, msg in findings:
        print(f"{rule}  {rel}: {msg}")
    print(f"Files checked: {checked}; findings: {len(findings)}; phase: {a.phase}")
    print("RESULT:", "PASS" if not findings else "FAIL")
    sys.exit(0 if not findings else 1)


if __name__ == "__main__":
    main()
