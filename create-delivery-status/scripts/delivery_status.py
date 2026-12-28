"""
@file delivery_status.py
@module create-delivery-status
@description Builds DELIVERY-STATUS.md and .html for any project that follows the pipeline layout:
  steps done and open (pipeline-state.json + skills registry), one row per epic (stories, LLD, pseudo-code, sub-tasks, test cases),
  and, once code is built, modules, releases and the user stories built and pending.
  Each story row also says whether its code is on the remote repository (read from git, no network call).
  Reads only; writes the two output files. Client-agnostic: names come from the project files.
Usage:
  python delivery_status.py --root <project root> [--state docs/Pipeline/pipeline-state.json] [--registry <skills-registry.json>]
                            [--out docs/Pipeline] [--order "PLT CUS ..."] [--title "<project title>"] [--audience "<who reads it>"] [--date YYYY-MM-DD]
"""
import argparse, csv, glob, html, json, math, re, subprocess, sys
from datetime import date, datetime
from pathlib import Path

ROW = re.compile(r"^\| (US-[^|]*)\|[^|]*\|\s*(S\d+(?:\.\d+)?)", re.M)
IDS = re.compile(r"US-([A-Z]+\d+)-(\d+)((?:,\s*\d{3}\b)*)")


def num(tag):
    return float((re.search(r"\d+(?:\.\d+)?", tag) or ["0"])[0])  # S17.5 sorts between S17 and S18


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


def closed_sprints(text):
    """Sprint -> True/False from the scope table of a release note (first cell Sn, last cell the status)."""
    out = {}
    for line in text.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(c) > 2 and re.fullmatch(r"S\d+(?:\.\d+)?", c[0]):
            out[c[0]] = bool(re.search(r"\bclosed\b", c[-1], re.I)) and not re.search(r"\bnot (yet )?closed\b", c[-1], re.I)
    return out


def plan_map(root):
    """Story -> (release, sprint) from the newest release plan: '### S17 (release R9)' headings and their story rows."""
    plans = sorted(glob.glob(str(root / "docs/releases/RELEASE-PLAN-v*.md")),
                   key=lambda f: [int(x) for x in re.findall(r"\d+", Path(f).stem)])
    out, cur = {}, None
    if plans:
        for line in open(plans[-1], encoding="utf-8"):
            if line.startswith("#"):
                m = re.match(r"###\s+(S\d+(?:\.\d+)?)\s+\(release (R\d+)\)", line)
                cur = (m[2], m[1]) if m else None
            elif cur:
                m = re.match(r"\| (US-[A-Z]+\d+-\d+)\b", line)
                if m:
                    out.setdefault(m[1], cur)
    return out


def sprint_tasks(root):
    """Sprint -> its TASKS.md as a list of [done, task number, title, story or None]."""
    out = {}
    for f in glob.glob(str(root / "docs/releases/R*/sprints/S*/TASKS.md")):
        tasks = []
        for line in open(f, encoding="utf-8"):
            m = re.match(r"- \[([ xX])\] Task (\d+):\s*(.*)", line)
            if m:
                tasks.append([m[1] != " ", int(m[2]), m[3], None])
            elif tasks and line.strip().startswith("- Story / criterion:"):
                sid = re.search(r"US-[A-Z]+\d+-\d+", line)
                tasks[-1][3] = sid[0] if sid else None
        out[Path(f).parent.name] = tasks
    return out


def git(root, *args):
    """Output of a read-only git command, or None when git or the repository is not there."""
    try:
        r = subprocess.run(["git", "-C", str(root), "-c", "core.quotepath=off", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def story_ids(text):
    """US-X-nnn named directly or through a sub-task id ST-X-nnn-YY-nn."""
    return {f"US-{m[0]}-{m[1]}" for m in re.findall(r"\b(?:US|ST)-([A-Z]+\d+)-(\d{3})\b", text)}


def is_code(path):
    return not path.startswith("docs/") and not path.endswith((".md", ".html"))


def on_remote(root):
    """Story -> True when its code is on the upstream branch, False when some of it is not. A story with no code is left out;
    None means this is not a git repository. Evidence: code commits whose message names the story, and code files tagged `@story`."""
    top = git(root, "rev-parse", "--show-toplevel")
    if top is None:
        return None
    top = Path(top.strip())
    upstream = git(top, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    remote = set((git(top, "rev-list", upstream.strip()) or "").split()) if upstream else set()
    out, named = {}, set()
    for block in (git(top, "log", "--name-only", "--format=%x01%H%x02%B%x03", "HEAD") or "").split("\x01")[1:]:
        sha, rest = block.split("\x02", 1)
        message, files = rest.split("\x03", 1)
        if any(is_code(f) for f in files.split("\n") if f):
            for sid in story_ids(message):
                named.add(sid)
                out[sid] = out.get(sid, True) and sha in remote
    dirty = {line[3:].split(" -> ")[-1].strip('"') for line in (git(top, "status", "--porcelain", "-uall") or "").splitlines()}
    ahead = set((git(top, "diff", "--name-only", upstream.strip()) or "").split("\n")) if upstream else None
    skeletons = set((git(top, "grep", "--untracked", "-I", "-l", "-E", "@status[[:space:]]+pseudo") or "").splitlines())
    for line in (git(top, "grep", "--untracked", "-I", "-E", "@story[[:space:]]+US-") or "").splitlines():
        path, text = line.split(":", 1)
        if is_code(path):
            for sid in story_ids(text):
                # commits that name the story are the better evidence; for the others the tagged files must match the remote
                pushed = path not in skeletons and path not in dirty and (sid in named or (ahead is not None and path not in ahead))
                out[sid] = out.get(sid, True) and pushed
    return out


def defects(root):
    """Rows of the defect register, if the project has one."""
    f = root / "docs/defects/DEFECT-REGISTER.csv"
    return list(csv.DictReader(open(f, encoding="utf-8-sig"))) if f.exists() else []


def releases(root):
    built, rs, closed = {}, {}, set()
    for f in glob.glob(str(root / "docs/releases/R*/RELEASE.md")):
        r = Path(f).parent.name
        text = open(f, encoding="utf-8").read()
        pairs = list(row_ids(text))
        state = closed_sprints(text)
        for sid, sp in pairs:
            if state.get(sp, True):  # a sprint that the note lists as not closed is not built yet
                built.setdefault(sid, (r, sp))
        names = set(re.findall(r"^S\d+(?:\.\d+)?", text, re.M)) | {sp for _, sp in pairs} | set(state)
        rs[r] = sorted(names, key=num)
        closed |= {sp for sp in names if state.get(sp, True)}
    return built, rs, closed


def mark(b):
    return "yes" if b else "-"


def build(root, a):
    st, reg = load_state(root, a.state, a.registry)
    epics = epics_table(root)
    built, rs, closed = releases(root)
    tasks = sprint_tasks(root)
    place = plan_map(root)
    pushed = on_remote(root)
    for r in rs:  # the release notes win over the plan
        for sid, sp in row_ids((root / "docs/releases" / r / "RELEASE.md").read_text(encoding="utf-8")):
            place[sid] = (r, sp)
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
    rels = sorted((r for r in rs if rs[r] and set(rs[r]) <= closed), key=num)
    sprints = sorted(closed, key=num)
    running = sorted((sp for sp in tasks if sp not in closed), key=num)

    def of_story(i):
        sp = place.get(i, (None, None))[1]
        t = [x for x in tasks.get(sp, []) if x[3] == i]
        return sum(1 for x in t if x[0]), len(t)

    def status(i):
        if i in built:
            return "Done"
        sp = place.get(i, (None, None))[1]
        if not sp:
            return "Not in the plan"
        if sp not in running:
            return "Planned"
        d, n = of_story(i)
        if n and d == n:
            return "Built, sprint not closed"
        nxt = next((x for x in tasks[sp] if not x[0]), None)
        return "Running" if d or (nxt and nxt[3] == i) else "In sprint, waiting"

    def gh(i):
        return "-" if pushed is None else ("Yes" if pushed.get(i) else "No")

    def cell(t):
        return t.replace("|", "/")
    pace = sum(1 for i in stories if i in built and built[i][0] in rels) / max(len(rels), 1)
    complete = sum(1 for m in mods if all(i in built for i in stories if stories[i]["mod"] == m) and any(stories[i]["mod"] == m for i in stories))
    L = [f"# Delivery status - {title}", "",
         f"Last refreshed {today} (local time). Generated by `create-delivery-status` (`scripts/delivery_status.py`) from the pipeline state, the stories files, the planning documents and the release notes; refreshed after every pipeline step and every sprint close.", "",
         f"Written for: {a.audience}", "",
         "## 1. Totals", "", "| Item | Count |", "|---|---|",
         f"| Modules | {len(mods)} (complete {complete}) |",
         f"| User stories in the plan | {total} |", f"| User stories built | {nb} |", f"| User stories pending | {total - nb} |",
         f"| Built stories with code on GitHub | {'-' if pushed is None else f'{sum(1 for i in stories if i in built and pushed.get(i))} of {nb}'} |",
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
         "**Code on GitHub:** Yes means all the code of the story is on the remote branch (as of the last push or fetch from this computer); No means it is not written yet, not committed or not pushed.", "",
         "## 2. Running now", ""]
    if not running:
        nxt = sorted({place[i] for i in stories if i in place and i not in built} | {(r, sp) for r in rs for sp in rs[r] if sp not in closed}, key=lambda p: num(p[1]))  # a defect sprint (S17.5) has no stories
        L += [f"No sprint is open. Next in the plan: sprint {nxt[0][1]} (release {nxt[0][0]})." if nxt else "No sprint is open.", ""]
    for sp in running:
        ids = sorted(i for i in stories if place.get(i, (None, None))[1] == sp)
        rr = next((place[i][0] for i in ids), next((r for r in rs if sp in rs[r]), "-"))  # a defect sprint has no stories
        d = sum(1 for x in tasks[sp] if x[0])
        if not ids:  # a sprint with no planned story, for example a defect sprint
            rr = next((r for r in rs if sp in rs[r]), "-")
            left = [x for x in tasks[sp] if not x[0]]
            state = "planned, not started" if not d else ("all tasks ticked, not yet closed" if not left else "in progress")
            gate = next((x for x in left if "REVIEW GATE" in x[2]), None)
            L += [f"**Release {rr}, sprint {sp} (no planned user story): {state}.** {d} of {len(tasks[sp])} tasks done."
                  + (f" Open tasks: {', '.join(str(x[1]) for x in left)}." if left else "")
                  + (f" Task {gate[1]} is the review gate: the sprint waits there for the owner's decision." if gate and d else ""), ""]
            reg_rows = defects(root)
            mine = [r for r in reg_rows if r.get("Fix sprint") == sp]
            if mine:
                L += ["| Defect | Severity | Title | Story | Tasks done | Defect status |", "|---|---|---|---|---|---|"]
                for r in mine:
                    t = [x for x in tasks[sp] if f"[{r['ID']}]" in x[2]]
                    L.append(f"| {r['ID']} | {r['Severity']} | {cell(r['Title'])} | {r['Story']} | {sum(1 for x in t if x[0])} of {len(t)} | {r['Status']} |")
                L.append("")
            other = [r for r in reg_rows if not r.get("Fix sprint") and r.get("Status") == "Open"]
            if other:
                L += ["Open defects not yet given to a sprint:", "", "| Defect | Severity | Title | Story |", "|---|---|---|---|"]
                L += [f"| {r['ID']} | {r['Severity']} | {cell(r['Title'])} | {r['Story']} |" for r in other] + [""]
            continue
        t = next((x for x in tasks[sp] if not x[0]), None)
        now = "All tasks are ticked; the release note does not yet mark the sprint closed."
        if t:
            who = f"{t[3]} {stories[t[3]]['name']}" if t[3] in stories else "none, this is a sprint level task"
            now = f"Next open: Task {t[1]} ({t[2].split(':')[0]}). Story being worked on: {who}."
        L += [f"**Release {rr}, sprint {sp}:** {d} of {len(tasks[sp])} tasks done. {now}", "",
              "| Story | Name | Kind | Tasks done | Status | Code on GitHub |", "|---|---|---|---|---|---|"]
        L += [f"| {i} | {cell(stories[i]['name'])} | {stories[i]['type']} | {of_story(i)[0]} of {of_story(i)[1]} | {status(i)} | {gh(i)} |" for i in ids] + [""]
    L += ["## 3. Modules (build order)", "",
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
    by_rel = {}
    for i in stories:
        r, sp = place.get(i, ("-", "-"))
        by_rel.setdefault(r, []).append((num(sp), sp, i))
    L += ["", "## 4. Release, sprint and user story map", "",
          "Select a release to open its sprints and stories. The mapping comes from the release notes and, for work not yet started, from the release plan (it can change at sprint planning).", ""]
    for r in sorted(by_rel, key=lambda r: num(r) or 9999):
        rows = sorted(by_rel[r])
        dn = sum(1 for _, _, i in rows if i in built)
        sps = ", ".join(dict.fromkeys(sp for _, sp, _ in rows))
        live = any(sp in running for _, sp, _ in rows)
        state = "Done" if dn == len(rows) else ("Running" if live else ("In progress" if dn else "Planned"))
        name = f"Release {r}" if r != "-" else "Not in the release plan"
        L += [f"<details id='rel-{r}'{' open' if live else ''}><summary>{name} | sprints {sps} | {dn} of {len(rows)} stories done | {state}</summary>",
              "", "| Sprint | Story | Name | Kind | Status | Code on GitHub |", "|---|---|---|---|---|---|"]
        L += [f"| {sp} | {i} | {cell(stories[i]['name'])} | {stories[i]['type']} | {status(i)} | {gh(i)} |" for _, sp, i in rows]
        L += ["", "</details>"]
    L += ["", "## 5. User stories still to build", ""]
    for m in mods:
        if pend[m]:
            L += [f"### {m} ({len(pend[m])} pending)", "", "| Story | Name | Kind | Release | Sprint | Status | Code on GitHub |", "|---|---|---|---|---|---|---|"]
            L += [f"| {i} | {cell(stories[i]['name'])} | {stories[i]['type']} | {place.get(i, ('-', '-'))[0]} | {place.get(i, ('-', '-'))[1]} | {status(i)} | {gh(i)} |" for i in pend[m]] + [""]
    L += ["## 6. Planning documents: what exists for each epic", "",
          "| Module | Epic | Stories (BE / FE / INT) | LLD | Pseudo-code files | Sub-task docs | Cards | Test cases | Automated | Built |", "|---|---|---|---|---|---|---|---|---|---|"]
    for e in sorted(epics, key=lambda e: (mods.index(e["mod"]), e["epic"])):
        b = sum(1 for i in e["stories"] if i in built)
        L.append(f"| {e['mod']} | {e['epic']} | {e['total']} ({e['types'].get('BE', 0)} / {e['types'].get('FE', 0)} / {e['types'].get('INT', 0)}) | {mark(e['lld'])} | {e['pseudo'] or '-'} | {e['subs'] or '-'} | {e['cards'] or '-'} | {e['tc'] or '-'} | {e['auto'] or '-'} | {b} of {e['total']} |")
    L += ["", "## 7. Pipeline steps", "", "| Step | Phase | Title | Skill | Status | Date | Evidence |", "|---|---|---|---|---|---|---|"]
    for k in order:
        s = steps.get(k, {})
        r = reg.get(k, {})
        status = s.get("status") or ("Planned" if k in plan else "Not started")
        ev = (s.get("evidence") or s.get("note") or "").replace("|", "/")
        L.append(f"| {k} | {r.get('phase', '')} | {r.get('title', '')} | {r.get('skill', '')} | {status} | {s.get('date', '')} | {ev[:140]} |")
    L += ["", "Other statuses (Planned, Not started, In progress, Waiting on others, Deferred) are shown as the tracker holds them.", ""]
    L += ["", "## 8. Project documents (latest activity)", "",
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
       ".Done{background:#e3f6e3}.Deferred{background:#f3f3f3}"
       "td.st-done{background:#e3f6e3}td.st-run{background:#ffe9a8;font-weight:600}td.st-built{background:#dceeff}td.st-wait{background:#fff7dd}"
       "summary{cursor:pointer;padding:6px 8px;border:1px solid #ccc;background:#f7f7fb;margin-top:4px;font-weight:600}")
STATUS_CLASS = {"Yes": "st-done", "Done": "st-done", "Running": "st-run", "Built, sprint not closed": "st-built", "In sprint, waiting": "st-wait"}
# keeps the releases the reader opened or closed across the 60 second reload
SCRIPT = ("<script>document.querySelectorAll('details[id]').forEach(function(d){var k='ds-'+d.id,v=sessionStorage.getItem(k);"
          "if(v!==null)d.open=v==='1';d.addEventListener('toggle',function(){sessionStorage.setItem(k,d.open?'1':'0')})})</script>")


def render(md, title):
    out, tbl = [], False
    for line in md.splitlines():
        if line.startswith(("<details ", "</details>")):
            if tbl:
                out.append("</table>")
                tbl = False
            if line.startswith("<details "):
                head, text = line.split("<summary>")
                line = head + "<summary>" + html.escape(text.replace("</summary>", "")) + "</summary>"
            out.append(line)
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set("".join(cells)) <= set("-"):
                continue
            if not tbl:
                out.append("<table>")
            tag = "th" if not tbl else "td"
            tbl = True
            cls = f" class='{cells[4]}'" if tag == "td" and len(cells) == 7 and cells[4] in ("Done", "Deferred") else ""
            out.append(f"<tr{cls}>" + "".join(f"<{tag} class='{STATUS_CLASS[c]}'>{html.escape(c)}</{tag}>" if tag == "td" and c in STATUS_CLASS else f"<{tag}>{html.escape(c)}</{tag}>" for c in cells) + "</tr>")
            continue
        if tbl:
            out.append("</table>")
            tbl = False
        m = re.match(r"(#+) (.*)", line)
        if m:
            out.append(f"<h{len(m[1])}>{html.escape(m[2])}</h{len(m[1])}>")
        elif line.strip():
            out.append("<p>" + re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(line).replace("`", "")) + "</p>")
    if tbl:
        out.append("</table>")
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><meta http-equiv='refresh' content='60'><title>Delivery status - {html.escape(title)}</title><style>{CSS}</style></head><body>{''.join(out)}{SCRIPT}</body></html>"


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
