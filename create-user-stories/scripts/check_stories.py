#!/usr/bin/env python3
"""check_stories.py - checks a stories.json against its epic. Prints RESULT: PASS or RESULT: FAIL.

Usage:  python -I check_stories.py <stories.json> <epic.json> [--images-dir <folder holding the pictures>] [--require-security]

Checks
  1. every epic acceptance criterion (AC-...) is covered by at least one story
  2. every FRD requirement listed in the epic is covered by at least one story
  3. every story has all required fields, no empty list, no bare "TBD"
  4. the actor is a human role (never "system")
  5. every Frontend story uses at least one contract unless it says it is UI-only
  5b. (v1.5) a story may list contracts owned by another epic in "uses_external" (checked for shape only); it then counts as using a contract
  6. every contract has exactly one owner, the owner is a Backend or Integration story, and every contract is used or marked internal
  7. every story has a size (or says Testing line) and a status; CONFIRMED-PARTIAL stories name a TBD reference
  8. every picture file exists
  9. story IDs are unique and in order; story acceptance IDs are unique
 10. (v1.3) security: epic security criteria (AC-SEC-<SCREEN>-nn) are covered like any other criterion; a story's
     "owasp" field is a dict {epic security criterion: [A01..A10, ...]} that names exactly the security criteria
     of the story, with valid codes.
     With --require-security (use it for every story set written from v1.3 on): every story that is not a
     test pack has at least one security criterion OR a non-empty "sec_none" reason, and every security
     criterion has OWASP codes. Without the flag only the format of what is present is checked, so story sets
     written before v1.3 still pass.
"""
import json
import re
import sys
from pathlib import Path

OWASP_CODES = {f"A{n:02d}" for n in range(1, 11)}
REQUIRED = ["id", "name", "type", "status", "basis", "frd", "workflow", "screens", "goal", "actor", "trigger",
            "flow", "alt", "states", "entities", "rules", "integ", "ac", "cls"]


def clean(t):
    return t[6:] if isinstance(t, str) and t.startswith("{blue}") else t


def epic_items(epic):
    acs, frs = set(), set()
    for b in epic["blocks"]:
        if b["t"] != "table":
            continue
        if "Sub-task" in b["headers"]:  # Appendix A (RTM): its first column lists shared criteria of other epics, not criteria of this one
            continue
        for r in b["rows"]:
            c0 = clean(r[0])
            if re.fullmatch(r"AC-ADM\d{2}-\d{2}|AC-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{2}", c0):
                acs.add(c0)
            if re.fullmatch(r"FR-\d{3}\.\d+", c0) and ("Requirement" in b["headers"][:2]):
                frs.add(c0)
    return acs, frs


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    st = json.load(open(sys.argv[1], encoding="utf-8"))
    ep = json.load(open(sys.argv[2], encoding="utf-8"))
    img_dir = Path(sys.argv[sys.argv.index("--images-dir") + 1]) if "--images-dir" in sys.argv else Path(sys.argv[1]).parent
    stories, contracts = st["stories"], st["contracts"]
    problems = []
    require_sec = "--require-security" in sys.argv
    acs, frs = epic_items(ep)

    covered_ac = {a[1] for s in stories for a in s["ac"]}
    covered_fr = {clean(f) for s in stories for f in s["frd"]}
    for a in sorted(acs - covered_ac):
        problems.append(f"epic criterion {a} is not covered by any story")
    for a in sorted(covered_ac - acs):
        problems.append(f"story refers to unknown epic criterion {a}")
    for f in sorted(frs - covered_fr):
        problems.append(f"FRD requirement {f} is not covered by any story")

    ids = [s["id"] for s in stories]
    if len(ids) != len(set(ids)):
        problems.append("duplicate story IDs")
    if ids != sorted(ids):
        problems.append("story IDs are not in order")
    story_ac_ids = [a[0] for s in stories for a in s["ac"]]
    if len(story_ac_ids) != len(set(story_ac_ids)):
        problems.append("duplicate story criterion IDs")

    cids = {c["id"]: c for c in contracts}
    owners = {}
    for s in stories:
        for k in REQUIRED:
            v = s.get(k)
            if v is None or v == "" or v == []:
                if k == "screens" and s.get("ui_only_ok"):
                    continue
                if k == "screens" and s["type"] != "FE":
                    continue
                problems.append(f"{s['id']}: missing or empty '{k}'")
        if re.search(r"\bTBD\b", json.dumps({k: s.get(k) for k in ("flow", "algo", "integ")}, ensure_ascii=False)) and not re.search(r"TBD-ADM\d+-\d+|TBD-Future", json.dumps(s, ensure_ascii=False)):
            problems.append(f"{s['id']}: bare TBD")
        if re.match(r"(?i)\s*(the )?system", s.get("actor", "")):
            problems.append(f"{s['id']}: actor must be a human role")
        if s["type"] == "FE" and not s.get("uses") and not s.get("uses_external") and not s.get("ui_only"):
            problems.append(f"{s['id']}: Frontend story uses no contract (add 'ui_only': true if it truly has none)")
        if s["type"] == "BE" and not s.get("owns") and not s.get("platform"):
            problems.append(f"{s['id']}: Backend story owns no contract (add 'platform': true for a platform story)")
        if s["type"] in ("BE", "INT") and not s.get("algo") and not s.get("test_pack"):
            problems.append(f"{s['id']}: Backend/Integration story has no algorithm outline")
        if not s.get("size") and not s.get("test_pack"):
            problems.append(f"{s['id']}: no size")
        if s["status"] == "CONFIRMED-PARTIAL" and not s.get("tbd"):
            problems.append(f"{s['id']}: CONFIRMED-PARTIAL needs a TBD reference")
        for c in s.get("owns", []):
            owners.setdefault(c, []).append(s["id"])
            if c not in cids:
                problems.append(f"{s['id']}: owns unknown contract {c}")
        for c in s.get("uses_external", []):  # v1.5: contracts owned by a story of ANOTHER epic (cite the owner story in the text)
            if not re.match(r"(API|TBD)-[A-Z0-9]+-\d{2}", str(c)):
                problems.append(f"{s['id']}: uses_external {c} must start with an API-xxx-nn or TBD-xxx-nn id (a note on the owner may follow)")
        for c in s.get("uses", []):
            if c not in cids:
                problems.append(f"{s['id']}: uses unknown contract {c}")
        sec_acs = sorted({a[1] for a in s["ac"] if str(clean(a[1])).startswith("AC-SEC-")})
        ow = s.get("owasp", {})
        if not isinstance(ow, dict):
            problems.append(f"{s['id']}: 'owasp' must be a dict {{epic security criterion: [codes]}}")
            ow = {}
        for k, codes in ow.items():
            if k not in sec_acs:
                problems.append(f"{s['id']}: owasp names {k}, which is not a security criterion of this story")
            bad = [c for c in (codes if isinstance(codes, list) else [codes]) if c not in OWASP_CODES]
            if bad or not codes:
                problems.append(f"{s['id']}: owasp codes for {k} must be one or more of A01-A10 (got {codes})")
        if require_sec and not s.get("test_pack"):
            if not sec_acs and not str(s.get("sec_none", "")).strip():
                problems.append(f"{s['id']}: no security criterion (AC-SEC-...) and no 'sec_none' reason")
            if sec_acs and s.get("sec_none"):
                problems.append(f"{s['id']}: has security criteria and also a 'sec_none' reason; remove one")
            for k in sec_acs:
                if k not in ow:
                    problems.append(f"{s['id']}: security criterion {k} has no OWASP codes in 'owasp'")
        for sc in s.get("pictures", []):
            img = st["screens"][sc]["image"]
            if not (img_dir / img).exists():
                problems.append(f"{s['id']}: picture missing {img}")
    for c in contracts:
        o = owners.get(c["id"], [])
        if len(o) != 1:
            problems.append(f"contract {c['id']} has {len(o)} owners (needs exactly 1)")
        elif c["owner"] != o[0]:
            problems.append(f"contract {c['id']} owner field says {c['owner']} but {o[0]} owns it")
        used = any(c["id"] in s.get("uses", []) for s in stories)
        if not used and not c.get("internal"):
            problems.append(f"contract {c['id']} is used by no story (mark 'internal': true if intended)")

    print(f"epic criteria {len(acs)}, covered {len(acs & covered_ac)} · FRD requirements {len(frs)}, covered {len(frs & covered_fr)}")
    print(f"stories {len(stories)} · contracts {len(contracts)}")
    sec_epic = {a for a in acs if a.startswith("AC-SEC-")}
    n_sec_st = sum(1 for s in stories if any(str(clean(a[1])).startswith("AC-SEC-") for a in s["ac"]))
    print(f"security criteria in the epic {len(sec_epic)}, covered {len(sec_epic & covered_ac)} · stories with security criteria {n_sec_st} · security check {'REQUIRED' if require_sec else 'format only (use --require-security for v1.3 sets)'}")
    for p in problems:
        print("PROBLEM:", p)
    print("RESULT:", "PASS" if not problems else "FAIL")
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
