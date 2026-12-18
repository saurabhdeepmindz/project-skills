"""
structure_view.py - the functional view as renderer-neutral blocks, so render_docx.py and
render_html.py print exactly the same strings. Printed only in the module layout (meta.layout = 'modules'):

    3. Functional Landscape   4. Actors
    5. M001 - <module>        5.1 Overview  5.2 Features  5.3.. feature sections (rendered by the renderers)
                              5.n Workflows  5.n+1 Screens  5.n+2 Integrations
    N. Overall Workflows      N.1 Module / Use-case  N.2 Integration  N.3 Actor-wise  N.4 Business Workflows
    Appendix D. Differences from Source Documents

Block shapes:
    ('h1', text) ('h2', text) ('h3', text) ('src', text) ('body', text) ('note', text) ('label', text) ('empty', text)
    'empty' is the explicit statement printed for a fixed template part with no content (v1.6).
    ('table', headers, rows, widths, styles)   styles[r][c] in black | blue | grey | amber
"""

def clean(t):
    """One line per cell: line breaks from imported documents become '; ' so Word and HTML show the same text."""
    import re
    return re.sub(r'\s*\n+\s*', '; ', str(t)).strip()


def _clean_blocks(blocks):
    out = []
    for b in blocks:
        if b[0] == 'table': out.append(('table', b[1], [[clean(c) for c in r] for r in b[2]], b[3], b[4]))
        else: out.append((b[0], clean(b[1])))
    return out


STATUS_STYLE = {'stated': 'black', 'analyst': 'blue', 'indicative': 'grey', 'depends': 'blue', 'differs': 'amber'}


def status_label(m, it):
    s = it.get('status', 'analyst')
    if s == 'stated':
        sid = it.get('confirmed_in') or it.get('session')
        return f'Stated (S{sid})' if sid else 'Stated'
    if s == 'analyst': return 'Assumed - confirm'
    if s == 'indicative': return f"Indicative ({it.get('source_ref') or 'source'})"
    if s == 'depends': return f"Depends on client input ({it.get('oi', '')})".replace(' ()', '')
    if s == 'differs':
        doc = (it.get('source_ref') or 'source').split(' ')[0]
        return f"Differs from {doc} - possible CR ({it.get('oi', '')})".replace(' ()', '')
    return s


def _row_styles(n_cols, status, status_col):
    st = STATUS_STYLE.get(status, 'black')
    return ['black'] * status_col + [st] + ['black'] * (n_cols - status_col - 1)


def _wf_text(w):
    return ' -> '.join(w['main_path']) if w.get('main_path') else w.get('description', '')


def _actor_names(m, w):
    names = {a['id']: a['name'] for a in m.d['structure'].get('actors', [])}
    return ', '.join(names.get(x, x) for x in w.get('actors', []))


def _page_note(m, module_id):
    page = m.d['structure'].get('workflow_pages') or {}
    url = (page.get('base_url') or '').rstrip('/')
    pg = (page.get('pages') or {}).get(module_id)
    return ('note', f'Note: Swimlane diagrams for these workflows: {url}/{pg}') if url and pg else None


def _first_sentence(sec):
    if sec.get('summary'): return sec['summary']
    for b in sec.get('overview', []):
        if b.get('kind', 'body') == 'body' and b.get('text'):
            t = b['text']
            i = t.find('. ')
            return t if i < 0 or i > 260 else t[:i + 1]
    return ''


def section_status(sec):
    if sec.get('status'): return sec['status']
    reqs = sec.get('requirements', [])
    return 'analyst' if reqs and all(r.get('kind') == 'blue' for r in reqs) else 'stated'


# ------------------------------------------------------------------ front parts
def front_blocks(m):
    st = m.d['structure']
    out, toc = [], []
    for i, (key, title) in enumerate(m.front_parts()):
        no = 3 + i
        h = f'{no}. {title}'
        out.append(('h1', h)); toc.append((1, h))
        if key == 'landscape':
            first_mod = m.module_no(m.modules_in_order()[0]['id']) if m.modules_in_order() else no + 1
            for lv in m.visuals('landscape'):
                url = m.visual_url(lv)
                out.append(('note', f"Note: The landscape as a diagram - {lv['id']} {lv['title']}: " + (url or f"to be published ({lv['page']})") + '.'))
            out.append(('note', 'Note: The modules of the solution, grouped into bands, with their scope. Each module has its own '
                                f'section from Section {first_mod}: its features (with the requirements that specify them), workflows, '
                                'screens and integrations. After the modules, the System Overview and the Information Architecture give the whole '
                                'picture, and the Overall Workflows section follows with the workflows that cross modules.'))
            if m.meta.get('offering_matrix'):
                _b, _t = offering_matrix_blocks(m, no)
                out += _b; toc += _t
            if st.get('bands'):
                rows = [[b.get('name', b['id']), ', '.join(x['id'] for x in st['modules'] if x.get('band') in (b['id'], b.get('name'))),
                         b.get('scope', ''), b.get('note', '')] for b in st['bands']]
                out.append(('table', ['Band', 'Modules', 'Scope', 'What it means for scope'], rows, [2200, 1800, 1500, 4580],
                            [['black'] * 4] * len(rows)))
            rows, sty = [], []
            for x in m.modules_in_order():
                rows.append([x['id'], x['name'], x.get('purpose', ''), x.get('scope', ''), f"Section {m.module_no(x['id'])}", sv_status(m, x)])
                sty.append(_row_styles(6, x.get('status'), 5))
            out.append(('table', ['Ref', 'Module', 'Purpose', 'Scope', 'Detail', 'Status'], rows, [900, 1900, 3580, 1100, 1000, 1600], sty))
        elif key == 'actors':
            rows, sty = [], []
            for a in st['actors']:
                rows.append([a['id'], a['name'], a.get('type', ''), a.get('notes', ''), sv_status(m, a)])
                sty.append(_row_styles(5, a.get('status'), 4))
            if rows:
                out.append(('table', ['Ref', 'Actor', 'Type', 'Notes', 'Status'], rows, [800, 2300, 1300, 4080, 1600], sty))
            else:
                out.append(('empty', m.empty_message(m.d, 'actors')))
    return _clean_blocks(out), toc


sv_status = status_label

TAG_LABELS = (('offering', 'Offering'), ('phase', 'Phase'), ('status', 'Status'))


def tag_line(s):
    """v2: 'Offering: Core | Phase: P1 | Status: Available (POC)' printed under a feature heading."""
    t = s.get('tags') or {}
    bits = [f'{lab}: {t[k]}' for k, lab in TAG_LABELS if t.get(k)]
    return ' | '.join(bits) if bits else None


def offering_matrix_blocks(m, no):
    """v2: one row per feature with its offering, phase and status - the table to share with the customer."""
    h = f'{no}.1 Offering Matrix'
    out = [('h2', h), ('note', 'Note: Which features belong to which offering of the product (Full-stack = the product with its own '
                              'screens; SDK = the REST APIs the customer integrates with, with the customer building the screens), '
                              'in which phase each is delivered, and how far it has progressed. Core features are in both offerings.')]
    rows = []
    for mod in m.modules_in_order():
        for sec in m.module_sections(mod['id']):
            t = sec.get('tags') or {}
            fam = ' / '.join(sec.get('fr_ids', []))
            rows.append([fam, sec['title'], mod['id'], t.get('offering', '-'), t.get('phase', '-'), t.get('status', '-')])
    if rows:
        out.append(('table', ['Feature', 'Name', 'Module', 'Offering', 'Phase', 'Status'], rows, [900, 3300, 900, 1500, 1000, 2480],
                    [['black'] * 6] * len(rows)))
    return out, [(2, h)]


# ------------------------------------------------------------------ module sections
def module_head_blocks(m, mod):
    """h1 + X.1 Overview + X.2 Features. Feature sections X.3.. follow (rendered by the renderer)."""
    st = m.d['structure']
    no = m.module_no(mod['id'])
    out = []
    h = f"{no}. {mod['id']} - {mod['name']}"
    out.append(('h1', h))
    strip = ' - '.join(v for v in ((mod.get('scope') or '').upper(), next((b.get('name', '') for b in st.get('bands', [])
                                    if b['id'] == mod.get('band') or b.get('name') == mod.get('band')), mod.get('band', '')).upper(),
                                   status_label(m, mod)) if v)
    out.append(('src', strip))
    out.append(('h2', f'{no}.1 Overview'))
    if mod.get('purpose'): out.append(('body', mod['purpose']))
    for n in mod.get('notes', []): out.append(('note', n))
    out.append(('h2', f'{no}.2 Features'))
    secs = m.module_sections(mod['id'])
    sow = {}
    for f in st.get('features', []):
        if f.get('family'): sow.setdefault(f['family'], []).append(f.get('source_id') or f['id'])
    rows, sty = [], []
    for sec in secs:
        fam = ' / '.join(sec.get('fr_ids', []))
        reqs = [r['id'] for r in sec.get('requirements', [])]
        rng = (reqs[0] if len(reqs) == 1 else f'{reqs[0]} - {reqs[-1]} ({len(reqs)})') if reqs else '-'
        refs = ', '.join(x for f_ in sec.get('fr_ids', []) for x in sow.get(f_, []))
        rows.append([fam, sec['title'], _first_sentence(sec), rng, f'Section {m.section_label(sec)}', refs or '-'])
        sty.append(_row_styles(6, section_status(sec), 9))
    for f in st.get('features', []):
        if f.get('module') == mod['id'] and not f.get('family'):
            rows.append([f.get('source_id') or f['id'], f['name'], f.get('text', ''), '-', status_label(m, f), f.get('source_ref', '-')])
            sty.append(['grey' if f.get('status') == 'indicative' else STATUS_STYLE.get(f.get('status'), 'black')] * 6)
    if not rows:
        out.append(('empty', m.empty_message(mod, 'features')))
    if rows:
        out.append(('note', 'Note: Each feature is an FR family; its sub-features are the numbered requirements in its section. '
                            'Rows in grey are features from a source document that have not been discussed yet.'))
        out.append(('table', ['Feature', 'Name', 'What it covers', 'Requirements', 'Detail', 'Source ref'], rows,
                    [900, 1900, 3580, 1500, 1100, 1100], [r[:6] for r in sty]))
    return _clean_blocks(out)


def module_tail_blocks(m, mod):
    st = m.d['structure']
    out = []
    for key, num, title in m.module_tail(mod['id']):
        out.append(('h2', f'{num} {title}'))
        if key == 'workflows':
            rows, sty = [], []
            for w in st['workflows']:
                if w.get('module') != mod['id'] or w.get('kind') == 'integrated': continue
                kind = 'Integration' if w.get('kind') == 'integration' else 'Use case'
                rows.append([w['id'], w['title'], kind, _wf_text(w), _actor_names(m, w), status_label(m, w), ', '.join(w.get('fr_ids', [])) or '-'])
                sty.append(_row_styles(7, w.get('status'), 5))
            if not rows:
                out.append(('empty', m.empty_message(mod, 'workflows'))); continue
            out.append(('table', ['#', 'Workflow', 'Type', 'Steps (plain words)', 'Actor', 'Status', 'Requirements'], rows,
                        [600, 1500, 900, 3080, 1200, 1500, 1300], sty))
            pn = _page_note(m, mod['id'])
            if pn: out.append(pn)
        elif key == 'screens':
            rows, sty = [], []
            for x in st['screens']:
                if x.get('module') != mod['id']: continue
                rows.append([x['id'], x['name'], x.get('purpose', ''), ', '.join(x.get('features', [])) or '-',
                             ', '.join('Figure ' + f for f in x.get('figures', [])) or '-', status_label(m, x)])
                sty.append(_row_styles(6, x.get('status'), 5))
            if not rows:
                out.append(('empty', m.empty_message(mod, 'screens'))); continue
            out.append(('table', ['ID', 'Screen', 'Purpose', 'Features', 'Figures', 'Status'], rows, [700, 1900, 3480, 1300, 1200, 1500], sty))
        elif key == 'integrations':
            rows, sty = [], []
            for x in st['integrations']:
                if x.get('module') != mod['id']: continue
                rows.append([x['id'], x.get('system', ''), x.get('direction', ''), x.get('data', ''), x.get('trigger', ''),
                             ', '.join(x.get('workflows', [])) or '-', status_label(m, x)])
                sty.append(_row_styles(7, x.get('status'), 6))
            if not rows:
                out.append(('empty', m.empty_message(mod, 'integrations'))); continue
            out.append(('table', ['ID', 'System', 'Direction', 'Data exchanged', 'When', 'Workflows', 'Status'], rows,
                        [600, 1500, 1100, 2580, 1500, 1200, 1600], sty))
    return _clean_blocks(out)


def module_toc(m, mod):
    no = m.module_no(mod['id'])
    t = [(1, f"{no}. {mod['id']} - {mod['name']}"), (2, f'{no}.1 Overview'), (2, f'{no}.2 Features')]
    return t


def module_tail_toc(m, mod):
    return [(2, f'{num} {title}') for _, num, title in m.module_tail(mod['id'])]


# ------------------------------------------------------------------ overall workflows
def overall_workflows_blocks(m):
    no = m.overall_workflows_no()
    if no is None: return [], []
    st = m.d['structure']
    wf = st['workflows']
    out, toc = [], []
    h = f'{no}. Overall Workflows'
    out.append(('h1', h)); toc.append((1, h))
    page = st.get('workflow_pages') or {}
    url = (page.get('base_url') or '').rstrip('/')
    out.append(('note', 'Note: All workflows in one place - by module and use case, integrations with other systems, by actor, and the '
                        'business workflows: end-to-end scenarios that join several module workflows. The swimlane diagrams, with the '
                        'data each step reads and writes, are on the companion workflow pages' + (f' ({url}/index.html).' if url else '.')))
    k = 0
    use = [w for w in wf if w.get('kind', 'module') == 'module' and not w.get('ia_group')]
    iaw = [w for w in wf if w.get('ia_group')]                 # v1.15.2: workflows drawn per information architecture
    iacfg = st.get('ia_workflows') or {}
    integ = [w for w in wf if w.get('kind') == 'integration']
    ibw = [w for w in wf if w.get('kind') == 'integrated']
    mods = {x['id']: x for x in m.modules_in_order()}

    def wtable(ws, desc_key='description'):
        rows, sty = [], []
        for w in ws:
            md = w.get('module', '')
            rows.append([w['id'], w['title'], w.get(desc_key) or _wf_text(w), md or '-', _actor_names(m, w), status_label(m, w)])
            sty.append(_row_styles(6, w.get('status'), 5))
        return ('table', ['#', 'Workflow', 'Description', 'Module', 'Actor', 'Status'], rows, [700, 1800, 4080, 900, 1300, 1300], sty)

    fixed = m.fixed_template()
    doc = m.d
    if use or fixed:
        k += 1; h2 = f'{no}.{k} Module / Use-case Workflows'; out.append(('h2', h2)); toc.append((2, h2))
        out.append(wtable(use) if use else ('empty', m.empty_message(doc, 'overall_use_case')))
    if integ or fixed:
        k += 1; h2 = f'{no}.{k} Integration Workflows'; out.append(('h2', h2)); toc.append((2, h2))
        if integ:
            out.append(('note', 'Note: Exchanges with systems outside the solution - files coming in, data going out, notifications.'))
            out.append(wtable(integ))
        else:
            out.append(('empty', m.empty_message(doc, 'overall_integration')))
    if st.get('actors') or fixed:
        k += 1; h2 = f'{no}.{k} Actor-wise Workflows'; out.append(('h2', h2)); toc.append((2, h2))
        rows = []
        for a in st.get('actors', []):
            mine = [w for w in wf if a['id'] in w.get('actors', []) or a['name'] in w.get('actors', [])]
            txt = a.get('usage') or ('Takes part in: ' + '; '.join(f"{w['id']} {w['title']}" for w in mine) if mine else
                                     m.empty_message(a, 'workflows', 'No workflow names this actor.'))
            rows.append([f"{a['id']} {a['name']}", txt])
        if rows:
            out.append(('table', ['Actor', 'How the actor uses the solution'], rows, [2600, 7480], [['black', 'black']] * len(rows)))
        else:
            out.append(('empty', m.empty_message(doc, 'overall_actor')))
    if iaw or iacfg.get('groups') or fixed:
        k += 1; h2 = f'{no}.{k} Information Architecture-based Workflows'; out.append(('h2', h2)); toc.append((2, h2))
        groups = iacfg.get('groups') or []
        if not (iaw or groups):
            out.append(('empty', m.empty_message(doc, 'overall_ia', 'No workflow has been drawn per information architecture.')))
        else:
            idx = iacfg.get('index_url', '')
            out.append(('note', 'Note: The workflows of each information architecture (role), in the order of its menus: what the role '
                                'does, the screens used and how each workflow relates to the module workflows above (copy, new version, '
                                'new, or shared with another role).' + (f' All of them on one page: {idx}' if idx else '')))
            for g in groups:
                mine = [w for w in iaw if w.get('ia_group') == g['id']]
                rows = [[w['id'], w['title'], w.get('relation', '-'), w.get('screens', '-'), ', '.join(w.get('fr_ids', [])) or '-',
                         w.get('page', '-'), w.get('status')] for w in mine]
                rows += [[x['id'], x['title'], f"Shared - see {x['see']}", x.get('screens', '-'), '-', x.get('page', '-'), 'stated']
                         for x in g.get('shared', [])]
                rows.sort(key=lambda r: r[0])
                out.append(('h3', g['title']))
                if g.get('note') or g.get('url'):
                    out.append(('note', 'Note: ' + ' '.join(x for x in (g.get('note', ''), (f"Workflows page: {g['url']}" if g.get('url') else '')) if x)))
                if not rows:
                    out.append(('empty', m.empty_message(g, 'workflows', 'No workflow drawn for this information architecture.'))); continue
                out.append(('table', ['ID', 'Workflow', 'Relation to module workflows', 'Screens', 'Requirements', 'Page'],
                            [r[:6] for r in rows], [800, 2200, 1700, 1400, 1300, 2680], [['black'] * 6 for r in rows]))
            loose = [w for w in iaw if w.get('ia_group') not in {g['id'] for g in groups}]
            if loose:
                out.append(wtable(loose))
    if ibw or fixed:
        k += 1; h2 = f'{no}.{k} Business Workflows'; out.append(('h2', h2)); toc.append((2, h2))
        if not ibw:
            out.append(('empty', m.empty_message(doc, 'overall_business')))
    if ibw:
        out.append(('note', 'Note: End-to-end business scenarios. Each joins the module and integration workflows listed; '
                            'the coverage table below shows which workflows each scenario uses.'))
        rows, sty = [], []
        for w in ibw:
            rows.append([w['id'], w['title'], w.get('scenario') or w.get('description', ''), ', '.join(w.get('uses', [])), status_label(m, w)])
            sty.append(_row_styles(5, w.get('status'), 4))
        out.append(('table', ['ID', 'Business workflow', 'Scenario', 'Workflows used', 'Status'], rows, [800, 2000, 4080, 1600, 1600], sty))
        comp = use + integ + iaw
        if comp:
            out.append(('label', 'Coverage - business workflows x module and integration workflows'))
            for i in range(0, len(ibw), 8):
                chunk = ibw[i:i + 8]
                n = len(chunk); first = 3200; last = 1200
                each = (10080 - first - last) // n
                widths = [first] + [each] * (n - 1) + [10080 - first - last - each * (n - 1)] + [last]
                rows = []
                for w in comp:
                    used = [x for x in ibw if w['id'] in x.get('uses', [])]
                    rows.append([f"{w['id']} {w['title']}"] + ['X' if w['id'] in x.get('uses', []) else '' for x in chunk] +
                                [str(len(used)) if used else 'not used'])
                out.append(('table', ['Workflow'] + [x['id'] for x in chunk] + ['Scenarios'], rows, widths,
                            [['black'] * (n + 1) + ['black' if r[-1] != 'not used' else 'amber'] for r in rows]))
    return _clean_blocks(out), toc


# ------------------------------------------------------------------ Appendix D
def appendix_d_blocks(m):
    rows = m.differences()
    has_src = bool(m.d.get('reference_docs') or m.d.get('reference_frs'))
    if not rows and not (m.fixed_template() and (has_src or m.module_layout())): return [], []
    h = 'Appendix D. Differences from Source Documents'
    if not rows:
        msg = m.empty_message(m.d, 'appendix_d') if has_src else \
            'Not applicable - no source document (SOW, reference FRD) has been loaded for this FRD.'
        if has_src and not m.d.get('empty', {}).get('appendix_d'):
            msg = 'None identified - no session has changed what a source document says.'
        return [('h1', h), ('empty', msg)], [(1, h)]
    out = [('h1', h), ('note', 'Note: Items where a session changed what a source document (SOW or reference FRD) said. Each is a '
                               'potential Change Request and has an open issue; the source wording is kept verbatim.')]
    out.append(('table', ['Item', 'Source', 'Source wording', 'FRD wording', 'Session', 'Open issue'],
                [[r['item'], r['source'], r['source_text'], r['frd_text'], (f"S{r['session']} {r['ts']}".strip() if r['session'] else '-'),
                  r['oi'] or '-'] for r in rows], [1000, 1400, 3000, 3000, 900, 780],
                [['black', 'black', 'grey', 'amber', 'black', 'black']] * len(rows)))
    return _clean_blocks(out), [(1, h)]


# ------------------------------------------------------------------ System Overview and Information Architecture (v1.7)
PAGE_NOTE = ('Note: The diagrams are published as companion HTML pages next to this FRD (the Page column gives each link). '
             'Where the Page column reads "To be published", the page will be released with the companion pages and its link '
             'added in the next version.')


def _page_cell(m, v):
    url = m.visual_url(v)
    return url if url else f"To be published ({v['page']})"


def visual_blocks(m):
    """System Overview (concept infographics, ecosystem view, state machines) and Information Architecture (one
    diagram per login role). Fixed template: every part is printed; an empty part carries one statement."""
    from frd_model import SYSTEM_OVERVIEW_PARTS
    out, toc = [], []
    parts = {k: (n, t) for k, n, t in m.visual_parts()}
    hdr = ['Ref', 'Diagram', 'What it shows', 'Status', 'Page']
    widths = [700, 2100, 3780, 1500, 2000]
    if 'system_overview' in parts:
        no, title = parts['system_overview']
        h = f'{no}. {title}'; out.append(('h1', h)); toc.append((1, h))
        out.append(('note', 'Note: Diagrams that give the whole picture before the detail - how the main business entities, '
                            'quantities and rules connect; who takes part and how they interact; and the life cycle of the main '
                            'business object. Each diagram cites the requirements it draws on, and they are the starting point '
                            'for the workflows that follow. ' + PAGE_NOTE[6:]))
        for k, (kind, key, sub) in enumerate(SYSTEM_OVERVIEW_PARTS, 1):
            h2 = f'{no}.{k} {sub}'; out.append(('h2', h2)); toc.append((2, h2))
            vs = m.visuals(kind)
            if not vs:
                out.append(('empty', m.empty_message(m.d, key))); continue
            rows, sty = [], []
            for v in vs:
                rows.append([v['id'], v['title'], v.get('purpose', ''), status_label(m, v), _page_cell(m, v)])
                sty.append(_row_styles(5, v.get('status'), 3))
            out.append(('table', hdr, rows, widths, sty))
    if 'information_architecture' in parts:
        no, title = parts['information_architecture']
        h = f'{no}. {title}'; out.append(('h1', h)); toc.append((1, h))
        out.append(('note', 'Note: One diagram per role that signs in: from login and the landing page to every menu and screen, '
                            'what the user can do there, the FRD section and requirements behind it, and the screen or figure that '
                            'shows it (or that none exists yet). The screens listed here are the basis for the workflows and the '
                            'wireframes. ' + PAGE_NOTE[6:]))
        actors = {a['id']: a for a in (m.d.get('structure') or {}).get('actors', [])}
        ias = m.visuals('ia')
        role_names = lambda v: '; '.join(f"{r} {actors.get(r, {}).get('name', '')}".strip() for r in (v.get('roles') or [v.get('role')]))
        if ias:                                       # v1.15.2: register first, then the diagrams
            h2 = f'{no}.1 Information Architectures at a Glance'; out.append(('h2', h2)); toc.append((2, h2))
            out.append(('note', 'Note: Every information architecture of the solution in one table - who it is for, what the role does '
                                'there, where the role lands after signing in, its screens, and the page that shows it.'))
            rows, sty = [], []
            for v in ias:
                sp = v.get('spec') or {}
                land = v.get('landing') or (sp.get('dashboard') or {}).get('title') or '-'
                nscr = sum(len(g.get('screens', [])) for g in sp.get('groups', []))
                scr = v.get('screens_text') or (f'{nscr} screens' if nscr else '-')
                rows.append([v.get('ia_label') or v['title'], v.get('roles_text') or role_names(v), v.get('overview') or v.get('purpose', ''), land, scr,
                             v.get('source_ref') or status_label(m, v), v.get('page_url') or _page_cell(m, v)])
                sty.append(['black'] * 7)
            out.append(('table', ['Information architecture', 'Roles', 'Overview', 'Landing page', 'Screens', 'Source', 'Page'],
                        rows, [1200, 1100, 2780, 1200, 1200, 800, 1800], sty))
            h2 = f'{no}.2 Information Architecture Diagrams'; out.append(('h2', h2)); toc.append((2, h2))
        rows, sty = [], []
        for v in ias:
            menus = ', '.join(g.get('name', '') for g in (v.get('spec') or {}).get('groups', [])) or \
                (v.get('menus') or v.get('purpose') or '-')     # v1.15: an existing IA linked by url has no spec groups
            rows.append([v['id'], role_names(v), menus, status_label(m, v), _page_cell(m, v)])
            sty.append(_row_styles(5, v.get('status'), 3))
        roles = m.ia_roles()
        for a in m.login_actors():
            if a['id'] in roles: continue
            rows.append(['-', f"{a['id']} {a['name']}", m.empty_message(a, 'ia', 'No information architecture drawn for this role.'), '-', '-'])
            sty.append(['black', 'black', 'grey', 'black', 'black'])
        if rows:
            out.append(('table', ['Ref', 'Role', 'Menus', 'Status', 'Page'], rows, [700, 2300, 3580, 1500, 2000], sty))
        else:
            out.append(('empty', m.empty_message(m.d, 'ia', 'No actor signs in to the solution.')))
    if 'dashboards' in parts:                       # v2.3: Dashboards - one register, then every panel mapped
        no, title = parts['dashboards']
        h = f'{no}. {title}'; out.append(('h1', h)); toc.append((1, h))
        out.append(('note', 'Note: Every dashboard of the solution in one place: who uses it, the screen that shows it, the requirements behind '
                            'it, and each panel with the source of its figure (live from the check records, or measured in a test run) and its '
                            'target. The requirements themselves stay in their feature sections; this section maps them to the screens.'))
        ds = m.dashboards()
        actors = {a['id']: a for a in (m.d.get('structure') or {}).get('actors', [])}
        if not ds:
            out.append(('empty', m.empty_message(m.d, 'dashboards', 'The solution has no dashboard.')))
        else:
            h2 = f'{no}.1 Dashboards at a Glance'; out.append(('h2', h2)); toc.append((2, h2))
            rows, sty = [], []
            for d in ds:
                who = '; '.join(f"{r} {actors.get(r, {}).get('name', '')}".strip() for r in d.get('roles', [])) or '-'
                rows.append([d['id'], d['title'], who, ', '.join(d.get('screens', [])) or '-', ', '.join(d.get('fr_ids', [])) or '-',
                             d.get('purpose', ''), status_label(m, d)])
                sty.append(_row_styles(7, d.get('status'), 6))
            out.append(('table', ['Ref', 'Dashboard', 'Roles', 'Screens', 'Requirements', 'What it shows', 'Status'], rows,
                        [600, 1700, 1500, 1000, 1300, 2980, 1000], sty))
            h2 = f'{no}.2 Panels'; out.append(('h2', h2)); toc.append((2, h2))
            rows, sty = [], []
            for d in ds:
                for p in d.get('panels', []):
                    rows.append([d['id'], p.get('name', ''), p.get('fr', '-'), p.get('screen_item', '-'), p.get('source', '-'), p.get('target', '-')])
                    sty.append(['black'] * 6)
            if rows:
                out.append(('table', ['Dashboard', 'Panel', 'Requirement', 'Screen item', 'Source', 'Target or status'], rows,
                            [900, 2500, 1300, 1400, 1700, 2280], sty))
            else:
                out.append(('empty', 'None identified - the panels of the dashboards are not listed yet.'))
    return _clean_blocks(out), toc


# ------------------------------------------------------------------ "Shown in" (v1.11)
def shown_in(m, s):
    """One line under a feature section's Source line naming the diagrams, IA screens and workflows that show this
    feature - printed only once such views exist (they are built late, so early versions simply have no line)."""
    fam = s.get('fr_ids', [])
    if not fam: return None
    lab = m.section_label(s)
    st = m.d.get('structure') or {}
    hits_fam = lambda txt: any(f in txt for f in fam) or f'Section {lab} ' in txt or txt.endswith(f'Section {lab}')
    parts = []
    for v in st.get('visuals', []):
        if v['kind'] == 'ia':
            names = [sc['name'] for g in (v.get('spec') or {}).get('groups', []) for sc in g.get('screens', [])
                     if hits_fam(' | '.join(sc.get('frd', [])))]
            if names:
                who = v['title'].split(' - ', 1)[-1]
                parts.append(f"{v['id']} {who} IA ({', '.join(dict.fromkeys(names))})")
        elif any(x.startswith(tuple(fam)) for x in v.get('fr_ids', [])):
            parts.append(f"{v['id']} {v['title']}")
    wf = [w['id'] for w in st.get('workflows', []) if w.get('kind') != 'integrated'
          and any(x.startswith(tuple(fam)) for x in w.get('fr_ids', []))]
    if wf: parts.append('workflows ' + ', '.join(wf))
    if st.get('wireframes'):                                        # v1.14: drawn and planned wireframes of this feature
        import render_wireframes as rw
        wfs = [w['id'] for w in st['wireframes'] if any(f['family'] in fam for f in rw.mapping(m, w)['features'])]
        if wfs: parts.append('wireframes ' + ', '.join(wfs))
    return ('Shown in: ' + '; '.join(parts) + '.') if parts else None


# ------------------------------------------------------------------ queries for the customer (v1.15)
def client_query_blocks(m):
    no = m.client_queries_no()
    if no is None: return [], []
    h = f'{no}. {m.client_queries_title()}'
    out, toc = [('h1', h)], [(1, h)]
    out.append(('note', 'Note: The questions to put to the customer, grouped by module. Each row gives the suggestion or '
                        'assumption this FRD is written on until the customer answers; an answered query is kept with its '
                        'answer and the session it came in. Related open issues are listed in the Open Issues section.'))
    if m.meta.get('client_queries_file'):      # v2: the same queries as a spreadsheet the customer fills in and returns
        out.append(('note', 'Note: The same queries are available as a spreadsheet with a response column for the customer, to be '
                            'downloaded, filled in and returned: ' + m.meta['client_queries_file'] + '.'))
    qs = m.client_queries()
    if not qs:
        out.append(('empty', m.empty_message(m.d, 'client_queries', 'No query for the customer has been raised.'))); return _clean_blocks(out), toc
    mods = {x['id']: x for x in (m.d.get('structure') or {}).get('modules', [])}
    order = [x['id'] for x in m.modules_in_order()] if m.module_layout() else list(mods)
    groups = {}
    for q in qs: groups.setdefault(q.get('module') or '', []).append(q)
    keys = [k for k in order if k in groups] + [k for k in groups if k not in order]
    hdr = ['ID', 'Question', 'Suggestion / assumption', 'Source', 'Related', 'Needed by', 'Status']
    widths = [700, 2700, 2600, 1300, 1000, 900, 880]
    for k in keys:
        if k and k in mods: out.append(('body', f"{k} - {mods[k]['name']}"))
        else: out.append(('body', 'General'))
        rows, sty = [], []
        for q in groups[k]:
            rel = ', '.join(list(q.get('fr_ids', [])) + ([q['oi']] if q.get('oi') else [])) or '-'
            st = 'Open' if q.get('status') == 'open' else f"Answered (Session {q.get('answered_in', '')}): {q.get('answer', '')}"
            rows.append([q['id'], q['question'], q['suggestion'], q['source'], rel, q.get('needed_by') or '-', st])
            sty.append(['black', 'black', 'blue', 'black', 'black', 'black', 'black'])
        out.append(('table', hdr, rows, widths, sty))
    return _clean_blocks(out), toc
