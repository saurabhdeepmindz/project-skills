#!/usr/bin/env python3
"""copy_pseudo.py - copy the pseudo-code of ONE story from the LLD folder into the real source folder.

Used by the /prd step. Nobody else copies pseudo-code (Standard v0.3 section 11).

Usage:
    python copy_pseudo.py --docs-root <project root that holds docs/lld> --lld-dir docs/modules/<MODULE>/lld/<EPIC>
                          --story US-XXXX-nnn --target <source repository root> [--dry-run]

Rules
  * A file is picked when its text names the story in an @story tag (header, class or method block).
    A file with no class or method (an index, an interface file) therefore carries @story in its header.
  * It is written to the same relative path under --target (the leading "pseudo-code/" is dropped).
  * A file that already exists is NEVER overwritten: the script prints a unified diff and skips it.
  * @lld-synced is set to the latest LLD version; the copy keeps @lld-file, @pseudo-source and @status.
  * A line is appended to <target>/docs/pseudo-copy-log.csv: date, story, file, LLD version, result.
Prints RESULT: PASS when every picked file was copied or already identical; RESULT: REVIEW when a difference was found.
"""
import argparse
import csv
import difflib
import re
import sys
from datetime import date
from pathlib import Path


def latest_version(lld_dir: Path):
    best = None
    for f in lld_dir.glob("LLD-*-v*.md"):
        m = re.search(r"-v(\d+)\.(\d+)\.md$", f.name)
        if m:
            key = (int(m.group(1)), int(m.group(2)))
            if best is None or key > best:
                best = key
    return f"v{best[0]}.{best[1]}" if best else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs-root", required=True)
    ap.add_argument("--lld-dir", required=True)
    ap.add_argument("--story", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default="", help="comma-separated path prefixes (relative to the pseudo-code folder, for example libs/,apps/,tests/api/): copy only the files under them. Use it to split a story that has back-end and front-end files between the two repositories")
    a = ap.parse_args()
    lld_dir = Path(a.docs_root) / a.lld_dir
    pseudo = lld_dir / "pseudo-code"
    target = Path(a.target)
    ver = latest_version(lld_dir)
    if not ver or not pseudo.is_dir():
        print("RESULT: FAIL (no LLD or no pseudo-code folder)")
        return 1
    picked = []
    for f in sorted(pseudo.rglob("*")):
        if f.is_file() and f.suffix in (".ts", ".tsx", ".py", ".json", ".prisma", ".md"):
            if re.search(r"@story\s+[^\n]*" + re.escape(a.story) + r"\b", f.read_text(encoding="utf-8")):
                picked.append(f)
    prefixes = [p.strip() for p in a.only.split(",") if p.strip()]
    if prefixes:
        picked = [f for f in picked if any(f.relative_to(pseudo).as_posix().startswith(p) for p in prefixes)]
    if not picked:
        print("RESULT: FAIL (no pseudo-code file names", a.story, "under", a.only or "the folder", ")")
        return 1
    review = 0
    log = []
    for f in picked:
        rel = f.relative_to(pseudo)
        dest = target / rel
        text = f.read_text(encoding="utf-8")
        text = re.sub(r"(@lld-synced\s+)v\d+\.\d+", r"\g<1>" + ver, text)
        if dest.exists():
            old = dest.read_text(encoding="utf-8")
            if old == text:
                result = "identical"
            else:
                result = "EXISTS-DIFFERENT (not overwritten)"
                review += 1
                print("".join(difflib.unified_diff(old.splitlines(True), text.splitlines(True), f"source/{rel.as_posix()}", f"pseudo/{rel.as_posix()}", n=1)))
        else:
            result = "copied" if not a.dry_run else "would copy"
            if not a.dry_run:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(text, encoding="utf-8", newline="\n")
        print(f"  {result:34} {rel.as_posix()}")
        log.append([date.today().isoformat(), a.story, rel.as_posix(), ver, result])
    if not a.dry_run:
        lp = target / "docs" / "pseudo-copy-log.csv"
        lp.parent.mkdir(parents=True, exist_ok=True)
        new = not lp.exists()
        with lp.open("a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(["date", "story", "file", "lld_version", "result"])
            w.writerows(log)
    print(f"{len(picked)} files for {a.story}, LLD {ver}")
    print("RESULT:", "REVIEW" if review else "PASS")
    done = sum(1 for r in log if r[4] in ("copied", "would copy"))
    same = sum(1 for r in log if r[4] == "identical")
    bar = "=" * 72
    what = "DRY RUN (nothing written)" if a.dry_run else "PSEUDO-CODE COPIED INTO THE SOURCE REPOSITORY"
    print(f"\n{bar}\n  /prd checkpoint: {what}\n  story {a.story} | LLD {ver} | target {target}\n"
          f"  {"would copy" if a.dry_run else "copied"} {done} | already identical {same} | needs review {review}\n{bar}")
    return 1 if review else 0


if __name__ == "__main__":
    sys.exit(main())
