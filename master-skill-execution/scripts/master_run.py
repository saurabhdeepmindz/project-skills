#!/usr/bin/env python3
"""master-skill-execution: scope a run of the master skill list, show the impact, write the run file (md + html).

  list    [--state S]
  impact  --include all|A,B|S01,S02 [--defer IDS] [--skip IDS] [--state S]
  write   --project NAME --out-dir DIR --include ... [--defer IDS] [--skip IDS] [--reason TEXT]
          [--order IDS] [--state S] [--confirmed-by TEXT] [--purpose TEXT]
  status  --state S --runs-dir DIR --out-dir DIR --project NAME     PIPELINE-STATUS.md and .html: steps x runs with ticks
  preflight --project-dir DIR [--scan-refs]      read-only checks of the docs folder (case, mirrors, references)

Scope options (impact, write): --profile ui,api,sdk  what the project delivers (steps tagged for a kind it does not
deliver are left out as not applicable); --modules LGN,PLT  modules or epics the repeated steps cover.

Reads the registry of the create-pipeline skill (the skills root is the folder above this skill).
Writes RUN-NNN_<date>.md and RUN-NNN_<date>.html in --out-dir. It never runs a skill and never changes the registry.
Needs Python 3 only.
"""
import argparse, datetime, glob, html, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS_ROOT = os.path.dirname(os.path.dirname(HERE))
PIPE_DIR = os.path.join(SKILLS_ROOT, "create-pipeline")
REGISTRY = os.path.join(PIPE_DIR, "registry", "skills-registry.json")
TODAY = datetime.date.today().isoformat()


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def pipeline_module():
    p = os.path.join(PIPE_DIR, "scripts", "pipeline.py")
    if not os.path.isfile(p):
        return None
    try:
        spec = importlib.util.spec_from_file_location("pipeline_mod", p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    except Exception:
        return None


def latest_version(step):
    if step["kind"] != "skill":
        return ""
    pm = pipeline_module()
    if not pm:
        return ""
    return pm.read_version(os.path.join(SKILLS_ROOT, step["location"]))


def csv(t):
    return [x.strip() for x in t.split(",") if x.strip()] if t else []


# ---------- scope and impact ----------
def resolve_include(reg, text):
    ids = [s["id"] for s in reg["steps"]]
    phases = list(reg["phases"].keys())
    if not text or text.lower() == "all":
        return [s["id"] for s in reg["steps"] if not s.get("optional")], "All skills (utilities on demand are left out)"
    chosen, label = [], []
    for tok in csv(text):
        if tok in ids:
            chosen.append(tok)
            label.append(tok)
        elif tok.upper() in phases:
            chosen += [s["id"] for s in reg["steps"] if s["phase"] == tok.upper()]
            label.append("phase " + tok.upper())
        else:
            sys.exit(f"unknown step or phase: {tok}")
    return chosen, "Selected: " + ", ".join(label)


def dependents(reg, root_ids):
    """All steps that need any of root_ids, directly or through other steps."""
    out, grew = set(), True
    roots = set(root_ids)
    while grew:
        grew = False
        for s in reg["steps"]:
            if s["id"] in out:
                continue
            if any(n in roots or n in out for n in s["needs"]):
                out.add(s["id"])
                grew = True
    return out


def analyse(reg, state, include, defer, skip, order, profile=("ui", "api", "sdk")):
    by = {s["id"]: s for s in reg["steps"]}
    for x in include + defer + skip + order:
        if x not in by:
            sys.exit(f"unknown step {x}")
    done = {k for k, v in (state or {}).get("steps", {}).items() if v.get("status") in ("Done", "Not applicable")}
    excluded = set(defer) | set(skip)
    na = {s["id"] for s in reg["steps"] if s.get("applies_to") and not (set(s["applies_to"]) & set(profile))}
    selected = [x for x in include if x not in excluded and x not in done and x not in na]
    selected = list(dict.fromkeys(selected))
    # order: registry order unless the user gave one
    reg_order = [s["id"] for s in reg["steps"]]
    if order:
        seq = [x for x in order if x in selected] + [x for x in reg_order if x in selected and x not in order]
    else:
        seq = [x for x in reg_order if x in selected]
    impacts = []
    in_run = set(seq)
    # 1. a step in the run needs a step that is neither in the run nor done
    for i, x in enumerate(seq):
        for n in by[x]["needs"]:
            if n in done or n in na:
                continue
            if n not in in_run:
                why = "deferred" if n in defer else ("skipped" if n in skip else "not in this run")
                impacts.append(dict(level="High", step=x, cause=n,
                                    text=f"{x} needs {n} ({by[n]['title']}), which is {why} and not yet Done."))
            elif seq.index(n) > i:
                impacts.append(dict(level="High", step=x, cause=n,
                                    text=f"{x} is placed before {n}, which it needs."))
    # 2. knock-on effect of everything left out
    left_out = [x for x in reg_order if x in excluded and x not in done]
    for x in left_out:
        down = sorted(dependents(reg, [x]) & in_run, key=reg_order.index)
        if down:
            impacts.append(dict(level="Medium", step=x, cause=x,
                                text=f"Leaving out {x} ({by[x]['title']}) affects {len(down)} step(s): {', '.join(down[:6])}{' ...' if len(down) > 6 else ''}."))
        else:
            impacts.append(dict(level="Low", step=x, cause=x,
                                text=f"Leaving out {x} ({by[x]['title']}) affects no other step in this run."))
    # 3. steps outside the include list that nothing covers
    not_scoped = [s["id"] for s in reg["steps"] if s["id"] not in include and s["id"] not in done and s["id"] not in na and not s.get("optional")]
    if not_scoped:
        impacts.append(dict(level="Info", step="", cause="",
                            text=f"Not in scope of this run and not Done: {', '.join(not_scoped)}. They stay Not started."))
    # 4. skills that appear more than once or are repeatable
    counts = {}
    for s in reg["steps"]:
        if s["skill"]:
            counts[s["skill"]] = counts.get(s["skill"], []) + [s["id"]]
    repeated = [x for x in seq if len(counts.get(by[x]["skill"], [])) > 1 or by[x].get("repeatable")]
    # 5. placeholder skills
    placeholders = []
    for x in seq:
        v = latest_version(by[x])
        if by[x]["kind"] == "skill" and v and v.startswith("0."):
            placeholders.append(x)
    if placeholders:
        impacts.append(dict(level="Medium", step=", ".join(placeholders), cause="",
                            text="Placeholder skills (version 0.x, no workflow yet): " + ", ".join(f"{x} {by[x]['skill']}" for x in placeholders)
                                 + ". They produce nothing until defined. Define them first, or defer them."))
    if na:
        impacts.append(dict(level="Info", step="", cause="",
                            text=f"Not applicable for the project profile ({','.join(profile)}): " + ", ".join(sorted(na, key=reg_order.index))
                                 + ". Steps that need them treat the need as met."))
    # provisional: steps that run while a step they need is left out
    provisional = {}
    for i in impacts:
        if i["level"] == "High" and i["cause"] and "placed before" not in i["text"]:
            provisional.setdefault(i["step"], []).append(i["cause"])
    covered = {k: v for k, v in (state or {}).get("steps", {}).items() if v.get("covered_by")}
    # 6. re-run advice from the tracker
    if state:
        pm = pipeline_module()
        if pm:
            try:
                st = dict(state)
                st["latest"] = {s["skill"]: pm.read_version(os.path.join(SKILLS_ROOT, s["location"]))
                                for s in reg["steps"] if s["kind"] == "skill"}
                for s in reg["steps"]:
                    c = pm.version_check(st, s)
                    if c.startswith("Re-run advised") and s["id"] in include:
                        impacts.append(dict(level="Medium", step=s["id"], cause=s["id"],
                                            text=f"{s['id']} is Done but {c.lower()}. Decide: re-run it, or mark it covered."))
            except Exception:
                pass
    return dict(by=by, seq=seq, done=sorted(done), left_out=left_out, impacts=impacts, repeated=repeated, counts=counts,
                na=sorted(na, key=reg_order.index), placeholders=placeholders, provisional=provisional, covered=covered)


def print_impact(res, label):
    print(label)
    print("Sequence:", " -> ".join(res["seq"]) or "(nothing)")
    if res["left_out"]:
        print("Left out:", ", ".join(res["left_out"]))
    order = {"High": 0, "Medium": 1, "Low": 2, "Info": 3}
    for i in sorted(res["impacts"], key=lambda i: order[i["level"]]):
        print(f"[{i['level']}] {i['text']}")
    if res["repeated"]:
        print("Repeated or repeatable steps (safeguards will be written into the run file):", ", ".join(res["repeated"]))


# ---------- documents ----------
def esc_md(t):
    return str(t).replace("|", "\\|").replace("\n", " ")


class Doc:
    def __init__(self):
        self.blocks = []

    def h(self, level, text): self.blocks.append(("h", level, text))
    def p(self, text): self.blocks.append(("p", text))
    def ul(self, items): self.blocks.append(("ul", items))
    def table(self, head, rows): self.blocks.append(("t", head, rows))

    def md(self):
        out = []
        for b in self.blocks:
            if b[0] == "h": out.append("#" * b[1] + " " + b[2] + "\n")
            elif b[0] == "p": out.append(b[1] + "\n")
            elif b[0] == "ul": out.append("\n".join("- " + i for i in b[1]) + "\n")
            else:
                out.append("| " + " | ".join(b[1]) + " |")
                out.append("|" + "|".join("---" for _ in b[1]) + "|")
                for r in b[2]: out.append("| " + " | ".join(esc_md(c) for c in r) + " |")
                out.append("")
        return "\n".join(out)

    def html(self, title):
        css = ("body{font:15px/1.5 -apple-system,Segoe UI,Arial,sans-serif;color:#1f2937;max-width:1180px;margin:2rem auto;padding:0 1.2rem}"
               "h1{font-size:1.7rem;border-bottom:3px solid #1f4e79;padding-bottom:.4rem;color:#1f4e79}h2{margin-top:2rem;color:#1f4e79}"
               "table{border-collapse:collapse;width:100%;margin:.6rem 0 1.2rem;font-size:.9rem}th{background:#1f4e79;color:#fff;text-align:left}"
               "th,td{border:1px solid #cbd5e1;padding:.4rem .55rem;vertical-align:top}tr:nth-child(even) td{background:#f4f7fb}"
               ".High{background:#fde2e2!important;font-weight:600}.Medium{background:#fff1d6!important}.Low,.Info{background:#e8f3ea!important}"
               "code{background:#eef2f7;padding:0 .25rem;border-radius:3px}")
        out = [f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{css}</style></head><body>"]
        for b in self.blocks:
            if b[0] == "h": out.append(f"<h{b[1]}>{html.escape(b[2])}</h{b[1]}>")
            elif b[0] == "p": out.append("<p>" + re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(b[1])) + "</p>")
            elif b[0] == "ul": out.append("<ul>" + "".join("<li>" + re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(i)) + "</li>" for i in b[1]) + "</ul>")
            else:
                out.append("<table><tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in b[1]) + "</tr>")
                for r in b[2]:
                    cls = r[0] if r and r[0] in ("High", "Medium", "Low", "Info") else ""
                    out.append(f"<tr class='{cls}'>" + "".join(f"<td class='{cls}'>{html.escape(str(c))}</td>" for c in r) + "</tr>")
                out.append("</table>")
        out.append("</body></html>")
        return "\n".join(out)


SAFEGUARDS = [
    "Scope: write down which IA, epic, story or module this run covers, and which inputs it reads.",
    "Mode: new, or update of an existing output. In update mode change only what the new inputs affect.",
    "Must not change: name the signed-off artifacts that stay as they are (for example the baseline FRD and HLD).",
    "Snapshot: copy the previous output to an archive folder (or tag it in git) before the run.",
    "Version: compare the skill version with the one the earlier run used (the tracker shows Re-run advised).",
    "Done: run the done-check, show the result and a diff, and record the evidence. The user confirms.",
]


def next_run_no(out_dir):
    nums = [int(m.group(1)) for f in glob.glob(os.path.join(out_dir, "RUN-*.md"))
            for m in [re.match(r"RUN-(\d+)_", os.path.basename(f))] if m]
    return max(nums, default=0) + 1


def build_doc(a, reg, state, res, label, run_id):
    by, seq = res["by"], res["seq"]
    d = Doc()
    d.h(1, f"Skill execution run {run_id} - {a.project}")
    d.p(f"Date: {TODAY}. Mode: {label}. Confirmed by: {a.confirmed_by or 'NOT YET CONFIRMED'}.")
    if a.purpose:
        d.p("Purpose of this run: " + a.purpose)
    d.p("This file records which skills run, in which sequence, and what was left out and why. It was written by "
        "`master-skill-execution` after the impact was shown. The tracker (`create-pipeline`) holds the status of each step.")

    d.h(2, "1. Scope decision")
    d.table(["Item", "Steps"], [
        ["In this run (in order)", ", ".join(seq) or "-"],
        ["Deferred (kept in the list, not run now)", ", ".join(csv(a.defer)) or "-"],
        ["Skipped (not applicable)", ", ".join(csv(a.skip)) or "-"],
        ["Already Done (not repeated)", ", ".join(res["done"]) or "-"],
        ["Project profile", a.profile],
        ["Not applicable for the profile", ", ".join(res["na"]) or "-"],
        ["Modules / epics covered by repeated steps", a.modules or "(not stated)"],
    ])
    if a.reason:
        d.p("Reason for deferring or skipping: " + a.reason)

    d.h(2, "2. Impact of this scope")
    if res["impacts"]:
        order = {"High": 0, "Medium": 1, "Low": 2, "Info": 3}
        d.table(["Level", "Step", "Impact"], [[i["level"], i["step"] or "-", i["text"]]
                                              for i in sorted(res["impacts"], key=lambda i: order[i["level"]])])
    else:
        d.p("No impact found.")

    d.h(2, "3. Execution sequence")
    rows = []
    for n, x in enumerate(seq, 1):
        s = by[x]
        v = latest_version(s)
        rows.append([n, x, reg["phases"][s["phase"]], "Skill" if s["kind"] == "skill" else "Manual",
                     s["skill"] or "(manual)", ("v" + v) if v else "-", "Yes" if x in res["repeated"] else "No",
                     ", ".join(s["needs"]) or "-", s["done_check"]])
    d.table(["#", "Step", "Phase", "Kind", "Skill", "Version", "Repeated", "Needs", "Done-check"], rows)

    if res["repeated"]:
        d.h(2, "4. Safeguards for steps that run more than once")
        d.p("Applies to: " + ", ".join(res["repeated"]) + ". Fill these in before each of those steps starts.")
        d.ul(SAFEGUARDS)
        d.table(["Step", "Scope (IA / epic / story)", "Mode (new / update)", "Must not change", "Snapshot taken"],
                [[x, "", "", "", ""] for x in res["repeated"]])

    mods = csv(a.modules)
    if res["repeated"] and mods:
        d.h(2, "4a. Repeated steps by module")
        d.p("Mark each cell when that step has run for that module or epic (date, or n/a).")
        d.table(["Step"] + mods, [[x] + ["" for _ in mods] for x in res["repeated"]])

    d.h(2, "5. Left out of this run")
    if res["left_out"]:
        d.table(["Step", "Title", "Status"], [[x, by[x]["title"], "Deferred" if x in csv(a.defer) else "Skipped"]
                                              for x in res["left_out"]])
    else:
        d.p("Nothing left out.")

    if res["provisional"]:
        d.h(2, "5a. Provisional steps and their re-check triggers")
        d.p("These steps run while a step they need is left out. Their outputs are provisional. When the needed step closes, "
            "re-check them and record the result.")
        d.table(["Provisional step", "Waiting for", "Re-checked on", "Result"],
                [[x, ", ".join(dict.fromkeys(c)), "", ""] for x, c in res["provisional"].items()])
    if res["covered"]:
        d.h(2, "5b. Steps covered by a later step (from the tracker)")
        d.table(["Step", "Covered by", "At version"], [[k, v.get("covered_by", ""), v.get("covered_version", "")]
                                                      for k, v in res["covered"].items()])

    d.h(2, "6. Run log (filled in while the run goes)")
    log = []
    for x in seq:
        passes = by[x].get("passes") or [""]
        for ps in passes:
            log.append([x + (" - " + ps if ps else ""), "", "", "", "", ""])
    d.table(["Step (pass)", "Started", "Finished", "Skill version used", "Check result / evidence", "User confirmed"], log)

    d.h(2, "7. Hand-off to the tracker")
    plan = ",".join(seq)
    d.p("Apply the same sequence in the tracker so there is one source of status:")
    d.ul([f"`python create-pipeline/scripts/pipeline.py plan --state <project>/Docs/Pipeline/pipeline-state.json --order {plan}"
          + (f" --defer {a.defer}" if a.defer else "") + (f" --skip {a.skip} --reason \"{a.reason}\"" if a.skip else "") + "`",
          "Then `pipeline.py confirm`, and run one step at a time with a pause after each (see create-pipeline)."])
    return d


# ---------- commands ----------
def get_state(a):
    return load_json(a.state) if getattr(a, "state", "") and os.path.isfile(a.state) else None


def cmd_list(a):
    reg, state = load_json(REGISTRY), get_state(a)
    for ph, name in reg["phases"].items():
        print(f"\nPhase {ph}: {name}")
        for s in reg["steps"]:
            if s["phase"] == ph:
                stt = (state or {}).get("steps", {}).get(s["id"], {}).get("status", "Not started")
                print(f"  {s['id']}  {'[manual] ' if s['kind']=='manual' else ''}{s['title']}  ({stt}){'  needs ' + ','.join(s['needs']) if s['needs'] else ''}")


def cmd_impact(a):
    reg, state = load_json(REGISTRY), get_state(a)
    inc, label = resolve_include(reg, a.include)
    res = analyse(reg, state, inc, csv(a.defer), csv(a.skip), csv(a.order), csv(a.profile))
    print_impact(res, label)


def cmd_write(a):
    reg, state = load_json(REGISTRY), get_state(a)
    inc, label = resolve_include(reg, a.include)
    res = analyse(reg, state, inc, csv(a.defer), csv(a.skip), csv(a.order), csv(a.profile))
    os.makedirs(a.out_dir, exist_ok=True)
    run_id = f"RUN-{next_run_no(a.out_dir):03d}"
    d = build_doc(a, reg, state, res, label, run_id)
    base = os.path.join(a.out_dir, f"{run_id}_{TODAY}")
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(d.md())
    with open(base + ".html", "w", encoding="utf-8") as f:
        f.write(d.html(f"Skill execution run {run_id} - {a.project}"))
    print("written:", base + ".md")
    print("written:", base + ".html")


# ---------- status view: steps x runs, with ticks ----------
def parse_runs(runs_dir):
    """Read the scope table of every RUN-NNN_*.md: which steps it plans, defers or skips."""
    runs = []
    for f in sorted(glob.glob(os.path.join(runs_dir, "RUN-*.md"))):
        text = open(f, encoding="utf-8", errors="replace").read()
        rid = re.match(r"(RUN-\d+)", os.path.basename(f)).group(1)

        def ids(label):
            m = re.search(r"^\| " + label + r"[^|]*\|([^|]*)\|", text, re.M)
            return re.findall(r"S\d+(?:\.\d+)?", m.group(1)) if m else []
        prof = re.search(r"^\| Project profile \|([^|]*)\|", text, re.M)
        runs.append(dict(id=rid, file=os.path.basename(f), plan=ids("In this run"), defer=ids("Deferred"), skip=ids("Skipped"),
                         na=ids("Not applicable"), profile=(prof.group(1).strip() if prof else ""),
                         date=re.search(r"Date: (\d{4}-\d{2}-\d{2})", text).group(1) if re.search(r"Date: (\d{4}-\d{2}-\d{2})", text) else ""))
    return runs


def cmd_status(a):
    reg, state = load_json(REGISTRY), load_json(a.state)
    runs = parse_runs(a.runs_dir)
    pm = pipeline_module()
    steps = state.get("steps", {})
    latest = {}
    if pm:
        for s in reg["steps"]:
            if s["kind"] == "skill":
                latest[s["skill"]] = pm.read_version(os.path.join(SKILLS_ROOT, s["location"]))
    plan = state.get("plan", [])
    nxt = next((x for x in plan if steps.get(x, {}).get("status", "Not started") not in ("Done", "Deferred", "Not applicable")), "")
    na_all = set(x for r in runs for x in r["na"])
    SYM = {"Done": ("\u2714", "Done", "done"), "In progress": ("\u25d0", "In progress", "prog"),
           "Waiting on others": ("\u23f3", "Waiting on others", "wait"), "Deferred": ("\u23f8", "Deferred", "defer"),
           "Not applicable": ("n/a", "Not applicable", "na")}
    rows = []
    for s in reg["steps"]:
        sid = s["id"]
        ss = steps.get(sid, {})
        status = ss.get("status", "Not started")
        in_runs = [r["id"] for r in runs if sid in r["plan"]]
        deferred_in = [r["id"] for r in runs if sid in r["defer"]]
        if status in SYM:
            sym, label, cls = SYM[status]
        elif sid in na_all:
            sym, label, cls = SYM["Not applicable"]
        elif sid in plan or in_runs:
            sym, label, cls = "\u25cb", "Planned", "plan"
        elif deferred_in:
            sym, label, cls = SYM["Deferred"]
        else:
            sym, label, cls = "\u2013", "Not in a run yet", "none"
        if sid == nxt and status != "Done":
            label += " (next)"
        cells = {}
        for r in runs:
            if sid in r["plan"]:
                cells[r["id"]] = "\u2714" if status == "Done" else "\u25cf"
            elif sid in r["defer"]:
                cells[r["id"]] = "\u23f8"
            elif sid in r["skip"] or sid in r["na"]:
                cells[r["id"]] = "n/a"
            else:
                cells[r["id"]] = ""
        rows.append(dict(id=sid, phase=s["phase"], phase_name=reg["phases"][s["phase"]], title=s["title"], skill=s["skill"] or "(manual)",
                         kind=s["kind"], version=("v" + latest.get(s["skill"], "")) if latest.get(s["skill"]) else "-",
                         ran=("v" + ss["executed_with"]) if ss.get("executed_with") else "", sym=sym, label=label, cls=cls,
                         next=(sid == nxt), cells=cells, placeholder=bool(latest.get(s["skill"], "").startswith("0.")) if s["kind"] == "skill" else False,
                         note=ss.get("evidence", "") or ss.get("note", "")))
    total = len(rows)
    n_done = sum(1 for r in rows if r["cls"] == "done")
    n_plan = sum(1 for r in rows if r["cls"] in ("plan", "prog", "wait"))
    # ---- markdown ----
    head = ["Step", "Phase", "Skill", "Version", "Status"] + [r["id"] for r in runs]
    md = [f"# Pipeline status - {a.project}", "", f"Made {TODAY}. Done {n_done} of {total} steps; planned or in progress {n_plan}. "
          f"Next step: {nxt or '-'}.", "", "Legend: \u2714 done, \u25d0 in progress (waiting for confirmation), \u25cb planned, \u25cf in that run (not done yet), "
          "\u23f8 deferred, n/a not applicable, \u2013 not in any run yet.", "",
          "| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    for r in rows:
        md.append("| " + " | ".join([r["id"], r["phase"], r["skill"] + (" (placeholder)" if r["placeholder"] else ""), r["version"],
                                    f"{r['sym']} {r['label']}"] + [r["cells"][x["id"]] for x in runs]) + " |")
    md += ["", "Runs: " + "; ".join(f"{r['id']} ({r['date']}, {len(r['plan'])} steps, profile {r['profile'] or '-'})" for r in runs), ""]
    # ---- html ----
    css = ("body{font:14px/1.45 -apple-system,Segoe UI,Arial,sans-serif;color:#1f2937;max-width:1250px;margin:1.5rem auto;padding:0 1rem}"
           "h1{margin:.2rem 0;color:#1f4e79}.sub{color:#556;margin-bottom:.8rem}"
           ".bar{height:14px;background:#e5e7eb;border-radius:7px;overflow:hidden;margin:.4rem 0 .2rem}.bar i{display:block;height:100%;background:#2e8b57}"
           ".cards{display:flex;gap:.8rem;flex-wrap:wrap;margin:.8rem 0}.card{border:1px solid #cbd5e1;border-radius:8px;padding:.5rem .9rem;background:#f8fafc}"
           ".card b{font-size:1.4rem;display:block}.legend span{margin-right:1rem;white-space:nowrap}"
           "table{border-collapse:collapse;width:100%;margin:.6rem 0}th{background:#1f4e79;color:#fff;text-align:left;position:sticky;top:0}"
           "th,td{border:1px solid #cbd5e1;padding:.35rem .5rem;vertical-align:top}.ph td{background:#dbe7f3;font-weight:600;color:#1f4e79}"
           ".c{text-align:center;font-size:1.05rem}.done .s{color:#1e7e34;font-weight:700}.prog .s{color:#b45309;font-weight:700}"
           ".plan .s{color:#2563eb}.defer .s{color:#6b7280}.none .s,.na .s{color:#9ca3af}.wait .s{color:#b45309}"
           "tr.next td{background:#fff7d6!important;outline:2px solid #f59e0b;outline-offset:-2px}tr.done td{background:#effaf1}"
           ".tag{font-size:.72rem;border-radius:4px;padding:0 .35rem;margin-left:.3rem;background:#fde2e2;color:#9b1c1c}.man{background:#e5e7eb;color:#374151}"
           ".note{color:#556;font-size:.8rem}")
    h = [f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>Pipeline status - {html.escape(a.project)}</title><style>{css}</style></head><body>",
         f"<h1>Pipeline status - {html.escape(a.project)}</h1><div class='sub'>Made {TODAY} from the tracker and the run files. Next step: <b>{html.escape(nxt or '-')}</b></div>",
         f"<div class='bar'><i style='width:{(100 * n_done // total) if total else 0}%'></i></div><div class='note'>{n_done} of {total} steps done</div>",
         "<div class='cards'>" + "".join(f"<div class='card'><b>{v}</b>{k}</div>" for k, v in [
             ("Done", n_done), ("In progress", sum(1 for r in rows if r['cls'] in ('prog', 'wait'))), ("Planned", sum(1 for r in rows if r['cls'] == 'plan')),
             ("Deferred", sum(1 for r in rows if r['cls'] == 'defer')), ("Not in a run yet", sum(1 for r in rows if r['cls'] == 'none')),
             ("Not applicable", sum(1 for r in rows if r['cls'] == 'na'))]) + "</div>",
         "<div class='legend'><span>\u2714 done</span><span>\u25d0 in progress, waiting for your confirmation</span><span>\u25cb planned</span>"
         "<span>\u25cf in that run, not done yet</span><span>\u23f8 deferred</span><span>n/a not applicable for the project profile</span><span>\u2013 not in any run yet</span></div>",
         "<table><tr><th>Step</th><th>Skill / what it does</th><th>Version</th><th>Status</th>" + "".join(f"<th class='c'>{r['id']}<br><span class='note' style='color:#dbe7f3'>{r['date']}</span></th>" for r in runs) + "<th>Evidence / note</th></tr>"]
    cur = None
    ncol = 5 + len(runs)
    for r in rows:
        if r["phase"] != cur:
            cur = r["phase"]
            h.append(f"<tr class='ph'><td colspan='{ncol}'>Phase {html.escape(cur)}: {html.escape(r['phase_name'])}</td></tr>")
        tags = (" <span class='tag man'>manual</span>" if r["kind"] == "manual" else "") + (" <span class='tag'>placeholder skill</span>" if r["placeholder"] else "")
        ver = r["version"] + (f" <span class='note'>(ran {r['ran']})</span>" if r["ran"] else "")
        h.append(f"<tr class='{r['cls']}{' next' if r['next'] else ''}'><td><b>{r['id']}</b></td>"
                 f"<td>{html.escape(r['skill'])}{tags}<div class='note'>{html.escape(r['title'])}</div></td><td>{ver}</td>"
                 f"<td><span class='s'>{r['sym']}</span> {html.escape(r['label'])}</td>"
                 + "".join(f"<td class='c'>{r['cells'][x['id']]}</td>" for x in runs) + f"<td class='note'>{html.escape(r['note'][:200])}</td></tr>")
    h.append("</table><div class='note'>Runs: " + "; ".join(f"{html.escape(r['id'])} = {html.escape(r['file'])} ({len(r['plan'])} steps, profile {html.escape(r['profile'] or '-')})" for r in runs) + "</div></body></html>")
    os.makedirs(a.out_dir, exist_ok=True)
    base = os.path.join(a.out_dir, "PIPELINE-STATUS")
    open(base + ".md", "w", encoding="utf-8").write("\n".join(md))
    open(base + ".html", "w", encoding="utf-8").write("\n".join(h))
    print("written:", base + ".md")
    print("written:", base + ".html")


SKIP_DIRS = {"node_modules", ".git", ".next", "__pycache__", ".venv", "venv", "ipl-venv", ".ruff_cache", ".pytest_cache", "dist", "build"}


def cmd_preflight(a):
    """Read-only. Checks the docs folder of a project: one name in one case, no mirror copies, no mixed references."""
    root = os.path.abspath(a.project_dir)
    if not os.path.isdir(root):
        sys.exit(f"not a folder: {root}")
    out, problems = [], 0
    top = [n for n in os.listdir(root) if os.path.isdir(os.path.join(root, n))]
    docs = [n for n in top if n.casefold() == "docs"]
    if not docs:
        out.append("[Info] no docs folder at the top of the project (run setup-project-docs first).")
    elif docs != ["docs"]:
        out.append(f"[Warn] the docs folder is spelled {docs}; the standard spelling is lowercase 'docs'.")
        problems += 1
    else:
        out.append("[OK] docs folder is spelled 'docs'.")
    mirrors = [n for n in top if re.match(r"(?i)^docs[_\- ]", n)]
    if mirrors:
        out.append(f"[Warn] sibling folders that look like copies of docs: {mirrors}. They drift; keep one source and say which.")
        problems += 1
    git = os.path.join(root, ".git")
    if os.path.exists(git):
        import subprocess
        try:
            names = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True, timeout=60).stdout.splitlines()
            tops = sorted({n.split("/")[0] for n in names if "/" in n})
            variants = [n for n in tops if n.casefold() == "docs"]
            if len(variants) > 1:
                out.append(f"[Warn] git tracks the docs folder under more than one spelling: {variants}.")
                problems += 1
            elif variants and variants != ["docs"]:
                out.append(f"[Warn] git tracks the docs folder as '{variants[0]}', not 'docs'. On Linux or in CI the two names are different folders.")
                problems += 1
        except Exception as e:
            out.append(f"[Info] git check skipped ({e}).")
    if a.scan_refs:
        counts = {"Docs/": 0, "docs/": 0}
        files = {"Docs/": [], "docs/": []}
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if d not in SKIP_DIRS and d.casefold() != "docs" and not re.match(r"(?i)^docs[_\- ]", d)]
            for f in fn:
                if not f.lower().endswith((".py", ".ts", ".tsx", ".js", ".json", ".md", ".yml", ".yaml", ".sh", ".bat", ".ps1", ".toml", "makefile", "jenkinsfile", ".cfg", ".txt")):
                    continue
                fp = os.path.join(dp, f)
                try:
                    if os.path.getsize(fp) > 2_000_000:
                        continue
                    s = open(fp, encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                for k in counts:
                    if re.search(r"(?<![A-Za-z0-9_])" + re.escape(k), s):
                        counts[k] += 1
                        if len(files[k]) < 5:
                            files[k].append(os.path.relpath(fp, root))
        out.append(f"[Info] files outside docs that mention 'docs/': {counts['docs/']}; 'Docs/': {counts['Docs/']}.")
        if counts["Docs/"] and counts["docs/"]:
            out.append(f"[Warn] mixed spelling in references. Examples of 'Docs/': {files['Docs/']}")
            problems += 1
    print("Preflight of", root)
    print("\n".join(out))
    print("RESULT:", "PASS" if not problems else f"{problems} problem(s) found (nothing was changed)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, **extra):
        p = sp.add_parser(name)
        p.add_argument("--state", default="")
        for k, v in extra.items():
            p.add_argument("--" + k.replace("_", "-"), **v)
        p.set_defaults(fn=fn)

    add("list", cmd_list)
    scope = dict(include=dict(default="all"), defer=dict(default=""), skip=dict(default=""), order=dict(default=""),
                 profile=dict(default="ui,api,sdk"), modules=dict(default=""))
    add("impact", cmd_impact, **scope)
    add("write", cmd_write, project=dict(required=True), out_dir=dict(required=True), reason=dict(default=""),
        confirmed_by=dict(default=""), purpose=dict(default=""), **scope)
    st = sp.add_parser("status")
    for k, v in dict(state=dict(required=True), runs_dir=dict(required=True), out_dir=dict(required=True), project=dict(required=True)).items():
        st.add_argument("--" + k.replace("_", "-"), **v)
    st.set_defaults(fn=cmd_status)
    pf = sp.add_parser("preflight")
    pf.add_argument("--project-dir", required=True)
    pf.add_argument("--scan-refs", action="store_true")
    pf.set_defaults(fn=cmd_preflight)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
