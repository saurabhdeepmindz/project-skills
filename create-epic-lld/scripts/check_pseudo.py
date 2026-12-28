#!/usr/bin/env python3
"""check_pseudo.py - check pseudo-code (or copied source) files against their LLD.

Usage:
    python check_pseudo.py --root <project root> --lld-dir docs/modules/<MODULE>/lld/<EPIC> --files <folder or file> [--max-lines 250]

Checks for every file found under --files (v1.5: any suffix, so pipeline, infrastructure, SQL and document items are checked too):
  1. the header has @lld, @lld-file, @pseudo-source, @lld-synced and @status
  2. @lld-file exists and @lld-synced is the latest LLD version in the LLD folder
  3. @pseudo-source exists
  4. every @subtask ID (ST-...) appears in the LLD text; every @story and @contract ID too
  5. the file is not longer than --max-lines
Prints RESULT: PASS or RESULT: FAIL. Client-agnostic: no project names inside.
"""
import argparse
import re
import sys
from pathlib import Path

REQUIRED = ["@lld", "@lld-file", "@pseudo-source", "@lld-synced", "@status"]


def latest_lld(lld_dir: Path):
    best = None
    for f in lld_dir.glob("LLD-*-v*.md"):
        m = re.search(r"-v(\d+)\.(\d+)\.md$", f.name)
        if m:
            key = (int(m.group(1)), int(m.group(2)))
            if best is None or key > best[0]:
                best = (key, f)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--lld-dir", required=True)
    ap.add_argument("--files", required=True)
    ap.add_argument("--max-lines", type=int, default=250)
    a = ap.parse_args()
    root = Path(a.root)
    lld_dir = root / a.lld_dir
    best = latest_lld(lld_dir)
    if not best:
        print("FAIL: no LLD markdown file found in", lld_dir)
        print("RESULT: FAIL")
        return 1
    (maj, mnr), lld_path = best
    latest = f"v{maj}.{mnr}"
    lld_text = lld_path.read_text(encoding="utf-8")
    target = root / a.files
    files = [target] if target.is_file() else [p for p in target.rglob("*") if p.is_file()]
    problems = []
    for f in sorted(files):
        text = f.read_text(encoding="utf-8")
        head = text[:2500]
        name = f.relative_to(root).as_posix()
        for tag in REQUIRED:
            if not re.search(re.escape(tag) + r"\s", head):
                problems.append(f"{name}: header lacks {tag}")
        m = re.search(r"@lld-synced\s+(v\d+\.\d+)", head)
        if m and m.group(1) != latest:
            problems.append(f"{name}: @lld-synced {m.group(1)} but the latest LLD is {latest}")
        m = re.search(r"@lld-file\s+(\S+)", head)
        if m and not (root / m.group(1)).exists():
            problems.append(f"{name}: @lld-file not found: {m.group(1)}")
        m = re.search(r"@pseudo-source\s+(\S+)", head)
        if m and not (root / m.group(1)).exists():
            problems.append(f"{name}: @pseudo-source not found: {m.group(1)}")
        for tag, pat in (("subtask", r"@subtask\s+(ST-[A-Z0-9]+-\d{3}-[A-Z]{2}-\d{2})"),
                         ("story", r"@story\s+(US-[A-Z0-9]+-\d{3})"),
                         ("contract", r"@contract\s+(API-[A-Z]{3}-\d{2})")):
            for ident in set(re.findall(pat, text)):
                if ident not in lld_text:
                    problems.append(f"{name}: @{tag} {ident} is not in the LLD")
        n = len(text.splitlines())
        if n > a.max_lines:
            problems.append(f"{name}: {n} lines, limit {a.max_lines}")
    print(f"Checked {len(files)} files against {lld_path.name} (latest {latest})")
    for p in problems:
        print("  -", p)
    print("RESULT:", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
