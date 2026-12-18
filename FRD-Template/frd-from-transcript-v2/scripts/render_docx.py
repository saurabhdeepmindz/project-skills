"""
render_docx.py - render the JSON master into the house-format Word document.

    python3 render_docx.py <master.json> <out.docx> [--img-dir DIR]

The whole document is regenerated from the master every run (cover, history, TOC,
sections, open issues, revision trail). Figures are read from `file` (relative to
--img-dir, default: the master's folder) or from an inline `data_uri`.
"""
import sys, os, base64, io, types, argparse
from docx import Document
from docx.shared import Emu
from docx.oxml import parse_xml
from docx.oxml.ns import qn
import fmt, frd_new
from frd_model import Master
import structure_view as sv

FULL_W = 5943600


def section_heading(m, s):
    """'7. FR-005: Title' (legacy) or '7.3 FR-005: Title' (feature inside module 7)."""
    fr = ' / '.join(s.get('fr_ids', []))
    lab = m.section_label(s)
    nested = m.module_layout() and s.get('module')
    return f"{lab}{'' if nested else '.'} {fr + ': ' if fr else ''}{s['title']}"


def toc_entries(m):
    """(level, text) for the TOC. Module layout lists modules, their sub-sections and features (feature sub-sections omitted)."""
    out = [(1, '1. Introduction'), (2, '1.1 Purpose'), (2, '1.2 Scope'), (2, '1.3 Source Sessions'),
           (1, '2. Definitions')]
    layman = m.meta.get('layman', True)
    if m.module_layout():
        out += sv.front_blocks(m)[1]
        for mod in m.modules_in_order():
            out += sv.module_toc(m, mod)
            for s in m.module_sections(mod['id']):
                out.append((2, section_heading(m, s)))
            out += sv.module_tail_toc(m, mod)
        out += sv.visual_blocks(m)[1]
        out += sv.overall_workflows_blocks(m)[1]
    else:
        for s in m.d['sections']:
            out.append((1, section_heading(m, s)))
            for lvl, t in subsection_titles(m, s, layman):
                out.append((2, t))
        out += sv.visual_blocks(m)[1]
    out.append((1, f'{next_no(m)}. Open Issues'))
    out += sv.client_query_blocks(m)[1]
    if m.revision_trail() or m.fixed_template():
        out.append((1, 'Appendix A. Revision Trail'))
    out.append((1, 'Appendix B. Requirement Provenance'))
    if m.d.get('action_items') or m.fixed_template():
        out.append((1, 'Appendix C. Action Items'))
    out += sv.appendix_d_blocks(m)[1]
    return out


def next_no(m):
    """Number of the Open Issues section."""
    return m.open_issues_no()


def feature_parts(m, s):
    """Tables after Functional Requirements in their printed order: reference tables first, then the screen field
    reference. Fixed template (v1.6): when there is no screen field table, an explicit statement takes its place.
    Returns [(title, table_or_None, empty_message_or_None)]."""
    tabs = s.get('tables', [])
    other = [t for t in tabs if not m.is_screen_table(t)]
    scr = [t for t in tabs if m.is_screen_table(t)]
    out = [(t['title'], t, None) for t in other + scr]
    if not scr and m.fixed_template():
        out.append(('Screen Field Reference', None, m.empty_message(s, 'screen_fields')))
    return out


def subsection_titles(m, s, layman):
    no = m.section_label(s); k = 1; out = [(2, f'{no}.{k} Overview')]
    if layman:
        k += 1; out.append((2, f'{no}.{k} Layman Description'))
    k += 1; out.append((2, f'{no}.{k} Functional Requirements'))
    for title, _, _ in feature_parts(m, s):
        k += 1; out.append((2, f'{no}.{k} {title}'))
    return out


def figure_bytes(fig, img_dir):
    if fig.get('data_uri'):
        return base64.b64decode(fig['data_uri'].split(',', 1)[1])
    with open(os.path.join(img_dir, fig['file']), 'rb') as f:
        return f.read()


def render(master_path, out_path, img_dir=None):
    m = Master.load(master_path)
    meta = m.meta
    img_dir = img_dir or os.path.dirname(os.path.abspath(master_path))
    sessions = m.d['sessions']
    source = '; '.join(f"Session {s['id']} - {s['source']}" for s in sessions) or 'No session yet'

    args = types.SimpleNamespace(
        project=meta['project'], module=meta['module'], module_long=meta.get('module_long', ''),
        system=meta.get('system', ''), author=meta['author'], source=source, date=meta['date'], out=out_path,
        version=meta['version'], status=meta['status'], layman=meta.get('layman', True),
        doc_based=bool(sessions) and all(x.get('kind') == 'document' for x in sessions),
        history_rows=[(h['version'], h['date'], h['author'], h['summary']) for h in m.d['history']] or None)
    frd_new.build(args)

    doc = Document(out_path)
    body = doc.element.body
    sectPr = body.find(qn('w:sectPr'))
    add = sectPr.addprevious

    def figure(fig):
        doc.add_picture(io.BytesIO(figure_bytes(fig, img_dir)), width=Emu(fig.get('width_emu', FULL_W)))
        pic = None
        for el in reversed(list(body)):
            if el.tag == qn('w:p') and el.find('.//' + qn('w:drawing')) is not None:
                pic = el; break
        body.remove(pic)
        ppr = pic.find(qn('w:pPr'))
        if ppr is not None: pic.remove(ppr)
        pic.insert(0, parse_xml(fmt.FIGURE_PPR))
        add(pic)
        add(fmt.caption(f"Figure {fig['id']} - {fig['caption']}"))

    def emit(blocks):
        for b in blocks:
            k = b[0]
            if k == 'h1': add(fmt.h1(b[1]))
            elif k == 'h2': add(fmt.h2(b[1]))
            elif k == 'h3': add(fmt.h3(b[1]))
            elif k == 'src': add(fmt.caption_left(b[1]))
            elif k == 'body': add(fmt.body(b[1]))
            elif k == 'note': add(fmt.note(b[1]))
            elif k == 'label': add(fmt.label(b[1]))
            elif k == 'empty': add(fmt.empty(b[1]))
            elif k == 'table': add(fmt.table(b[1], b[2], b[3], cell_styles=b[4]))

    def para(block):
        kind = block.get('kind', 'body')
        if kind == 'note': add(fmt.note(block['text']))
        elif kind == 'bullet': add(fmt.bullet(block['text']))
        else: add(fmt.body(block['text']))

    # ---- TOC
    for lvl, t in toc_entries(m):
        add(fmt.toc(t, lvl))

    # ---- 1 Introduction
    add(fmt.h1('1. Introduction'))
    add(fmt.h2('1.1 Purpose'))
    add(fmt.body(m.d['intro']['purpose']))
    for n in m.d['intro'].get('notes', []):
        add(fmt.note(n))
    add(fmt.h2('1.2 Scope'))
    for b in m.d['intro']['scope']:
        add(fmt.bullet(b))
    add(fmt.h2('1.3 Source Sessions'))
    add(fmt.table(['Session', 'Date / Duration', 'Source', 'Speakers'],
                  [[s['id'], s.get('date', ''), s.get('source', ''), s.get('speakers', '')] for s in sessions],
                  fmt.HISTORY_W, col_styles=[(fmt.BLACK, False)] * 4))
    if m.d['intro'].get('source_note'):
        add(fmt.note(m.d['intro']['source_note']))

    # ---- 2 Definitions
    add(fmt.h1('2. Definitions'))
    add(fmt.table(['Term', 'Meaning'],
                  [[d['term'], d['meaning']] for d in m.d['definitions']], fmt.DEF_W,
                  col_styles=[(fmt.BLACK, False), (fmt.BLACK, False)]))
    if m.d['intro'].get('definitions_note'):
        add(fmt.note(m.d['intro']['definitions_note']))

    # ---- requirement (feature) sections; in module layout they sit inside their module
    layman = meta.get('layman', True)

    def feature(s, nested):
        H, Hs = (fmt.h2, fmt.h3) if nested else (fmt.h1, fmt.h2)
        no = m.section_label(s); k = 1
        add(H(section_heading(m, s)))
        src = ', '.join(m.session_label(x) for x in m.section_sessions(s))
        if src: add(fmt.caption_left(f'Source: {src}'))
        tl = sv.tag_line(s)
        if tl: add(fmt.caption_left(tl))
        si = sv.shown_in(m, s)
        if si: add(fmt.note(si))
        add(Hs(f'{no}.{k} Overview'))
        for b in s.get('overview', []): para(b)
        for f in s.get('figures', []): figure(f)
        if layman:
            k += 1
            add(Hs(f'{no}.{k} Layman Description', color=fmt.TEAL))
            caps = s.get('layman', [])
            for i, c in enumerate(caps):
                add(fmt.layman_body(c.get('lead', ''), c['explanation']))
                add(fmt.layman_example(c['example'], fmt.example_ref(no, i) if len(caps) > 1 else None))
        k += 1
        add(Hs(f'{no}.{k} Functional Requirements'))
        for r in s.get('requirements', []):
            rev = len([e for e in r.get('revisions', []) if e['type'] != 'rejected-alternative'])
            label = f"{r['id']}: "
            if r.get('kind') == 'blue': add(fmt.fr_blue(label, r['text'], rev))
            else: add(fmt.fr(label, r['text'], rev))
            if r.get('source_text'): add(fmt.note(f"Source wording: {r['source_text']}"))
        for title, t, msg in feature_parts(m, s):
            k += 1
            add(Hs(f'{no}.{k} {title}'))
            if t is None:
                add(fmt.empty(msg)); continue
            if t.get('note'): add(fmt.note(t['note']))
            styles = [(fmt.BLUE, True) if c == 'blue' else (fmt.BLACK, False) for c in t['col_styles']]
            add(fmt.table(t['headers'], t['rows'], t['widths'], col_styles=styles))
            if t.get('after_note'): add(fmt.note(t['after_note']))
        for a in s.get('amendments', []):
            add(Hs(f"Amendments from Session {a['session']}", color=fmt.NAVY))
            add(fmt.body(a['text']))

    if m.module_layout():
        emit(sv.front_blocks(m)[0])
        for mod in m.modules_in_order():
            emit(sv.module_head_blocks(m, mod))
            for s in m.module_sections(mod['id']): feature(s, True)
            emit(sv.module_tail_blocks(m, mod))
        emit(sv.visual_blocks(m)[0])
        emit(sv.overall_workflows_blocks(m)[0])
    else:
        for s in m.d['sections']: feature(s, False)
        emit(sv.visual_blocks(m)[0])

    # ---- Open Issues
    add(fmt.h1(f'{next_no(m)}. Open Issues'))
    if not m.d['open_issues'] and m.fixed_template():
        add(fmt.empty(m.empty_message(m.d, 'open_issues', 'No open issue has been raised.')))
    by_session = {}
    for o in m.d['open_issues']:
        by_session.setdefault(o['session'], []).append(o)
    for sid in sorted(by_session):
        add(fmt.body(f'From {m.session_label(sid)}:'))
        rows = []
        for o in by_session[sid]:
            desc = o['description']
            pri = o.get('priority', '')
            if o.get('status') == 'resolved':
                pri = 'Resolved'
                desc += f" Resolved in Session {o['resolved_in']}: {o['resolution']}"
            rows.append([o['id'], pri, desc, o.get('owner', '')])
        add(fmt.table(['ID', 'Priority', 'Description', 'Owner'], rows, fmt.OI_W,
                      col_styles=[(fmt.BLACK, False)] * 4))

    # ---- Queries for the customer (v1.15)
    emit(sv.client_query_blocks(m)[0])

    # ---- Revision Trail
    trail = m.revision_trail()
    if not trail and m.fixed_template():
        add(fmt.h1('Appendix A. Revision Trail'))
        add(fmt.empty(m.empty_message(m.d, 'appendix_a', 'No requirement, definition or item has been revised since it was first written.')))
    if trail:
        add(fmt.h1('Appendix A. Revision Trail'))
        add(fmt.note('Note: Every change to a requirement after it was first written is listed here, oldest first, '
                     'with the wording before and after and the reason given in the session. Requirements that have '
                     'changed carry a grey [rev N] marker in the body; N is the count of overrides and reverts. '
                     'Alternatives that were raised and dropped within a session are recorded as "considered and rejected".'))
        for fr_id, sec_no, entries in trail:
            add(fmt.body(f'{fr_id} (Section {sec_no})'))
            for i, e in enumerate(entries, 1):
                lab = f"Session {e['session']}" + (f" ({e.get('ts')})" if e.get('ts') else '') + f", v{e['version']} - "
                if e['type'] == 'confirmed':
                    txt = f"Confirmed in the session (was { e['previous'] })." + (f" { e['reason'] }" if e.get('reason') and e['reason'] != 'Confirmed in the session.' else '')
                elif e['type'] == 'rejected-alternative':
                    txt = f"Considered and rejected: \"{e['new']}\" Reason: {e['reason']}"
                elif e['type'] == 'revert':
                    txt = (f"Reverted to the Session {e['reverts_to']} wording. Was: \"{e['previous']}\" "
                           f"Now: \"{e['new']}\" Reason: {e['reason']}")
                else:
                    txt = f"Was: \"{e['previous']}\" Now: \"{e['new']}\" Reason: {e['reason']}"
                add(fmt.trail_entry(lab, txt))

    # ---- Appendix B: provenance
    add(fmt.h1('Appendix B. Requirement Provenance'))
    add(fmt.note('Note: Where each requirement came from - the session and the original meeting date it was discussed in, '
                 'the transcript timestamp cited, whether it was stated by the client (black) or derived by the analyst (blue), '
                 'and how many times it has been revised since. Use it to trace any feature back to its meeting.'))
    sess = {x['id']: x for x in m.d['sessions']}
    with_refs = any(r.get('related_refs') for s in m.d['sections'] for r in s.get('requirements', []))
    rows = []
    for s in m.d['sections']:
        for r in s.get('requirements', []):
            sid = r.get('session') or ''
            md = sess.get(sid, {}).get('meeting_date', '') or sess.get(sid, {}).get('date', '')
            revs = [e for e in r.get('revisions', []) if e['type'] != 'rejected-alternative']
            last = f"; last revised S{revs[-1]['session']}" if revs else ''
            if r.get('origin') == 'reference':
                docs = {m.reference(l['ref'])['doc'] for l in r.get('related_refs', [])}
                row = [r['id'], 'Not discussed - ' + ', '.join(m.reference_doc_title(d) for d in sorted(docs)), '', 'reference', f'{len(revs)}{last}']
            else:
                row = [r['id'], f'S{sid} - {md}', r.get('ts', ''), 'analyst' if r.get('kind') == 'blue' else 'stated', f'{len(revs)}{last}']
            if with_refs:
                row.append(', '.join(l['ref'] + ('' if l['relation'] == 'confirms' else f" ({l['relation']})") for l in r.get('related_refs', [])))
            rows.append(row)
    if with_refs:
        add(fmt.table(['Requirement', 'Session - meeting date', 'Timestamp', 'Origin', 'Revisions', 'Related FR (reference)'], rows,
                      [1500, 2400, 1200, 1000, 1600, 2380], col_styles=[(fmt.BLACK, False)] * 6))
    else:
        add(fmt.table(['Requirement', 'Session - meeting date', 'Timestamp', 'Origin', 'Revisions'], rows,
                      [1700, 3000, 1300, 1400, 2680], col_styles=[(fmt.BLACK, False)] * 5))

    # ---- Appendix C: action items
    if not m.d.get('action_items') and m.fixed_template():
        add(fmt.h1('Appendix C. Action Items'))
        add(fmt.empty(m.empty_message(m.d, 'appendix_c', 'No one has committed to a task in the sessions.')))
    if m.d.get('action_items'):
        add(fmt.h1('Appendix C. Action Items'))
        add(fmt.note('Note: Tasks that individuals committed to in the sessions, with the person responsible. Items are never removed; '
                     'a completed item stays here marked Done with the session in which it was closed.'))
        by = {}
        for a in m.d['action_items']: by.setdefault(a['session'], []).append(a)
        for sid in sorted(by):
            add(fmt.body(f'From {m.session_label(sid)}:'))
            rows = []
            for a in by[sid]:
                st = 'Open' if a.get('status', 'open') == 'open' else f"Done (Session {a.get('closed_in', '')}): {a.get('outcome', '')}"
                task = a['task'] + (f" (S{sid} {a['ts']})" if a.get('ts') else '')
                rows.append([a['id'], task, a.get('owner', ''), a.get('due', '') or '-', st])
            add(fmt.table(['ID', 'Task', 'Owner', 'Due', 'Status'], rows, [1000, 4200, 1900, 1080, 1900],
                          col_styles=[(fmt.BLACK, False)] * 5))

    # ---- Appendix D: differences from source documents (v1.5)
    emit(sv.appendix_d_blocks(m)[0])

    body.remove(sectPr); body.append(sectPr)
    doc.save(out_path)
    return out_path


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('master'); ap.add_argument('out'); ap.add_argument('--img-dir')
    a = ap.parse_args()
    print('rendered', render(a.master, a.out, a.img_dir))
