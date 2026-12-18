"""review_doc.py - Phase A: the per-IA wireframe review document, and reading the team's answers back.

    python review_doc.py build <review.json> <out.docx>          # write the review for the team
    python review_doc.py answers <answered.docx> [<out.json>]    # read the Team input column back

review.json (see templates/review.example.json): title, subtitle, summary, how_to_respond[], paths{wireframes,workflows},
workflows[{id, wireframes, status, input}], decisions[{id, decision, detail, options[]}], gaps_intro,
gaps[{id, screen, gap, fixed}], dependencies[{ia, screens, why, input}], changes_intro, changes[{wireframe, change, also}].

Every decision row has a yellow "Team input" cell holding the suggested response ("Choose one: ..." + options). The team
keeps one option, edits it or writes its own under it. `answers` returns, per decision: the answer text (what was written
after the suggested options), the raw cell, and a flag: answered / no-answer / check (the answer adds a condition, a
question or a clarification - read it before building; never treat "check" as a plain yes).
"""
import json, re, sys
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

YELLOW, HEAD, NAVY = 'FFF2CC', 'DCE6F1', RGBColor(0x1F, 0x38, 0x64)


def shade(cell, hexfill):
    tc = cell._tc.get_or_add_tcPr(); s = OxmlElement('w:shd')
    s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), hexfill); tc.append(s)


def para(cell_or_doc, text, bold=False, size=10, color=None, first=False):
    p = cell_or_doc.paragraphs[0] if first and cell_or_doc.paragraphs and not cell_or_doc.paragraphs[0].text else cell_or_doc.add_paragraph()
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    return p


def table(doc, headers, rows, widths, input_col=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; shade(c, HEAD); para(c, h, bold=True, size=9.5, first=True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            lines = v if isinstance(v, list) else [v]
            for j, line in enumerate(lines):
                para(cells[i], str(line), size=9.5, first=(j == 0), bold=(i == 0 and j == 0))
            if input_col is not None and i == input_col:
                shade(cells[i], YELLOW)
    t.autofit = False
    grid = t._tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn('w:gridCol'))):
        gc.set(qn('w:w'), str(int(widths[i] * 567)))
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def build(spec_path, out):
    s = json.load(open(spec_path, encoding='utf-8'))
    doc = Document()
    for sec in doc.sections:
        sec.left_margin = sec.right_margin = Cm(1.8); sec.top_margin = sec.bottom_margin = Cm(1.6)
    st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10)
    para(doc, s['title'], bold=True, size=18, color=NAVY, first=True)
    para(doc, s.get('subtitle', ''), size=10, color=RGBColor(0x59, 0x59, 0x59))
    if s.get('summary'): para(doc, s['summary'], size=10.5)
    para(doc, 'How to respond', bold=True, size=12, color=NAVY)
    for x in s.get('how_to_respond', ['Write your answer in the Team input column (yellow cells). Each cell has a suggested response - keep one option, edit it, or write your own.',
                                      'Rows marked "No input needed - fixed" are already done; check them in the wireframes and comment only if you disagree.']):
        doc.add_paragraph(x, style='List Bullet')
    if s.get('paths'):
        para(doc, ' · '.join(f"{k.capitalize()}: {v}" for k, v in s['paths'].items()), size=9.5, color=RGBColor(0x59, 0x59, 0x59))
    para(doc, '1. Workflow ↔ wireframe check', bold=True, size=13, color=NAVY)
    table(doc, ['Workflow', 'Wireframes', 'Status', 'Team input (suggested response)'],
          [[w['id'], w.get('wireframes', ''), w.get('status', ''), w.get('input', '')] for w in s.get('workflows', [])], [4, 2.6, 7.4, 3.6], input_col=3)
    para(doc, '2. Decisions needed', bold=True, size=13, color=NAVY)
    rows = []
    for d in s.get('decisions', []):
        opts = d.get('options') or []
        sug = (['Choose one:'] + ['• ' + o for o in opts]) if len(opts) > 1 else (opts or ['Accepted / edit — ' + d.get('suggestion', '')])
        rows.append([d['id'], d['decision'], d.get('detail', ''), sug])
    table(doc, ['#', 'Decision', 'Detail', 'Team input (suggested response)'], rows, [1.6, 3.6, 6.4, 6], input_col=3)
    para(doc, '3. Gaps in the wireframes', bold=True, size=13, color=NAVY)
    if s.get('gaps_intro'): para(doc, s['gaps_intro'], size=9.5)
    table(doc, ['#', 'Screen', 'Gap', 'Team input (suggested response)'],
          [[g['id'], g.get('screen', ''), [g['gap']] + ([g['fixed']] if g.get('fixed') else []), g.get('input', 'No input needed — fixed' if g.get('fixed') else 'Decide: ...')] for g in s.get('gaps', [])],
          [1.6, 3, 8.6, 4.4], input_col=3)
    if s.get('dependencies'):
        para(doc, '4. Dependencies on other IAs\' screens', bold=True, size=13, color=NAVY)
        table(doc, ['IA', 'Screens', 'Why this IA depends on it', 'Team input (suggested response)'],
              [[x['ia'], x.get('screens', ''), x.get('why', ''), x.get('input', '—')] for x in s['dependencies']], [3, 3, 7.6, 4], input_col=3)
    if s.get('changes'):
        para(doc, f"{5 if s.get('dependencies') else 4}. What was changed in the wireframes", bold=True, size=13, color=NAVY)
        if s.get('changes_intro'): para(doc, s['changes_intro'], size=9.5)
        table(doc, ['Wireframe', 'Change', 'Same copy also updated in'], [[c['wireframe'], c['change'], c.get('also', '')] for c in s['changes']], [3.4, 10, 4.2])
    doc.save(out)
    print(f"review written: {out} ({len(s.get('decisions', []))} decisions, {len(s.get('gaps', []))} gaps)")


OPT = re.compile(r'^(choose one|•|-\s|accepted\s*/\s*edit|no input needed)', re.I)
CHECK = re.compile(r'\b(but|except|unless|only if|clarif|confirm|depends|tbd|to be decided|\?|however|small change|edit:)', re.I)


def answers(path, out=None):
    doc = Document(path); res = []
    for t in doc.tables:
        hdr = [c.text.strip().lower() for c in t.rows[0].cells]
        if not hdr or not hdr[-1].startswith('team input'):
            continue
        for r in t.rows[1:]:
            cells = r.cells; rid = cells[0].paragraphs[0].text.strip() if cells[0].paragraphs else cells[0].text.strip()
            ps = [p.text.strip() for p in cells[-1].paragraphs if p.text.strip()]
            raw = '\n'.join(ps)
            last_opt = max([i for i, p in enumerate(ps) if OPT.match(p) or p.lower().startswith('other:')] or [-1])
            ans = '\n'.join(ps[last_opt + 1:]).strip()
            if not ans and len(ps) == 1 and not OPT.match(ps[0]):
                ans = ps[0]
            fixed = raw.lower().startswith('no input needed')
            flag = 'fixed' if fixed and not ans else ('no-answer' if not ans else ('check' if CHECK.search(ans) or len(ans) > 60 and not ans.lower().startswith('accepted') else 'answered'))
            if ans and re.match(r'^accepted\b', ans, re.I) and len(ans) > 12:
                flag = 'check'        # "Accepted with a small clarification ..." - read it
            res.append({'id': rid, 'topic': cells[1].text.strip()[:80], 'answer': ans, 'flag': flag, 'raw': raw})
    if out:
        json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for x in res:
        print(f"{x['flag']:10} {x['id']:10} {x['topic'][:40]:40} {x['answer'][:90].replace(chr(10), ' / ')}")
    n = {k: sum(1 for x in res if x['flag'] == k) for k in ('answered', 'check', 'no-answer', 'fixed')}
    print(f"\n{n['answered']} answered, {n['check']} to read (conditions / clarifications), {n['no-answer']} without answer, {n['fixed']} fixed rows")
    return res


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == 'build': build(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'answers': answers(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else: sys.exit(__doc__)
