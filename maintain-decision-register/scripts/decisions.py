#!/usr/bin/env python3
"""decisions.py - keep the decision register of a project: one JSON file is the truth, the two pages are made from it.

Usage:
  python -I decisions.py seed   --project <root> --hld <hld.md>        first fill from the HLD lists (G.1 open decisions, G.2 assumptions, G.4 differences, G.5 confirmations); refuses when a register exists unless --force
  python -I decisions.py add    --project <root> --title T [--detail D] [--kind decision|assumption|confirmation|open] [--status Taken|Suggested|Pending] [--by W] [--date D] [--source S] [--affects A] [--recheck R] [--owner O]
  python -I decisions.py close  --project <root> --id DEC-nn --status Taken|Superseded [--by W] [--date D] [--note N] [--superseded-by DEC-mm]
  python -I decisions.py render --project <root> [--brand-teal 00646B]  writes ToDo/DECISIONS-TAKEN.md/.html and ToDo/DECISIONS-PENDING.md/.html

Statuses: Taken (decided and final on our side), Suggested (we decided on the client's behalf; shown in blue until the client confirms), Pending (open, no answer yet), Superseded (replaced by a later decision; stays in the register).
Files: <project>/ToDo/decisions.json (the truth), ToDo/DECISIONS-TAKEN.*, ToDo/DECISIONS-PENDING.* (made, do not edit by hand). Edits archive the previous json in ToDo/archive/.
A change writes no secret and never edits a document it names; a closed decision lists the steps to re-check, and the person runs `pipeline.py reopen` for them.
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); SKILLS = os.path.dirname(os.path.dirname(HERE))
RENDER = os.path.join(SKILLS, "create-epic-lld", "scripts", "render_md.py")
STATUSES = ("Taken", "Suggested", "Pending", "Superseded"); KINDS = ("decision", "assumption", "confirmation", "open")
DATE = re.compile(r"\b(\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* 20\d\d)")


def jpath(root): return os.path.join(root, "ToDo", "decisions.json")


def load(root):
    p = jpath(root)
    return json.load(open(p, encoding="utf8")) if os.path.exists(p) else {"project": "", "decisions": []}


def save(root, d):
    p = jpath(root); os.makedirs(os.path.join(root, "ToDo", "archive"), exist_ok=True)
    if os.path.exists(p):
        shutil.copy(p, os.path.join(root, "ToDo", "archive", "decisions-%s.json" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S")))
    json.dump(d, open(p, "w", encoding="utf8"), indent=1, ensure_ascii=False)


def next_id(d): return "DEC-%02d" % (1 + max([int(x["id"][4:]) for x in d["decisions"]] or [0]))


def tables(md):
    """Return {'G.1': [row dict...], ...} from the Gaps and Assumptions appendix of an HLD markdown file."""
    out, cur, hdr = {}, None, None
    for ln in open(md, encoding="utf8").read().splitlines():
        m = re.match(r"^### (G\.\d)\b", ln)
        if m: cur, hdr = m.group(1), None; out[cur] = []; continue
        if ln.startswith("## ") or (ln.startswith("### ") and not m): cur = None
        if cur and ln.startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if hdr is None: hdr = cells
            elif set("".join(cells)) <= set("-: "): continue
            else: out[cur].append(dict(zip(hdr, cells)))
    return out


def seed(root, hld):
    t = tables(hld); rows = []
    def dt(s): m = DATE.search(s or ""); return m.group(1) if m else ""
    for r in t.get("G.1", []):
        opt = r.get("Options", ""); decided = "ecided by the product owner" in opt
        st = ("Suggested" if ("[S]" in opt or "to confirm" in opt) else "Taken") if decided else "Pending"
        rows.append(dict(kind="decision", title=r["Decision needed"], detail=opt, status=st, by="Product owner" if decided else "", date=dt(opt), source=r["ID"], affects=r.get("What it changes", ""), owner=r.get("Owner", ""), needed_by=r.get("Needed by", ""), recheck=""))
    for r in t.get("G.2", []):
        rows.append(dict(kind="assumption", title=r["Assumption"], detail="If wrong: " + r.get("Impact if wrong", ""), status="Suggested", by="", date="", source=r["ID"], affects=r.get("Impact if wrong", ""), owner="", needed_by="", recheck=""))
    for r in t.get("G.4", []):
        who = r.get("Decision (who, when)", "")
        rows.append(dict(kind="decision", title=r["Topic"] + ": " + r.get("What the HLD does", ""), detail="Team work says: %s | FRD says: %s" % (r.get("Team work says", ""), r.get("FRD says", "")), status="Taken", by=who.split(",")[0], date=dt(who), source=r["ID"], affects="", owner="", needed_by="", recheck=""))
    for r in t.get("G.5", []):
        src = r.get("Source of the value", "")
        rows.append(dict(kind="confirmation", title=r["Item to confirm"] + ": " + r.get("Value used in this HLD", ""), detail="Effect if different: " + r.get("Effect if different", ""), status="Suggested", by="Product owner" if "decided by the product owner" in src or "User decision" in src else "", date=dt(src), source=r["ID"], affects=r.get("Effect if different", ""), owner="Client", needed_by="", recheck=""))
    d = {"project": "", "decisions": []}
    for i, x in enumerate(rows, 1): x["id"] = "DEC-%02d" % i; d["decisions"].append(x)
    return d


def esc(s): return (s or "").replace("|", "/").replace("\n", " ")


def render(root, teal):
    d = load(root); name = d.get("project") or os.path.basename(os.path.abspath(root)); D = d["decisions"]
    def blue(r, s): return "{blue}%s{/blue}" % s if r["status"] == "Suggested" else s
    taken = [r for r in D if r["status"] in ("Taken", "Superseded")]; pend = [r for r in D if r["status"] in ("Pending", "Suggested")]
    t = ["# Decisions taken - %s" % name, "", "Made from `ToDo/decisions.json`. Do not edit by hand: use `decisions.py`. Statuses: Taken (final on our side), Superseded (replaced; kept for history). %d rows." % len(taken), "", "## Taken", "", "| ID | Decision | Detail | By | Date | Source | Status | Re-check |", "|---|---|---|---|---|---|---|---|"]
    t += ["| %s | %s | %s | %s | %s | %s | %s | %s |" % (r["id"], esc(r["title"]), esc(r["detail"]), esc(r["by"]), r["date"], r["source"], r["status"] + (" by " + r["superseded_by"] if r.get("superseded_by") else ""), esc(r["recheck"])) for r in taken if r["status"] == "Taken"]
    sup = [r for r in taken if r["status"] == "Superseded"]
    if sup: t += ["", "## Superseded", "", "| ID | Decision | Replaced by | Date |", "|---|---|---|---|"] + ["| %s | %s | %s | %s |" % (r["id"], esc(r["title"]), r.get("superseded_by", ""), r["date"]) for r in sup]
    p = ["# Decisions pending - %s" % name, "", "Made from `ToDo/decisions.json`. Pending = open, no answer yet. {blue}Suggested = we decided on the client's behalf; the text in blue needs the client's confirmation.{/blue} %d rows (%d pending, %d suggested)." % (len(pend), sum(r["status"] == "Pending" for r in pend), sum(r["status"] == "Suggested" for r in pend)), ""]
    for kind, head in (("decision", "Design decisions"), ("assumption", "Assumptions"), ("confirmation", "Confirmations needed from the client"), ("open", "Other open points")):
        rows = [r for r in pend if r["kind"] == kind]
        if not rows: continue
        p += ["## %s" % head, "", "| ID | Item | Status | Suggested or decided by | Date | Source | Owner | Needed by |", "|---|---|---|---|---|---|---|---|"]
        p += ["| %s | %s | %s | %s | %s | %s | %s | %s |" % (r["id"], blue(r, esc(r["title"])), r["status"], esc(r["by"]), r["date"], r["source"], esc(r["owner"]), esc(r["needed_by"])) for r in rows] + [""]
    for fn, lines, ttl in (("DECISIONS-TAKEN", t, "Decisions taken"), ("DECISIONS-PENDING", p, "Decisions pending")):
        md = os.path.join(root, "ToDo", fn + ".md"); open(md, "w", encoding="utf8", newline="\n").write("\n".join(lines) + "\n")
        subprocess.run([sys.executable, "-I", RENDER, md, "--out", md[:-3] + ".html", "--title", ttl, "--subtitle", name, "--brand-teal", teal], check=True)
        print("wrote", fn + ".md/.html")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["seed", "add", "close", "render"]); ap.add_argument("--project", required=True)
    for k in ("hld", "title", "detail", "kind", "status", "by", "date", "source", "affects", "recheck", "owner", "id", "note", "superseded-by", "brand-teal"): ap.add_argument("--" + k)
    ap.add_argument("--force", action="store_true"); a = ap.parse_args(); root = a.project
    if a.cmd == "seed":
        if os.path.exists(jpath(root)) and not a.force: print("register exists; use --force to replace it"); return 1
        d = seed(root, a.hld); d["project"] = os.path.basename(os.path.abspath(root)); save(root, d)
        from collections import Counter; print("seeded", len(d["decisions"]), dict(Counter(x["status"] for x in d["decisions"])))
    elif a.cmd == "add":
        d = load(root); st = a.status or "Pending"; kd = a.kind or "decision"
        assert st in STATUSES and kd in KINDS, "bad status or kind"
        d["decisions"].append(dict(id=next_id(d), kind=kd, title=a.title, detail=a.detail or "", status=st, by=a.by or "", date=a.date or "", source=a.source or "", affects=a.affects or "", owner=a.owner or "", needed_by="", recheck=a.recheck or "")); save(root, d); print("added", d["decisions"][-1]["id"])
    elif a.cmd == "close":
        d = load(root); r = next((x for x in d["decisions"] if x["id"] == a.id), None)
        if not r: print("no such id"); return 1
        assert a.status in ("Taken", "Superseded"); r["status"] = a.status
        for k, v in (("by", a.by), ("date", a.date)):
            if v: r[k] = v
        if a.note: r["detail"] = (r["detail"] + " | Closed: " + a.note).strip(" |")
        if a.superseded_by: r["superseded_by"] = a.superseded_by
        save(root, d); print("closed", a.id, "as", a.status, "- re-check:", r.get("recheck") or "none named; check the documents under 'affects' and run pipeline.py reopen where a signed-off step changes")
    render(root, a.brand_teal or "00646B")
    return 0


if __name__ == "__main__":
    sys.exit(main())
