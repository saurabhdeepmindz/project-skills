#!/usr/bin/env python3
"""create-pipeline: master list of skills, their order and status for one project.

Commands (all take --state <pipeline-state.json>):
  init   --project NAME [--skills-root DIR] [--outputs-prefix NAME]   create the state file
  show   [--all]                                    print the master list (default view)
  plan   [--order S05,S02,...] [--defer S10,..] [--skip S11,..] [--reason TEXT]
                                                    set the agreed sequence, check dependencies
  confirm                                           mark the plan as agreed ("good to execute")
  next                                              the next step to run, with skill file and check
  start|wait|defer|reopen  ID [--note TEXT]
  skip   ID --reason TEXT
  covered ID --by Sxx --version X --evidence TEXT   a later step did what a re-run would add (recorded version unchanged)
  done   ID --evidence TEXT [--used-version X] [--note TEXT] [--final]
  refresh                                           re-read the latest version of every skill
  export                                            write the xlsx, md and html tracker

Every change re-writes the xlsx, md and html tracker next to the state file.
Only the python standard library plus openpyxl (for the xlsx) are used.
"""
import argparse, datetime, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
REGISTRY = os.path.join(SKILL_DIR, "registry", "skills-registry.json")
STATUSES = ["Not started", "In progress", "Waiting on others", "Done", "Deferred", "Not applicable"]
TODAY = lambda: datetime.date.today().isoformat()


# ---------- versions ----------
def vtuple(v):
    try:
        return tuple(int(x) for x in v.split("."))
    except Exception:
        return None


def read_version(folder):
    """Highest version found in CHANGELOG.md (top headings) and the head of SKILL.md."""
    found = []
    cl = os.path.join(folder, "CHANGELOG.md")
    if os.path.isfile(cl):
        for line in open(cl, encoding="utf-8", errors="replace"):
            m = re.match(r"^##\s+v?(\d+(?:\.\d+)+)", line)
            if m:
                found.append(m.group(1))
                break
    sk = os.path.join(folder, "SKILL.md")
    if os.path.isfile(sk):
        head = open(sk, encoding="utf-8", errors="replace").read().splitlines()[:14]
        for line in head:
            m = re.search(r"^version:\s*v?(\d+(?:\.\d+)+)", line, re.I) or \
                re.search(r"[Vv]ersion\s+v?(\d+(?:\.\d+)+)", line) or \
                re.search(r"\(v(\d+(?:\.\d+)+)\)", line)
            if m:
                found.append(m.group(1))
                break
    found = [v for v in found if vtuple(v)]
    return max(found, key=vtuple) if found else ""


# ---------- state ----------
def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, st):
    st["updated"] = TODAY()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)
    refresh_delivery_status(path)


def refresh_delivery_status(path):
    """If docs/Pipeline/delivery-status.json exists next to the state file, rebuild DELIVERY-STATUS.md/.html
    (skill create-delivery-status) after every change of the tracker. A missing config means: do nothing."""
    try:
        import subprocess
        cfg_path = os.path.join(os.path.dirname(os.path.abspath(path)), "delivery-status.json")
        if not os.path.exists(cfg_path):
            return
        cfg = json.load(open(cfg_path, encoding="utf-8"))
        script = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "create-delivery-status", "scripts", "delivery_status.py")
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(path))))
        cmd = [sys.executable, "-I", script, "--root", root]
        for k in ("order", "title", "audience"):
            if cfg.get(k):
                cmd += ["--" + k, cfg[k]]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90, env=dict(os.environ, PYTHONIOENCODING="utf8"))
        print("delivery status:", "refreshed" if r.returncode == 0 else "NOT refreshed (" + r.stderr.strip()[-120:] + ")")
    except Exception as e:  # never block the tracker
        print("delivery status: NOT refreshed (" + str(e)[:100] + ")")


def registry():
    return load(REGISTRY)


def step_state(st, sid):
    return st["steps"].setdefault(sid, {"status": "Not started"})


def refresh_versions(st, reg):
    root = st["skills_root"]
    st["latest"] = {}
    for s in reg["steps"]:
        if s["kind"] == "skill":
            st["latest"][s["skill"]] = read_version(os.path.join(root, s["location"]))


def skill_file(st, s):
    if s["kind"] != "skill":
        return ""
    return os.path.normpath(os.path.join(st["skills_root"], s["location"], "SKILL.md"))


def version_check(st, s):
    ss = st["steps"].get(s["id"], {})
    if ss.get("status") != "Done" or s["kind"] != "skill":
        return "-"
    used = ss.get("executed_with", "")
    latest = st.get("latest", {}).get(s["skill"], "")
    if not used:
        return "Version not recorded"
    cv0 = ss.get("covered_version", "")
    if vtuple(used) and vtuple(latest) and vtuple(used) < vtuple(latest) and not (cv0 and vtuple(cv0) and vtuple(cv0) >= vtuple(latest) and ss.get("covered_by")):
        return f"Re-run advised (ran v{used}, latest v{latest})"
    cv = ss.get("covered_version", "")
    if cv and vtuple(cv) and vtuple(latest) and vtuple(cv) >= vtuple(latest) and ss.get("covered_by"):
        return f"Current (covered by {ss['covered_by']}, v{cv})"
    return "Current"


def rows(st, reg):
    out = []
    for s in reg["steps"]:
        ss = st["steps"].get(s["id"], {})
        status = ss.get("status", "Not started")
        out.append(dict(
            id=s["id"], phase=s["phase"], phase_name=reg["phases"][s["phase"]], title=s["title"],
            skill=s["skill"] or "(manual)", kind=s["kind"], needs=", ".join(s["needs"]) or "-",
            status=status, used=ss.get("executed_with", ""), latest=st.get("latest", {}).get(s["skill"], "") if s["kind"] == "skill" else "",
            check=version_check(st, s), location=skill_file(st, s) or "-", date=ss.get("date", ""),
            note=" | ".join(x for x in [ss.get("evidence", ""), ss.get("note", "")] if x),
            done_check=s["done_check"], optional=s.get("optional", False), repeatable=s.get("repeatable", False),
            position=(st.get("plan", []).index(s["id"]) + 1) if s["id"] in st.get("plan", []) else None))
    return out


# ---------- views ----------
def print_table(rs):
    cols = [("ID", "id", 4), ("Phase", "phase", 5), ("Step", "title", 58), ("Skill", "skill", 28),
            ("Status", "status", 17), ("Ran", "used", 6), ("Latest", "latest", 6), ("Version check", "check", 30)]
    line = "  ".join(h.ljust(w) for h, _, w in cols)
    print(line)
    print("-" * len(line))
    for r in rs:
        print("  ".join(str(r[k] if r[k] != "" else "-")[:w].ljust(w) for _, k, w in cols))


def counts(rs):
    c = {}
    for r in rs:
        c[r["status"]] = c.get(r["status"], 0) + 1
    return c


def write_html(st, reg, rs, base):
    """HTML view of the tracker, written on every export (v1.2)."""
    import html as _h
    e = _h.escape
    icon = {"Done": "&#10004;", "In progress": "&#9680;", "Waiting on others": "&#8987;", "Deferred": "&#9208;", "Not started": "&#9675;"}
    cls = {"Done": "done", "In progress": "prog", "Waiting on others": "prog", "Deferred": "defer", "Skipped": "defer"}
    c = counts(rs)
    cards = "".join(f"<div class='card'><b>{v}</b>{e(k)}</div>" for k, v in c.items())
    body, last = [], None
    for r in sorted(rs, key=lambda r: (r["position"] or 999, r["id"])) if False else rs:
        if r["phase"] != last:
            last = r["phase"]
            body.append(f"<tr class='ph'><td colspan='9'>Phase {e(r['phase'])}: {e(r['phase_name'])}</td></tr>")
        man = " <span class='tag'>manual step</span>" if r["kind"] == "manual" else ""
        skill = "" if r["kind"] == "manual" else e(r["skill"])
        body.append(
            f"<tr class='{cls.get(r['status'], 'plan')}'><td class='c'>{r['position'] or '-'}</td><td><b>{r['id']}</b></td>"
            f"<td>{skill}{man}<div class='note'>{e(r['title'])}</div></td><td>{e(r['used'] or '-')}</td><td>{e(r['latest'] or '-')}</td>"
            f"<td><span class='s'>{icon.get(r['status'], '')}</span> {e(r['status'])}</td><td class='note'>{e(r['check'])}</td>"
            f"<td class='note'>{e(r['needs'])}</td><td class='note'>{e(r['done_check'])}"
            f"{'<br><b>Note:</b> ' + e(r['note']) if r['note'] else ''}</td></tr>")
    plan = " &rarr; ".join(st.get("plan", [])) or "not set"
    css = ("body{font:14px/1.45 -apple-system,Segoe UI,Arial,sans-serif;color:#1f2937;max-width:1350px;margin:1.5rem auto;padding:0 1rem}"
           "h1{margin:.2rem 0;color:#1f4e79}.sub{color:#556;margin-bottom:.8rem}.cards{display:flex;gap:.8rem;flex-wrap:wrap;margin:.8rem 0}"
           ".card{border:1px solid #cbd5e1;border-radius:8px;padding:.5rem .9rem;background:#f8fafc}.card b{font-size:1.4rem;display:block}"
           "table{border-collapse:collapse;width:100%;margin:.6rem 0}th{background:#1f4e79;color:#fff;text-align:left;position:sticky;top:0}"
           "th,td{border:1px solid #cbd5e1;padding:.35rem .5rem;vertical-align:top}.ph td{background:#dbe7f3;font-weight:600;color:#1f4e79}"
           ".c{text-align:center}.done .s{color:#1e7e34;font-weight:700}.done td{background:#effaf1}.prog .s{color:#b45309;font-weight:700}"
           ".plan .s{color:#2563eb}.defer td{color:#6b7280;background:#f3f4f6}.tag{font-size:.72rem;border-radius:4px;padding:0 .35rem;background:#e5e7eb;color:#374151}"
           ".note{color:#556;font-size:.8rem}.plan-line{font-size:.85rem;color:#374151;word-break:break-word}")
    doc = (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>Pipeline - {e(st['project'])}</title><style>{css}</style></head><body>"
           f"<h1>Skill pipeline: {e(st['project'])}</h1><div class='sub'>Updated {e(st.get('updated', ''))} &middot; plan {'agreed' if st.get('plan_confirmed') else 'not yet agreed'} "
           f"&middot; skills root {e(st['skills_root'])}</div><div class='cards'>{cards}</div>"
           f"<div class='plan-line'><b>Sequence:</b> {plan}</div>"
           "<table><tr><th class='c'>Seq</th><th>Step</th><th>Skill / what it does</th><th>Ran</th><th>Latest</th><th>Status</th><th>Version check</th><th>Needs</th><th>Done when / note</th></tr>"
           + "".join(body) + "</table></body></html>")
    code = re.sub(r"[_-]?Skill-Pipeline-Tracker$", "", os.path.basename(base)) or "project"
    open(os.path.join(os.path.dirname(base), code + "-pipeline.html"), "w", encoding="utf-8").write(doc)


def export(st, reg, path):
    rs = rows(st, reg)
    base = os.path.join(os.path.dirname(os.path.abspath(path)), st.get("outputs_prefix", "Skill-Pipeline-Tracker"))
    # markdown
    md = [f"# Skill pipeline tracker: {st['project']}", "",
          f"Updated {st.get('updated', '')} · skills root `{st['skills_root']}` · plan {'agreed' if st.get('plan_confirmed') else 'not yet agreed'}", "",
          "Status counts: " + ", ".join(f"{k} {v}" for k, v in counts(rs).items()), "",
          "| # | Step | Skill | Status | Ran | Latest | Version check | Location of skill file |", "|---|---|---|---|---|---|---|---|"]
    for r in rs:
        e = lambda x: str(x).replace("|", "/")
        md.append(f"| {r['id']} | {e(r['title'])} | {e(r['skill'])} | {r['status']} | {r['used'] or '-'} | {r['latest'] or '-'} | {e(r['check'])} | `{r['location']}` |")
    if st.get("plan"):
        md += ["", "## Agreed sequence", "", " → ".join(st["plan"])]
    open(base + ".md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    write_html(st, reg, rs, base)
    # xlsx
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
        from openpyxl.worksheet.datavalidation import DataValidation
    except ImportError:
        print("openpyxl missing: xlsx not written (pip install openpyxl)")
        return base
    wb = Workbook()
    ws = wb.active
    ws.title = "Master list"
    head = ["#", "Phase", "Step", "Skill", "Kind", "Needs", "Status", "Executed with version", "Latest version",
            "Version check", "Location of skill file", "Date done", "Evidence / note", "Done check", "Plan position"]
    keys = ["id", "phase_name", "title", "skill", "kind", "needs", "status", "used", "latest", "check", "location", "date", "note", "done_check", "position"]
    ws.append(head)
    thin = Side(style="thin", color="D0D5DD")
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F3A5F")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    fills = {"Done": "D1FADF", "In progress": "FEF0C7", "Waiting on others": "FDE7C3", "Deferred": "E4E7EC", "Not applicable": "F2F4F7"}
    for r in rs:
        ws.append([r[k] if r[k] is not None else "" for k in keys])
        row = ws.max_row
        for c in ws[row]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
        if r["status"] in fills:
            ws.cell(row, 7).fill = PatternFill("solid", fgColor=fills[r["status"]])
        if r["check"].startswith("Re-run") or r["check"].startswith("Version not"):
            ws.cell(row, 10).fill = PatternFill("solid", fgColor="FEE4E2")
    for col, w in zip("ABCDEFGHIJKLMNO", [6, 22, 56, 30, 8, 14, 18, 12, 10, 30, 62, 11, 50, 44, 8]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = ws.dimensions
    dv = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=False)
    ws.add_data_validation(dv)
    dv.add(f"G2:G{ws.max_row}")
    lg = wb.create_sheet("Legend")
    lines = [["Project", st["project"]], ["Updated", st.get("updated", "")], ["Skills root", st["skills_root"]],
             ["Plan", "agreed" if st.get("plan_confirmed") else "not yet agreed"], [], ["Status", "Meaning"],
             ["Not started", "Not run yet."], ["In progress", "Started; the skill is running or its result is not yet checked."],
             ["Waiting on others", "Needs an answer, sign-off or file from someone else."], ["Done", "Ran, its done-check passed, and the user confirmed."],
             ["Deferred", "Left for later by the user."], ["Not applicable", "Skipped on purpose, with a reason in the note."], [],
             ["Version check", "Done steps only: Current, or Re-run advised when the skill now has a newer version than the one it ran with."],
             ["Executed with version", "The skill version in force when the step was marked Done."],
             ["Latest version", "Read from the skill's CHANGELOG.md and the head of SKILL.md at the last refresh."], [],
             ["Counts", ", ".join(f"{k}: {v}" for k, v in counts(rs).items())],
             ["Change it", "Use the create-pipeline skill; do not edit status by hand (a hand edit is overwritten at the next export)."]]
    for l in lines:
        lg.append(l)
    lg.column_dimensions["A"].width = 24
    lg.column_dimensions["B"].width = 110
    for r in (1, 6):
        for c in lg[r]:
            c.font = Font(bold=True)
    wb.save(base + ".xlsx")
    return base


def after(args, st, reg):
    save(args.state, st)
    export(st, reg, args.state)


# ---------- commands ----------
def ensure_delivery_status_config(path, project):
    """A new project gets DELIVERY-STATUS.md/.html from the start: write its config once, never overwrite it."""
    folder = os.path.dirname(os.path.abspath(path))
    cfg_path = os.path.join(folder, "delivery-status.json")
    if not os.path.exists(cfg_path):
        os.makedirs(folder, exist_ok=True)
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump({"order": "", "title": project, "audience": "the product owner and the delivery team, to follow what is done and what is left."}, f, indent=2)


def cmd_init(a):
    reg = registry()
    root = a.skills_root or os.path.dirname(SKILL_DIR)
    st = {"project": a.project, "skills_root": os.path.abspath(root), "registry_version": reg["registry_version"],
          "outputs_prefix": a.outputs_prefix or (re.sub(r"[^A-Za-z0-9]+", "", a.project) + "_Skill-Pipeline-Tracker"),
          "steps": {}, "plan": [], "plan_confirmed": False, "created": TODAY()}
    refresh_versions(st, reg)
    ensure_delivery_status_config(a.state, a.project)  # before after(), so the first page is built at once
    after(a, st, reg)
    print("state written:", a.state)


def cmd_show(a):
    st, reg = load(a.state), registry()
    refresh_versions(st, reg)
    save(a.state, st)
    rs = rows(st, reg)
    if not a.all:
        rs = [r for r in rs if not r["optional"] or r["status"] != "Not started"]
    print(f"Project: {st['project']}   skills root: {st['skills_root']}   plan: {'agreed' if st['plan_confirmed'] else 'not yet agreed'}")
    print_table(rs)
    print("\nCounts:", ", ".join(f"{k} {v}" for k, v in counts(rows(st, reg)).items()))
    adv = [r["id"] for r in rows(st, reg) if r["check"].startswith(("Re-run", "Version not"))]
    if adv:
        print("Needs attention (newer skill version or version not recorded):", ", ".join(adv))
    if st.get("plan"):
        print("Plan:", " -> ".join(st["plan"]))


def cmd_plan(a):
    st, reg = load(a.state), registry()
    ids = {s["id"]: s for s in reg["steps"]}
    split = lambda t: [x.strip() for x in t.split(",") if x.strip()] if t else []
    order, defer, skip = split(a.order), split(a.defer), split(a.skip)
    for x in order + defer + skip:
        if x not in ids:
            sys.exit(f"unknown step {x}")
    for x in defer:
        step_state(st, x)["status"] = "Deferred"
    for x in skip:
        step_state(st, x).update(status="Not applicable", note=a.reason or "skipped by the user")
    if not order:  # default: registry order of everything still to do
        order = [s["id"] for s in reg["steps"] if not s.get("optional")]
    plan = [x for x in order if st["steps"].get(x, {}).get("status", "Not started") not in ("Done", "Deferred", "Not applicable")]
    warns = []
    for i, x in enumerate(plan):
        for n in ids[x]["needs"]:
            ns = st["steps"].get(n, {}).get("status", "Not started")
            if ns in ("Done", "Not applicable"):
                continue
            if n not in plan[:i]:
                where = "is deferred" if ns == "Deferred" else ("comes later in the plan" if n in plan else "is not in the plan")
                warns.append(f"{x} needs {n}, which {where}")
    st["plan"], st["plan_confirmed"] = plan, False
    after(a, st, reg)
    print("Plan:", " -> ".join(plan) or "(nothing to run)")
    for w in warns:
        print("WARNING:", w)
    if not warns:
        print("No dependency problems.")


def cmd_confirm(a):
    st, reg = load(a.state), registry()
    st["plan_confirmed"] = True
    after(a, st, reg)
    print("Plan agreed.")


def cmd_next(a):
    st, reg = load(a.state), registry()
    refresh_versions(st, reg)
    ids = {s["id"]: s for s in reg["steps"]}
    for x in st.get("plan", []):
        ss = st["steps"].get(x, {})
        if ss.get("status", "Not started") in ("Not started", "In progress", "Waiting on others"):
            s = ids[x]
            print(f"NEXT {x}: {s['title']}")
            print(f"  kind: {s['kind']}   skill: {s['skill'] or '(manual)'}   version: {st['latest'].get(s['skill'], '-')}")
            print(f"  skill file: {skill_file(st, s) or '-'}")
            print(f"  done check: {s['done_check']}")
            print(f"  status now: {ss.get('status', 'Not started')}")
            return
    print("Nothing left in the plan.")


def mark(a, status):
    st, reg = load(a.state), registry()
    ids = {s["id"]: s for s in reg["steps"]}
    if a.id not in ids:
        sys.exit(f"unknown step {a.id}")
    ss = step_state(st, a.id)
    ss["status"] = status
    if getattr(a, "note", None):
        ss["note"] = a.note
    after(a, st, reg)
    print(f"{a.id} -> {status}")


def cmd_done(a):
    st, reg = load(a.state), registry()
    refresh_versions(st, reg)
    s = {x["id"]: x for x in reg["steps"]}.get(a.id)
    if not s:
        sys.exit(f"unknown step {a.id}")
    if not a.evidence.strip():
        sys.exit("done needs --evidence: the result of the done-check")
    ss = step_state(st, a.id)
    ss["runs"] = ss.get("runs", 0) + 1
    ss["evidence"] = a.evidence
    if a.note:
        ss["note"] = a.note
    ss["date"] = TODAY()
    if s["kind"] == "skill":
        ss["executed_with"] = a.used_version or st["latest"].get(s["skill"], "")
    ss["status"] = "In progress" if s.get("repeatable") and not a.final else "Done"
    after(a, st, reg)
    print(f"{a.id} -> {ss['status']} (run {ss['runs']})")


def cmd_covered(a):
    """v1.1: a later step already did what a re-run would add. The recorded version of the step is NOT changed."""
    st, reg = load(a.state), registry()
    refresh_versions(st, reg)
    if a.id not in {x["id"] for x in reg["steps"]}:
        sys.exit(f"unknown step {a.id}")
    if not a.evidence.strip():
        sys.exit("covered needs --evidence: what the other step did")
    ss = step_state(st, a.id)
    if ss.get("status") != "Done":
        sys.exit(f"{a.id} is not Done; only a Done step can be marked covered")
    ss["covered_by"], ss["covered_version"], ss["covered_evidence"] = a.by, a.version, a.evidence
    ss["note"] = (ss.get("note", "") + f" | Covered by {a.by} at v{a.version} ({TODAY()}): {a.evidence}").strip(" |")
    after(a, st, reg)
    print(f"{a.id}: covered by {a.by} at v{a.version}; recorded version stays v{ss.get('executed_with','')}")


def cmd_skip(a):
    st, reg = load(a.state), registry()
    ss = step_state(st, a.id)
    ss.update(status="Not applicable", note=a.reason)
    after(a, st, reg)
    print(f"{a.id} -> Not applicable")


def cmd_refresh(a):
    st, reg = load(a.state), registry()
    refresh_versions(st, reg)
    after(a, st, reg)
    print("versions refreshed")


def cmd_export(a):
    st, reg = load(a.state), registry()
    refresh_versions(st, reg)
    print("written:", export(st, reg, a.state) + ".xlsx / .md and <code>-pipeline.html")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, **kw):
        sp = sub.add_parser(name)
        sp.add_argument("--state", required=True)
        for k, v in kw.items():
            sp.add_argument(f"--{k.replace('_', '-')}", **v)
        sp.set_defaults(fn=fn)
        return sp

    add("init", cmd_init, project=dict(required=True), skills_root=dict(), outputs_prefix=dict())
    add("show", cmd_show, all=dict(action="store_true"))
    add("plan", cmd_plan, order=dict(default=""), defer=dict(default=""), skip=dict(default=""), reason=dict(default=""))
    add("confirm", cmd_confirm)
    add("next", cmd_next)
    add("refresh", cmd_refresh)
    add("export", cmd_export)
    for nm, stt in (("start", "In progress"), ("wait", "Waiting on others"), ("defer", "Deferred"), ("reopen", "Not started")):
        sp = add(nm, lambda a, s=stt: mark(a, s), note=dict(default=""))
        sp.add_argument("id")
    sp = add("covered", cmd_covered, by=dict(required=True), version=dict(required=True), evidence=dict(required=True)); sp.add_argument("id")
    sp = add("skip", cmd_skip, reason=dict(required=True)); sp.add_argument("id")
    sp = add("done", cmd_done, evidence=dict(required=True), used_version=dict(default=""), note=dict(default=""), final=dict(action="store_true"))
    sp.add_argument("id")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
