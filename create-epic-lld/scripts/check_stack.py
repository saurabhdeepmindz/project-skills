#!/usr/bin/env python3
"""check_stack.py - check that pseudo-code or source uses the libraries and database set-up that the HLD names.

Usage:
    python check_stack.py --root <project root> --files <pseudo-code or source folder> [--map <file>] [--lld <LLD md>] [--manifests]

The stack map (default docs/foundation/stack-map.json) is written from the HLD technology stack. Keys:
  rules      list of {id, why, files, exclude?, when?, require?, forbid?, sibling?, library?}
             files/exclude: regex on the path below --files (with /). when: regex on the file text.
             require: regex that must match the CODE (comment lines do not count). forbid: regex that must not match it.
             sibling: a file that must exist in the same folder.
  manifests  {"<package.json path below --root>": ["name", ...]}  checked with --manifests
With --lld the LLD must have a "Libraries from the HLD" section and name the library of every rule that applied.
A rule that matches no file is listed, so that an empty check is seen. Prints RESULT: PASS or RESULT: FAIL.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKIP = {"node_modules", ".next", "dist", "storybook-static", "coverage", "archive"}


def code_only(text):
    """The text without block comments and whole-line comments, so that a comment cannot satisfy a rule."""
    text = re.sub(r"(?m)^\s*/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"(?m)^\s*(//|#).*$", "", text)


def check_files(folder, rules):
    problems, applied = [], {r["id"]: 0 for r in rules}
    for f in sorted(p for p in folder.rglob("*") if p.is_file()):
        rel = f.relative_to(folder).as_posix()
        if SKIP & set(rel.split("/")):
            continue
        hits = [r for r in rules if re.search(r["files"], rel) and not (r.get("exclude") and re.search(r["exclude"], rel))]
        if not hits:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        code = code_only(text)
        for r in hits:
            if r.get("when") and not re.search(r["when"], text):
                continue
            applied[r["id"]] += 1
            why = f"{rel}: [{r['id']}] {r['why']}"
            if r.get("require") and not re.search(r["require"], code):
                problems.append(why)
            if r.get("forbid") and re.search(r["forbid"], code):
                problems.append(why)
            if r.get("sibling") and not (f.parent / r["sibling"]).is_file():
                problems.append(f"{why} (missing {r['sibling']})")
    return problems, applied


def check_lld(lld, rules, applied):
    text = lld.read_text(encoding="utf-8")
    if not re.search(r"(?mi)^#{2,4} .*Libraries from the HLD", text):
        return [f"{lld.name}: no 'Libraries from the HLD' section"]
    return [f"{lld.name}: library {r['library']} (rule {r['id']}) is not named"
            for r in rules if r.get("library") and applied[r["id"]] and r["library"] not in text]


def check_manifests(root, manifests):
    problems = []
    for path, names in manifests.items():
        f = root / path
        if not f.is_file():
            problems.append(f"{path}: file not found")
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        have = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
        problems += [f"{path}: {n} is in the stack map but not installed" for n in names if n not in have]
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--files", required=True)
    ap.add_argument("--map", default="docs/foundation/stack-map.json")
    ap.add_argument("--lld")
    ap.add_argument("--manifests", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root)
    map_file, folder = root / a.map, root / a.files
    if not map_file.is_file() or not folder.is_dir():
        print("  - not found:", map_file if not map_file.is_file() else folder)
        print("RESULT: FAIL")
        return 1
    stack = json.loads(map_file.read_text(encoding="utf-8"))
    rules = stack.get("rules", [])
    problems, applied = check_files(folder, rules)
    if a.lld:
        problems += check_lld(root / a.lld, rules, applied)
    if a.manifests:
        problems += check_manifests(root, stack.get("manifests", {}))
    for r in rules:
        print(f"  rule {r['id']}: {applied[r['id']]} file(s)")
    for p in problems:
        print("  -", p)
    print("RESULT:", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
