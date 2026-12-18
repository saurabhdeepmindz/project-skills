"""
swimlanes.py - draft and apply workflow swimlanes (v1.8).

    python3 swimlanes.py scaffold <master.json> W6 [W7 ... | all] --out lanes.json
    python3 swimlanes.py apply    <master.json> lanes.json [--session 09]

Order of work: modules and features -> System Overview -> Information Architecture -> workflows -> wireframes.
`scaffold` drafts one swimlane per workflow from what the master already holds:
  - lanes: the workflow's actors that sign in (one lane each), the system lane, and "Data and systems";
  - rows: a start row (the trigger), one row per main-path step, the last row as the end;
    a step goes to the system lane when it reads as the system acting ("System ...", "... flagged", "... stored"),
    otherwise to the actor it names (or the first actor);
  - refs: for a human step, the IA screen of that actor whose FRD references share most with the workflow's
    requirements and whose name / functions share most words with the step; plus the best-matching FR id;
  - data: left empty - add "reads M1 · writes T2" by hand from structure.codes.
Every draft row is a starting point: shorten the text, add decisions (no_to), back-jumps (goto) and data, then
`apply`, render with render_workflows.py and look at each swimlane. The JSON shape:
    [{"workflow": "W6", "lanes": [["ord", "Order team", "actor"], ...],
      "rows": [["ord", "start", "text", "refs", "data", no_to, goto], ...], "notes": ["..."]}]
"""
import os, sys, re, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frd_model import Master

STOP = set('a an the and or of to for in on with by from is are be it its each per as at this that then if not into all '
           'shall should will can may when where which order orders'.split())
SYSTEM_HINT = re.compile(r'^(system|the system)\b|\b(flagged|stored|generated|validated|appended|mapped|sent|produced|'
                         r'calculated|checked|grouped|recorded)\b', re.I)


def words(t):
    return {w for w in re.findall(r'[a-z]{3,}', str(t).lower()) if w not in STOP}


def fams(text):
    return {x[:6] for x in re.findall(r'FR-\d{3}', str(text))}


def lane_id(name, used):
    base = re.sub(r'[^a-z]', '', name.lower())[:3] or 'act'
    lid, k = base, 1
    while lid in used: k += 1; lid = f'{base}{k}'
    used.add(lid)
    return lid


def short(name, n=28):
    name = re.sub(r'\s*\(.*?\)', '', name).strip()
    return name if len(name) <= n else name[:n].rsplit(' ', 1)[0]


def ia_screens(m, actor_id):
    out = []
    for v in m.visuals('ia'):
        if actor_id not in (v.get('roles') or [v.get('role')]): continue
        for g in (v.get('spec') or {}).get('groups', []):
            for sc in g.get('screens', []):
                out.append((sc['name'], words(' '.join(sc.get('functions', []))), fams(' '.join(sc.get('frd', []))), words(sc['name'])))
    return out


def scaffold(m, wid):
    w = m.item('workflows', wid)
    st = m.d['structure']
    actors = {a['id']: a for a in st.get('actors', [])}
    login = {a['id'] for a in m.login_actors()}
    used, lanes, by_actor = set(), [], {}
    for a in w.get('actors', []):
        if a in actors and a in login:
            lid = lane_id(actors[a]['name'], used)
            lanes.append([lid, short(actors[a]['name']), 'actor']); by_actor[a] = lid
    sys_label = st.get('engine_label') or short(re.split(r'[(]', m.meta.get('system') or 'System')[0]) or 'System'
    lanes.append(['sys', sys_label, 'engine']); lanes.append(['d', 'Data and systems', 'data'])
    first = lanes[0][0] if by_actor else 'sys'
    wf_fams = fams(' '.join(w.get('fr_ids', [])))
    reqs = []
    for x in w.get('fr_ids', []):
        try: reqs.append((x, words(m.requirement(x)[1]['text'])))
        except KeyError: pass

    def pick_lane(step):
        if SYSTEM_HINT.search(step): return 'sys', 'auto'
        lw = words(step)
        for a, lid in by_actor.items():
            if words(actors[a]['name']) & lw: return lid, 'human'
        return first, ('human' if first != 'sys' else 'auto')

    def refs_for(step, lid):
        out = []
        actor = next((a for a, l in by_actor.items() if l == lid), None)
        if actor:
            sw = words(step)          # screen name counts most, then shared requirement families, then its functions
            cands = [(len(nw & sw) * 4 + min(len(f & wf_fams), 1) * 2 + len(ws & sw), n) for n, ws, f, nw in ia_screens(m, actor)]
            cands = [c for c in cands if c[0] > 0]
            if cands: out.append(max(cands)[1])
        if reqs:
            best = max(reqs, key=lambda r: len(r[1] & words(step)))
            if best[1] & words(step): out.append(best[0])
        return ' · '.join(out)

    rows = [[first, 'start', (w.get('trigger') or w['title'])[:120], '', None, None, None]]
    path = w.get('main_path', [])
    for i, step in enumerate(path):
        lid, kind = pick_lane(step)
        if i == len(path) - 1: kind = 'end'
        rows.append([lid, kind, step[:120], refs_for(step, lid), None, None, None])
    notes = ['Draft from the main path - shorten texts, add decisions (no_to), back-jumps (goto) and data steps.']
    if not by_actor: notes.append('No actor of this workflow signs in: all steps are on the system lane.')
    missing = [r for r in rows[1:] if r[0] != 'sys' and not r[3]]
    if missing: notes.append(f'{len(missing)} human step(s) without an IA screen - check the IA covers them.')
    return {'workflow': wid, 'title': w['title'], 'lanes': lanes, 'rows': rows, 'notes': notes}


def apply(m, items, session=None):
    for it in items:
        rows = [tuple(r) for r in it['rows']]
        m.set_swimlane(it['workflow'], it['lanes'], rows, session=session, reason=it.get('reason', 'Swimlane drawn from the main path, naming the IA screens.'))
        print(f"{it['workflow']}: {len(rows)} steps, {len(it['lanes'])} lanes")


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['scaffold', 'apply']); ap.add_argument('master'); ap.add_argument('args', nargs='+')
    ap.add_argument('--out'); ap.add_argument('--session')
    a = ap.parse_args()
    m = Master.load(a.master)
    if a.cmd == 'scaffold':
        ids = [w['id'] for w in m.d['structure']['workflows']] if a.args == ['all'] else a.args
        res = [scaffold(m, x) for x in ids]
        s = json.dumps(res, indent=1, ensure_ascii=False)
        if a.out: open(a.out, 'w', encoding='utf-8').write(s); print(f'{len(res)} draft swimlane(s) written to {a.out}')
        else: print(s)
    else:
        apply(m, json.load(open(a.args[0], encoding='utf-8')), a.session)
        m.save()
