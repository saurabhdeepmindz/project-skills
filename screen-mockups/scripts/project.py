"""
project.py - the project file the screen-mockups skill reads and writes.

The project file is JSON. It can be
  * an FRD master written by another skill (for example frd-from-transcript): the mockups live in
    structure.wireframes / structure.customer_queries / structure.wireframe_pages next to the FRD content, or
  * a standalone file made with new_project.py, holding only what the mockups need:
        {"meta": {"project", "vendor", "version"},
         "sections": [],                                  # optional FRD sections (fr_ids, requirements)
         "open_issues": [],                               # optional
         "structure": {"actors": [{"id", "name"}],
                       "visuals": [{"id": "V01", "kind": "ia", "title", "role", "roles", "spec": {"login", "dashboard",
                                    "groups": [{"name", "screens": [{"name", "functions": [], "frd": []}]}]}}],
                       "workflows": [],                   # optional swimlanes (steps with refs naming screens)
                       "modules": [{"id", "name"}],       # optional
                       "wireframes": [], "customer_queries": [], "wireframe_pages": {}}}

Only this module touches the file, so the mockups work whichever tool wrote the rest of it. Keys this skill does
not know are kept untouched on save.

    from project import Project
    p = Project.load('Acme.master.json')
    p.add_item('wireframes', {...}, status='stated'); p.add_query({...}); p.save()
"""
import json, re, os

WIREFRAME_KINDS = ('screen', 'gap', 'outside')
ACCESS = ('Full', 'View', 'Approve', 'Edit')
STATUS = ('stated', 'analyst', 'indicative', 'depends', 'differs')


class Project:
    def __init__(self, d, path=None):
        self.d, self.path = d, path
        self.bridge = {}                       # optional links / feature sections exported by the FRD tool
        if path:
            b = os.path.join(os.path.dirname(os.path.abspath(path)), 'mockup-bridge.json')
            if os.path.exists(b): self.bridge = json.load(open(b, encoding='utf-8'))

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
        return self.d.setdefault('meta', {})

    def structure(self):
        st = self.d.setdefault('structure', {})
        for k in ('actors', 'modules', 'workflows', 'visuals', 'wireframes', 'customer_queries'):
            st.setdefault(k, [])
        st.setdefault('wireframe_pages', {})
        return st

    def sections(self):
        return self.d.get('sections', [])

    def open_issues(self):
        return self.d.get('open_issues', [])

    def visuals(self, kind=None):
        return [v for v in self.structure()['visuals'] if kind is None or v.get('kind') == kind]

    def wireframes(self, kind=None):
        return [w for w in self.structure()['wireframes'] if not kind or w.get('kind') == kind]

    def item(self, kind, item_id):
        for it in self.structure()[kind]:
            if it['id'] == item_id: return it
        raise KeyError(f'{kind} {item_id}')

    def section_label(self, s):
        """Printed number of a feature section: taken from the bridge file when the FRD tool exported one."""
        fam = (s.get('fr_ids') or [''])[0]
        f = (self.bridge.get('features') or {}).get(fam)
        return f['section'].replace('Section ', '') if f else str(s.get('no', ''))

    # ------------------------------------------------------------ authoring
    def add_item(self, kind, obj, session=None, ts='', status=None, source_ref=None):
        """Add a wireframe (the only kind this skill writes). status: stated | analyst | indicative | depends | differs."""
        assert kind == 'wireframes', 'screen-mockups only adds wireframes; actors, IAs and workflows come from the FRD'
        items = self.structure()['wireframes']
        assert obj['id'] not in [x['id'] for x in items], obj['id']
        assert re.fullmatch(r'WF-\d{2,}', obj['id']), 'wireframe ids are WF-01, WF-02 ...'
        obj.setdefault('kind', 'screen'); assert obj['kind'] in WIREFRAME_KINDS, obj['kind']
        obj.setdefault('ia', []); obj.setdefault('access', {}); obj.setdefault('fr_ids', []); obj.setdefault('spec', {})
        for a in obj['access']: self.item('actors', a)
        assert all(v in ACCESS for v in obj['access'].values()), f'access must be one of {ACCESS}'
        obj.setdefault('status', status or ('stated' if session else 'analyst'))      # same item shape as an FRD master
        assert obj['status'] in STATUS, obj['status']
        obj.setdefault('session', session); obj.setdefault('ts', ts); obj.setdefault('revisions', [])
        if source_ref: obj['source_ref'] = source_ref
        slug = re.sub(r'[^a-z0-9]+', '-', obj['title'].lower()).strip('-')[:44]
        obj.setdefault('page', f"{obj['id'].lower()}-{slug}.html")
        items.append(obj)
        return obj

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
