#!/usr/bin/env python3
"""changes.py - keep the change registers of a project from one JSON file: customer change requests (CR-nn) and internal changes (ICR-nn).

Usage:
  python -I changes.py add    --project <root> --type customer|internal --title T --why W [--baseline B] [--requested-by R] [--date D]
                              [--scope yes|no] [--cost yes|no] [--schedule yes|no] [--responsibility yes|no]
                              [--epics E1,E2] [--stories S1,S2] [--lld L1] [--tests T1] [--hld H1] [--estimate-effect TEXT] [--cr-baseline CRIT1,CRIT2]
  python -I changes.py status --project <root> --id CR-nn --status Assessed|Approved|Rejected|Implemented|Withdrawn [--by W] [--date D] [--reopen S13,S14|none] [--note N]
  python -I changes.py render --project <root> [--brand-teal 00646B]     writes docs/change-requests/CHANGE-REGISTER.md/.html

Rule that picks the register: a change that touches scope, cost, schedule or responsibilities is a customer change request (CR); a change that only makes the design text match what is built, with none of those four, is internal (ICR).
Statuses: Draft, Assessed, Approved, Rejected, Implemented, Withdrawn. Truth file: docs/change-requests/changes.json (the previous copy goes to docs/change-requests/archive/).
`--cr-baseline` names the criteria built ahead of an approved change request: the same list the RTM shows in its CR-baseline column.
Approving or implementing a change never edits a document: the output lists the steps to re-open with `pipeline.py reopen` and the documents to change; a person does both.
"""
import argparse, datetime, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); SKILLS = os.path.dirname(os.path.dirname(HERE))
RENDER = os.path.join(SKILLS, "create-epic-lld", "scripts", "render_md.py")
STATUSES = ("Draft", "Assessed", "Approved", "Rejected", "Implemented", "Withdrawn")


def jp(root): return os.path.join(root, "docs", "change-requests", "changes.json")


def load(root): return json.load(open(jp(root), encoding="utf8")) if os.path.exists(jp(root)) else {"project": os.path.basename(os.path.abspath(root)), "changes": []}


def save(root, d):
    os.makedirs(os.path.join(root, "docs", "change-requests", "archive"), exist_ok=True)
    if os.path.exists(jp(root)): shutil.copy(jp(root), os.path.join(root, "docs", "change-requests", "archive", "changes-%s.json" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S")))
    json.dump(d, open(jp(root), "w", encoding="utf8"), indent=1, ensure_ascii=False)


def lst(s): return [x.strip() for x in (s or "").split(",") if x.strip()]


def esc(s): return (s or "").replace("|", "/").replace("\n", " ")


def render(root, teal):
    d = load(root); C = d["changes"]; name = d["project"]
    def table(rows, cust):
        h = ["ID", "Change", "Baseline (what it says now)", "Why", "Effect (scope / cost / schedule / responsibility)", "Affects", "Status", "Approval", "Re-open"]
        t = ["| " + " | ".join(h) + " |", "|" + "---|" * len(h)]
        for r in rows:
            e = r["effect"]; ef = " / ".join(e[k] for k in ("scope", "cost", "schedule", "responsibility"))
            af = "; ".join("%s: %s" % (k, ", ".join(v)) for k, v in r["affects"].items() if v) or "-"
            ap = ("%s, %s" % (r.get("approved_by", ""), r.get("approved_date", ""))) if r["status"] in ("Approved", "Implemented") else "-"
            t.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (r["id"], esc(r["title"]), esc(r["baseline"]), esc(r["why"]), ef, esc(af), r["status"], esc(ap), esc(", ".join(r.get("reopen", [])) or "-")))
        return t
    cr = [r for r in C if r["type"] == "customer"]; ic = [r for r in C if r["type"] == "internal"]
    L = ["# Change register - %s" % name, "", "Made from `docs/change-requests/changes.json`; do not edit by hand. Rule: a change that touches scope, cost, schedule or responsibilities is a customer change request (CR); any other change that only makes the design match what is built is internal (ICR). %d customer, %d internal." % (len(cr), len(ic)), "", "## Customer change requests", ""]
    L += table(cr, True) if cr else ["None yet."]
    L += ["", "## Internal changes", ""] + (table(ic, False) if ic else ["None yet."])
    ahead = [r for r in C if r.get("cr_baseline")]
    if ahead: L += ["", "## Built ahead of a change request (CR-baseline)", "", "| Change | Criteria built ahead |", "|---|---|"] + ["| %s | %s |" % (r["id"], ", ".join(r["cr_baseline"])) for r in ahead]
    md = os.path.join(root, "docs", "change-requests", "CHANGE-REGISTER.md"); open(md, "w", encoding="utf8", newline="\n").write("\n".join(L) + "\n")
    subprocess.run([sys.executable, "-I", RENDER, md, "--out", md[:-3] + ".html", "--title", "Change register", "--subtitle", name, "--brand-teal", teal], check=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["add", "status", "render"]); ap.add_argument("--project", required=True)
    for k in ("type", "title", "why", "baseline", "requested-by", "date", "scope", "cost", "schedule", "responsibility", "epics", "stories", "lld", "tests", "hld", "estimate-effect", "cr-baseline", "id", "status", "by", "reopen", "note", "brand-teal"): ap.add_argument("--" + k)
    a = ap.parse_args(); root = a.project; d = load(root)
    if a.cmd == "add":
        assert a.type in ("customer", "internal") and a.title and a.why, "need --type, --title, --why"
        pre = "CR" if a.type == "customer" else "ICR"; n = 1 + max([int(x["id"].split("-")[1]) for x in d["changes"] if x["id"].startswith(pre + "-")] or [0])
        eff = {k: (getattr(a, k) or "no") for k in ("scope", "cost", "schedule", "responsibility")}
        d["changes"].append(dict(id="%s-%02d" % (pre, n), type=a.type, title=a.title, why=a.why, baseline=a.baseline or "", requested_by=a.requested_by or "", date=a.date or datetime.date.today().strftime("%d %b %Y"), status="Draft", effect=eff,
                                 affects=dict(epics=lst(a.epics), stories=lst(a.stories), lld=lst(a.lld), tests=lst(a.tests), hld=lst(a.hld)), estimate_effect=a.estimate_effect or "", cr_baseline=lst(a.cr_baseline), reopen=[], note=""))
        save(root, d); print("added", d["changes"][-1]["id"])
        if a.type == "internal" and any(v != "no" for v in eff.values()): print("WARNING: an internal change must not touch scope, cost, schedule or responsibilities; make it a customer change request")
    elif a.cmd == "status":
        r = next((x for x in d["changes"] if x["id"] == a.id), None)
        if not r or a.status not in STATUSES: print("unknown id or status"); return 1
        r["status"] = a.status
        if a.status in ("Approved", "Implemented") and a.by: r["approved_by"] = a.by; r["approved_date"] = a.date or datetime.date.today().strftime("%d %b %Y")
        if a.reopen: r["reopen"] = [] if a.reopen == "none" else lst(a.reopen)
        if a.note: r["note"] = a.note
        save(root, d); print(a.id, "->", a.status)
        if a.status == "Approved":
            print("Next (a person does these): re-open", ", ".join(r["reopen"]) or "the steps named by the affected documents", "with pipeline.py reopen; change:", "; ".join("%s %s" % (k, ", ".join(v)) for k, v in r["affects"].items() if v) or "(affected items not named: name them first)")
    render(root, a.brand_teal or "00646B")
    return 0


if __name__ == "__main__":
    sys.exit(main())
