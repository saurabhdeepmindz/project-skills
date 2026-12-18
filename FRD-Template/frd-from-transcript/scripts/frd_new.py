"""
frd_new.py - create the v1 master FRD with the exact house formatting.

Run once per new customer, before any session content is appended.

    python3 frd_new.py --project "Acme" --module "Order Management" \
        --system "Acme OMS (Vendor / Acme)" --author "Your Name" \
        --source "Requirements Discussion - Session 01 - 12 Aug 2026" \
        --out Acme_OMS_FRD-v1.docx

Produces: page setup, cover page, colour-convention note, Document History table,
Table of Contents block, running header and footer. Section 1 onward is appended
by the session run.
"""
import argparse
from docx import Document
from docx.shared import Emu
from docx.enum.section import WD_SECTION
from docx.oxml import parse_xml
from docx.oxml.ns import qn
import fmt

# Measured from the delivered master - do not change without a reason
PAGE_W, PAGE_H = 7772400, 10058400          # A4
M_L = M_R = 685800
M_T, M_B = 1371600, 762000                  # usable width = 10080 twips


def tab_para(left, right, color=fmt.GREY, sz=18, border_below=False, page_field=False):
    """Header/footer paragraph: left text, right-aligned tail at the text margin."""
    bdr = ('<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" '
           f'w:color="{fmt.NAVY}"/></w:pBdr>') if border_below else ''
    tabs = f'<w:tabs><w:tab w:val="right" w:pos="10080"/></w:tabs>'
    if page_field:
        tail = (fmt.run('Page ', color=color, sz=sz)
                + f'<w:r>{fmt._rpr(False,False,color,sz)}<w:fldChar w:fldCharType="begin"/></w:r>'
                + f'<w:r>{fmt._rpr(False,False,color,sz)}<w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
                + f'<w:r>{fmt._rpr(False,False,color,sz)}<w:fldChar w:fldCharType="end"/></w:r>'
                + fmt.run(' of ', color=color, sz=sz)
                + f'<w:r>{fmt._rpr(False,False,color,sz)}<w:fldChar w:fldCharType="begin"/></w:r>'
                + f'<w:r>{fmt._rpr(False,False,color,sz)}<w:instrText xml:space="preserve"> NUMPAGES </w:instrText></w:r>'
                + f'<w:r>{fmt._rpr(False,False,color,sz)}<w:fldChar w:fldCharType="end"/></w:r>')
    else:
        tail = fmt.run(right, color=color, sz=sz)
    runs = fmt.run(left, bold=True, color=color, sz=sz) + '<w:r><w:tab/></w:r>' + tail
    return parse_xml(f'<w:p {fmt.W}><w:pPr>{tabs}{bdr}'
                     f'<w:spacing w:after="60" w:before="0"/></w:pPr>{runs}</w:p>')


def cover_line(label, value):
    return fmt._p('<w:spacing w:after="60" w:before="60"/>',
                  fmt.run(label, bold=True, color=fmt.GREY, sz=22)
                  + fmt.run(value, color=fmt.NAVY, sz=22))


def convention_text(layman=True, doc_based=False):
    """Cover note on the colour convention: [[(text, colour)]] per paragraph (v1.15.1: document-based wording, no
    Layman sentence when layman = no)."""
    if doc_based:
        first = [('Text in black is stated in a source document (SOW, addendum) or has been agreed by the client. Text in ', 'black'),
                 ('blue italic', 'blue'),
                 (' is a suggestion or design assumption by the analyst that the client has not yet confirmed; each has a query in the '
                  'Queries section. ', 'black')]
    else:
        first = [('Text in ', 'black'), ('blue italic', 'blue'),
                 (' throughout this document represents analyst-generated descriptions of screen fields and behaviour, derived by '
                  'interpreting the session screens and discussion. Text in black is stated directly in the requirements discussions '
                  'or read from a source document on screen. ', 'black')]
    if layman:
        first += [('Text in dark teal', 'teal'),
                  (' marks the Layman Description subsections. These restate each capability in everyday language and give a worked '
                   'example, so that readers outside the project and the implementation team can picture the behaviour without reading '
                   'the specification detail. They are explanatory only and create no requirement.', 'black')]
    return [first]


def build(a):
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Emu(PAGE_W), Emu(PAGE_H)
    s.left_margin, s.right_margin = Emu(M_L), Emu(M_R)
    s.top_margin, s.bottom_margin = Emu(M_T), Emu(M_B)

    # running header / footer
    for p in list(s.header.paragraphs):
        p._p.getparent().remove(p._p)
    s.header._element.append(
        tab_para(f'{a.project} - {a.module}', 'Functional Requirements Document (FRD)',
                 color=fmt.NAVY, border_below=True))
    for p in list(s.footer.paragraphs):
        p._p.getparent().remove(p._p)
    s.footer._element.append(
        tab_para('Confidential - Internal Use Only', '', page_field=True))

    b = doc.element.body
    for p in list(doc.paragraphs):
        p._p.getparent().remove(p._p)

    # ---------------- cover ----------------
    b.append(fmt.spacer())
    b.append(fmt._p('<w:spacing w:after="40" w:before="0"/>',
                    fmt.run(a.project, bold=True, color=fmt.NAVY, sz=56)))        # 28pt
    b.append(fmt._p('<w:spacing w:after="320" w:before="0"/>',
                    fmt.run(a.module_long or a.module, color=fmt.MIDBLUE, sz=40)))  # 20pt
    b.append(fmt.spacer())
    version = getattr(a, 'version', None) or '0.1'
    status = getattr(a, 'status', None) or 'For Review'
    for lab, val in (('Module:  ', a.module), ('System:  ', a.system),
                     ('Source:  ', a.source), ('Version:  ', f'{version} - Draft' if status != 'Final' else f'{version} - Final'),
                     ('Status:  ', status), ('Prepared by:  ', a.author)):
        b.append(cover_line(lab, val))
    b.append(fmt.spacer())

    # ---------------- colour convention ----------------
    b.append(fmt._p('<w:spacing w:after="80" w:before="200"/>',
                    fmt.run('Note on Colour Convention', bold=True, color=fmt.NAVY, sz=20)))
    for txt in convention_text(getattr(a, 'layman', True), getattr(a, 'doc_based', False)):
        b.append(fmt._p(fmt.BODY_PPR, ''.join(fmt.run(t, color={'black': fmt.BLACK, 'blue': fmt.BLUE, 'teal': fmt.TEAL}[c],
                                                          italic=(c == 'blue'), sz=20) for t, c in txt)))

    # ---------------- document history ----------------
    b.append(fmt.h1('Document History'))
    rows = getattr(a, 'history_rows', None) or [('0.1', a.date, a.author, 'Initial draft created from ' + a.source + '.')]
    b.append(fmt.table(
        ['Version', 'Date', 'Author', 'Summary of Change'],
        rows, fmt.HISTORY_W, col_styles=[(fmt.BLACK, False)] * 4))

    # ---------------- table of contents ----------------
    b.append(fmt.h1('Table of Contents'))
    b.append(fmt.note('Note: In Microsoft Word, right-click the TOC entries and select Update '
                      'Field to refresh page numbers.'))

    sect = b.find(qn('w:sectPr'))
    b.remove(sect); b.append(sect)
    doc.save(a.out)
    return a.out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--module', required=True)
    ap.add_argument('--module-long', default='')
    ap.add_argument('--system', required=True)
    ap.add_argument('--author', required=True)
    ap.add_argument('--source', required=True)
    ap.add_argument('--date', default='')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    print('created', build(args))
