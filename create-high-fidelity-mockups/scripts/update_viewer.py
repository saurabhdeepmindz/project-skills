"""update_viewer.py - a simple index of all high-fidelity folders for reviewers.

    python update_viewer.py <HF root> [--title "Project - high-fidelity mockups"]

Writes <HF root>/index.html listing every IA folder: its review page, mapping page, IA diagram, wireframes and each HF
screen (title from the page). If <HF root>/index.html exists and was NOT written by this script (a project's own viewer),
it writes hf-viewer.html instead and tells you to add the new entries to the project's viewer by hand.
"""
import html, os, re, sys

MARK = '<!-- written by update_viewer.py -->'


def title(p):
    m = re.search(r'<title>(.*?)</title>', open(p, encoding='utf-8').read(), re.S)
    return html.unescape(m.group(1).split(' · ')[0].strip()) if m else os.path.basename(p)


def main(root, name):
    rows = []
    for d in sorted(x for x in os.listdir(root) if os.path.isdir(os.path.join(root, x)) and not x.startswith(('.', '_')) and x != 'wireframes'):
        base = os.path.join(root, d); files = sorted(os.listdir(base))
        hf = [f for f in files if f.startswith('HF-') and f.endswith('.html')]
        png = [f for f in files if f.lower().endswith('.png')]
        wf = len(os.listdir(os.path.join(base, 'wireframes'))) if os.path.isdir(os.path.join(base, 'wireframes')) else 0
        links = ' · '.join([f'<a href="{d}/index.html"><b>Review page</b></a>'] * ('index.html' in files) +
                           [f'<a href="{d}/wireframe-mapping.html">HF ↔ wireframe mapping</a>'] * ('wireframe-mapping.html' in files) +
                           [f'<a href="{d}/{p}" target="_blank" rel="noopener">{html.escape(p)}</a>' for p in png] + [f'{wf} wireframes'] * bool(wf))
        items = ''.join(f'<li><a href="{d}/{f}">{html.escape(f.split("-", 3)[1] + "-" + f.split("-", 3)[2])}</a> {html.escape(title(os.path.join(base, f)))}</li>' for f in hf)
        rows.append(f'<section><h2>{html.escape(d)}</h2><p>{links or "—"}</p>{"<ul>" + items + "</ul>" if items else "<p><i>No high-fidelity screens yet.</i></p>"}</section>')
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(name)}</title><meta name="robots" content="noindex,nofollow">{MARK}
<style>body{{font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;margin:0;background:#f5f7fa;color:#1f2933}}main{{max-width:1100px;margin:0 auto;padding:32px 20px 60px}}
h1{{margin:0 0 6px}}section{{background:#fff;border:1px solid #e3e7ec;border-radius:8px;padding:16px 20px;margin-top:16px}}h2{{margin:0 0 6px;font-size:18px}}
ul{{columns:2;margin:8px 0 0;padding-left:20px}}a{{color:#245a95}}@media(max-width:700px){{ul{{columns:1}}}}</style></head>
<body><main><h1>{html.escape(name)}</h1><p>One section per Information Architecture (IA). Each review page lists the screens, their states, the decisions and the open points.</p>
{"".join(rows)}</main></body></html>'''
    out = os.path.join(root, 'index.html')
    if os.path.exists(out) and MARK not in open(out, encoding='utf-8').read():
        out = os.path.join(root, 'hf-viewer.html')
        print('index.html is a project viewer - wrote hf-viewer.html; add the new folders / pages to index.html by hand')
    open(out, 'w', encoding='utf-8').write(page)
    print('written', out, f'({len(rows)} folders)')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    t = sys.argv[sys.argv.index('--title') + 1] if '--title' in sys.argv else 'High-fidelity mockups'
    main(sys.argv[1], t)
