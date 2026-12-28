"""
@file delivery_status.py
@module create-delivery-status
@description Builds DELIVERY-STATUS.md and .html for any project that follows the pipeline layout:
  steps done and open (pipeline-state.json + skills registry), one row per epic (stories, LLD, pseudo-code, sub-tasks, test cases),
  and, once code is built, modules, releases and the user stories built and pending.
  Reads only; writes the two output files. Client-agnostic: names come from the project files.
Usage:
  python delivery_status.py --root <project root> [--state docs/Pipeline/pipeline-state.json] [--registry <skills-registry.json>]
                            [--out docs/Pipeline] [--order "PLT CUS ..."] [--title "<project title>"] [--audience "<who reads it>"] [--date YYYY-MM-DD]
"""
import argparse, csv, glob, html, json, math, re, sys
from datetime import date, datetime
from pathlib import Path

ROW = re.compile(r"^\| (US-[^|]*)\|[^|]*\|\s*(S\d+)", re.M)
IDS = re.compile(r"US-([A-Z]+\d+)-(\d+)((?:,\s*\d{3}\b)*)")


def num(tag):
    return int(re.sub(r"\D", "", tag) or 0)


def rel(p, root):
    return str(Path(p).relative_to(root)).replace("\\", "/")


def row_ids(text):
    for cell, sp in ROW.findall(text):
        for epic, n, more in IDS.findall(cell):
            for k in [n] + re.findall(r"\d{3}", more):
                yield f"US-{epic}-{k}", sp


def load_state(root, state_arg, registry_arg):
    sp = Path(state_arg) if state_arg else root / "docs/Pipeline/pipeline-state.json"
    if not sp.is_absolute():
        sp = root / sp
    if not sp.exists():
        return None, {}
    st = json.loads(sp.read_text(encoding="utf-8"))
    reg_path = Path(registry_arg) if registry_arg else Path(st.get("skills_root", "")) / "create-pipeline/registry/skills-registry.json"
    reg = {}
    if reg_path.exists():
        for s in json.loads(reg_path.read_text(encoding="utf-8"))["steps"]:
            reg[s["id"]] = s
    return st, reg


def epics_table(root):
    rows = []
    for f in sorted(glob.glob(str(root / "docs/modules/*/stories/*/stories.json"))):
        f = Path(f)
        mod = f.parts[-4]
        d = json.loads(f.read_text(encoding="utf-8"))
        ep = d["meta"].get("epic_id") or re.match(r"EPIC-[A-Z]+-\d+", f.parent.name).group(0)
        types = {"BE": 0, "FE": 0, "INT": 0}
        for s in d["stories"]:
            types[s["type"]] = types.get(s["type"], 0) + 1
        base = root / "docs/modules" / mod
        lld = sorted(glob.glob(str(base / "lld" / ep / "LLD-*.md")))
        pseudo = [p for p in (base / "lld" / ep / "pseudo-code").rglob("*") if p.is_file()] if (base / "lld" / ep / "pseudo-code").exists() else []
        subs = sorted(glob.glob(str(base / "subtasks" / ep / "SUBTASKS-*.md")))
        cards = sum(len(re.findall(r"\bST-[A-Z0-9]+-\d+-[A-Z]{2}-\d+\b", open(s, encoding="utf-8").read())) // 1 for s in subs) if subs else 0
        cards = 0
        for s in subs:
            cards += len(set(re.findall(r"\bST-[A-Z0-9]+-\d{3}-[A-Z]{2}-\d+\b", open(s, encoding="utf-8").read())))
        tr = sorted(glob.glob(str(base / "testcases" / ep / "TRACE-*.csv")))
        tc, auto = 0, 0
        if tr:
            for r in csv.DictReader(open(tr[-1], encoding="utf-8-sig")):
                tc += 1
                auto += r.get("State") == "Automated"
        rows.append(dict(mod=mod, epic=ep, title=d["meta"].get("title", ""), total=len(d["stories"]), types=types,
                         stories={s["id"]: s for s in d["stories"]}, lld=bool(lld), pseudo=len(pseudo), subs=len(subs), cards=cards, tc=tc, auto=auto))
    return rows


def releases(root):
    built, rs = {}, {}
    for f in glob.glob(str(root / "docs/releases/R*/RELEASE.md")):
        r = Path(f).parent.name
        text = open(f, encoding="utf-8").read()
        pairs = list(row_ids(text))
        for sid, sp in pairs:
            built.setdefault(sid, (r, sp))
        rs[r] = sorted(set(re.findall(r"^S\d+", text, re.M)) | {sp for _, sp in pairs}, key=num)
    return built, rs


def mark(b):
    return "yes" if b else "-"


def build(root, a):
    st, reg = load_state(root, a.state, a.registry)
    epics = epics_table(root)
    built, rs = releases(root)
    today = a.date or datetime.now().strftime("%Y-%m-%d %H:%M")
    title = a.title or (st or {}).get("project") or root.name
    stories = {}
    for e in epics:
        for i, s in e["stories"].items():
            stories[i] = dict(s, mod=e["mod"], epic=e["epic"])
    mods = a.order.split() if a.order else sorted({e["mod"] for e in epics})
    mods += [m for m in sorted({e["mod"] for e in epics}) if m not in mods]
    steps = (st or {}).get("steps", {})
    order = sorted(reg, key=lambda k: num(k)) if reg else sorted(steps, key=num)
    plan = (st or {}).get("plan", [])
    done = [k for k in steps if steps[k].get("status") == "Done"]
    last = sorted((steps[k] for k in done), key=lambda x: x.get("date", ""))[-1:] if done else []
    last_id = next((k for k in done if steps[k] is last[0]), "-") if last else "-"
    total = len(stories)
    nb = sum(1 for i in stories if i in built)
    rels = sorted(rs, key=num)
    sprints = sorted({sp for r in rs.values() for sp in r}, key=num)
    pace = nb / max(len(rels), 1)
    complete = sum(1 for m in mods if all(i in built for i in stories if stories[i]["mod"] == m) and any(stories[i]["mod"] == m for i in stories))
    L = [f"# Delivery status - {title}", "",
         f"Last refreshed {today} (local time). Generated by `create-delivery-status` (`scripts/delivery_status.py`) from the pipeline state, the stories files, the planning documents and the release notes; refreshed after every pipeline step and every sprint close.", "",
         f"Written for: {a.audience}", "",
         "## 1. Totals", "", "| Item | Count |", "|---|---|",
         f"| Modules | {len(mods)} (complete {complete}) |",
         f"| User stories in the plan | {total} |", f"| User stories built | {nb} |", f"| User stories pending | {total - nb} |",
         f"| Releases cut so far | {(str(len(rels)) + ' (' + rels[0] + ' to ' + rels[-1] + ')') if rels else '0 (none yet)'} |",
         f"| Sprints built so far | {(str(len(sprints)) + ' (' + sprints[0] + ' to ' + sprints[-1] + ')') if sprints else '0 (none yet)'} |",
         f"| Stories per release so far | {('%.1f' % pace) if rels else '-'} |",
         f"| Releases still to come (estimate) | {('about %d at the same pace' % math.ceil((total - nb) / pace)) if pace else 'not known until the first release'} |",
         f"| Pipeline steps done | {len(done)} of {len(reg) or len(steps)} steps in the master list |",
         f"| Last step done | {last_id} on {last[0].get('date', '-') if last else '-'} |",
         f"| Step in progress | {', '.join(k + ' ' + reg.get(k, {}).get('title', '')[:60] for k in order if steps.get(k, {}).get('status') == 'In progress') or 'none'} |",
         f"| Epics | {len(epics)} |",
         f"| Stories by kind | backend {sum(e['types'].get('BE', 0) for e in epics)}, front end {sum(e['types'].get('FE', 0) for e in epics)}, integration {sum(e['types'].get('INT', 0) for e in epics)} |",
         f"| Epics with an LLD | {sum(e['lld'] for e in epics)} |",
         f"| Pseudo-code files | {sum(e['pseudo'] for e in epics)} |",
         f"| Sub-task documents / cards | {sum(e['subs'] for e in epics)} / {sum(e['cards'] for e in epics)} |",
         f"| Test cases proposed / automated | {sum(e['tc'] for e in epics)} / {sum(e['auto'] for e in epics)} |", "",
         "The estimate is stories pending divided by the pace so far. It is a guide, not a plan: security packs and client screens (built last) change the pace. Two sprints make a release.", "",
         "## 2. Modules (build order)", "",
         "| Order | Module | Stories | Built | Pending | Done | Releases used | Next story |", "|---|---|---|---|---|---|---|---|"]
    pend = {}
    for n, m in enumerate(mods, 1):
        ids = sorted(i for i in stories if stories[i]["mod"] == m)
        b = [i for i in ids if i in built]
        p = [i for i in ids if i not in built]
        pend[m] = p
        rr = sorted({built[i][0] for i in b}, key=num)
        used = f"{rr[0]} to {rr[-1]}" if rr else "-"
        api = [i for i in p if stories[i]["type"] != "FE"]
        pick = (api or p or [None])[0]
        nxt = (f"{pick} {stories[pick]['name']}" + ("" if api else " (screens last)")) if pick else "-"
        state = "Complete" if not p else ("In progress" if b else "Not started")
        L.append(f"| {n} | {m} | {len(ids)} | {len(b)} | {len(p)} | {100 * len(b) // max(len(ids), 1)}% ({state}) | {used} | {nxt} |")
    L += ["", "## 3. Releases", "", "| Release | Sprints | User stories built |", "|---|---|---|"]
    if rels:
        for r in rels:
            ids = sorted((i for i, (rr, _) in built.items() if rr == r), key=lambda i: (num(built[i][1]), i))
            L.append(f"| {r} | {', '.join(rs[r])} | {'; '.join(ids) or '-'} |")
    else:
        L.append("| - | - | No release cut yet (the build phase has not started) |")
    L += ["", "## 4. User stories still to build", ""]
    for m in mods:
        if pend[m]:
            L += [f"### {m} ({len(pend[m])} pending)", "", "| Story | Name | Kind |", "|---|---|---|"]
            L += [f"| {i} | {stories[i]['name'].replace('|', '/')} | {stories[i]['type']} |" for i in pend[m]] + [""]
    L += ["## 5. Planning documents: what exists for each epic", "",
          "| Module | Epic | Stories (BE / FE / INT) | LLD | Pseudo-code files | Sub-task docs | Cards | Test cases | Automated | Built |", "|---|---|---|---|---|---|---|---|---|---|"]
    for e in sorted(epics, key=lambda e: (mods.index(e["mod"]), e["epic"])):
        b = sum(1 for i in e["stories"] if i in built)
        L.append(f"| {e['mod']} | {e['epic']} | {e['total']} ({e['types'].get('BE', 0)} / {e['types'].get('FE', 0)} / {e['types'].get('INT', 0)}) | {mark(e['lld'])} | {e['pseudo'] or '-'} | {e['subs'] or '-'} | {e['cards'] or '-'} | {e['tc'] or '-'} | {e['auto'] or '-'} | {b} of {e['total']} |")
    L += ["", "## 6. Pipeline steps", "", "| Step | Phase | Title | Skill | Status | Date | Evidence |", "|---|---|---|---|---|---|---|"]
    for k in order:
        s = steps.get(k, {})
        r = reg.get(k, {})
        status = s.get("status") or ("Planned" if k in plan else "Not started")
        ev = (s.get("evidence") or s.get("note") or "").replace("|", "/")
        L.append(f"| {k} | {r.get('phase', '')} | {r.get('title', '')} | {r.get('skill', '')} | {status} | {s.get('date', '')} | {ev[:140]} |")
    L += ["", "Other statuses (Planned, Not started, In progress, Waiting on others, Deferred) are shown as the tracker holds them.", ""]
    L += ["", "## 7. Project documents (latest activity)", "",
          "| Folder under docs | Files | Last change |", "|---|---|---|"]
    docs = root / "docs"
    rows = []
    if docs.exists():
        for d in sorted(p for p in docs.iterdir() if p.is_dir() and p.name not in ("archive",)):
            fs = [f for f in d.rglob("*") if f.is_file() and "archive" not in f.parts and "node_modules" not in f.parts]
            if fs:
                rows.append((max(f.stat().st_mtime for f in fs), d.name, len(fs)))
    for t, name, n in sorted(rows, reverse=True):
        L.append(f"| {name} | {n} | {datetime.fromtimestamp(t).strftime('%Y-%m-%d %H:%M')} |")
    L += ["", "The folders are listed with the most recently changed first. The page also reloads itself every 60 seconds while it is open in a browser.", ""]
    return "\n".join(L) + "\n"


CSS = ("body{font:14px Segoe UI,Arial;margin:24px;max-width:1300px}table{border-collapse:collapse;margin:8px 0}"
       "td,th{border:1px solid #ccc;padding:4px 8px;text-align:left;vertical-align:top}th{background:#eef}"
       ".Done{background:#e3f6e3}.Deferred{background:#f3f3f3}")


def render(md, title):
    out, tbl = [], False
    for line in md.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set("".join(cells)) <= set("-"):
                continue
            if not tbl:
                out.append("<table>")
            tag = "th" if not tbl else "td"
            tbl = True
            cls = f" class='{cells[4]}'" if tag == "td" and len(cells) == 7 and cells[4] in ("Done", "Deferred") else ""
            out.append(f"<tr{cls}>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in cells) + "</tr>")
            continue
        if tbl:
            out.append("</table>")
            tbl = False
        m = re.match(r"(#+) (.*)", line)
        if m:
            out.append(f"<h{len(m[1])}>{html.escape(m[2])}</h{len(m[1])}>")
        elif line.strip():
            out.append("<p>" + html.escape(line).replace("`", "") + "</p>")
    if tbl:
        out.append("</table>")
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><meta http-equiv='refresh' content='60'><title>Delivery status - {html.escape(title)}</title><style>{CSS}</style></head><body>{''.join(out)}</body></html>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--state")
    ap.add_argument("--registry")
    ap.add_argument("--out", default="docs/Pipeline")
    ap.add_argument("--title")
    ap.add_argument("--audience", default="the product owner, to follow what is done and what is left.")
    ap.add_argument("--date")
    ap.add_argument("--order", help="module codes in build order, e.g. \"PLT CUS TEN\" (default: alphabetical)")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    md = build(root, a)
    out = Path(a.out) if Path(a.out).is_absolute() else root / a.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "DELIVERY-STATUS.md").write_text(md, encoding="utf-8")
    title = a.title or (json.loads((root / "docs/Pipeline/pipeline-state.json").read_text(encoding="utf-8")).get("project") if (root / "docs/Pipeline/pipeline-state.json").exists() else root.name)
    (out / "DELIVERY-STATUS.html").write_text(render(md, title), encoding="utf-8")
    print("DELIVERY-STATUS written:", out / "DELIVERY-STATUS.html")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
