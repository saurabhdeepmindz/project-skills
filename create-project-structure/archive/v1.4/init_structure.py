#!/usr/bin/env python3
"""
init_structure.py - install the structure checkers and their configuration into a project (client-agnostic).

Usage:
    python -I init_structure.py --root <project folder> [--profile nextjs-nestjs | nextjs-fastapi] [--frontend frontend] [--backend backend] [--author "Team name"] [--update]

What it does (nothing that exists is overwritten; --update replaces only the two checker scripts):
  1. <frontend>/scripts/check-structure.mjs (+ .d.mts) and <backend>/scripts/check-structure.js
  2. <frontend>/structure.config.json, <backend>/structure.config.json and an empty structure-allowlist.json in each (the rules as data)
  (profile nextjs-fastapi: the back-end checker is scripts/check_structure.py and the back end gets a Makefile target lint-structure)
  3. package.json of each side: a script "lint:structure"; the existing "lint" script gets "&& node scripts/check-structure..." appended
  4. <root>/structure.profile.json (folder names and author, read by new_item.py)
Prints RESULT: PASS or RESULT: FAIL.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def copy(src: Path, dst: Path, update: bool = False):
    if dst.exists() and not update:
        print(f"  kept     {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    print(f"  {'updated ' if dst.exists() and update else 'created '} {dst}")


def wire(package: Path, command: str):
    if not package.exists():
        print(f"  no package.json at {package}: add the script \"lint:structure\": \"{command}\" by hand")
        return
    data = json.loads(package.read_text(encoding="utf-8"))
    scripts = data.setdefault("scripts", {})
    scripts.setdefault("lint:structure", command)
    lint = scripts.get("lint")
    if lint and "check-structure" not in lint:
        scripts["lint"] = f"{lint} && {command}"
    package.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"  scripts  {package}: lint:structure, lint")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--profile", default="nextjs-nestjs")
    ap.add_argument("--frontend", default="frontend")
    ap.add_argument("--backend", default="backend")
    ap.add_argument("--author", default="Project team")
    ap.add_argument("--component-areas", default="", help="comma list of areas under src/components (default: the profile list ui,layout,common)")
    ap.add_argument("--update", action="store_true", help="replace the two checker scripts with the skill's version")
    a = ap.parse_args()
    root = Path(a.root)
    profile = SKILL / "profiles" / a.profile
    if not profile.is_dir():
        print(f"RESULT: FAIL (no profile {a.profile} in {SKILL / 'profiles'})")
        return 1
    fe, be = root / a.frontend, root / a.backend
    if not fe.is_dir() or not be.is_dir():
        print(f"RESULT: FAIL ({fe} or {be} is not a folder; use --frontend and --backend)")
        return 1
    copy(SKILL / "scripts/check-structure.mjs", fe / "scripts/check-structure.mjs", a.update)
    copy(SKILL / "scripts/check-structure.d.mts", fe / "scripts/check-structure.d.mts", a.update)
    python_be = a.profile == "nextjs-fastapi"
    if python_be:
        copy(SKILL / "scripts/check_structure.py", be / "scripts/check_structure.py", a.update)
    else:
        copy(SKILL / "scripts/check-structure.js", be / "scripts/check-structure.js", a.update)
    copy(profile / "frontend.structure.config.json", fe / "structure.config.json")
    if a.component_areas:                         # v1.4: the areas follow the project, not the profile
        cfg_path = fe / "structure.config.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["componentAreas"] = [f"src/components/{x.strip()}" for x in a.component_areas.split(",") if x.strip()]
        cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        print(f"  areas    {cfg['componentAreas']}")
    copy(profile / "backend.structure.config.json", be / "structure.config.json")
    for side in (fe, be):
        allow = side / "structure-allowlist.json"
        if not allow.exists():
            allow.write_text("[]\n", encoding="utf-8")
            print(f"  created  {allow}")
    wire(fe / "package.json", "node scripts/check-structure.mjs .")
    if python_be:
        mk = be / "Makefile"
        if not mk.exists():
            mk.write_text("lint-structure:\n\tpython scripts/check_structure.py .\n\n.PHONY: lint-structure\n", encoding="utf-8")
            print(f"  created  {mk} (target lint-structure)")
        else:
            print(f"  kept     {mk}: add the target lint-structure: python scripts/check_structure.py .")
    else:
        wire(be / "package.json", "node scripts/check-structure.js .")
    prof = root / "structure.profile.json"
    if not prof.exists():
        data = json.loads((profile / "structure.profile.json").read_text(encoding="utf-8"))
        data.update({"profile": a.profile, "frontend": a.frontend, "backend": a.backend, "author": a.author})
        prof.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(f"  created  {prof}")
    else:
        print(f"  kept     {prof}")
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
