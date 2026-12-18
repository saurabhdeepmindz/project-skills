"""
frd_model.py - the JSON master behind every FRD.

The master file (<Project>_FRD.master.json) is the single source of truth. The .docx
and .html are renderings regenerated from it on every run. Nothing in the master is
ever deleted: requirements, definitions, table rows and open issues are superseded
and the change is logged in the requirement's revision trail.

    from frd_model import Master
    m = Master.load('Acme_FRD.master.json')          # or Master.new(meta)
    m.add_session({...}); m.add_section({...})
    m.override('FR-002.3', 'new wording', session='03', ts='14:20', reason='...')
    m.resolve_issue('OI-002', session='03', resolution='...')
    m.bump_version('03', 'Session 03 incorporated: ...')
    m.save()

Run `python3 frd_model.py <master.json>` to print the index (next numbers, counts).
"""
import json, sys, datetime, copy, re

SCHEMA_VERSION = '1.1'

# ---- structure layer (v1.5): actors, modules, features, workflows - the functional view over the requirements
STRUCT_KINDS = ('actors', 'modules', 'features', 'workflows', 'screens', 'integrations', 'visuals', 'wireframes', 'dashboards')
STRUCT_LABEL = {'actors': 'Actor', 'modules': 'Module', 'features': 'Feature', 'workflows': 'Workflow', 'screens': 'Screen',
                'integrations': 'Integration', 'visuals': 'Diagram', 'wireframes': 'Wireframe', 'dashboards': 'Dashboard'}
# ---- visuals (v1.7): System Overview diagrams and role-wise Information Architecture, drawn by render_visuals.py
VISUAL_KINDS = ('landscape', 'concept', 'ecosystem', 'statechart', 'ia')
SYSTEM_OVERVIEW_PARTS = (('concept', 'so_concept', 'Concept Infographics'), ('ecosystem', 'so_ecosystem', 'Ecosystem View'),
                         ('statechart', 'so_statechart', 'State Machines'))
STATUSES = ('stated', 'analyst', 'indicative', 'depends', 'differs')
# text fields compared/logged when an item changes (lists are logged as joined text)
STRUCT_TEXT = {'actors': ('name', 'type', 'notes'), 'modules': ('name', 'band', 'purpose', 'scope'),
               'features': ('name', 'text', 'module', 'family'),
               'screens': ('name', 'purpose', 'module'), 'integrations': ('system', 'direction', 'data', 'trigger', 'module'),
               'workflows': ('title', 'description', 'trigger', 'preconditions', 'outcome', 'steps'),
               'visuals': ('title', 'kind', 'purpose', 'role'),
               'wireframes': ('title', 'kind', 'module', 'batch'), 'dashboards': ('title', 'purpose', 'roles')}
# ---- wireframes (v1.14): one item per screen, mapped to the IA screens it covers; drawn by render_wireframes.py
WIREFRAME_KINDS = ('screen', 'gap', 'outside')
IA_KINDS = ('signin', 'capability')


def check_states(states):
    """v2.4: states of a wireframe - [{id (lower-case slug), label, drawn (default True), view, modal, note}], first = default."""
    ids = [s.get('id') for s in states]
    assert all(isinstance(s, dict) and s.get('id') and s.get('label') for s in states), 'each state needs id and label'
    assert all(re.fullmatch(r'[a-z][a-z0-9-]*', i) for i in ids), 'state ids are lower-case slugs: list, detail, return-dialog ...'
    assert len(ids) == len(set(ids)), 'state ids must be unique within a screen'
ACCESS = ('Full', 'View', 'Approve', 'Edit')


def _today():
    # v2: the weekday is part of every date, e.g. 'Fri, 4 Dec 2026'
    d = datetime.date.today()
    return f"{d.strftime('%a')}, {d.day} {d.strftime('%b %Y')}"


def now_stamp(tz='IST'):
    """v2: date, weekday and time for a session, version or query, e.g. 'Fri, 4 Dec 2026, 14:30 IST'."""
    n = datetime.datetime.now()
    return f"{n.strftime('%a')}, {n.day} {n.strftime('%b %Y')}, {n.strftime('%H:%M')} {tz}"


class Master:
    def __init__(self, data, path=None):
        self.d = data
        self.path = path

    # ------------------------------------------------------------ io
    @classmethod
    def new(cls, meta, path=None):
        d = {
            'schema_version': SCHEMA_VERSION,
            'meta': {
                'project': meta['project'], 'module': meta['module'],
                'module_long': meta.get('module_long', ''), 'system': meta.get('system', ''),
                'client': meta.get('client', ''), 'vendor': meta.get('vendor', ''),
                'author': meta['author'], 'layman': meta.get('layman', True),
                'version': '0.1', 'status': 'For Review', 'date': meta.get('date') or _today(),
                'jargon_terms': meta.get('jargon_terms', []),
            },
            'sessions': [], 'history': [],
            'intro': {'purpose': '', 'notes': [], 'scope': [], 'source_note': ''},
            'definitions': [], 'sections': [], 'open_issues': [], 'action_items': [],
        }
        return cls(d, path)

    @classmethod
    def load(cls, path):
        with open(path, encoding='utf-8') as f:
            return cls(json.load(f), path)

    def save(self, path=None):
        path = path or self.path
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.d, f, ensure_ascii=False, indent=2)
        self.path = path
        return path

    # ------------------------------------------------------------ lookups
    @property
    def meta(self):
        return self.d['meta']

    def section(self, no):
        for s in self.d['sections']:
            if s['no'] == no:
                return s
        raise KeyError(f'section {no}')

    def requirement(self, fr_id):
        for s in self.d['sections']:
            for r in s.get('requirements', []):
                if r['id'] == fr_id:
                    return s, r
        raise KeyError(fr_id)

    def issue(self, oi_id):
        for o in self.d['open_issues']:
            if o['id'] == oi_id:
                return o
        raise KeyError(oi_id)

    def index(self):
        """Next free numbers and counts - the thing project-status.md used to guess."""
        frs = [r['id'] for s in self.d['sections'] for r in s.get('requirements', [])]
        families = sorted({int(x.split('-')[1].split('.')[0]) for x in frs}) if frs else []
        ois = sorted(int(o['id'].split('-')[1]) for o in self.d['open_issues'])
        secs = [s['no'] for s in self.d['sections']]
        figs = [f['id'] for s in self.d['sections'] for f in s.get('figures', [])]
        ais = sorted(int(a['id'].split('-')[1]) for a in self.d.get('action_items', []))
        return {
            'version': self.meta['version'],
            'next_ai': (ais[-1] + 1) if ais else 1,
            'open_action_items': sum(1 for a in self.d.get('action_items', []) if a.get('status', 'open') == 'open'),
            'sessions': [s['id'] for s in self.d['sessions']],
            'next_fr_family': (families[-1] + 1) if families else 1,
            'next_oi': (ois[-1] + 1) if ois else 1,
            'next_section': (max(secs) + 1) if secs else 1,
            'last_fr': frs[-1] if frs else None,
            'figures': figs,
            'open_issue_count': sum(1 for o in self.d['open_issues'] if o.get('status', 'open') == 'open'),
            'resolved_issue_count': sum(1 for o in self.d['open_issues'] if o.get('status') == 'resolved'),
            'revised_requirements': [r['id'] for s in self.d['sections'] for r in s.get('requirements', []) if r.get('revisions')],
            'structure': ({k: [x['id'] for x in self.d['structure'].get(k, [])][-1:] + [len(self.d['structure'].get(k, []))]
                           for k in STRUCT_KINDS} if self.d.get('structure') else None),
            'layout': 'modules' if self.module_layout() else 'legacy',
            'section_labels': {s['no']: self.section_label(s) for s in self.d['sections']},
            'reference_coverage': {k: len(v) for k, v in self.reference_coverage().items()} if self.d.get('reference_frs') else None,
        }

    # ------------------------------------------------------------ building
    def add_session(self, session):
        """session: {id:'02', date, duration, source, speakers, note?}"""
        assert session['id'] not in [s['id'] for s in self.d['sessions']], 'session already present'
        self.d['sessions'].append(session)

    def add_section(self, section):
        """section: see schema - no, fr_ids, title, overview[], figures[], layman[], requirements[], tables[], amendments[]"""
        assert section['no'] not in [s['no'] for s in self.d['sections']], 'section number in use'
        section.setdefault('overview', []); section.setdefault('figures', [])
        section.setdefault('layman', []); section.setdefault('requirements', [])
        section.setdefault('tables', []); section.setdefault('amendments', [])
        self.d['sections'].append(section)
        self.d['sections'].sort(key=lambda s: s['no'])

    def add_requirement(self, section_no, req):
        """req: {id, text, kind:'black'|'blue', session, ts}"""
        s = self.section(section_no)
        assert req['id'] not in [r['id'] for sec in self.d['sections'] for r in sec['requirements']], 'FR id in use'
        req.setdefault('kind', 'black'); req.setdefault('revisions', [])
        s['requirements'].append(req)

    def add_issue(self, issue):
        """issue: {id, priority, description, owner, session}"""
        assert issue['id'] not in [o['id'] for o in self.d['open_issues']], 'OI id in use'
        issue.setdefault('status', 'open')
        self.d['open_issues'].append(issue)

    def session_label(self, sid):
        """'Session 02 (1 Oct 2026, 17:30-31:00)' - meeting_date and span if recorded."""
        for s in self.d['sessions']:
            if s['id'] == sid:
                bits = [b for b in (s.get('meeting_date'), s.get('span')) if b]
                return f"Session {sid}" + (f" ({', '.join(bits)})" if bits else '')
        return f'Session {sid}'

    def section_sessions(self, section):
        """Ordered session ids that contributed to a section: requirements, revisions, figures, amendments."""
        ids = []
        def add(x):
            if x and x not in ids: ids.append(x)
        for r in section.get('requirements', []):
            add(r.get('session'))
            for e in r.get('revisions', []): add(e.get('session'))
        for f in section.get('figures', []): add(f.get('session'))
        for a in section.get('amendments', []): add(a.get('session'))
        return sorted(ids)

    # ------------------------------------------------------------ reference FRD (checklist, not content)
    # Requirements from another document (a requirement sheet, an HLD-based FRD) are held as a hidden
    # checklist. They never appear in the FRD until a meeting confirms them (link_reference) or the
    # final run adopts the ones never discussed (adopt_reference, rendered blue and labelled).
    def add_reference_doc(self, doc_id, title, note=''):
        docs = self.d.setdefault('reference_docs', [])
        assert doc_id not in [x['id'] for x in docs], 'reference doc already loaded'
        docs.append({'id': doc_id, 'title': title, 'note': note})

    def add_reference(self, ref):
        """ref: {id, doc, text, module?, priority?, source?}"""
        refs = self.d.setdefault('reference_frs', [])
        assert ref['id'] not in [x['id'] for x in refs], f"reference {ref['id']} already loaded"
        refs.append(ref)

    def reference(self, ref_id):
        for x in self.d.get('reference_frs', []):
            if x['id'] == ref_id: return x
        raise KeyError(ref_id)

    def reference_doc_title(self, doc_id):
        for x in self.d.get('reference_docs', []):
            if x['id'] == doc_id: return x['title']
        return doc_id

    def link_reference(self, fr_id, ref_id, relation, session, note='', oi=''):
        """relation: confirms | partial | contradicts | extends. A contradiction should also get an open issue."""
        assert relation in ('confirms', 'partial', 'contradicts', 'extends'), relation
        self.reference(ref_id)
        _, r = self.requirement(fr_id)
        links = r.setdefault('related_refs', [])
        for l in links:
            if l['ref'] == ref_id:
                l.update(relation=relation, session=session, note=note, oi=oi); return l
        links.append({'ref': ref_id, 'relation': relation, 'session': session, 'note': note, 'oi': oi})
        return links[-1]

    def reference_coverage(self):
        """{covered, partial, contradicted, uncovered}: reference ids by how the meetings treated them."""
        rel = {}
        for s in self.d['sections']:
            for r in s.get('requirements', []):
                for l in r.get('related_refs', []):
                    rel.setdefault(l['ref'], set()).add(l['relation'])
        out = {'covered': [], 'partial': [], 'contradicted': [], 'uncovered': []}
        for x in self.d.get('reference_frs', []):
            k = rel.get(x['id'], set())
            if 'contradicts' in k: out['contradicted'].append(x['id'])
            elif k & {'confirms', 'extends'}: out['covered'].append(x['id'])
            elif 'partial' in k: out['partial'].append(x['id'])
            else: out['uncovered'].append(x['id'])
        return out

    def adopt_reference(self, section_no, ref_id, fr_id, text=None):
        """Final run: bring a never-discussed reference requirement into the FRD, blue, labelled with its origin."""
        x = self.reference(ref_id)
        self.add_requirement(section_no, {'id': fr_id, 'text': text or x['text'], 'kind': 'blue', 'session': None, 'ts': '',
                                          'origin': 'reference', 'related_refs': [{'ref': ref_id, 'relation': 'confirms',
                                                                                   'session': None, 'note': 'adopted, not discussed'}]})

    # ------------------------------------------------------------ action items (tasks people committed to)
    def add_action_item(self, item):
        """item: {id:'AI-001', task, owner, session, ts?, due?} - owner is the person who committed to do it."""
        self.d.setdefault('action_items', [])
        assert item['id'] not in [a['id'] for a in self.d['action_items']], 'AI id in use'
        item.setdefault('status', 'open')
        self.d['action_items'].append(item)

    def close_action_item(self, ai_id, session, outcome):
        for a in self.d.get('action_items', []):
            if a['id'] == ai_id:
                a['status'] = 'done'; a['closed_in'] = session; a['outcome'] = outcome
                return a
        raise KeyError(ai_id)

    def add_definition(self, term, meaning, session, kind='black'):
        for d in self.d['definitions']:
            if d['term'].lower() == term.lower():
                raise ValueError(f'definition for {term} exists - use override_definition')
        self.d['definitions'].append({'term': term, 'meaning': meaning, 'session': session, 'kind': kind, 'revisions': []})

    # ------------------------------------------------------------ overriding (never destructive)
    def override(self, fr_id, new_text, session, ts, reason, kind=None):
        """
        Rewrite a requirement in place and log the change. If the new wording equals an
        earlier revision's wording, the entry is typed 'revert' and names that session.
        """
        _, r = self.requirement(fr_id)
        prev = r['text']
        entry = {'type': 'override', 'session': session, 'ts': ts, 'version': None,
                 'previous': prev, 'new': new_text, 'reason': reason}
        # who authored each earlier wording: the original session, then each override's session
        author = r.get('session', '?')
        for past in r.get('revisions', []):
            if past['type'] == 'rejected-alternative':
                continue
            if past['previous'].strip() == new_text.strip():
                entry['type'] = 'revert'
                entry['reverts_to'] = author
                break
            author = past['session']
        r.setdefault('revisions', []).append(entry)
        r['text'] = new_text
        if kind:
            r['kind'] = kind
        return entry

    def reject_alternative(self, fr_id, alternative, session, ts, reason):
        """Log an alternative that was floated and dropped within a session - no change to the text."""
        _, r = self.requirement(fr_id)
        r.setdefault('revisions', []).append({
            'type': 'rejected-alternative', 'session': session, 'ts': ts, 'version': None,
            'previous': r['text'], 'new': alternative, 'reason': reason})

    def override_definition(self, term, new_meaning, session, reason):
        for d in self.d['definitions']:
            if d['term'].lower() == term.lower():
                d.setdefault('revisions', []).append({'session': session, 'version': None,
                                                      'previous': d['meaning'], 'new': new_meaning, 'reason': reason})
                d['meaning'] = new_meaning
                return d
        raise KeyError(term)

    def resolve_issue(self, oi_id, session, resolution):
        o = self.issue(oi_id)
        o['status'] = 'resolved'; o['resolved_in'] = session; o['resolution'] = resolution
        return o

    def add_amendment(self, section_no, session, text):
        self.section(section_no)['amendments'].append({'session': session, 'text': text})

    def bump_version(self, session, summary, author=None, date=None):
        major, minor = self.meta['version'].split('.')
        self.meta['version'] = f'{major}.{int(minor) + 1}'
        self.meta['date'] = date or _today()
        # stamp every revision logged since the last bump with the version it lands in
        for sec in self.d['sections']:
            for r in sec.get('requirements', []):
                for e in r.get('revisions', []):
                    if e.get('version') is None: e['version'] = self.meta['version']
        for d in self.d['definitions']:
            for e in d.get('revisions', []):
                if e.get('version') is None: e['version'] = self.meta['version']
        for kind in STRUCT_KINDS:
            for it in self.d.get('structure', {}).get(kind, []):
                for e in it.get('revisions', []):
                    if e.get('version') is None: e['version'] = self.meta['version']
        self.d['history'].append({'version': self.meta['version'], 'date': self.meta['date'],
                                  'author': author or self.meta['author'], 'summary': summary, 'session': session})

    # ------------------------------------------------------------ structure layer
    def structure(self):
        st = self.d.setdefault('structure', {})
        for k in STRUCT_KINDS + ('bands', 'codes', 'external_systems'):
            st.setdefault(k, [])
        st.setdefault('workflow_pages', {'base_url': '', 'pages': {}})
        st.setdefault('visual_pages', {'base_url': '', 'frd_url': ''})
        st.setdefault('customer_queries', [])
        return st

    def has_structure(self):
        st = self.d.get('structure') or {}
        return any(st.get(k) for k in STRUCT_KINDS if k != 'visuals')

    # ---- layout. Legacy: requirement sections numbered 3, 4, 5 ... Module layout (after restructure,
    # meta.layout == 'modules'): Landscape, Actors, then one section per module with the feature sections
    # (FR families) nested inside it, then Overall Workflows. Structure is printed only in module layout.
    def module_layout(self):
        return self.meta.get('layout') == 'modules' and bool((self.d.get('structure') or {}).get('modules'))

    def front_parts(self):
        if not self.module_layout(): return []
        st = self.d['structure']
        parts = [('landscape', 'Functional Landscape')]
        if st.get('actors') or self.fixed_template(): parts.append(('actors', 'Actors'))
        return parts

    def modules_in_order(self):
        return list((self.d.get('structure') or {}).get('modules', []))

    def module_no(self, module_id):
        ids = [x['id'] for x in self.modules_in_order()]
        return 3 + len(self.front_parts()) + ids.index(module_id)

    def module_sections(self, module_id):
        return sorted([s for s in self.d['sections'] if s.get('module') == module_id], key=lambda s: s['no'])

    def section_label(self, s):
        """Printed number of a requirement (feature) section: '7' in legacy layout, '7.3' inside module 7."""
        if not self.module_layout() or not s.get('module'):
            return str(s['no'])
        secs = self.module_sections(s['module'])
        return f"{self.module_no(s['module'])}.{3 + secs.index(s)}"

    def module_tail(self, module_id):
        """Sub-sections after the features of a module: [(key, number, title)]. Fixed template (v1.6):
        Workflows, Screens and Integrations are always printed - with an explicit statement when empty."""
        k = 3 + len(self.module_sections(module_id)); mno = self.module_no(module_id); out = []
        for key, title in (('workflows', 'Workflows'), ('screens', 'Screens'), ('integrations', 'Integrations')):
            out.append((key, f'{mno}.{k}', title)); k += 1
        return out

    # ---- explicit statements for empty template parts (v1.6)
    EMPTY_KINDS = ('na', 'none', 'tbc')

    def set_empty(self, scope, key, kind, reason='', oi='', session=None):
        """Record why a fixed template part is empty.
        scope: a module id ('M003'), an actor id ('A2'), a section number (int, feature section) or 'document'.
        key:   workflows | screens | integrations | features | screen_fields | overall_use_case | overall_integration |
               overall_actor | overall_ia | overall_business | open_issues | appendix_a | appendix_c | appendix_d |
               so_concept | so_ecosystem | so_statechart (System Overview parts, scope 'document') |
               dashboards (v2.3; scope 'document': the Dashboards section when the solution has no dashboard) |
               ia (scope: an actor that logs in, or 'document' when no actor logs in)
        kind:  na (not applicable - give the reason) | none (none identified to date) | tbc (to be confirmed - give the OI)."""
        assert kind in self.EMPTY_KINDS, kind
        if kind == 'na': assert reason, 'a Not applicable statement needs a reason'
        if kind == 'tbc': assert oi, 'a To be confirmed statement needs an open issue'
        if scope == 'document': holder = self.d
        elif isinstance(scope, int): holder = self.section(scope)
        else:
            try: holder = self.item('modules', scope)
            except KeyError: holder = self.item('actors', scope)
        empty = holder.setdefault('empty', {})
        prev = empty.get(key)
        empty[key] = {'kind': kind, 'reason': reason, 'oi': oi, 'session': session}
        return prev

    def empty_message(self, holder, key, default_reason=''):
        """The one-line statement printed for an empty fixed part."""
        e = (holder or {}).get('empty', {}).get(key)
        if not e or e['kind'] == 'none':
            ids = [x['id'] for x in self.d['sessions']]
            span = f"Sessions {ids[0]}-{ids[-1]}" if len(ids) > 1 else (f"Session {ids[0]}" if ids else 'no session yet')
            r = (e or {}).get('reason') or default_reason
            return f"None identified in the sessions to date ({span}).{(' ' + r) if r else ''}"
        if e['kind'] == 'na':
            return f"Not applicable - {e['reason']}"
        r = e.get('reason', '')
        return f"To be confirmed - {r + '; ' if r else ''}see {e['oi']}."

    def unresolved_empties(self):
        """Fixed parts still at 'none identified' - to be decided (na or tbc) before finalise()."""
        out = self.unresolved_visual_empties()
        if not self.module_layout(): return out
        st = self.d['structure']
        for mod in self.modules_in_order():
            if not self.module_sections(mod['id']) and not [f for f in st.get('features', []) if f.get('module') == mod['id']] \
                    and mod.get('empty', {}).get('features', {}).get('kind', 'none') == 'none':
                out.append(f"{mod['id']} features")
            for key in ('workflows', 'screens', 'integrations'):
                kinds = {'workflows': 'workflows', 'screens': 'screens', 'integrations': 'integrations'}
                has = [x for x in st.get(kinds[key], []) if x.get('module') == mod['id'] and x.get('kind') != 'integrated']
                if not has and mod.get('empty', {}).get(key, {}).get('kind', 'none') == 'none':
                    out.append(f"{mod['id']} {key}")
        for s in self.d['sections']:
            if not any(self.is_screen_table(t) for t in s.get('tables', [])) and \
                    s.get('empty', {}).get('screen_fields', {}).get('kind', 'none') == 'none':
                out.append(f"section {s['no']} ({' / '.join(s.get('fr_ids', []))}) screen_fields")
        return out

    @staticmethod
    def is_screen_table(t):
        return t.get('kind') == 'screen_fields' or t.get('title', '').lower().startswith('screen field reference')

    def fixed_template(self):
        return self.meta.get('fixed_template', True)

    def first_section_no(self):
        return 3 + len(self.front_parts())

    def overall_workflows_no(self):
        """Number of the Overall Workflows section, or None when it is not printed. From v1.7.1 it follows the
        System Overview and Information Architecture sections: workflows are written with those views in hand."""
        if not self.module_layout(): return None
        if not self.d['structure'].get('workflows') and not self.fixed_template(): return None
        parts = self.visual_parts()
        return parts[-1][1] + 1 if parts else self._after_requirements_no()

    def workflows_section_no(self):
        n = self.overall_workflows_no()
        return n if n is not None else self.open_issues_no()

    def _after_requirements_no(self):
        """First number after the requirement part (last module / last section)."""
        if self.module_layout():
            if self.modules_in_order(): return self.module_no(self.modules_in_order()[-1]['id']) + 1
            return self.first_section_no()
        return (max(s['no'] for s in self.d['sections']) + 1) if self.d['sections'] else 3

    def visual_parts(self):
        """[(key, number, title)] of the System Overview and Information Architecture sections (v1.7). Printed in the
        fixed template even when empty; without the fixed template only when the master has visuals of that group."""
        vis = (self.d.get('structure') or {}).get('visuals', [])
        n = self._after_requirements_no(); out = []
        if self.fixed_template() or any(v['kind'] != 'ia' for v in vis):
            out.append(('system_overview', n, 'System Overview')); n += 1
        if self.fixed_template() or any(v['kind'] == 'ia' for v in vis):
            out.append(('information_architecture', n, 'Information Architecture')); n += 1
        if self.fixed_template() or self.dashboards():                    # v2.3: Dashboards, after the Information Architecture
            out.append(('dashboards', n, 'Dashboards')); n += 1
        return out

    def open_issues_no(self):
        n = self.overall_workflows_no()
        if n is not None: return n + 1
        parts = self.visual_parts()
        return parts[-1][1] + 1 if parts else self._after_requirements_no()

    # ---- queries for the customer (v1.15): the questions to take to the client, one register, printed as its own
    # section right after Open Issues. An open issue says what is undecided about the system; a query is the question
    # put to the client to decide it, with the suggestion / assumption the FRD is written on.
    def client_queries(self):
        return self.d.get('client_queries', [])

    def client_queries_no(self):
        """Number of the 'Queries for <client>' section, or None when the project has none and does not want one."""
        if self.client_queries() or self.meta.get('client_queries_section'):
            return self.open_issues_no() + 1
        return None

    def client_queries_title(self):
        return f"Queries for {self.meta.get('client_short') or self.meta.get('client', 'the Customer')} (Clarifications Needed)"

    def add_client_query(self, q):
        """q: {question, suggestion, source, module?, fr_ids?, oi?, needed_by?, owner?, session} -> id Q-001.."""
        qs = self.d.setdefault('client_queries', [])
        q.setdefault('id', f"Q-{len(qs) + 1:03d}")
        assert q['id'] not in [x['id'] for x in qs], q['id']
        for k in ('question', 'suggestion', 'source', 'session'): assert q.get(k), f'client query needs {k}'
        q.setdefault('module', ''); q.setdefault('fr_ids', []); q.setdefault('oi', ''); q.setdefault('needed_by', '')
        q.setdefault('owner', ''); q.setdefault('status', 'open'); q.setdefault('answer', '')
        qs.append(q)
        return q

    def answer_client_query(self, qid, answer, session):
        q = next(x for x in self.client_queries() if x['id'] == qid)
        q.update(status='answered', answer=answer, answered_in=session)
        return q

    # ---- visuals (v1.7)
    def visuals(self, kind=None):
        vs = (self.d.get('structure') or {}).get('visuals', [])
        return [v for v in vs if kind is None or v['kind'] == kind]

    def login_actors(self):
        """Actors that use the solution's screens: actor['login'] when set, otherwise every actor whose type is not a
        system or an external party."""
        out = []
        for a in (self.d.get('structure') or {}).get('actors', []):
            if 'login' in a:
                if a['login']: out.append(a)
            elif not re.search(r'system|external|channel', a.get('type', ''), re.I):
                out.append(a)
        return out

    def ia_roles(self):
        return {a for v in self.visuals('ia') for a in (v.get('roles') or [v.get('role')])}

    def visual_url(self, v):
        if v.get('url'): return v['url']                    # v1.15: an existing page / image made outside the skill
        base = ((self.d.get('structure') or {}).get('visual_pages') or {}).get('base_url', '').rstrip('/')
        return f"{base}/{v['page']}" if base else ''          # base may be relative ('visuals') or a full URL

    def unresolved_visual_empties(self):
        if not self.fixed_template(): return []
        out = []
        for kind, key, title in SYSTEM_OVERVIEW_PARTS:
            if not self.visuals(kind) and self.d.get('empty', {}).get(key, {}).get('kind', 'none') == 'none':
                out.append(f'System Overview - {title}')
        roles = self.ia_roles()
        actors = self.login_actors()
        for a in actors:
            if a['id'] not in roles and a.get('empty', {}).get('ia', {}).get('kind', 'none') == 'none':
                out.append(f"Information Architecture - {a['id']} {a['name']}")
        if not actors and not self.visuals('ia') and self.d.get('empty', {}).get('ia', {}).get('kind', 'none') == 'none':
            out.append('Information Architecture')
        return out

    def current_labels(self):
        """Every printed number a text reference can point at: section labels, module numbers, Open Issues."""
        lab = {f"sec:{s['no']}": self.section_label(s) for s in self.d['sections']}
        if self.module_layout():
            for x in self.modules_in_order(): lab[f"mod:{x['id']}"] = str(self.module_no(x['id']))
            for k, (key, _) in enumerate(self.front_parts()): lab[f'part:{key}'] = str(3 + k)
            if self.overall_workflows_no(): lab['part:workflows'] = str(self.overall_workflows_no())
        for key, no, _ in self.visual_parts(): lab[f'part:{key}'] = str(no)
        lab['part:open_issues'] = str(self.open_issues_no())
        return lab

    # ---- customer queries (v1.14): questions for the customer raised while drawing wireframes. Each carries the
    # assumption the screen is drawn on; answered queries feed the next FRD run (then usually close an OI).
    def set_states(self, wf_id, states):
        """v2.4: list the states of a screen (each becomes a state of the high-fidelity screen with the same id)."""
        check_states(states)
        w = self.item('wireframes', wf_id); w.setdefault('spec', {})['states'] = states
        return w

    def add_query(self, q):
        qs = self.structure()['customer_queries']
        q.setdefault('id', f"CQ-{len(qs) + 1:02d}")
        assert q['id'] not in [x['id'] for x in qs], q['id']
        for k in ('wf', 'area', 'question', 'assumption'): assert q.get(k), f'customer query needs {k}'
        self.item('wireframes', q['wf'])
        q.setdefault('status', 'open'); q.setdefault('oi', ''); q.setdefault('answer', '')
        qs.append(q)
        return q

    def answer_query(self, qid, answer, session):
        q = next(x for x in self.structure()['customer_queries'] if x['id'] == qid)
        q.update(status='answered', answer=answer, answered_in=session)
        return q

    def dashboards(self):
        """v2.3: dashboards of the solution - id D01.., title, roles (actor ids), screens (WF ids), fr_ids, purpose,
        panels [{name, fr, screen_item, source (live | measured | ...), target}], status."""
        return (self.d.get('structure') or {}).get('dashboards', [])

    def wireframes(self, kind=None):
        return [w for w in (self.d.get('structure') or {}).get('wireframes', []) if not kind or w.get('kind') == kind]

    def structure_section_no(self, kind, it=None):
        if kind == 'wireframes':
            vp = {k: str(n) for k, n, _ in self.visual_parts()}
            return vp.get('information_architecture', str(self.open_issues_no()))
        if kind == 'dashboards':
            return {k: str(n) for k, n, _ in self.visual_parts()}.get('dashboards', str(self.open_issues_no()))
        if kind == 'visuals':
            vp = {k: str(n) for k, n, _ in self.visual_parts()}
            return vp.get('information_architecture' if (it or {}).get('kind') == 'ia' else 'system_overview', str(self.open_issues_no()))
        parts = {k: str(3 + i) for i, (k, _) in enumerate(self.front_parts())}
        if kind == 'actors' and 'actors' in parts: return parts['actors']
        if kind == 'modules' and 'landscape' in parts: return parts['landscape']
        if it is not None and it.get('module') and self.module_layout() and kind != 'workflows':
            try: return str(self.module_no(it['module']))
            except ValueError: pass
        if kind == 'workflows' and it is not None and it.get('module') and it.get('kind') != 'integrated' and self.module_layout():
            try: return str(self.module_no(it['module']))
            except ValueError: pass
        return str(self.overall_workflows_no() or self.open_issues_no())

    def item(self, kind, item_id):
        for it in self.structure()[kind]:
            if it['id'] == item_id: return it
        raise KeyError(f'{kind} {item_id}')

    def add_item(self, kind, obj, session=None, ts='', status=None, source_ref=None):
        """Add an actor / module / feature / workflow. status: stated | analyst | indicative | depends | differs."""
        assert kind in STRUCT_KINDS, kind
        items = self.structure()[kind]
        assert obj['id'] not in [x['id'] for x in items], f"{kind} id {obj['id']} in use"
        obj.setdefault('status', status or ('stated' if session else 'analyst'))
        assert obj['status'] in STATUSES, obj['status']
        obj.setdefault('session', session); obj.setdefault('ts', ts); obj.setdefault('revisions', [])
        if source_ref: obj['source_ref'] = source_ref
        if kind == 'workflows':
            obj.setdefault('kind', 'module'); obj.setdefault('lanes', []); obj.setdefault('steps', [])
            obj.setdefault('main_path', []); obj.setdefault('alternatives', []); obj.setdefault('uses', [])
            obj.setdefault('fr_ids', []); obj.setdefault('actors', []); obj.setdefault('notes', [])
        if kind in ('features', 'screens', 'integrations'):
            obj.setdefault('fr_ids', [])
        if kind == 'wireframes':
            obj.setdefault('kind', 'screen'); assert obj['kind'] in WIREFRAME_KINDS, obj['kind']
            assert re.fullmatch(r'WF-\d{2,}', obj['id']), 'wireframe ids are WF-01, WF-02 ...'
            obj.setdefault('ia', []); obj.setdefault('access', {}); obj.setdefault('fr_ids', []); obj.setdefault('spec', {})
            for a in obj['access']: self.item('actors', a)
            assert all(v in ACCESS for v in obj['access'].values()), f'access must be one of {ACCESS}'
            check_states(obj['spec'].get('states', []))
            slug = re.sub(r'[^a-z0-9]+', '-', obj['title'].lower()).strip('-')[:44]
            obj.setdefault('page', f"{obj['id'].lower()}-{slug}.html")
        if kind == 'dashboards':
            assert re.fullmatch(r'D\d{2,}', obj['id']), 'dashboard ids are D01, D02 ...'
            obj.setdefault('roles', []); obj.setdefault('screens', []); obj.setdefault('fr_ids', []); obj.setdefault('panels', []); obj.setdefault('purpose', '')
            for a in obj['roles']: self.item('actors', a)
        if kind == 'visuals':
            assert obj.get('kind') in VISUAL_KINDS, f"visual kind must be one of {VISUAL_KINDS}"
            if obj['kind'] == 'ia':
                assert obj.get('role'), 'an information architecture needs role: the actor id'
                obj.setdefault('roles', [obj['role']])          # several actors may share one IA (same menus)
                for a in obj['roles']: self.item('actors', a)
                obj.setdefault('ia_kind', 'signin')             # v2.4: signin | capability (reached from other IAs' menus)
                assert obj['ia_kind'] in IA_KINDS, f'ia_kind must be one of {IA_KINDS}'
            obj.setdefault('purpose', ''); obj.setdefault('spec', {}); obj.setdefault('fr_ids', [])
            slug = re.sub(r'[^a-z0-9]+', '-', obj['title'].lower()).strip('-')[:48]
            obj.setdefault('page', f"{obj['id'].lower()}-{slug}.html")
        items.append(obj)
        return obj

    @staticmethod
    def _field(it, f):
        return ' | '.join(it.get('main_path', [])) if f == 'steps' else str(it.get(f, '') or '')

    @classmethod
    def _item_text(cls, kind, it, fields=None):
        out = []
        for f in fields or STRUCT_TEXT[kind]:
            v = cls._field(it, f)
            if v: out.append(f'{f}: {v}')
        return '; '.join(out)

    def update_item(self, kind, item_id, changes, session, ts, reason, status=None):
        """Change fields in place and log was/now (never delete). Returns the trail entry."""
        it = self.item(kind, item_id)
        before = {f: self._field(it, f) for f in STRUCT_TEXT[kind]}
        prev_status = it.get('status')
        it.update(changes)
        if status: assert status in STATUSES; it['status'] = status
        changed = [f for f in STRUCT_TEXT[kind] if self._field(it, f) != before[f]]
        prev = '; '.join(f'{f}: {before[f]}' for f in changed if before[f]) or '(not described)'
        new = self._item_text(kind, it, changed) if changed else 'diagram and links updated'
        entry = {'type': 'override', 'session': session, 'ts': ts, 'version': None, 'previous': prev,
                 'new': new, 'reason': reason, 'status_from': prev_status, 'status_to': it['status'], 'fields': changed}
        it['revisions'].append(entry)
        return entry

    # ---- swimlanes (v1.8): compact rows -> lanes and steps on the fixed grid
    def set_swimlane(self, workflow_id, lanes, rows, session=None, ts='', reason='Swimlane drawn from the main path.'):
        """Draw a workflow's swimlane from compact rows, one per step, in order (column = position):
            (lane, kind, text, refs, data=None, no_to=None, goto=None)
        lanes: [(id, label, kind)] with kind actor | engine | screen | data (or dicts). kind of a row: start | human |
        auto | decision | end | optional. A decision goes Yes to the next row and No to row `no_to` (1-based); `goto`
        sends a row back (or on) to row N instead of the next one; `data` adds a data step under the same column
        ("reads M1 · writes T2"). Logged in Appendix A. Returns the steps."""
        w = self.item('workflows', workflow_id)
        lanes = [l if isinstance(l, dict) else {'id': l[0], 'label': l[1], 'kind': l[2]} for l in lanes]
        ids = {l['id'] for l in lanes}
        steps = []
        for i, row in enumerate(rows, 1):
            row = list(row) + [None] * (7 - len(row))
            lane, kind, text, refs, data, no_to, goto = row[:7]
            assert lane in ids, f'{workflow_id} row {i}: unknown lane {lane}'
            assert kind in ('start', 'human', 'auto', 'decision', 'end', 'optional'), f'{workflow_id} row {i}: kind {kind}'
            assert len(text) <= 120, f'{workflow_id} row {i}: text over 120 characters'
            st = {'id': f's{i}', 'col': i, 'lane': lane, 'kind': kind, 'text': text}
            if refs: st['refs'] = refs
            nxt = []
            if goto: nxt.append({'to': f's{goto}'})
            elif i < len(rows) and kind != 'end':
                nxt.append({'to': f's{i + 1}', 'label': 'Yes'} if kind == 'decision' else {'to': f's{i + 1}'})
            if kind == 'decision' and no_to: nxt.append({'to': f's{no_to}', 'label': 'No'})
            if nxt: st['next'] = nxt
            steps.append(st)
            if data:
                dl = [l['id'] for l in lanes if l['kind'] == 'data']
                assert dl, f'{workflow_id}: a data step needs a lane of kind data'
                steps.append({'id': f'd{i}', 'col': i, 'lane': dl[0], 'kind': 'data', 'text': data})
        had = bool(w.get('steps'))
        w['lanes'], w['steps'] = lanes, steps
        w.setdefault('revisions', []).append({'type': 'override', 'session': session, 'ts': ts, 'version': None,
                                              'previous': 'swimlane (earlier version)' if had else '(no swimlane)',
                                              'new': f'swimlane of {len(rows)} steps in {len(lanes)} lanes', 'reason': reason,
                                              'status_from': w.get('status'), 'status_to': w.get('status'), 'fields': []})
        return steps

    def confirm_item(self, kind, item_id, session, ts, note=''):
        """A meeting confirmed an indicative / analyst item as described: status -> stated."""
        it = self.item(kind, item_id)
        it['revisions'].append({'type': 'confirmed', 'session': session, 'ts': ts, 'version': None,
                                'previous': it.get('status'), 'new': 'stated', 'reason': note or 'Confirmed in the session.'})
        it['status'] = 'stated'; it['confirmed_in'] = session

    def mark_differs(self, kind, item_id, changes, session, ts, reason, oi_id):
        """The meeting changed an item that came from a source document (SOW): log, flag as possible CR, link the OI."""
        e = self.update_item(kind, item_id, changes, session, ts, reason, status='differs')
        it = self.item(kind, item_id)
        it.setdefault('source_text', e['previous']); it['frd_text'] = e['new']
        it['oi'] = oi_id
        return e

    def map_feature(self, feature_id, family):
        """An imported / analyst feature is realised by an FR family (a requirement section), e.g. 'FR-004'."""
        assert any(family in s.get('fr_ids', []) for s in self.d['sections']), f'no section carries {family}'
        self.item('features', feature_id)['family'] = family

    def link_feature(self, feature_id, fr_ids):
        f = self.item('features', feature_id)
        for x in fr_ids:
            self.requirement(x)
            if x not in f['fr_ids']: f['fr_ids'].append(x)

    def feature_of(self, fr_id):
        return [f['id'] for f in self.structure()['features'] if fr_id in f.get('fr_ids', [])]

    def differences(self):
        """Appendix D rows: structure items that differ from their source, and requirements contradicting a reference."""
        rows = []
        for kind in STRUCT_KINDS:
            for it in self.d.get('structure', {}).get(kind, []):
                if it.get('status') == 'differs':
                    last = [e for e in it['revisions'] if e.get('status_to') == 'differs'][-1]
                    rows.append({'item': f"{STRUCT_LABEL[kind]} {it['id']}", 'source': it.get('source_ref', ''),
                                 'source_text': it.get('source_text', last['previous']), 'frd_text': it.get('frd_text', last['new']),
                                 'session': last['session'], 'ts': last.get('ts', ''), 'oi': it.get('oi', '')})
        for s in self.d['sections']:
            for r in s.get('requirements', []):
                for l in r.get('related_refs', []):
                    if l['relation'] == 'contradicts':
                        ref = self.reference(l['ref'])
                        rows.append({'item': r['id'], 'source': f"{self.reference_doc_title(ref['doc'])} {ref['id']}",
                                     'source_text': ref['text'], 'frd_text': r['text'], 'session': l.get('session') or '',
                                     'ts': '', 'oi': l.get('oi', '')})
        return rows

    def coverage(self):
        """Integrated workflows x module workflows: {ibw_id: [w ids]} plus module workflows no scenario uses."""
        wf = self.d.get('structure', {}).get('workflows', [])
        ibw = {w['id']: w.get('uses', []) for w in wf if w.get('kind') == 'integrated'}
        mods = [w['id'] for w in wf if w.get('kind') != 'integrated']
        used = {x for u in ibw.values() for x in u}
        return ibw, mods, [w for w in mods if w not in used]

    def finalise(self, force=False):
        left = self.unresolved_empties() if self.fixed_template() else []
        if left and not force:
            raise ValueError('decide these empty parts before finalising (set_empty na / tbc): ' + ', '.join(left))
        self.meta['status'] = 'Final'

    # ------------------------------------------------------------ derived views
    def revision_trail(self):
        """[(fr_id, section_no, [entries...])] for every requirement with history, in document order."""
        out = []
        for s in self.d['sections']:
            for r in s.get('requirements', []):
                if r.get('revisions'):
                    out.append((r['id'], self.section_label(s), r['revisions']))
        for d in self.d['definitions']:
            if d.get('revisions'):
                out.append((f'Definition: {d["term"]}', 2, [dict(e, type='override') for e in d['revisions']]))
        for kind in STRUCT_KINDS:
            for it in self.d.get('structure', {}).get(kind, []):
                revs = [e for e in it.get('revisions', []) if e['type'] != 'imported']
                if revs:
                    out.append((f"{STRUCT_LABEL[kind]} {it['id']}", self.structure_section_no(kind, it), revs))
        return out


if __name__ == '__main__':
    m = Master.load(sys.argv[1])
    print(json.dumps(m.index(), indent=2))
