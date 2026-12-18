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
  * --layout flat (default): every file keeps its path. --layout nested: a component file src/features/<f>/components/<Name>.tsx or
    src/components/<area>/<Name>.tsx is written to <Name>/<Name>.tsx with an index.ts (same trace tags; "./X" becomes "../X" and "../x"
    becomes "../../x"); a file in a feature root (src/features/<f>/<file>, not index.ts) is refused (no loose file in a feature root).
    A controller apps/<app>/src/controllers/<name>.controller.ts is written to controllers/<module>/<name>.controller.ts with the imports one level
    deeper; the module comes from --controller-module <name>=<module> (repeat the option); a controller with no mapping is refused (rule: controllers
    are grouped by module).
    The @pseudo-source tag always keeps pointing at the design file.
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


NESTED = [re.compile(r"^(src/features/[^/]+/components)/([A-Z][A-Za-z0-9]*)\.tsx$"), re.compile(r"^(src/components/[^/]+)/([A-Z][A-Za-z0-9]*)\.tsx$")]
CONTROLLER = re.compile(r"^(apps/[^/]+/src/controllers)/([a-z0-9-]+)\.controller\.ts$")
LOOSE = re.compile(r"^src/features/[^/]+/[^/]+\.(ts|tsx)$")
TAGS = ("@story", "@subtask", "@lld", "@lld-file", "@pseudo-source", "@lld-synced", "@hf", "@contract", "@status")


def nest_imports(text: str) -> str:
    """One folder deeper: './X' becomes '../X' and '../x' becomes '../../x'."""
    def fix(m):
        spec = m.group(2)
        if spec.startswith("./"):
            return m.group(1) + "'../" + spec[2:] + "'"
        if spec.startswith("../"):
            return m.group(1) + "'../../" + spec[3:] + "'"
        return m.group(0)
    return re.sub(r"(from )'([^']+)'", fix, text)


def index_text(name: str, text: str, author: str = "Project team") -> str:
    """index.ts of a component folder, with the trace tags of the component."""
    head = re.search(r"/\*\*.*?\*/", text, flags=re.S)
    lines = head.group(0).split("\n") if head else []
    tags = [l for l in lines if re.match(r"\s*\*\s*(" + "|".join(re.escape(t) for t in TAGS) + r")\b", l)]
    mod = re.search(r"@module\s+(\S+)", text)
    out = ["/**", " * @file    index.ts", f" * @module  {mod.group(1) if mod else 'Components'}", " *", " * @description",
           f" * Exports the component folder. In plain words: lets other files import {name} from the folder.", " *", f" * @author  {author}", " * @version 0.1.0", " *"]
    out += tags + [" */", f"export * from './{name}';", ""]
    return "\n".join(out)


def place(rel: str, text: str, layout: str, author: str = "Project team", modules: dict | None = None):
    """([(relative path, text), ...], refused reason or None) for one pseudo-code file."""
    if layout != "nested":
        return [(rel, text)], None
    if LOOSE.match(rel) and not rel.endswith("/index.ts"):
        return [], "REFUSED (rule F14: no loose file in a feature root; use utils/ or constants/)"
    cm = CONTROLLER.match(rel)
    if cm:
        module = (modules or {}).get(cm.group(2))
        if not module:
            return [], f"REFUSED (rule B15: give --controller-module {cm.group(2)}=<module>)"
        return [(f"{cm.group(1)}/{module}/{cm.group(2)}.controller.ts", nest_imports(text))], None
    for pat in NESTED:
        m = pat.match(rel)
        if m:
            base, name = m.group(1), m.group(2)
            return [(f"{base}/{name}/{name}.tsx", nest_imports(text)), (f"{base}/{name}/index.ts", index_text(name, text, author))], None
    return [(rel, text)], None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs-root", required=True)
    ap.add_argument("--lld-dir", required=True)
    ap.add_argument("--story", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--author", default="Project team", help="name written in the @author line of a generated index.ts")
    ap.add_argument("--controller-module", action="append", default=[], help="name=module for a controller (nested layout); repeat for each controller")
    ap.add_argument("--layout", choices=["flat", "nested"], default="flat", help="flat (default): same path as the pseudo-code; nested: one folder per component with an index.ts")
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
        text = f.read_text(encoding="utf-8")
        text = re.sub(r"(@lld-synced\s+)v\d+\.\d+", r"\g<1>" + ver, text)
        outputs, refused = place(rel.as_posix(), text, a.layout, a.author, dict(x.split("=", 1) for x in a.controller_module if "=" in x))
        if refused:
            review += 1
            print(f"  {refused:34} {rel.as_posix()}")
            log.append([date.today().isoformat(), a.story, rel.as_posix(), ver, refused])
            continue
        for out_rel, out_text in outputs:
            dest = target / out_rel
            if dest.exists():
                old = dest.read_text(encoding="utf-8")
                if old == out_text:
                    result = "identical"
                else:
                    result = "EXISTS-DIFFERENT (not overwritten)"
                    review += 1
                    print("".join(difflib.unified_diff(old.splitlines(True), out_text.splitlines(True), f"source/{out_rel}", f"pseudo/{rel.as_posix()}", n=1)))
            else:
                result = "copied" if not a.dry_run else "would copy"
                if not a.dry_run:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_text(out_text, encoding="utf-8", newline="\n")
            print(f"  {result:34} {out_rel}")
            log.append([date.today().isoformat(), a.story, out_rel, ver, result])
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
