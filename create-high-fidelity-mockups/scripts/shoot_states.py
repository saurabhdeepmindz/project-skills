"""shoot_states.py - the Python twin of shoot_states.js, for machines that have Playwright for Python (and Edge or Chrome) but not the npm package.

    python shoot_states.py <IA folder> <out dir> [--sizes 1440x900,390x844] [--only HF-APR-21] [--channel msedge]

Opens every HF-*.html page at every size, switches to every state by #id, waits 0.7 s, saves <out>/<page>_<state>_<w>.png and prints
one line per page; exits 1 when a page threw an error or scrolls sideways. Look at every picture before calling a set done.
"""
import argparse, glob, os, re, sys
from playwright.sync_api import sync_playwright


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('folder'); ap.add_argument('out'); ap.add_argument('--sizes', default='1440x900')
    ap.add_argument('--only', default=''); ap.add_argument('--channel', default='')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); bad = 0
    sizes = [tuple(int(x) for x in s.split('x')) for s in a.sizes.split(',')]
    with sync_playwright() as p:
        b = p.chromium.launch(channel=a.channel) if a.channel else p.chromium.launch()
        for f in sorted(glob.glob(os.path.join(a.folder, (a.only or 'HF-') + '*.html'))):
            m = re.search(r'data-states="([^"]*)"', open(f, encoding='utf-8').read())
            states = [x.split(':')[0] for x in (m.group(1) if m else '').split('|') if x] or ['']
            for w, h in sizes:
                pg = b.new_page(viewport={'width': w, 'height': h}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                over = 0
                for s in states:
                    pg.goto('file:///' + os.path.abspath(f).replace('\\', '/') + ('#' + s if s else '')); pg.wait_for_timeout(700)
                    pg.screenshot(path=os.path.join(a.out, f'{os.path.basename(f)[:-5]}_{s or "default"}_{w}.png'), full_page=True)
                    over += pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
                pg.close()
                flag = 'ERRORS' if errs else ('OVERFLOW' if over else 'ok')
                print(f'{os.path.basename(f)} {w}px: {len(states)} states {flag}', errs[:2] if errs else '')
                bad += bool(errs or over)
        b.close()
    sys.stdout.flush(); os._exit(1 if bad else 0)


if __name__ == '__main__':
    main()
