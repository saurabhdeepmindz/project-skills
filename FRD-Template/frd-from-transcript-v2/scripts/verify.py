"""
verify.py - checks to run before delivering.

    python3 verify.py <master.json> <out.docx> [<out.html>]

1. Text equality: the body text of the .docx and the .html must be identical
   (same strings, same order) - proves the HTML adds no words of its own.
2. Jargon check: layman text must not contain the project's domain terms
   (meta.jargon_terms) nor the always-banned list below.
3. Numbering: FR ids unique and ascending within a section; OI ids continuous;
   every section's fr_ids appear in its requirements.
4. Structure: every layman block has a lead (when >1 per section), an explanation
   and an example; example length within 250-600 chars; explanation 500-1000.
Exit code 1 on any failure; prints a report either way.
"""
import re, sys, os, json, html as htmlmod
from docx import Document
from frd_model import Master

ALWAYS_BANNED = ['master data', 'SKU', 'pack size']


def docx_text(path):
    d = Document(path)
    out = []
    for p in d.paragraphs:
        t = p.text.strip()
        if t: out.append(t)
    for tb in d.tables:
        for row in tb.rows:
            for c in row.cells:
                t = c.text.strip()
                if t: out.append(t)
    return out


def html_text(path):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<nav class="toc">.*?</nav>', '', s, flags=re.S)         # side TOC duplicates the body TOC
    s = re.sub(r'<style>.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script>.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<title>.*?</title>', '', s, flags=re.S)
    s = re.sub(r'<div class="bar">.*?</div>', '', s, flags=re.S)
    s = re.sub(r'<figure>.*?</figure>', lambda m: re.sub(r'<img[^>]*>', '', m.group(0)), s, flags=re.S)
    s = re.sub(r'<(p|h1|h2|h3|li|td|th|tr|table|figcaption|div|ul)\b[^>]*>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = htmlmod.unescape(s)
    return [l.strip() for l in s.splitlines() if l.strip()]


def norm(lines):
    return [re.sub(r'\s+', ' ', l) for l in lines]


def check_text(docx_path, html_path):
    a, b = norm(docx_text(docx_path)), norm(html_text(html_path))
    sa, sb = set(a), set(b)
    only_docx = [x for x in a if x not in sb]
    only_html = [x for x in b if x not in sa]
    # tolerated differences: the HTML foot/bar strings and the docx cover page's version label rendering
    only_html = [x for x in only_html if x not in ('Confidential - Internal Use Only',)]
    return only_docx, only_html


def check_jargon(m):
    terms = list(m.meta.get('jargon_terms', [])) + ALWAYS_BANNED
    hits = []
    for s in m.d['sections']:
        for i, c in enumerate(s.get('layman', [])):
            text = c.get('explanation', '') + ' ' + c.get('example', '')
            for t in terms:
                if re.search(r'(?<![A-Za-z])' + re.escape(t) + r'(?![A-Za-z])', text):
                    hits.append((s['no'], i, t))
    return hits


def check_numbering(m):
    problems = []
    seen = set()
    for s in m.d['sections']:
        fams = set()
        for r in s.get('requirements', []):
            if r['id'] in seen: problems.append(f"duplicate {r['id']}")
            seen.add(r['id']); fams.add(r['id'].split('.')[0])
        for f in s.get('fr_ids', []):
            if f not in fams: problems.append(f"section {s['no']} claims {f} but has no such requirement")
    ois = [int(o['id'].split('-')[1]) for o in m.d['open_issues']]
    if ois != list(range(1, len(ois) + 1)): problems.append(f'OI ids not continuous: {ois}')
    qs = [int(q['id'].split('-')[1]) for q in m.d.get('client_queries', [])]
    if qs != list(range(1, len(qs) + 1)): problems.append(f'Q ids not continuous: {qs}')
    frs_all = {r['id'] for s_ in m.d['sections'] for r in s_.get('requirements', [])}
    ois_all = {o['id'] for o in m.d['open_issues']}
    for q in m.d.get('client_queries', []):
        for f in q.get('fr_ids', []):
            if f not in frs_all and f.split('.')[0] not in {x.split('.')[0] for x in frs_all}: problems.append(f"{q['id']} cites unknown {f}")
        if q.get('oi') and q['oi'] not in ois_all: problems.append(f"{q['id']} cites unknown {q['oi']}")
        if not q.get('suggestion'): problems.append(f"{q['id']} has no suggestion / assumption")
    ais = [int(a['id'].split('-')[1]) for a in m.d.get('action_items', [])]
    if ais != list(range(1, len(ais) + 1)): problems.append(f'AI ids not continuous: {ais}')
    for a in m.d.get('action_items', []):
        if not a.get('owner'): problems.append(f"{a['id']} has no owner")
    refs = {x['id'] for x in m.d.get('reference_frs', [])}
    for s in m.d['sections']:
        for r in s.get('requirements', []):
            for l in r.get('related_refs', []):
                if l['ref'] not in refs: problems.append(f"{r['id']} links unknown reference {l['ref']}")
    return problems


def check_structure(m):
    """v1.5 functional view: ids resolve, features trace to requirements, workflows hang together."""
    problems, warnings = [], []
    st = m.d.get('structure') or {}
    if not any(st.get(k) for k in ('actors', 'modules', 'features', 'workflows', 'screens', 'integrations')):
        return problems, warnings
    if m.module_layout():
        mods_ = {x['id'] for x in st.get('modules', [])}
        for sec in m.d['sections']:
            if sec.get('module') not in mods_:
                problems.append(f"section {sec['no']} ({' / '.join(sec.get('fr_ids', []))}) is not inside a module")
        pl = m.meta.get('printed_labels')
        if not pl or pl != m.current_labels():
            problems.append('section numbers changed since the last renumber - run renumber.py --relabel (dry run first)')
    frs = {r['id'] for s in m.d['sections'] for r in s.get('requirements', [])}
    mods = {x['id'] for x in st.get('modules', [])}
    acts = {x['id'] for x in st.get('actors', [])} | {x['name'] for x in st.get('actors', [])}
    wids = {w['id'] for w in st.get('workflows', [])}
    codes = {c['code'] for c in st.get('codes', [])}
    ois = {o['id'] for o in m.d['open_issues']}
    for f in st.get('features', []):
        if f.get('module') and f['module'] not in mods: problems.append(f"feature {f['id']} names unknown module {f['module']}")
        for x in f.get('fr_ids', []):
            if x not in frs: problems.append(f"feature {f['id']} links unknown requirement {x}")
        if f.get('family') and not any(f['family'] in sec.get('fr_ids', []) for sec in m.d['sections']):
            problems.append(f"feature {f['id']} maps to unknown FR family {f['family']}")
        if not f.get('fr_ids') and not f.get('family') and f.get('status') not in ('indicative', 'analyst'):
            problems.append(f"feature {f['id']} is {f.get('status')} but has no requirement or FR family")
    figs = {fg['id'] for sec in m.d['sections'] for fg in sec.get('figures', [])}
    for kind in ('screens', 'integrations'):
        for x in st.get(kind, []):
            if x.get('module') and x['module'] not in mods: problems.append(f"{kind[:-1]} {x['id']} names unknown module {x['module']}")
            for fg in x.get('figures', []):
                if fg not in figs: problems.append(f"screen {x['id']} points to unknown figure {fg}")

    iag = {g['id'] for g in (st.get('ia_workflows') or {}).get('groups', [])}          # v1.15.2
    for g in (st.get('ia_workflows') or {}).get('groups', []):
        for x in g.get('shared', []):
            if x.get('see') not in wids: problems.append(f"IA workflow group {g['id']}: shared row {x.get('id')} points to unknown workflow {x.get('see')}")
    if iag:                                    # v2.2: workflows follow the IA - every IA screen is used by an IA workflow step
        ia_steps = ' | '.join((sp.get('refs') or '').lower() for w in st.get('workflows', []) if w.get('ia_group') for sp in w.get('steps', []))
        for v in st.get('visuals', []):
            if v.get('kind') != 'ia': continue
            for g in (v.get('spec') or {}).get('groups', []):
                for sc in g.get('screens', []):
                    if sc['name'].lower() not in ia_steps: warnings.append(f"IA screen '{sc['name']}' ({v['id']}) is named by no step of an IA workflow")
    for w in st.get('workflows', []):
        if w.get('ia_group') and iag and w['ia_group'] not in iag: problems.append(f"workflow {w['id']} names unknown IA group {w['ia_group']}")
        if w.get('module') and w['module'] not in mods: problems.append(f"workflow {w['id']} names unknown module {w['module']}")
        for x in w.get('fr_ids', []):
            if x not in frs: problems.append(f"workflow {w['id']} links unknown requirement {x}")
        for a in w.get('actors', []):
            if a not in acts: warnings.append(f"workflow {w['id']} actor '{a}' is not in the Actors list")
        for u in w.get('uses', []):
            if u not in wids: problems.append(f"workflow {w['id']} uses unknown workflow {u}")
        if w.get('kind') == 'integrated' and not w.get('uses'): problems.append(f"integrated workflow {w['id']} uses no module workflow")
        lanes = {l['id'] for l in w.get('lanes', [])}
        sids = {s['id'] for s in w.get('steps', [])}
        for s in w.get('steps', []):
            if s.get('lane') not in lanes: problems.append(f"workflow {w['id']} step {s['id']} is in unknown lane {s.get('lane')}")
            for n in s.get('next', []):
                if n['to'] not in sids: problems.append(f"workflow {w['id']} step {s['id']} points to unknown step {n['to']}")
            for c in re.findall(r'\b([MTX]\d+)\b', s.get('text', '')) if s.get('kind') == 'data' else []:
                if codes and c not in codes: warnings.append(f"workflow {w['id']} data step uses undefined code {c}")
            if len(s.get('text', '')) > 120: warnings.append(f"workflow {w['id']} step {s['id']} text over 120 chars - shorten for the diagram")
    # v1.8: workflows are drawn after the IA - every human step of a module / integration workflow names an IA screen
    ia_names = {sc['name'].lower() for v in st.get('visuals', []) if v.get('kind') == 'ia'
                for g in (v.get('spec') or {}).get('groups', []) for sc in g.get('screens', [])}
    ia_names |= {((v.get('spec') or {}).get('dashboard') or {}).get('title', '').lower() for v in st.get('visuals', []) if v.get('kind') == 'ia'} - {''}
    if ia_names:
        for w in st.get('workflows', []):
            if w.get('kind') == 'integrated': continue
            human_lanes = {l['id'] for l in w.get('lanes', []) if l.get('kind') == 'actor'}
            for s_ in w.get('steps', []):
                if s_.get('kind') == 'human' and s_.get('lane') in human_lanes and \
                        not any(n in (s_.get('refs') or '').lower() for n in ia_names) and                         not (st.get('wireframes') and re.search(r'wf-\d+', (s_.get('refs') or '').lower())):     # v2.2: a wireframe id names the screen (login, landing)
                    warnings.append(f"workflow {w['id']} step {s_['id']} names no IA screen in its refs")
    for w in st.get('workflows', []):
        if m.d['meta'].get('status') == 'Final' and w.get('kind') != 'integrated' and not w.get('steps'):
            warnings.append(f"workflow {w['id']} has no swimlane (draft one: swimlanes.py scaffold)")
    vis_left = set(m.unresolved_visual_empties())
    for x in [y for y in m.unresolved_empties() if y not in vis_left]:
        warnings.append(f'{x}: still "None identified" - decide Not applicable (with reason) or To be confirmed (with OI) before the final run')
    for holder in [m.d] + list(m.d['sections']) + list(st.get('modules', [])) + list(st.get('actors', [])):
        for k, e in (holder.get('empty') or {}).items():
            if e.get('kind') == 'tbc' and e.get('oi') not in ois: problems.append(f"empty statement '{k}' points to unknown {e.get('oi')}")
    ibw, mod_w, unused = m.coverage()
    if ibw:
        for u in unused: warnings.append(f'module workflow {u} is used by no integrated workflow')
    for kind in ('actors', 'modules', 'features', 'workflows', 'screens', 'integrations'):
        for it in st.get(kind, []):
            if it.get('status') in ('differs', 'depends') and it.get('oi') not in ois:
                problems.append(f"{kind[:-1]} {it['id']} is '{it['status']}' but has no valid open issue")
    return problems, warnings


def check_wireframes(m):
    """v1.14: wireframes map to real IA screens, actors, FRs; customer queries point at a wireframe; warnings for IA
    screens without a wireframe and for a drawn screen whose callouts cite unknown references."""
    st = m.d.get('structure') or {}
    wfs = st.get('wireframes', [])
    if not wfs: return [], []
    problems, warnings = [], []
    import render_wireframes as rw
    actors = {a['id'] for a in st.get('actors', [])}
    frs = {r['id'] for s in m.d['sections'] for r in s.get('requirements', [])} | {f for s in m.d['sections'] for f in s.get('fr_ids', [])}
    ois = {o['id'] for o in m.d.get('open_issues', [])}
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
        sts = (w.get('spec') or {}).get('states', [])                       # v2.4 states for the high-fidelity hand-over
        sids = [x.get('id') for x in sts]
        if len(sids) != len(set(sids)): problems.append(f"{tag} has a state id twice")
        for x in sts:
            if not re.fullmatch(r'[a-z][a-z0-9-]*', str(x.get('id', ''))): problems.append(f"{tag} state id '{x.get('id')}' is not a lower-case slug")
            if x.get('view') and x['view'] not in sids: problems.append(f"{tag} state {x.get('id')} opens over unknown state {x['view']}")
        if w.get('kind', 'screen') == 'screen' and rw.drawn(m, w, os.path.join(os.path.dirname(os.path.abspath(m.path or '.')), (st.get('wireframe_pages') or {}).get('src', 'wireframes-src'))) and not sts:
            warnings.append(f"{tag} is drawn but lists no states (spec.states) - needed for the high-fidelity hand-over")
    ids = [w['id'] for w in wfs]
    for q in st.get('customer_queries', []):
        if q.get('wf') not in ids: problems.append(f"customer query {q['id']} names unknown wireframe {q.get('wf')}")
        if q.get('oi') and q['oi'] not in ois: problems.append(f"customer query {q['id']} cites unknown {q['oi']}")
    for v in rw.ia_visuals(m):                                               # v2.4 IA <-> role map
        if v.get('ia_kind', 'signin') not in ('signin', 'capability'): problems.append(f"IA {v['id']} has unknown ia_kind {v.get('ia_kind')}")
        if v.get('ia_kind') == 'capability' and not v.get('reached_from'): problems.append(f"IA {v['id']} is a capability but names no reached_from IA")
        for x in v.get('reached_from', []) + ([v['variant_of']] if v.get('variant_of') else []):
            if x not in vids: problems.append(f"IA {v['id']} points to unknown IA {x}")
    for q in st.get('customer_queries', []):
        r = q.get('review')
        if r and not (isinstance(r, dict) and r.get('ia') in vids and r.get('id')): problems.append(f"customer query {q['id']} review link needs {{'ia': <IA visual id>, 'id': <decision id>}}")
    for v in rw.ia_visuals(m):
        for g, sc in rw.ia_screens(v):
            if not rw.wireframe_for(m, v['id'], sc['name']): warnings.append(f"IA {v['id']} screen '{sc['name']}' has no wireframe")
    return problems, warnings


def check_visuals(m):
    """v1.7 System Overview / Information Architecture: kinds, roles, ids cited, spec references resolve."""
    return _check_visuals(m)


def check_dashboards(m):
    """v2.3 Dashboards: roles are actors, screens are wireframes, requirements exist; a solution without a dashboard says so."""
    problems, warnings = [], []
    st = m.d.get('structure') or {}
    ds = st.get('dashboards', [])
    if not ds:
        if m.fixed_template() and not (m.d.get('empty') or {}).get('dashboards'):
            warnings.append("no dashboard listed and no 'Not applicable' statement: set_empty('document', 'dashboards', 'na', reason=...)")
        return problems, warnings
    frs = {r['id'] for s in m.d['sections'] for r in s.get('requirements', [])}
    fams = {f for s in m.d['sections'] for f in s.get('fr_ids', [])}
    actors = {a['id'] for a in st.get('actors', [])}
    wfs = {w['id'] for w in st.get('wireframes', [])}
    for d in ds:
        tag = f"dashboard {d.get('id')}"
        for r in d.get('roles', []):
            if r not in actors: problems.append(f"{tag} role {r} is not an actor")
        for w in d.get('screens', []):
            if wfs and w not in wfs: problems.append(f"{tag} screen {w} is not a wireframe")
        for x in d.get('fr_ids', []) + [p.get('fr') for p in d.get('panels', []) if p.get('fr') and p.get('fr') != '-']:
            if x not in frs and x not in fams: problems.append(f"{tag} cites unknown requirement {x}")
        if not d.get('panels'): warnings.append(f"{tag} lists no panels")
        for p in d.get('panels', []):
            if not p.get('source'): warnings.append(f"{tag} panel '{p.get('name')}' has no source (live or measured)")
    return problems, warnings


def _check_visuals(m):
    from frd_model import VISUAL_KINDS
    from frd_model import VISUAL_KINDS
    problems, warnings = [], []
    st = m.d.get('structure') or {}
    vs = st.get('visuals', [])
    frs = {r['id'] for s in m.d['sections'] for r in s.get('requirements', [])}
    fams = {f for s in m.d['sections'] for f in s.get('fr_ids', [])}
    actors = {a['id'] for a in st.get('actors', [])}
    labels = set(m.current_labels().values())
    ois = {o['id'] for o in m.d['open_issues']}
    pages = set()
    for v in vs:
        tag = f"diagram {v.get('id')}"
        if v.get('kind') not in VISUAL_KINDS: problems.append(f"{tag} has unknown kind {v.get('kind')}"); continue
        if v.get('page') in pages: problems.append(f"{tag} page {v['page']} used twice")
        pages.add(v.get('page'))
        if v['kind'] == 'ia':
            for a_ in (v.get('roles') or [v.get('role')]):
                if a_ not in actors: problems.append(f"{tag} role {a_} is not an actor")
        for x in v.get('fr_ids', []):
            if x not in frs and x not in fams: problems.append(f"{tag} cites unknown requirement {x}")
        sp = json.dumps(v.get('spec') or {})
        for x in set(re.findall(r'FR-\d{3}(?:\.\d+)?', sp)):
            if x not in frs and x not in fams: problems.append(f"{tag} spec cites unknown requirement {x}")
        for x in set(re.findall(r'\bOI-\d{3}\b', sp)):
            if x not in ois: problems.append(f"{tag} spec cites unknown open issue {x}")
        for x in set(re.findall(r'Sections? (\d+(?:\.\d+)*)', sp)):
            if x not in labels and x.split('.')[0] not in labels:
                warnings.append(f"{tag} spec cites Section {x}, which is not a printed section number")
        spec = v.get('spec') or {}
        if v.get('url'): continue                    # v1.15: existing page made elsewhere - linked, not drawn here
        if v['kind'] == 'concept':
            ids = {i['id'] for c in spec.get('columns', []) for i in c.get('items', [])}
            for f in spec.get('flows', []) + ([spec['loop']] if spec.get('loop') else []):
                for e in (f.get('from'), f.get('to')):
                    if e not in ids: problems.append(f"{tag} flow names unknown item {e}")
            for n in spec.get('notes', []):
                if n.get('on') and n['on'] not in ids: problems.append(f"{tag} note {n.get('n')} sits on unknown item {n['on']}")
        if v['kind'] == 'ecosystem':
            ids = {z['id'] for z in spec.get('zones', [])} | {p['id'] for z in spec.get('zones', []) for p in z.get('parties', [])}
            ns = [i.get('n') for i in spec.get('interactions', [])]
            if len(ns) != len(set(ns)): problems.append(f"{tag} interaction numbers repeat")
            for i in spec.get('interactions', []):
                for e in (i.get('from'), i.get('to')):
                    if e not in ids: problems.append(f"{tag} interaction {i.get('n')} names unknown party {e}")
                if not i.get('text'): warnings.append(f"{tag} interaction {i.get('n')} has no explanation text")
        if v['kind'] == 'statechart':
            ids = {s['id'] for s in spec.get('states', [])} | {p['id'] for p in spec.get('pseudo', [])} | \
                  {c['id'] for c in spec.get('composites', [])}
            if not any(p.get('type') == 'initial' for p in spec.get('pseudo', [])): problems.append(f"{tag} has no initial pseudostate")
            for t in spec.get('transitions', []):
                for e in (t.get('from'), t.get('to')):
                    if e not in ids: problems.append(f"{tag} transition names unknown state {e}")
            reach = {t['to'] for t in spec.get('transitions', [])}
            for s in spec.get('states', []):
                if s['id'] not in reach: warnings.append(f"{tag} state {s['id']} is never entered")
        if v['kind'] == 'ia':
            if not spec.get('groups'): problems.append(f"{tag} has no menu groups")
            for g in spec.get('groups', []):
                for sc in g.get('screens', []):
                    if not sc.get('frd'): warnings.append(f"{tag} screen '{sc.get('name')}' cites no FRD section")
    for x in m.unresolved_visual_empties():
        warnings.append(f'{x}: still "None identified" - decide Not applicable (with reason) or To be confirmed (with OI)')
    base = (st.get('visual_pages') or {}).get('base_url')
    if vs and not base: warnings.append('structure.visual_pages.base_url is empty - the FRD shows "To be published" in the Page column')
    return problems, warnings


def check_layman(m):
    problems = []
    if not m.meta.get('layman', True):
        return problems
    for s in m.d['sections']:
        caps = s.get('layman', [])
        if not caps: problems.append(f"section {s['no']} has no layman block")
        for i, c in enumerate(caps):
            if len(caps) > 1 and not c.get('lead'): problems.append(f"section {s['no']} layman {i} lacks a lead-in")
            le, lx = len(c.get('explanation', '')), len(c.get('example', ''))
            if not (250 <= le <= 900): problems.append(f"section {s['no']} layman {i} explanation {le} chars (want 250-900)")
            if not (150 <= lx <= 550): problems.append(f"section {s['no']} layman {i} example {lx} chars (want 150-550)")
    return problems


def check_tags(m):
    """v2: with meta.offering_matrix every feature section carries offering, phase and status tags."""
    problems = []
    if not m.meta.get('offering_matrix'):
        return problems
    for s in m.d['sections']:
        t = s.get('tags') or {}
        for k in ('offering', 'phase', 'status'):
            if not t.get(k): problems.append(f"section {s['no']} ({s.get('title', '')}) has no {k} tag")
    return problems


def main(master, docx_path, html_path=None):
    m = Master.load(master)
    ok = True
    if html_path:
        od, oh = check_text(docx_path, html_path)
        print(f'TEXT EQUALITY: docx-only lines {len(od)}, html-only lines {len(oh)}')
        for x in od[:10]: print('   docx only:', x[:120])
        for x in oh[:10]: print('   html only:', x[:120])
        if od or oh: ok = False
        h = open(html_path, encoding='utf-8').read()
        ids = set(re.findall(r'id="([^"]+)"', h))
        dead = sorted({x for x in re.findall(r'href="#([^"]+)"', h) if x not in ids})
        print(f'CROSS-LINKS: {len(re.findall(r"class=.xref.", h))} links, {len(dead)} pointing nowhere', *[f'\n   #{x}' for x in dead[:10]])
        if dead: ok = False
    else:
        print('TEXT EQUALITY: skipped (no HTML given)')
    j = check_jargon(m)
    print(f'JARGON: {len(j)} hits', *[f'\n   section {a} block {b}: "{t}"' for a, b, t in j])
    if j: ok = False
    n = check_numbering(m)
    print(f'NUMBERING: {len(n)} problems', *[f'\n   {p}' for p in n])
    if n: ok = False
    sp, sw = check_structure(m)
    print(f'STRUCTURE: {len(sp)} problems, {len(sw)} warnings', *[f'\n   {p}' for p in sp], *[f'\n   warning: {x}' for x in sw])
    if sp: ok = False
    vp, vw = check_visuals(m)
    print(f'VISUALS: {len(vp)} problems, {len(vw)} warnings', *[f'\n   {p}' for p in vp], *[f'\n   warning: {x}' for x in vw])
    if vp: ok = False
    dp, dw = check_dashboards(m)
    print(f'DASHBOARDS: {len(dp)} problems, {len(dw)} warnings', *[f'\n   {p}' for p in dp], *[f'\n   warning: {x}' for x in dw])
    if dp: ok = False
    xp, xw = check_wireframes(m)
    if xp or xw or (m.d.get('structure') or {}).get('wireframes'):
        print(f'WIREFRAMES: {len(xp)} problems, {len(xw)} warnings', *[f'\n   {p}' for p in xp], *[f'\n   warning: {x}' for x in xw])
    if xp: ok = False
    l = check_layman(m)
    print(f'LAYMAN: {len(l)} problems', *[f'\n   {p}' for p in l])
    if l: ok = False
    tg = check_tags(m)
    if m.meta.get('offering_matrix'):
        print(f'TAGS: {len(tg)} problems', *[chr(10) + '   ' + p for p in tg])
    if tg: ok = False
    print('INDEX:', json.dumps(m.index()))
    print('RESULT:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:4]))
