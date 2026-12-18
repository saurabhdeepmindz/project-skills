#!/usr/bin/env python3
"""check_decisions.py - check the decision register of a project.

Usage: python -I check_decisions.py --project <root> [--hld <hld.md>] [--max-suggested-days 30]

PROBLEM (exit 1): bad or duplicate ID; unknown status or kind; a Taken row with no decider or no date; a Superseded row with no replacement or one that does not exist;
an empty title; a source ID that is not in the HLD file (when --hld is given); the pages (ToDo/DECISIONS-*.md) do not match the JSON (count of rows).
WARN: a Suggested row older than --max-suggested-days (the client has not confirmed); a Pending row with no owner.
"""
import argparse, datetime, json, os, re, sys

def elsewhere(root, sid):
    """True when the source ID appears in the name or text of any .md file under docs/ or ToDo/ (for sources that are not in the HLD, such as a review sheet)."""
    pat = re.compile(r"\b%s\b" % re.escape(sid))
    for base in ("docs", "ToDo"):
        for dp, dn, fn in os.walk(os.path.join(root, base)):
            dn[:] = [d for d in dn if d != "archive"]
            for f in fn:
                if f.endswith(".md") and (pat.search(f) or pat.search(open(os.path.join(dp, f), encoding="utf8", errors="ignore").read())): return True
    return False


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); ap.add_argument("--hld"); ap.add_argument("--max-suggested-days", type=int, default=30)
    a = ap.parse_args(); jp = os.path.join(a.project, "ToDo", "decisions.json")
    if not os.path.exists(jp): print("PROBLEM: ToDo/decisions.json missing"); print("RESULT: FAIL"); return 1
    D = json.load(open(jp, encoding="utf8"))["decisions"]; probs, warns, seen = [], [], set()
    hld = open(a.hld, encoding="utf8").read() if a.hld else None; today = datetime.date.today()
    ids = {x["id"] for x in D}
    for r in D:
        i = r.get("id", "?")
        if not re.fullmatch(r"DEC-\d{2,}", i) or i in seen: probs.append("%s: bad or duplicate ID" % i)
        seen.add(i)
        if r.get("status") not in ("Taken", "Suggested", "Pending", "Superseded"): probs.append("%s: unknown status %r" % (i, r.get("status")))
        if r.get("kind") not in ("decision", "assumption", "confirmation", "open"): probs.append("%s: unknown kind" % i)
        if not r.get("title"): probs.append("%s: empty title" % i)
        if r.get("status") == "Taken" and (not r.get("by") or not r.get("date")): probs.append("%s: Taken needs who decided and the date" % i)
        if r.get("status") == "Superseded" and r.get("superseded_by") not in ids: probs.append("%s: Superseded needs an existing replacement" % i)
        if hld is not None and r.get("source") and not re.search(r"\b%s\b" % re.escape(r["source"]), hld) and not elsewhere(a.project, r["source"]): probs.append("%s: source %s not found in the HLD or in any document under docs/ or ToDo/" % (i, r["source"]))
        if r.get("status") == "Pending" and not r.get("owner"): warns.append("%s: pending with no owner" % i)
        if r.get("status") == "Suggested" and r.get("date"):
            try:
                dd = datetime.datetime.strptime(r["date"], "%d %b %Y").date()
                if (today - dd).days > a.max_suggested_days: warns.append("%s: suggested %d days ago and not confirmed" % (i, (today - dd).days))
            except ValueError: pass
    for fn, sts in (("DECISIONS-TAKEN", ("Taken", "Superseded")), ("DECISIONS-PENDING", ("Pending", "Suggested"))):
        p = os.path.join(a.project, "ToDo", fn + ".md")
        if not os.path.exists(p): probs.append("%s.md missing; run decisions.py render" % fn); continue
        n = len(re.findall(r"(?m)^\| DEC-\d+ ", open(p, encoding="utf8").read())); want = sum(r["status"] in sts for r in D)
        if n != want: probs.append("%s.md has %d rows, the register has %d; run decisions.py render" % (fn, n, want))
    for w in warns[:15]: print("WARN:", w)
    if len(warns) > 15: print("WARN: ... and %d more" % (len(warns) - 15))
    for p in probs: print("PROBLEM:", p)
    from collections import Counter; print("Register:", len(D), dict(Counter(r["status"] for r in D)))
    print("RESULT:", "FAIL" if probs else "PASS"); return 1 if probs else 0

if __name__ == "__main__":
    sys.exit(main())
