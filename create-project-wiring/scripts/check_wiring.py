#!/usr/bin/env python3
"""check_wiring.py - check that the project wiring still points to existing files. Prints one line per check and RESULT: PASS or FAIL.

Usage: python -I check_wiring.py --project <root>
"""
import argparse, os, re, sys

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); a = ap.parse_args(); root = os.path.abspath(a.project)
    probs, notes = [], []
    sp = os.path.join(root, ".claude", "skills-path")
    sk = None
    if not os.path.exists(sp): probs.append(".claude/skills-path is missing (one line: the skills folder)")
    else:
        sk = open(sp, encoding="utf8").read().splitlines()[0].strip()
        if not os.path.isabs(sk): sk = os.path.normpath(os.path.join(root, sk))
        if not os.path.isdir(sk): probs.append(f"skills folder not found: {sk}")
    want = {"prd.md": "prd-from-lld", "dev.md": "dev-from-lld", "test.md": "run-tests", "merge-fix.md": "merge-accepted-fixes"}
    for f, skill in want.items():
        p = os.path.join(root, ".claude", "commands", f)
        if not os.path.exists(p): probs.append(f".claude/commands/{f} is missing"); continue
        t = open(p, encoding="utf8").read()
        if f"{skill}/SKILL.md" not in t: probs.append(f".claude/commands/{f} does not name {skill}/SKILL.md")
        if sk and not os.path.exists(os.path.join(sk, skill, "SKILL.md")): probs.append(f"skill file not found: {skill}/SKILL.md in {sk}")
        if "skills-path" not in t: probs.append(f".claude/commands/{f} does not read .claude/skills-path")
    cm = os.path.join(root, "CLAUDE.md")
    if not os.path.exists(cm): probs.append("CLAUDE.md is missing")
    else:
        t = open(cm, encoding="utf8").read(); n = len(t.splitlines())
        if n > 40: probs.append(f"CLAUDE.md has {n} lines (limit 40: it is read at the start of every session)")
        for need, why in (("make check", "the code gate"), ("docs-check", "the document gate"), ("/prd", "the commands")):
            if need not in t: probs.append(f"CLAUDE.md does not mention {need} ({why})")
        if not re.search(r"standard", t, re.I): probs.append("CLAUDE.md does not point to the coding standard")
    mk = os.path.join(root, "Makefile"); mt = open(mk, encoding="utf8").read() if os.path.exists(mk) else ""
    for tgt in ("check:", "docs-check:"):
        if tgt not in mt: probs.append(f"Makefile has no target {tgt[:-1]}")
    for s in ("scripts/check.sh", "scripts/docs-check.sh"):
        if not os.path.exists(os.path.join(root, s)): probs.append(f"{s} is missing")
    if not os.path.isdir(os.path.join(root, ".git")): notes.append("not a git repository (commit hooks and branch rules need one)")
    for p in probs: print("PROBLEM:", p)
    for n in notes: print("NOTE:", n)
    print("RESULT: " + ("FAIL" if probs else "PASS")); sys.exit(1 if probs else 0)

if __name__ == "__main__":
    main()
