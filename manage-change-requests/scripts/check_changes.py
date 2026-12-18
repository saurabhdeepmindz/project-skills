#!/usr/bin/env python3
"""check_changes.py - check the change registers of a project.

Usage: python -I check_changes.py --project <root>

PROBLEM (exit 1): bad or duplicate ID, or an ID prefix that does not match the type (CR = customer, ICR = internal); unknown status; an internal change that touches scope, cost, schedule or
responsibilities (it must be a CR); an Approved or Implemented customer change with no approver, date or estimate effect; an Implemented change with no re-open list ("none" is a valid answer);
an epic or story named in "affects" that does not exist under docs/modules; the pages do not match the JSON (row count).
WARN: a customer change with no affected items named; a Draft or Assessed change older than 30 days.
"""
import argparse, datetime, glob, json, os, re, sys

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); a = ap.parse_args(); r = a.project
    jp = os.path.join(r, "docs", "change-requests", "changes.json")
    if not os.path.exists(jp): print("No register yet (docs/change-requests/changes.json): nothing to check"); print("RESULT: PASS"); return 0
    C = json.load(open(jp, encoding="utf8"))["changes"]; probs, warns, seen = [], [], set()
    stories, epics = set(), set()
    for f in glob.glob(os.path.join(r, "docs", "modules", "*", "stories", "*", "stories.json")):
        try: stories |= {s["id"] for s in json.load(open(f, encoding="utf8"))["stories"]}
        except Exception: pass
    for f in glob.glob(os.path.join(r, "docs", "modules", "*", "epics", "EPIC-*")):
        m = re.match(r"(EPIC-[A-Z]+-\d+)", os.path.basename(f)); epics.add(m.group(1)) if m else None
    today = datetime.date.today()
    for c in C:
        i = c.get("id", "?")
        if i in seen or not re.fullmatch(r"(CR|ICR)-\d{2,}", i): probs.append("%s: bad or duplicate ID" % i)
        seen.add(i)
        if (c["type"] == "customer") != i.startswith("CR-"): probs.append("%s: ID prefix does not match type %s" % (i, c["type"]))
        if c["status"] not in ("Draft", "Assessed", "Approved", "Rejected", "Implemented", "Withdrawn"): probs.append("%s: unknown status" % i)
        if c["type"] == "internal" and any(v != "no" for v in c["effect"].values()): probs.append("%s: internal change touches %s; make it a customer change request" % (i, ", ".join(k for k, v in c["effect"].items() if v != "no")))
        if c["type"] == "customer" and c["status"] in ("Approved", "Implemented") and not (c.get("approved_by") and c.get("approved_date") and c.get("estimate_effect")): probs.append("%s: approved change needs approver, date and estimate effect" % i)
        if c["status"] == "Implemented" and "reopen" not in c: probs.append("%s: implemented change needs a re-open list (or none)" % i)
        for e in c["affects"].get("epics", []):
            if e not in epics: probs.append("%s: epic %s not found" % (i, e))
        for s in c["affects"].get("stories", []):
            if s not in stories: probs.append("%s: story %s not found" % (i, s))
        if c["type"] == "customer" and not any(c["affects"].values()): warns.append("%s: no affected items named" % i)
        if c["status"] in ("Draft", "Assessed"):
            try:
                if (today - datetime.datetime.strptime(c["date"], "%d %b %Y").date()).days > 30: warns.append("%s: open for more than 30 days" % i)
            except ValueError: pass
    p = os.path.join(r, "docs", "change-requests", "CHANGE-REGISTER.md")
    n = len(re.findall(r"(?m)^\| I?CR-\d+ ", open(p, encoding="utf8").read())) if os.path.exists(p) else -1
    if n != len(C): probs.append("CHANGE-REGISTER.md has %d rows, the register has %d; run changes.py render" % (n, len(C)))
    for w in warns: print("WARN:", w)
    for p_ in probs: print("PROBLEM:", p_)
    print("Register:", len(C), "changes"); print("RESULT:", "FAIL" if probs else "PASS"); return 1 if probs else 0

if __name__ == "__main__":
    sys.exit(main())
