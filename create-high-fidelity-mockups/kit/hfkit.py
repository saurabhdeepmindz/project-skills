"""hfkit.py - helpers for writing high-fidelity screens as small Python page modules.

A page module does `from hfkit import *`, builds its HTML from the helpers and calls page(...) once. build.py sets the
context (IA config, output folder) before importing the modules, so the same module can build a variant IA too.
Everything here is client-agnostic; wording and data live in the page modules of the project.
"""
import html, json, os

IA = {}          # the IA config being built (hf-ia.json + project defaults); set by build.py
PROJECT = {}     # hf-project.json
OUT = ''         # output folder of the IA
PAGES = []       # (file, title, sid, wireframe, desc, states) of every page written in this run
E = html.escape


def sid(n):
    """Screen id for this IA (variants get their own code): sid('20') -> 'PRC-20' or 'SP-20'."""
    return f"{IA.get('sid_code') or IA['code']}-{n}"


def is_variant():
    return bool(IA.get('variant_of'))


def ic(name, cls=''):
    return f'<span data-icon="{E(name)}"{" data-icon-cls=" + chr(34) + cls + chr(34) if cls else ""}></span>'


def badge(text, tone='b-neutral', plain=False):
    return f'<span class="badge {tone}{" plain" if plain else ""}">{text}</span>'


def crumbs(*items):
    """crumbs(('Dashboard', 'HF-X-20.html'), 'This page'): a tuple is a link, a string the current page."""
    parts = [f'<a href="{E(i[1])}">{i[0]}</a>' if isinstance(i, tuple) else f'<span>{i}</span>' for i in items]
    return '<nav class="crumbs" aria-label="Breadcrumb">' + ' <span aria-hidden="true">/</span> '.join(parts) + '</nav>'


def head(title, desc='', actions=''):
    return f'<div class="page-head"><div><h1>{title}</h1>{"<p>" + desc + "</p>" if desc else ""}</div>{"<div class=" + chr(34) + "page-actions" + chr(34) + ">" + actions + "</div>" if actions else ""}</div>'


def kpi(label, val, sub='', icon='', tone='', href=''):
    tag, at = ('a', f' href="{E(href)}"') if href else ('div', '')
    ico = f'<span class="ico {tone}" data-icon="{icon}"></span>' if icon else ''
    return f'<{tag} class="kpi"{at}><div class="top"><span class="lbl">{label}</span>{ico}</div><span class="val">{val}</span><span class="sub">{sub}</span></{tag}>'


def tiles(*k, cols=4):
    st = f' style="grid-template-columns:repeat({cols},minmax(0,1fr))"' if cols != 4 else ''
    return f'<section class="tile-grid"{st}>{"".join(k)}</section>'


def card(title, body, sub='', right='', foot='', pad=True, id=''):
    h = f'<div class="card-head"><div><h2>{title}</h2>{"<p>" + sub + "</p>" if sub else ""}</div>{right}</div>' if title else ''
    b = f'<div class="card-body">{body}</div>' if pad else body
    f = f'<div class="card-foot">{foot}</div>' if foot else ''
    return f'<section class="card"{" id=" + chr(34) + id + chr(34) if id else ""}>{h}{b}{f}</section>'


def table(headers, rows, cls=''):
    """headers: list of str (prefix 'num:' / 'act:' for right-aligned); rows: list of lists of cell html or a raw <tr> string."""
    th = ''.join(f'<th class="{h.split(":")[0]}">{h.split(":", 1)[1]}</th>' if h.split(':')[0] in ('num', 'act') else f'<th>{h}</th>' for h in headers)
    al = [h.split(':')[0] if h.split(':')[0] in ('num', 'act') else '' for h in headers]
    tr = ''.join(r if isinstance(r, str) else '<tr>' + ''.join(f'<td class="{al[i]}">{c}</td>' if al[i] else f'<td>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="table-wrap"><table class="tbl {cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def alert(tone, title, body='', icon='info'):
    return f'<div class="alert {tone}">{ic(icon)}<div><b>{title}</b>{body}</div></div>'


def fld(id, label, val='', req=True, help='', kind='textarea', options=None, type='text'):
    rq = '<span class="req">*</span>' if req else ''
    rule = ' data-rule="req"' if req else ''
    if kind == 'select':
        ctl = f'<select class="select" id="{id}"{rule}>' + ''.join(f'<option{" selected" if o == val else ""}>{o}</option>' for o in (options or [])) + '</select>'
    elif kind == 'input':
        ctl = f'<input class="input" id="{id}" type="{type}" value="{E(val)}"{rule}>'
    else:
        ctl = f'<textarea class="textarea" id="{id}"{rule}>{val}</textarea>'
    hp = f'<span class="help">{ic("info", "sm")}{help}</span>' if help else ''
    return f'<div class="field"><label for="{id}">{label}{rq}</label>{ctl}<span class="err">{ic("alertC", "sm")}<span></span></span>{hp}</div>'


def split(left, right):
    return f'<div class="split"><div style="display:grid;gap:24px;min-width:0">{left}</div><aside style="display:grid;gap:24px;min-width:0">{right}</aside></div>'


def timeline(rows):
    """rows: (tone done|cur|err|'', mark, title, sub)."""
    return '<ul class="tl">' + ''.join(f'<li><span class="dot {c}">{m}</span><b>{a}</b><span>{b}</span></li>' for c, m, a, b in rows) + '</ul>'


def modal(id, title, body, foot, wide=False, sub=''):
    s = f'<p class="muted" style="margin:4px 0 0;font-size:var(--fs-2)">{sub}</p>' if sub else ''
    return (f'<div class="scrim" id="{id}"><div class="modal{" wide" if wide else ""}" role="dialog" aria-modal="true" aria-labelledby="{id}-t">'
            f'<div class="modal-head"><div><h2 id="{id}-t">{title}</h2>{s}</div><button class="btn btn-text sm" type="button" data-close="{id}" aria-label="Close">{ic("x")}</button></div>'
            f'<div class="modal-body">{body}</div><div class="modal-foot">{foot}</div></div></div>')


def drawer(id, title, body, foot=''):
    return (f'<div class="scrim drawer-scrim" id="{id}"><aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="{id}-t">'
            f'<div class="modal-head"><h2 id="{id}-t">{title}</h2><button class="btn btn-text sm" type="button" data-close="{id}" aria-label="Close">{ic("x")}</button></div>'
            f'<div class="modal-body">{body}</div>{"<div class=" + chr(34) + "modal-foot" + chr(34) + ">" + foot + "</div>" if foot else ""}</aside></div>')


def views(**v):
    """views(list='<html>', detail='<html>'): sections switched by the states (first one visible)."""
    return ''.join(f'<div data-view="{k}"{"" if i == 0 else " hidden"}>{h}</div>' for i, (k, h) in enumerate(v.items()))


def states(*s):
    """states(('list', 'List'), ('ret', 'Return', 'list', 'retM')) -> the data-states string."""
    enc = lambda x: x.replace('%', '%25').replace(':', '%3A').replace('|', '%7C')   # v1.1: a label may contain a colon or a bar
    return '|'.join(':'.join([x[0], enc(x[1])] + list(x[2:])) if len(x) > 1 else x[0] for x in s)


def page(file, title, nav, sid_, wf, states_, main, modals='', js='', css='', desc=''):
    """Write one screen. nav = menu id to highlight; sid_ = screen id; wf = wireframe file name (in the IA's
    wireframes folder) or ''; states_ = 'id:Label|id:Label:view|id:Label:view:modalId' (first = default)."""
    if is_variant() and IA.get('code') and IA.get('sid_code'):
        sid_ = sid_.replace(IA['base_code'] + '-', IA['sid_code'] + '-', 1)
    fonts = PROJECT.get('fonts_css', '')
    extra_css = ''.join(f'<link rel="stylesheet" href="assets/{c}">' for c in IA.get('css', []))
    doc = f'''<!doctype html>
<html lang="{PROJECT.get('lang', 'en')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} · {E(PROJECT.get('product', {}).get('name', ''))}</title>
<meta name="robots" content="noindex,nofollow">
<meta name="description" content="{E(desc)}">
{'<link rel="stylesheet" href="' + fonts + '">' if fonts else ''}
<link rel="stylesheet" href="assets/hf-tokens.css">
<link rel="stylesheet" href="assets/hf-ui.css">{extra_css}
{"<style>" + css + "</style>" if css else ""}
</head>
<body data-nav="{E(nav)}" data-sid="{E(sid_)}" data-wf="{E(wf)}" data-states="{E(states_)}">
<div class="app"><aside class="side" id="side"></aside>
<div class="main"><div class="proto" id="proto"></div><header class="topbar" id="topbar"></header>
<main class="content" id="main">
{main}
</main></div></div>
{modals}
<div class="toasts" id="toasts" aria-live="polite"></div>
<script src="assets/hf-config.js"></script>
<script src="assets/hf-shell.js"></script>
<script>
var A = window.HF;
{js}
</script>
</body>
</html>
'''
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, file), 'w', encoding='utf-8') as f:
        f.write(doc)
    PAGES.append((file, title, sid_, wf, desc, states_))
    return file
