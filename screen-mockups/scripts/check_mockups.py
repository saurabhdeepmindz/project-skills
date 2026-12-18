"""
check_mockups.py - checks the wireframes of a project file (screen-mockups skill).

    python3 check_mockups.py <project.json> [<site>/wireframes]

Problems: a wireframe naming an IA screen, actor, requirement or open issue that does not exist; a customer query
pointing at no wireframe; a click-through (spec.flows) to an unknown screen; with the output folder, a drawn screen
whose page is missing. Warnings: IA screens with no wireframe. Exit code 1 when there are problems.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from project import Project
import render_mockups as rw


def check(m, out=None):
    """v1.14: wireframes map to real IA screens, actors, FRs; customer queries point at a wireframe; warnings for IA
    screens without a wireframe and for a drawn screen whose callouts cite unknown references."""
    st = m.structure()
    wfs = st.get('wireframes', [])
    if not wfs: return [], []
    problems, warnings = [], []
    actors = {a['id'] for a in st.get('actors', [])}
    frs = {r['id'] for s in m.sections() for r in s.get('requirements', [])} | {f for s in m.sections() for f in s.get('fr_ids', [])}
    ois = {o['id'] for o in m.open_issues()}
    ia = {(v['id'], sc['name'].lower()) for v in rw.ia_visuals(m) for _, sc in rw.ia_screens(v)}
    vids = {v['id'] for v in rw.ia_visuals(m)}
    pages = set()
    for w in wfs:
        tag = f"wireframe {w['id']}"
        if w['page'] in pages: problems.append(f"{tag} page {w['page']} used twice")
        pages.add(w['page'])
        for vid, name in w.get('ia', []):
            if name.startswith('#'):
                if vid != '*' and vid not in vids: problems.append(f"{tag} names unknown IA {vid}")
            elif (vid, name.lower()) not in ia and not (vid == '*' and any(n == name.lower() for _, n in ia)):
                problems.append(f"{tag} covers '{name}', not a screen of IA {vid}")
        for a in w.get('access', {}):
            if a not in actors: problems.append(f"{tag} gives access to unknown actor {a}")
        for f in w.get('fr_ids', []):
            if f not in frs: problems.append(f"{tag} cites unknown {f}")
        for it in (w.get('spec') or {}).get('items', []):
            for tok in re.findall(r'FR-\d{3}(?:\.\d+)?|OI-\d{3}', str(it.get('ref', '')) + ' ' + str((it.get('query') or {}).get('ref', ''))):
                if tok not in frs and tok not in ois: problems.append(f"{tag} callout {it.get('n')} cites unknown {tok}")
        if w.get('kind') == 'screen' and not w.get('ia'): warnings.append(f"{tag} covers no IA screen")
    ids = [w['id'] for w in wfs]
    for q in st.get('customer_queries', []):
        if q.get('wf') not in ids: problems.append(f"customer query {q['id']} names unknown wireframe {q.get('wf')}")
        if q.get('oi') and q['oi'] not in ois: problems.append(f"customer query {q['id']} cites unknown {q['oi']}")
    for v in rw.ia_visuals(m):
        for g, sc in rw.ia_screens(v):
            if not rw.wireframe_for(m, v['id'], sc['name']): warnings.append(f"IA {v['id']} screen '{sc['name']}' has no wireframe")
    for w in wfs:
        for f in (w.get('spec') or {}).get('flows', []):
            if f.get('to') and f['to'] not in ids: problems.append(f"wireframe {w['id']} click-through '{f.get('action')}' opens unknown {f['to']}")
    vids = {v['id']: v for v in rw.ia_visuals(m)}
    for w in wfs:
        if w.get('kind') != 'gap': continue
        tr = (w.get('spec') or {}).get('tracker')
        af = list(w.get('after', []))
        if not af or af[0] not in vids: problems.append(f"missing screen {w['id']} names no IA set (after: [visual, menu group])")
        elif af[1] not in [g['name'] for g in (vids[af[0]].get('spec') or {}).get('groups', [])]: problems.append(f"missing screen {w['id']} names unknown menu group '{af[1]}'")
        if tr is None: warnings.append(f"missing screen {w['id']} has no tracker entry (spec.tracker)")
        elif not tr.get('description'): problems.append(f"missing screen {w['id']} has no description")
        for tok in re.findall(r'WF-\d{2,}', str((tr or {}).get('opened_from', ''))):
            if tok not in ids: problems.append(f"missing screen {w['id']} is opened from unknown {tok}")
    qwf = {q.get('wf') for q in st.get('customer_queries', [])}
    for w in wfs:                                   # 1.3: a page that shows another screen; a drawn missing screen stays a proposal
        ru = rw.reuse_of(w)
        if ru and ru.get('screen') not in ids: problems.append(f"wireframe {w['id']} reuses unknown screen {ru.get('screen')}")
        if ru and ru.get('screen') == w['id']: problems.append(f"wireframe {w['id']} reuses itself")
        if w.get('kind') == 'gap' and (ru or (out and os.path.exists(os.path.join(out, 'kit', 'screens', w['id'] + '.jsx')))) and w['id'] not in qwf:
            problems.append(f"missing screen {w['id']} is drawn as a proposal but has no customer query to confirm it")
    if out:
        src = os.path.join(out, 'kit')
        for w in wfs:
            if not os.path.exists(os.path.join(out, w['page'])): problems.append(f"wireframe {w['id']} page {w['page']} not rendered")
    return problems, warnings


if __name__ == '__main__':
    m = Project.load(sys.argv[1])
    p, w = check(m, sys.argv[2] if len(sys.argv) > 2 else None)
    for x in w: print('  warning:', x)
    for x in p: print('  PROBLEM:', x)
    print(f"MOCKUPS: {len(m.wireframes())} wireframes, {len(m.structure()['customer_queries'])} customer inputs - {len(p)} problems, {len(w)} warnings")
    sys.exit(1 if p else 0)
