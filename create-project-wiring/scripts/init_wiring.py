#!/usr/bin/env python3
"""init_wiring.py - wire a project so a Claude Code session follows the skills.

Usage: python -I init_wiring.py --project <root> [--skills <skills folder>] [--force]

Writes (never overwrites without --force): .claude/commands/{prd,dev,test,merge-fix}.md, .claude/skills-path (one line: the skills folder),
scripts/docs-check.sh, a `docs-check` target in the Makefile, and appends a short "Commands" and "Document gate" section to CLAUDE.md when the
file has none. It does not touch the global ~/.claude folder and writes no secret.
"""
import argparse, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)
DOCS_SH = '''#!/usr/bin/env bash
# Document gate: runs the checks of the documents with the skills' own check scripts. Slower than `make check`; run it before a document hand-over.
cd "$(dirname "$0")/.." || exit 1
SK="$(head -n1 .claude/skills-path | tr -d '\\r')"
case "$SK" in /*|[A-Za-z]:*) ;; *) SK="$(pwd)/$SK";; esac
[ -f "$SK/create-project-wiring/scripts/docs_check.py" ] || { echo "skills folder not found: $SK (see .claude/skills-path)"; exit 1; }
python -I "$SK/create-project-wiring/scripts/docs_check.py" --project . --skills "$SK"
'''

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True)
    ap.add_argument("--skills", default=os.path.dirname(SKILL).replace("\\", "/")); ap.add_argument("--force", action="store_true")
    a = ap.parse_args(); root = a.project
    def put(path, text, crlf=False):
        if os.path.exists(path) and not a.force: print("kept ", path); return
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf8", newline="").write(text.replace("\r\n", "\n").replace("\n", "\r\n" if crlf else "\n")); print("wrote", path)
    for f in ("prd.md", "dev.md", "test.md", "merge-fix.md"):
        put(os.path.join(root, ".claude", "commands", f), open(os.path.join(SKILL, "templates", "commands", f), encoding="utf8").read())
    put(os.path.join(root, ".claude", "skills-path"), a.skills + "\n")
    put(os.path.join(root, "scripts", "docs-check.sh"), DOCS_SH)
    mk = os.path.join(root, "Makefile")
    t = open(mk, encoding="utf8").read() if os.path.exists(mk) else ""
    if "docs-check:" not in t:
        t = t.rstrip("\n") + ("\n" if t else "") + ".PHONY: docs-check\ndocs-check:\n\tbash scripts/docs-check.sh\n"
        open(mk, "w", encoding="utf8", newline="\n").write(t); print("updated Makefile (docs-check)")
    cm = os.path.join(root, "CLAUDE.md")
    sec = open(os.path.join(SKILL, "templates", "CLAUDE-section.md"), encoding="utf8").read()
    c = open(cm, encoding="utf8").read() if os.path.exists(cm) else ""
    if "**Commands:**" not in c:
        open(cm, "w", encoding="utf8").write(c.rstrip("\n") + "\n" + sec); print("updated CLAUDE.md (commands and document gate)")
    if not os.path.isdir(os.path.join(root, ".git")): print("NOTE: this folder is not a git repository; commit hooks and branch rules of the standard need one.")
    print("Next: python -I check_wiring.py --project", root)

if __name__ == "__main__":
    main()
