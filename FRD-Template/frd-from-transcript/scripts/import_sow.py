"""
import_sow.py - read actors, modules, features and workflows from a SOW (or any structured
document) into a REVIEW file; after the user approves, apply it to the master.

Step 1 - extract (writes <out>.review.json, never touches the master):

    python3 import_sow.py extract <sow.docx> --doc-id SOW --title "Client SOW v0.33" --out sow \
        --map "actors=12.3 modules=4.3 features=10.2:M2,11.2:M3 workflows=10.3:M2,11.3:M3,12.1 integrated=12.2"

    --map  kind=section[:module],...   kinds: actors, modules, features, screens, integrations,
           workflows (use case), integration (integration workflows), integrated (business workflows)
           A ':M3' suffix assigns every feature / workflow found in that section to module M3.
           Sections are matched against Heading-styled paragraphs that start with the number
           ("11.3 Workflows [UPDATED]"); the section runs to the next heading of the same or higher level.

Step 2 - review: show the user the counts and every item (the plan). Edit the review JSON by hand
for anything the tables did not carry (prose sections, companion HTML workflow pages: extract those
yourself into the same shape). Items in "unparsed" are text the script could not classify.

Step 3 - apply (after approval):

    python3 import_sow.py apply <master.json> sow.review.json

Every imported item gets status "indicative" and source_ref "<doc-id> §<section>"; a meeting later
confirms it (confirm_item), changes it (mark_differs -> Appendix D, possible Change Request) or the
analyst marks it assumed. The source document is recorded in reference_docs with kind "sow".
"""
import sys, re, json, argparse
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from frd_model import Master

KEYS = {
    'id':    ('#', 'id', 'ref', 'ref.', 'no', 'no.', 'feature id', 'workflow id', 'sr', 'sr.'),
    'name':  ('feature', 'workflow', 'actor', 'module', 'capability', 'name', 'integrated workflow', 'role', 'user', 'title',
              'screen', 'screen name', 'system', 'integration', 'interface', 'business workflow', 'integration workflow',
              'use-case workflow', 'use case workflow'),
    'text':  ('full description', 'description', 'steps', 'what we believe', 'behaviour', 'how the actor', 'notes',
              'scenario', 'purpose', 'summary', 'what it must do', 'details'),
    'actor': ('actor', 'actors', 'role', 'user'),
    'scope': ('scope', 'status', 'phase'),
    'direction': ('direction', 'flow'),
    'srcref': ('br reference', 'source', 'reference', 'ref (sow)'),
    'uses':  ('module workflows used', 'uses', 'workflows used'),
    'type':  ('type', 'kind'),
    'band':  ('band', 'layer', 'group'),
}


def style_name(p):
    try:
        return p.style.name if p.style is not None else ''
    except Exception:
        return ''


def blocks(doc):
    for el in doc.element.body.iterchildren():
        if el.tag.endswith('}p'): yield Paragraph(el, doc)
        elif el.tag.endswith('}tbl'): yield Table(el, doc)


def heading_no(p):
    if not style_name(p).lower().startswith('heading'): return None
    m = re.match(r'^\s*(\d+(?:\.\d+)*)\.?\s+\S', p.text)
    return m.group(1) if m else None


def sections(doc, wanted):
    """{section_no: [blocks...]} for the wanted section numbers."""
    out, cur, cur_lvl = {}, None, None
    for b in blocks(doc):
        if isinstance(b, Paragraph):
            no = heading_no(b)
            if no:
                lvl = no.count('.') + 1
                if cur and lvl <= cur_lvl: cur = None
                if no in wanted: cur, cur_lvl = no, lvl; out[no] = []; continue
        if cur: out[cur].append(b)
    return out


def col_indexes(headers):
    """Assign each role a column: exact header matches first, then prefix matches among columns still free."""
    hs = [h.strip().lower() for h in headers]
    idx, used = {}, set()
    for role in KEYS:
        for i, h in enumerate(hs):
            if i not in used and h in KEYS[role]: idx[role] = i; used.add(i); break
    for role in KEYS:
        if role in idx: continue
        for i, h in enumerate(hs):
            if i not in used and any(h.startswith(k) for k in KEYS[role] if len(k) > 3): idx[role] = i; used.add(i); break
    return {r: idx.get(r) for r in KEYS}


def cell_text(c):
    """Paragraphs (often bullets) in one cell become one line separated by '; '."""
    return '; '.join(p.text.strip() for p in c.paragraphs if p.text.strip())


def parse_table(t, kind):
    rows = t.rows
    if not rows: return [], []
    headers = [cell_text(c) for c in rows[0].cells]
    idx = col_indexes(headers)
    if kind in ('actors',) and idx['name'] is None: idx['name'] = idx['actor']
    if idx['name'] == idx['actor'] and kind != 'actors': idx['actor'] = None
    items, groups, group = [], [], None
    for r in rows[1:]:
        vals = [cell_text(c) for c in r.cells]
        if len(set(v for v in vals)) == 1 or (vals and vals[0] and all(not v for v in vals[1:])):
            group = vals[0]; groups.append(group); continue
        g = lambda role: vals[idx[role]].strip() if idx[role] is not None and idx[role] < len(vals) else ''
        it = {'source_id': g('id'), 'name': g('name'), 'text': g('text'), 'group': group,
              'actor': g('actor'), 'scope': g('scope'), 'srcref': g('srcref'), 'uses': g('uses'),
              'type': g('type'), 'band': g('band'), 'direction': g('direction'), 'columns': dict(zip(headers, vals))}
        if not (it['name'] or it['text']): continue
        items.append(it)
    return items, headers


def extract(a):
    doc = Document(a.sow)
    plan = {}
    for part in a.map.split():
        kind, secs = part.split('=', 1)
        for s in secs.split(','):
            no, _, mod = s.partition(':')
            plan.setdefault(no, []).append((kind, mod or None))
    found = sections(doc, set(plan))
    review = {'doc': {'id': a.doc_id, 'title': a.title, 'kind': 'sow', 'section_map': a.map, 'file': a.sow},
              'actors': [], 'modules': [], 'features': [], 'screens': [], 'integrations': [], 'workflows': [],
              'unparsed': [], 'missing_sections': []}
    for no, targets in plan.items():
        if no not in found:
            review['missing_sections'].append(no); continue
        for kind, mod in targets:
            label = None
            for b in found[no]:
                if isinstance(b, Paragraph):
                    m = re.match(r'^\s*((?:[A-Z]+)?\d+(?:\.\d+)+)\s*[—–-]\s*(.+)$', b.text.strip())
                    if m and len(b.text) < 160: label = b.text.strip()
                    continue
                items, headers = parse_table(b, 'actors' if kind == 'actors' else kind)
                if not items:
                    review['unparsed'].append({'section': no, 'headers': headers}); continue
                for it in items:
                    it['section'] = no; it['label'] = label
                    if kind in ('features', 'workflows', 'integrated', 'integration', 'screens', 'integrations'): it['module'] = mod
                    if kind in ('integrated', 'integration'): it['kind'] = kind
                    review['workflows' if kind in ('workflows', 'integrated', 'integration') else kind].append(it)
    out = a.out + '.review.json'
    json.dump(review, open(out, 'w'), ensure_ascii=False, indent=2)
    print(f"wrote {out}: " + ', '.join(f"{k} {len(review[k])}" for k in ('actors', 'modules', 'features', 'workflows')) +
          f"; unparsed tables {len(review['unparsed'])}; missing sections {review['missing_sections'] or 'none'}")


def _uniq(existing, want, prefix, n):
    cand = re.sub(r'\s+', '', want or '') or f'{prefix}{n}'
    base, k = cand, 2
    while cand in existing: cand = f'{base}-{k}'; k += 1
    existing.add(cand); return cand


def apply(a):
    m = Master.load(a.master)
    r = json.load(open(a.review))
    d = r['doc']
    docs = m.d.setdefault('reference_docs', [])
    if d['id'] not in [x['id'] for x in docs]:
        docs.append({'id': d['id'], 'title': d['title'], 'kind': 'sow', 'section_map': d.get('section_map', ''), 'note': ''})
    st = m.structure()
    ids = {k: {x['id'] for x in st[k]} for k in ('actors', 'modules', 'features', 'workflows', 'screens', 'integrations')}
    ref = lambda it: f"{d['id']} §{it['section']}"
    for i, it in enumerate(r['actors'], 1):
        m.add_item('actors', {'id': _uniq(ids['actors'], it.get('source_id'), 'A', i), 'name': it['name'],
                              'type': it.get('type', ''), 'notes': it.get('text', '')}, status='indicative', source_ref=ref(it))
    for i, it in enumerate(r['modules'], 1):
        m.add_item('modules', {'id': _uniq(ids['modules'], it.get('source_id'), 'M00', i), 'name': it['name'],
                               'band': it.get('band', ''), 'purpose': it.get('text', ''), 'scope': it.get('scope', '')},
                   status='indicative', source_ref=ref(it))
    for i, it in enumerate(r['features'], 1):
        m.add_item('features', {'id': _uniq(ids['features'], it.get('source_id'), 'F', i), 'module': it.get('module') or '',
                                'name': it['name'], 'text': it.get('text', ''), 'group': it.get('label') or it.get('group') or '',
                                'source_id': it.get('source_id', '')}, status='indicative', source_ref=ref(it))
    for i, it in enumerate(r.get('screens', []), 1):
        m.add_item('screens', {'id': _uniq(ids['screens'], it.get('source_id'), 'S', i), 'module': it.get('module') or '',
                               'name': it['name'], 'purpose': it.get('text', ''), 'source_id': it.get('source_id', '')},
                   status='indicative', source_ref=ref(it))
    for i, it in enumerate(r.get('integrations', []), 1):
        m.add_item('integrations', {'id': _uniq(ids['integrations'], it.get('source_id'), 'I', i), 'module': it.get('module') or '',
                                    'system': it['name'], 'direction': it.get('direction', ''), 'data': it.get('text', ''),
                                    'source_id': it.get('source_id', '')}, status='indicative', source_ref=ref(it))
    for i, it in enumerate(r['workflows'], 1):
        uses = re.findall(r'\b[A-Z]{1,3}\d+(?:\.\d+)?\b', it.get('uses', ''))
        m.add_item('workflows', {'id': _uniq(ids['workflows'], it.get('source_id'), 'W', i), 'kind': it.get('kind', 'module'),
                                 'module': it.get('module') or '', 'title': it['name'], 'description': it.get('text', ''),
                                 'actors': [x.strip() for x in re.split(r'[,·/]', it.get('actor', '')) if x.strip()],
                                 'scope': it.get('scope', ''), 'uses': uses, 'group': it.get('group') or ''},
                   status='indicative', source_ref=ref(it))
    m.save()
    print('applied:', {k: len(st[k]) for k in ('actors', 'modules', 'features', 'screens', 'integrations', 'workflows')})


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    e = sp.add_parser('extract'); e.add_argument('sow'); e.add_argument('--doc-id', required=True)
    e.add_argument('--title', required=True); e.add_argument('--out', required=True); e.add_argument('--map', required=True)
    p = sp.add_parser('apply'); p.add_argument('master'); p.add_argument('review')
    a = ap.parse_args()
    extract(a) if a.cmd == 'extract' else apply(a)
