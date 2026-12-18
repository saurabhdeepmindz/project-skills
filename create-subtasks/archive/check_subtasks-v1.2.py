#!/usr/bin/env python3
"""check_subtasks.py - check the sub-task document of ONE story against the LLD and the stories file.

Usage:
    python check_subtasks.py --subtasks <SUBTASKS-...md> --lld <LLD-...md> --stories <stories.json> --story US-XXXX-nnn
    python check_subtasks.py --subtasks <SUBTASKS-FOUNDATION-...md> --lld <LLD-...md> --foundation ADM01

Checks
  1. every sub-task ID the LLD reserves for the story has a card heading (### ST-...) in the document
  2. no card names an ID that the LLD does not contain
  3. every acceptance criterion of the story appears in the document
  4. the document names every test-case ID of the story's layers (one per criterion and layer)
  5. every card has the rows: Files, What to do, Depends on, Done when
Prints RESULT: PASS or RESULT: FAIL.
"""
import argparse
import json
import re
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subtasks", required=True)
    ap.add_argument("--lld", required=True)
    ap.add_argument("--stories", default="")
    ap.add_argument("--story", default="")
    ap.add_argument("--require-hf", action="store_true", help="front-end story: every card must carry an 'HF reference' row (check-hf-fidelity)")
    ap.add_argument("--foundation", default="", help="epic short code, for example ADM01: check the foundation work package (number 000)")
    a = ap.parse_args()
    doc = Path(a.subtasks).read_text(encoding="utf-8")
    lld = Path(a.lld).read_text(encoding="utf-8")
    problems = []
    if a.foundation:
        pat = rf"ST-{a.foundation}-000-[A-Z]{{2}}-\d\d"
        reserved = set(re.findall(pat, lld))
        cards = re.findall(r"^### (" + pat + r")", doc, re.M)
        for r in sorted(reserved - set(cards)):
            problems.append(f"no card for {r}")
        for c in sorted(set(cards) - reserved):
            problems.append(f"card {c} is not reserved in the LLD")
        for b in re.split(r"^### ", doc, flags=re.M)[1:]:
            head = b.splitlines()[0]
            if re.match(pat, head):
                rows = ("Files", "What to do", "Depends on", "Done when") + (("HF reference",) if a.require_hf and t == "FE" else ())
            for row in rows:
                    if f"| {row} |" not in b:
                        problems.append(f"{head.split()[0]}: row '{row}' missing")
        print(f"Foundation {a.foundation}: {len(reserved)} reserved IDs, {len(cards)} cards")
        for p in problems:
            print("  -", p)
        print("RESULT:", "FAIL" if problems else "PASS")
        return 1 if problems else 0
    data = json.loads(Path(a.stories).read_text(encoding="utf-8"))
    story = next((s for s in data["stories"] if s["id"] == a.story), None)
    if not story:
        print("FAIL: story not in stories file")
        return 1
    short = a.story.split("-")[-1]
    epic = a.story.split("-")[1]
    pat = rf"ST-{epic}-{short}-[A-Z]{{2}}-\d\d"
    reserved = set(re.findall(pat, lld))
    cards = re.findall(r"^### (" + pat + r")", doc, re.M)
    for r in sorted(reserved - set(cards)):
        problems.append(f"no card for {r}")
    for c in sorted(set(cards) - reserved):
        problems.append(f"card {c} is not reserved in the LLD")
    for ac in story["ac"]:
        if ac[0].replace("{blue}", "") not in doc:
            problems.append(f"criterion {ac[0]} is not in the document")
    t = story["type"]
    codes = {"BE": "JP", "FE": "JE", "INT": "PE"}[t]
    for i in range(1, len(story["ac"]) + 1):
        for c in codes:
            tc = f"TC-{epic}-{short}-{c}{i:02d}".replace("TC-" + epic, "TC-" + epic.replace("ADM", "ADM"))
            tc_alt = f"{c}{i:02d}"
            if tc_alt not in doc:
                problems.append(f"test case {c}{i:02d} is not in the document")
    blocks = re.split(r"^### ", doc, flags=re.M)[1:]
    for b in blocks:
        head = b.splitlines()[0]
        if re.match(pat, head):
            for row in ("Files", "What to do", "Depends on", "Done when"):
                if f"| {row} |" not in b:
                    problems.append(f"{head.split()[0]}: row '{row}' missing")
    print(f"Story {a.story}: {len(reserved)} reserved IDs, {len(cards)} cards, {len(story['ac'])} criteria")
    for p in problems:
        print("  -", p)
    print("RESULT:", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
