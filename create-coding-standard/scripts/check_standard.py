#!/usr/bin/env python3
"""check_standard.py - check a produced coding and documentation standard.

Usage:
    python -I check_standard.py --standard docs/standards/CODING-AND-DOCUMENTATION-STANDARD-v0.1.md [--stack nestjs,mongoose,python,next]

Checks:
  1. sections 1 to 14 are present as "## n. Title" headings, in order
  2. no template marker is left: {{ }}, CHOOSE-BEGIN / CHOOSE-END, the template comment
  3. section 2 has the limits table (250 and 30 are written)
  4. section 4 names every required tag: @story @subtask @contract @ac @owasp @tc @rtm @dependencies
  5. for each --stack key the matching section is filled, not "Not applicable":
       nestjs -> 5, mongoose or prisma -> 6 (and names that tool), python -> 7, next -> 8
     a section that says "Not applicable" gives a reason of 8 characters or more
  6. the version history has at least one row with a date
Prints RESULT: PASS or RESULT: FAIL. Client-agnostic: no project names inside.
"""
import argparse
import re
import sys
from pathlib import Path

TITLES = {1: "Purpose", 2: "Hard limits", 3: "File header", 4: "Trace tags", 5: "Back end", 6: "Data layer",
          7: "Python", 8: "Front end", 9: "Tests", 10: "Pseudo-code", 11: "Commits", 12: "Security",
          13: "Reviewer", 14: "Version history"}
TAGS = ["@story", "@subtask", "@contract", "@ac", "@owasp", "@tc", "@rtm", "@dependencies"]
STACK_SECTION = {"nestjs": (5, "Controller"), "mongoose": (6, "Mongoose"), "prisma": (6, "Prisma"),
                 "python": (7, "ruff"), "next": (8, "token")}


def sections(text):
    parts = {}
    heads = list(re.finditer(r"^## (\d+)\. (.+)$", text, re.M))
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        parts[int(m.group(1))] = (m.group(2).strip(), text[m.end():end])
    return parts, [int(m.group(1)) for m in heads]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--standard", required=True)
    ap.add_argument("--stack", default="")
    a = ap.parse_args()
    text = Path(a.standard).read_text(encoding="utf-8")
    problems = []
    parts, order = sections(text)

    for n, word in TITLES.items():
        if n not in parts:
            problems.append(f"section {n} ({word}) is missing")
        elif word.lower() not in parts[n][0].lower():
            problems.append(f"section {n} is titled '{parts[n][0]}', expected a title with '{word}'")
    if order != sorted(order):
        problems.append("sections are not in order")

    for pat, label in ((r"\{\{|\}\}", "a {{placeholder}}"), (r"CHOOSE-(BEGIN|END)", "a CHOOSE marker"),
                       (r"TEMPLATE of the skill", "the template comment")):
        if re.search(pat, text):
            problems.append(f"{label} is still in the document")

    if 2 in parts:
        body = parts[2][1]
        if "250" not in body or not re.search(r"\b30\b", body):
            problems.append("section 2 does not state the 250-line and 30-line limits")
    if 4 in parts:
        body = parts[4][1]
        for t in TAGS:
            if t not in body:
                problems.append(f"section 4 does not name the tag {t}")

    for key in [k.strip() for k in a.stack.split(",") if k.strip()]:
        if key not in STACK_SECTION:
            problems.append(f"unknown --stack key '{key}' (use {', '.join(STACK_SECTION)})")
            continue
        n, word = STACK_SECTION[key]
        body = parts.get(n, ("", ""))[1]
        if re.search(r"Not applicable", body):
            problems.append(f"stack '{key}' is named but section {n} says Not applicable")
        elif word.lower() not in body.lower():
            problems.append(f"stack '{key}': section {n} does not mention '{word}'")
    for n in (5, 6, 7, 8):
        body = parts.get(n, ("", ""))[1]
        m = re.search(r"Not applicable\s*-?\s*(.*)", body)
        if m and len(m.group(1).strip()) < 8:
            problems.append(f"section {n} says Not applicable without a reason")
        if n in parts and len(body.strip()) < 40:
            problems.append(f"section {n} is empty")

    if 14 in parts and not re.search(r"^\|\s*[\d.]+\s*\|\s*\S*\d{4}", parts[14][1], re.M) \
            and not re.search(r"^\|\s*[\d.]+\s*\|\s*[^|]*\d", parts[14][1], re.M):
        problems.append("version history has no row with a date")

    for p in problems:
        print("PROBLEM:", p)
    print(f"Sections found: {len(parts)} of {len(TITLES)}")
    print("RESULT:", "PASS" if not problems else "FAIL")
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
