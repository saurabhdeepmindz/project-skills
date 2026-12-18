"""check_links.py - find broken links in the high-fidelity folders (pages and shell configs).

    python check_links.py <HF root> [IA folder ...]        (no folder = every sub-folder)

Checks href / src in every .html, the '../<folder>/...html' and 'HF-*.html' strings in assets/*.js (menus, workspace
links, notifications) and that every '#state' deep link names a state of the target page. Exit 1 when anything is
broken. Run it across ALL folders after every build: a link from another IA breaks silently otherwise.
"""
import os, re, sys
from urllib.parse import unquote


def states(path, cache={}):
    if path not in cache:
        try:
            m = re.search(r'data-states="([^"]*)"', open(path, encoding='utf-8').read())
            cache[path] = {x.split(':')[0] for x in (m.group(1) if m else '').split('|') if x}
        except OSError:
            cache[path] = set()
    return cache[path]


def check(root, folders):
    bad = []
    for d in folders:
        base = os.path.join(root, d)
        files = [os.path.join(base, f) for f in os.listdir(base) if f.endswith('.html')]
        adir = os.path.join(base, 'assets')
        js = [os.path.join(adir, f) for f in os.listdir(adir) if f.endswith('.js')] if os.path.isdir(adir) else []
        for f in files + js:
            s = open(f, encoding='utf-8').read()
            if f.endswith('.html'):
                links = re.findall(r'''(?:href|src)=["']([^"']+)["']''', s)
            else:
                links = re.findall(r'''["']((?:\.\./[^"'\s]+?|HF-[^"'\s/]+?)\.html(?:#[\w-]+)?)["']''', s)
            for h in links:
                if re.match(r'(https?:|mailto:|javascript:|data:|#)', h) or '{' in h or '+' in h:
                    continue
                p, _, frag = h.partition('#'); p = unquote(p.split('?')[0])
                if not p:
                    continue
                t = os.path.normpath(os.path.join(base, p))
                if not os.path.exists(t):
                    bad.append((os.path.relpath(f, root), h, 'missing file'))
                elif frag and t.endswith('.html') and states(t) and frag not in states(t) and not re.search(r'id="' + re.escape(frag) + '"', open(t, encoding='utf-8').read()):
                    bad.append((os.path.relpath(f, root), h, 'unknown state'))
    return bad


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    root = sys.argv[1]
    folders = sys.argv[2:] or sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and not d.startswith(('.', '_')))
    bad = check(root, folders)
    for f, h, why in bad:
        print(f'{why:14} {f} -> {h}')
    print(f'{len(bad)} broken link(s) in {len(folders)} folder(s)')
    sys.exit(1 if bad else 0)
