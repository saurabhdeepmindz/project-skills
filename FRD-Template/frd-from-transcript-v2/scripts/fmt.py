"""
fmt.py - formatting helpers for the FRD.

Every constant here is measured from the delivered master document.
Reuse verbatim; it encodes the whole specification.

Colour convention
    BLACK   000000  said in the meeting, or read off a source document on screen
    BLUE    1565C0  italic - analyst inference (field descriptions, Note: commentary)
    NAVY    1B3A5C  headings, requirement labels, table header fill, TOC lines
    TEAL    0F6E6E  Layman Description subsections - plain language plus a worked example
    GREY    555555  italic figure captions, cover metadata labels, [rev N] markers
    MIDBLUE 2E6DA4  cover subtitle only
"""
from docx.oxml import parse_xml

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'

NAVY    = '1B3A5C'
BLACK   = '000000'
BLUE    = '1565C0'
TEAL    = '0F6E6E'
GREY    = '555555'
MIDBLUE = '2E6DA4'
WHITE   = 'FFFFFF'
AMBER   = 'A35C00'      # v1.5: 'Differs from SOW - possible Change Request'
LGREY   = '6B6B6B'      # v1.5: 'Indicative' items taken from a source document, not yet discussed
STYLE = {'black': (BLACK, False), 'blue': (BLUE, True), 'grey': (LGREY, True), 'amber': (AMBER, False)}

LINE = 'w:line="276" w:lineRule="auto"'      # 1.15 line spacing, used everywhere


def esc(t):
    return (t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def _rpr(bold, italic, color, sz):
    b = '<w:b/><w:bCs/>' if bold else '<w:b w:val="false"/><w:bCs w:val="false"/>'
    i = '<w:i/><w:iCs/>' if italic else '<w:i w:val="false"/><w:iCs w:val="false"/>'
    return ('<w:rPr><w:rFonts w:ascii="Arial" w:cs="Arial" w:eastAsia="Arial" w:hAnsi="Arial"/>'
            f'{b}{i}<w:color w:val="{color}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>')


def run(text, bold=False, italic=False, color=BLACK, sz=20):
    """sz is half-points: 20 = 10pt body, 18 = 9pt table, 19 = 9.5pt example."""
    return f'<w:r>{_rpr(bold, italic, color, sz)}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def _p(ppr_inner, runs_xml):
    return parse_xml(f'<w:p {W}><w:pPr>{ppr_inner}</w:pPr>{runs_xml}</w:p>')


# ----------------------------------------------------------------- headings
def h1(text):
    """16pt bold navy, always starts a new page."""
    ppr = ('<w:pStyle w:val="Heading1"/><w:keepNext/><w:keepLines/>'
           f'<w:spacing w:after="220" w:before="0" {LINE}/>')
    return _p(ppr, '<w:r><w:br w:type="page"/></w:r>' + run(text, bold=True, color=NAVY, sz=32))


def h2(text, color=NAVY):
    """13pt bold navy."""
    ppr = ('<w:pStyle w:val="Heading2"/><w:keepNext/><w:keepLines/>'
           f'<w:spacing w:after="140" w:before="320" {LINE}/>')
    return _p(ppr, run(text, bold=True, color=color, sz=26))


def h3(text, color=NAVY):
    """11pt bold navy - a feature's sub-sections inside a module section (module layout, v1.5)."""
    ppr = ('<w:pStyle w:val="Heading3"/><w:keepNext/><w:keepLines/>'
           f'<w:spacing w:after="100" w:before="220" {LINE}/>')
    return _p(ppr, run(text, bold=True, color=color, sz=22))


# ----------------------------------------------------------------- body
BODY_PPR = f'<w:spacing w:after="160" w:before="160" {LINE}/>'


def body(text):
    return _p(BODY_PPR, run(text, color=BLACK, sz=20))


def note(text):
    """Analyst-generated commentary: blue italic."""
    return _p(BODY_PPR, run(text, italic=True, color=BLUE, sz=20))


def rev_marker(rev):
    """Grey '[rev N]' marker after a requirement label; '' when rev is 0/None."""
    return run(f'[rev {rev}] ', color=GREY, sz=18) if rev else ''


def fr(label, text, rev=None):
    """FR-0NN.n: navy bold label + optional grey [rev N] + black requirement text, one paragraph."""
    return _p(BODY_PPR, run(label, bold=True, color=NAVY, sz=20) + rev_marker(rev)
              + run(text, color=BLACK, sz=20))


def fr_blue(label, text, rev=None):
    """FR line whose body is analyst-derived (blue italic)."""
    return _p(BODY_PPR, run(label, bold=True, color=NAVY, sz=20) + rev_marker(rev)
              + run(text, italic=True, color=BLUE, sz=20))


def trail_entry(label, text):
    """Revision Trail appendix line: navy bold label + black text (e.g. 'Session 03 (v0.3, 14:20) - ')."""
    ppr = f'<w:spacing w:after="60" w:before="60" {LINE}/><w:ind w:left="340"/>'
    return _p(ppr, run(label, bold=True, color=NAVY, sz=19) + run(text, color=BLACK, sz=19))


def bullet(text, num_id=2):
    ppr = ('<w:pStyle w:val="ListParagraph"/>'
           f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num_id}"/></w:numPr>'
           f'<w:spacing w:after="90" w:before="90" {LINE}/>')
    return _p(ppr, run(text, color=BLACK, sz=20))


def spacer():
    return parse_xml(f'<w:p {W}/>')


def caption(text):
    """9pt grey italic, centred, sits below the figure."""
    ppr = f'<w:spacing w:after="200" w:before="0" {LINE}/><w:jc w:val="center"/>'
    return _p(ppr, run(text, italic=True, color=GREY, sz=18))


def caption_left(text):
    """9pt grey italic, left - the per-section 'Source: Session NN (date)' provenance line."""
    ppr = f'<w:spacing w:after="120" w:before="0" {LINE}/>'
    return _p(ppr, run(text, italic=True, color=GREY, sz=18))


FIGURE_PPR = f'<w:pPr {W}><w:keepNext/><w:jc w:val="center"/><w:spacing w:after="80" w:before="200" {LINE}/></w:pPr>'


# ----------------------------------------------------------------- layman
def layman_h2(text='Layman Description'):
    """Teal Heading 2. Numbered in a new document: 'X.2 Layman Description'."""
    return h2(text, color=TEAL)


def layman_body(lead, text):
    """
    Plain-language explanation, teal, 10pt.
    lead: bold teal lead-in naming the capability, or '' where the section has one.
    """
    runs = (run(lead, bold=True, color=TEAL, sz=20) if lead else '') + run(text, color=TEAL, sz=20)
    return _p(BODY_PPR, runs)


def layman_example(text, ref=None):
    """
    Worked example, teal italic, 9.5pt, indented, with a bold label.

    ref:  the Layman subsection plus a letter per capability - '1.2a', '30.2c'.
          Labels it 'Example 30.2c: '. Omit for a section with a single
          capability and it falls back to 'Example: '.

    A label, not a heading: it does not enter the TOC and implies no
    subsection structure. It exists so that one example among several in the
    same section can be cited - in a defect ticket, a review comment or a
    training deck - the way figures are cited.

    ALWAYS paired with layman_body. The explanation alone is not enough for the
    implementation team to picture the behaviour.
    """
    label = f'Example {ref}: ' if ref else 'Example: '
    ppr = f'<w:spacing w:after="200" w:before="60" {LINE}/><w:ind w:left="340"/>'
    return _p(ppr, run(label, bold=True, italic=True, color=TEAL, sz=19)
              + run(text, italic=True, color=TEAL, sz=19))


def example_ref(section_no, index):
    """'1.2a' for the first capability in section 1, '30.2c' for the third in 30."""
    return f'{section_no}.2{chr(ord("a") + index)}'


# ----------------------------------------------------------------- TOC
def toc(text, level=1, color=NAVY):
    if level == 1:
        ppr = '<w:spacing w:after="0" w:before="40"/>'
        t = text
    else:
        ppr = '<w:spacing w:after="20" w:before="20"/>'
        t = '    ' + text
    return _p(ppr, run(t, color=color, sz=20))


def empty(text):
    """The explicit statement for a fixed template part with no content (v1.6): grey italic body text."""
    return _p(BODY_PPR, run(text, italic=True, color=GREY))


def label(text):
    """Bold navy run-in label above a table (Features / Workflows)."""
    return _p(f'<w:keepNext/><w:spacing w:after="60" w:before="160" {LINE}/>', run(text, bold=True, color=NAVY, sz=20))


# ----------------------------------------------------------------- tables
def _cell(text, width, header=False, italic=False, color=BLACK):
    shd = f'<w:shd w:fill="{NAVY}" w:color="auto" w:val="clear"/>' if header else ''
    jc = '<w:jc w:val="left"/>' if header else ''
    rp = _rpr(header, italic, WHITE if header else color, 18)
    return (f'<w:tc><w:tcPr><w:tcW w:type="dxa" w:w="{width}"/>{shd}</w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:after="70" w:before="70"/>{jc}</w:pPr>'
            f'<w:r>{rp}<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p></w:tc>')


def table(headers, rows, widths, col_styles=None, cell_styles=None):
    """
    col_styles: list per column of (colour, italic). Default: last column blue italic.
    cell_styles: optional per-row list of style names (black | blue | grey | amber), overriding col_styles.
    widths MUST sum to exactly 10080 twips - the assert catches the usual mistake.
    """
    assert sum(widths) == 10080, f'column widths sum to {sum(widths)}, must be 10080'
    if col_styles is None:
        col_styles = [(BLACK, False)] * (len(headers) - 1) + [(BLUE, True)]
    grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    borders = ('<w:tblBorders>'
               '<w:top w:val="single" w:color="auto" w:sz="4"/>'
               '<w:left w:val="single" w:color="auto" w:sz="4"/>'
               '<w:bottom w:val="single" w:color="auto" w:sz="4"/>'
               '<w:right w:val="single" w:color="auto" w:sz="4"/>'
               '<w:insideH w:val="single" w:color="auto" w:sz="4"/>'
               '<w:insideV w:val="single" w:color="auto" w:sz="4"/>'
               '</w:tblBorders>')
    hdr = '<w:tr><w:trPr><w:tblHeader/></w:trPr>' + ''.join(
        _cell(h, widths[i], header=True) for i, h in enumerate(headers)) + '</w:tr>'
    rows_xml = ''
    for ri, r in enumerate(rows):
        cells = ''
        for i, v in enumerate(r):
            col, it = STYLE[cell_styles[ri][i]] if cell_styles else col_styles[i]
            cells += _cell(v, widths[i], italic=it, color=col)
        rows_xml += f'<w:tr>{cells}</w:tr>'
    xml = (f'<w:tbl {W}><w:tblPr><w:tblW w:type="dxa" w:w="{sum(widths)}"/>{borders}</w:tblPr>'
           f'<w:tblGrid>{grid}</w:tblGrid>{hdr}{rows_xml}</w:tbl>')
    return parse_xml(xml)


FIELD_W   = [2600, 2800, 4680]        # Field | Control Type | Description
OI_W      = [1200, 1600, 4800, 2480]  # ID | Priority | Description | Owner
DEF_W     = [2500, 7580]              # Term | Definition
HISTORY_W = [1440, 2000, 3500, 3140]  # Version | Date | Author | Summary of Change
