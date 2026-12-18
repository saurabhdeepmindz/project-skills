"""
import_reference.py - load another FRD's requirements into the master as a hidden checklist.

    python3 import_reference.py <master.json> <reference.docx> --doc-id REF --title "Reference FRD (date)" [--id-prefix FR]

Reads every table whose header has an ID column and a Requirement column (optional Priority,
Source columns). Rows whose ID looks like a requirement id (letters/digits with a hyphen) are
added to master.reference_frs. The heading above the table becomes the row's `module`.
Nothing is added to the FRD's sections; the renderers do not print this list.
"""
import sys, re, argparse
from docx import Document
from frd_model import Master


def iter_blocks(doc):
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    for el in doc.element.body.iterchildren():
        if el.tag.endswith('}p'): yield Paragraph(el, doc)
        elif el.tag.endswith('}tbl'): yield Table(el, doc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('master'); ap.add_argument('docx')
    ap.add_argument('--doc-id', required=True); ap.add_argument('--title', required=True)
    ap.add_argument('--note', default='')
    ap.add_argument('--id-prefix', default='', help='keep only ids starting with this, e.g. FR')
    a = ap.parse_args()
    m = Master.load(a.master)
    m.add_reference_doc(a.doc_id, a.title, a.note)
    heading, n = '', 0
    for b in iter_blocks(Document(a.docx)):
        if hasattr(b, 'style') and not hasattr(b, 'rows'):
            if b.style.name.lower().startswith('heading') and b.text.strip(): heading = b.text.strip()
            continue
        hdr = [c.text.strip().lower() for c in b.rows[0].cells]
        if 'id' not in hdr or 'requirement' not in hdr: continue
        ci, cr = hdr.index('id'), hdr.index('requirement')
        cp = hdr.index('priority') if 'priority' in hdr else None
        cs = hdr.index('source') if 'source' in hdr else None
        for row in b.rows[1:]:
            c = [x.text.strip() for x in row.cells]
            if not re.match(r'^[A-Za-z0-9]+(-[A-Za-z0-9]+)+$', c[ci]) or not c[ci].startswith(a.id_prefix): continue
            m.add_reference({'id': c[ci], 'doc': a.doc_id, 'module': heading, 'text': c[cr],
                             'priority': c[cp] if cp is not None else '', 'source': c[cs] if cs is not None else ''})
            n += 1
    m.save()
    print(f'loaded {n} reference requirements from {a.title}')


if __name__ == '__main__':
    main()
