"""
find_pages.py - which PDF pages carry the given headings, so verification looks only at the
pages that changed instead of the whole document.

    python3 find_pages.py <out.pdf> "7. FR-005" "8. FR-006" "Open Issues" "Appendix"

Prints one line per heading: the first page it appears on, and a ready-made pdftoppm range
covering that page and the next. Also prints the cover page (1) and the page count.
"""
import sys, subprocess, re

def main(pdf, headings):
    n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
    hits = {}; past_toc = False
    for p in range(1, n + 1):
        txt = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), pdf, '-'], capture_output=True, text=True).stdout
        if not past_toc:
            if 'Table of Contents' in txt:
                past_toc = True          # headings on the TOC page itself are entries, not sections
            continue
        lines = [l.strip() for l in txt.splitlines()]
        for h in headings:
            if h not in hits and any(l.startswith(h) for l in lines):
                hits[h] = p
    print(f'pages: {n}')
    print('cover: 1')
    for h in headings:
        p = hits.get(h)
        print(f'{h!r}: ' + (f'page {p}  -> pdftoppm -jpeg -r 50 -f {p} -l {min(p + 1, n)} {pdf} pg' if p else 'NOT FOUND'))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
