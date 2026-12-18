#!/usr/bin/env python3
"""check_subtasks.py - check the sub-task document of ONE story against the LLD and the stories file. (v1.3)

Usage:
    python check_subtasks.py --subtasks <SUBTASKS-...md> --lld <LLD-...md> --stories <stories.json> --story US-XXXX-nnn [--require-hf] [--require-owasp]
    python check_subtasks.py --subtasks <SUBTASKS-FOUNDATION-...md> --lld <LLD-...md> --foundation ADM01 [--require-hf] [--require-owasp]

Checks
  1. every sub-task ID the LLD reserves for the story has a card heading (### ST-...) in the document
  2. no card names an ID that the LLD does not contain
  3. every acceptance criterion of the story appears in the document
  4. the document names every test-case ID of the story: one per criterion and layer (J/P, J/E or P/E);
     a security criterion (epic criterion AC-SEC-...) has ONE security test S01, S02, ... instead (story set v1.3)
  5. every card has the rows: Files, What to do, Depends on, Done when
  6. --require-hf (v1.3 fix: also in story mode): every card of a front-end story has an 'HF reference' row
  7. --require-owasp (v1.3), use it for every story written from v1.3 on:
     a. every card that the LLD's OWASP control table (section 7a) assigns a control to has an 'OWASP' row
        that holds the control's code (A01..A10)
     b. every 'OWASP' row holds valid codes
     c. every security criterion (AC-SEC-...) of the story is named in at least one card that has an 'OWASP' row,
        and the document names its security test (S01, S02, ...)
Without --require-owasp, documents written before v1.3 still pass.
Prints RESULT: PASS or RESULT: FAIL.
"""
import argparse
import json
import re
import sys
from pathlib import Path

BASE_ROWS = ("Files", "What to do", "Depends on", "Done when")
CODES = {f"A{n:02d}" for n in range(1, 11)}
ST_ANY = re.compile(r"ST-[A-Z0-9]+-\d{3}-[A-Z]{2}-\d{2}")


def row_text(block, row):
    m = re.search(r"^\|\s*" + re.escape(row) + r"\s*\|(.*)$", block, re.M)
    return m.group(1) if m else None


def lld_controls(lld):
    """{sub-task id: set of codes} from the OWASP control table rows of the LLD (rows that start with | A01 | ... A10)."""
    out = {}
    for ln in lld.splitlines():
        m = re.match(r"^\|\s*(A(?:0[1-9]|10))\s*\|", ln)
        if not m:
            continue
        cells = [re.sub(r"[`*]|<[^>]+>|\{blue\}", "", c).strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) >= 5 and not cells[3].upper().startswith("N/A"):
            st = next((c for c in cells if ST_ANY.fullmatch(c)), None)
            if st:
                out.setdefault(st, set()).add(m.group(1))
    return out


def check_cards(doc, pat, require_hf, require_owasp, controls, problems):
    for b in re.split(r"^### ", doc, flags=re.M)[1:]:
        head = b.splitlines()[0]
        if not re.match(pat, head):
            continue
        sid = head.split()[0]
        rows = BASE_ROWS + (("HF reference",) if require_hf else ())
        for row in rows:
            if f"| {row} |" not in b:
                problems.append(f"{sid}: row '{row}' missing")
        ow = row_text(b, "OWASP")
        if ow is not None:
            bad = [c for c in re.findall(r"\bA\d{2}\b", ow) if c not in CODES]
            if bad or not re.findall(r"\bA\d{2}\b", ow):
                problems.append(f"{sid}: OWASP row must hold codes A01..A10 (got '{ow.strip()}')")
        if require_owasp and sid in controls:
            if ow is None:
                problems.append(f"{sid}: the LLD assigns control(s) {sorted(controls[sid])} to this card but it has no 'OWASP' row")
            else:
                for c in sorted(controls[sid]):
                    if c not in ow:
                        problems.append(f"{sid}: OWASP row lacks {c}, which the LLD control table assigns to this card")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subtasks", required=True)
    ap.add_argument("--lld", required=True)
    ap.add_argument("--stories", default="")
    ap.add_argument("--story", default="")
    ap.add_argument("--require-hf", action="store_true", help="front-end story: every card must carry an 'HF reference' row (check-hf-fidelity)")
    ap.add_argument("--require-owasp", action="store_true", help="security: OWASP row on control cards, security criteria and tests named (v1.3)")
    ap.add_argument("--foundation", default="", help="epic short code, for example ADM01: check the foundation work package (number 000)")
    a = ap.parse_args()
    doc = Path(a.subtasks).read_text(encoding="utf-8")
    lld = Path(a.lld).read_text(encoding="utf-8")
    controls = lld_controls(lld)
    problems = []
    if a.foundation:
        pat = rf"ST-{a.foundation}-000-[A-Z]{{2}}-\d\d"
        reserved = set(re.findall(pat, lld))
        cards = re.findall(r"^### (" + pat + r")", doc, re.M)
        for r in sorted(reserved - set(cards)):
            problems.append(f"no card for {r}")
        for c in sorted(set(cards) - reserved):
            problems.append(f"card {c} is not reserved in the LLD")
        check_cards(doc, pat, a.require_hf, a.require_owasp, controls, problems)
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
    sec_acs = [ac for ac in story["ac"] if str(ac[1]).replace("{blue}", "").startswith("AC-SEC-")]
    plain_acs = [ac for ac in story["ac"] if ac not in sec_acs]
    for i in range(1, len(plain_acs) + 1):
        for c in codes:
            if f"{c}{i:02d}" not in doc:
                problems.append(f"test case {c}{i:02d} is not in the document")
    for i in range(1, len(sec_acs) + 1):
        if f"S{i:02d}" not in doc:
            problems.append(f"security test S{i:02d} is not in the document")
    check_cards(doc, pat, a.require_hf and t == "FE", a.require_owasp, controls, problems)
    if a.require_owasp:
        owasp_cards = [b for b in re.split(r"^### ", doc, flags=re.M)[1:]
                       if re.match(pat, b.splitlines()[0]) and row_text(b, "OWASP") is not None]
        for ac in sec_acs:
            cid = ac[1].replace("{blue}", "")
            if not any(cid in b for b in owasp_cards):
                problems.append(f"security criterion {cid} is not named in any card with an 'OWASP' row")
    print(f"Story {a.story}: {len(reserved)} reserved IDs, {len(cards)} cards, {len(story['ac'])} criteria ({len(sec_acs)} security)")
    for p in problems:
        print("  -", p)
    print("RESULT:", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
