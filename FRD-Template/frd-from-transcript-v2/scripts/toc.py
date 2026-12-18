"""
toc.py - print the full table of contents of a rendered FRD, every heading level (v1.15).

    python3 toc.py <out.docx>            # Heading 1-3, indented
    python3 toc.py <out.docx> --md       # as a Markdown list, ready to paste into the hand-over

Run it at the end of every run and show the result to the user to reconfirm the structure (SKILL.md step 6).
"""
import sys, re
from docx import Document


def headings(path):
    for p in Document(path).paragraphs:
        st = p.style.name if p.style is not None else ''
        m = re.match(r'Heading (\d)', st)
        if m and p.text.strip() and p.text.strip() != 'Table of Contents':
            yield int(m.group(1)), p.text.strip()


if __name__ == '__main__':
    md = '--md' in sys.argv
    for lvl, t in headings(sys.argv[1]):
        print(('  ' * (lvl - 1)) + ('- ' if md else '') + t)
