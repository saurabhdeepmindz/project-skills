"""plan_from_handover.py - turn the wireframe hand-over (hf-handover.json from frd-from-transcript-v2 >= 2.4) into a
per-IA build plan and, with --write, a build-folder skeleton.

    python plan_from_handover.py <hf-handover.json>                       # print the plan (markdown)
    python plan_from_handover.py <hf-handover.json> --write <build dir> [--folders "V02=02-Approver,V04=04-Tracker"]

The plan lists, per IA: roles, kind (signs in / capability reached from ... / variant of ...), the screens in menu order
with their states (drawn or not), the proposed HF ids and the open customer queries. --write creates <build dir>/<IA
folder>/hf-ia.json (code, label, role, nav from the menu, screens) and one page stub p<NN>.py per screen with one
data-view per state. It never overwrites an existing file. Without hf-handover.json (older FRD skill, or wireframes made
another way) write the same plan by hand from the IA diagrams and the annotated wireframes.
"""
import json, os, re, sys


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def code_of(ia):
    """hf_code from the FRD (preferred) or a fallback from the IA label: 'IA 02 - Approver' -> 'APP'."""
    if ia.get('code'): return ia['code']
    lab = re.sub(r'^IA\s*\d+\s*[-:]\s*', '', ia['label'], flags=re.I)
    return re.sub(r'[^A-Z]', '', lab.upper())[:3] or 'SCR'


def is_login(s):
    return any(r[1] == '#login' for r in s.get('ia', [])) or (not s.get('ia') and 'sign in' in s.get('title', '').lower())


def num(wid):
    m = re.search(r'(\d+)$', wid)
    return m.group(1) if m else wid


def ia_screens(h, ia):
    """v1.1: the hand-over lists one representative screen per menu item in ia['screens']; the full map is in each screen's own
    'ia' field. Use both, so no screen of the IA is left out of the plan and the page stubs."""
    ids = list(ia.get('screens', []))
    extra = [w for w, s in h['screens'].items() if w not in ids and any(x[0] == ia['id'] for x in s.get('ia', []))]
    return ids + sorted(extra, key=lambda w: int(re.search(r'(\d+)$', w).group(1)) if re.search(r'(\d+)$', w) else 0)


def plan(h, folders):
    out = [f"# High-fidelity build plan - {h.get('project', '')} (FRD v{h.get('version', '')})", '']
    vlabel = {i['id']: i['label'] for i in h['ias']}
    for ia in h['ias']:
        code = code_of(ia)
        kind = {'signin': 'signs in'}.get(ia['ia_kind'], ia['ia_kind'])
        if ia['ia_kind'] == 'capability':
            kind += ' - reached from ' + ', '.join(vlabel.get(x, x) for x in ia.get('reached_from', []))
        if ia.get('variant_of'):
            kind += ' - variant of ' + vlabel.get(ia['variant_of'], ia['variant_of'])
        out += [f"## {ia['label']} ({ia['id']}) -> folder {folders.get(ia['id'], '?')}, code {code}{'' if ia.get('code') else ' (proposed - set hf_code on the IA)'}",
                f"Roles: {', '.join(r['name'] for r in ia['roles'])} · {kind} · landing: {ia.get('landing') or '-'}", '',
                '| Screen | HF id | States | Open queries |', '|---|---|---|---|']
        for wid in ia_screens(h, ia):
            s = h['screens'].get(wid, {})
            if s.get('kind') == 'outside' or is_login(s):
                continue
            sts = ', '.join(x['id'] + ('' if x.get('drawn', True) else ' (not drawn)') for x in s.get('states', [])) or 'NONE LISTED - ask'
            qs = [q['id'] for q in h['queries'] if q['wf'] == wid and q.get('status') != 'answered']
            hf = (s.get('hf') or {}).get('id') or f"HF-{code}-{num(wid)}"
            out.append(f"| {wid} {s.get('title', '')} | {hf} | {sts} | {', '.join(qs) or '-'} |")
        out.append('')
    gaps = [w for w, s in h['screens'].items() if s.get('kind') == 'gap']
    if gaps:
        out += ['Gap screens (a workflow needs them, no IA has them): ' + ', '.join(gaps), '']
    return '\n'.join(out)


STUB = '''from hfkit import *

# {wid} {title} - built from wireframe {page}. One data-view per state; replace the placeholders with the screen.
main = crumbs({crumb}'{title}') + views(
{views})
js = r"""
window.onState = function (s, v) {{ }};
"""
page('{file}', '{title}', '{nav}', sid('{n}'), '{page}',
     states({states}), main, {mods}, js,
     desc='{headline}')
'''


def write(h, bdir, folders):
    os.makedirs(bdir, exist_ok=True)
    for ia in h['ias']:
        folder = folders.get(ia['id'])
        if not folder:
            print(f"skip {ia['id']} {ia['label']}: no folder given (--folders {ia['id']}=NN-Name)"); continue
        d = os.path.join(bdir, folder); os.makedirs(d, exist_ok=True)
        code = code_of(ia)
        screens, nav, pages = {}, [], []
        landing = None
        for wid in ia_screens(h, ia):
            s = h['screens'].get(wid, {})
            if s.get('kind') == 'outside' or is_login(s):
                continue
            n = num(wid); sid = f'{code}-{n}'
            file = f"HF-{code}-{n}-{slug(s.get('title', wid))[:40]}.html"
            landing = landing or file
            screens[sid] = {'title': s.get('title', ''), 'source': f"Wireframe {wid}", 'workflow': '', 'wireframe': s.get('page', '')}
            nav.append({'id': slug(s.get('title', wid))[:12], 'label': s.get('title', wid), 'icon': 'file', 'href': file})
            mod = f'p{n}'; pages.append(mod)
            p = os.path.join(d, mod + '.py')
            if not os.path.exists(p):
                sts = s.get('states') or [{'id': 'main', 'label': s.get('title', 'Main')}]
                vs = ',\n'.join(f"    {re.sub(r'[^a-z0-9_]', '_', x['id'])}=card('{x['label']}', '<p class=\"muted\">State {x['id']}: build from the wireframe.</p>')"
                                for x in sts if not x.get('modal'))
                st = ', '.join("('" + x['id'] + "', '" + x['label'].replace("'", "") + "'" + (", '" + (x.get('view') or sts[0]['id']) + "'" if x.get('view') or x.get('modal') else '') +
                               (", '" + re.sub(r'[^a-zA-Z0-9]', '', x['id']) + "M'" if x.get('modal') else '') + ')' for x in sts)
                mods = ' + '.join("modal('" + re.sub(r'[^a-zA-Z0-9]', '', x['id']) + "M', '" + x['label'].replace("'", "") + "', '<p>Build from the wireframe.</p>', " +
                                  "'<button class=\"btn btn-neutral\" type=\"button\" data-close=\"" + re.sub(r'[^a-zA-Z0-9]', '', x['id']) + "M\">Cancel</button>')" for x in sts if x.get('modal')) or "''"
                open(p, 'w', encoding='utf-8').write(STUB.format(wid=wid, title=s.get('title', wid).replace("'", ''), page=s.get('page', ''), file=file,
                                                                 nav=nav[-1]['id'], n=n, states=st, mods=mods, views=vs, headline=(s.get('headline') or '').replace("'", ''),
                                                                 crumb="('Dashboard', '" + landing + "'), " if file != landing else ''))
        cfg = os.path.join(d, 'hf-ia.json')
        if not os.path.exists(cfg):
            json.dump({'code': code, 'label': ia['label'], 'role': (ia['roles'][0] or {}).get('name', ''), 'ia_kind': ia['ia_kind'],
                       'reached_from': [folders.get(x, x) for x in ia.get('reached_from', [])], 'variant_of': folders.get(ia.get('variant_of'), '') if ia.get('variant_of') else None,
                       'ia_png': '', 'wireframes': 'wireframes/', 'pages': pages, 'screens': screens,
                       'shell': {'nav': nav, 'notifications': []},
                       'index': {'intro': '', 'how_to_review': '', 'links': [], 'decisions': [], 'notes': []}},
                      open(cfg, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f"{folder}: hf-ia.json + {len(pages)} page stubs")


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    h = json.load(open(a[0], encoding='utf-8'))
    folders = {}
    if '--folders' in a:
        folders = dict(x.split('=', 1) for x in a[a.index('--folders') + 1].split(','))
    print(plan(h, folders))
    if '--write' in a:
        write(h, a[a.index('--write') + 1], folders)
