"""new_project.py - set up the high-fidelity build folder of a project (once).

    python new_project.py <build dir> --hf-root <HF folder, relative to the build dir> --product "<Product name>" [--sub "<subtitle>"]

Creates <build dir>/ with build.py and hfkit.py (a copy, so a later skill update does not change a project's screens
silently), assets/ (hf-tokens.css to map to the client's design system, hf-ui.css, hf-shell.js) and hf-project.json.
Never overwrites an existing file. Next: map the tokens, then plan_from_handover.py --write (or write hf-ia.json by hand).
"""
import argparse, json, os, shutil

KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit')


def copy(src, dst):
    if os.path.exists(dst):
        print('kept   ', dst); return
    shutil.copy2(src, dst); print('created', dst)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('build'); ap.add_argument('--hf-root', required=True)
    ap.add_argument('--product', required=True); ap.add_argument('--sub', default='')
    a = ap.parse_args()
    os.makedirs(os.path.join(a.build, 'assets'), exist_ok=True)
    for f in ('build.py', 'hfkit.py'):
        copy(os.path.join(KIT, f), os.path.join(a.build, f))
    for f in ('hf-tokens.css', 'hf-ui.css', 'hf-shell.js'):
        copy(os.path.join(KIT, 'assets', f), os.path.join(a.build, 'assets', f))
    p = os.path.join(a.build, 'hf-project.json')
    if not os.path.exists(p):
        json.dump({'hf_root': a.hf_root, 'date': '', 'today': '', 'lang': 'en', 'fonts_css': '',
                   'product': {'name': a.product, 'sub': a.sub, 'footer': 'Illustrative data, no backend.'},
                   'context': {'company': [], 'year': []},
                   'links': {'signOut': '../01-Login/HF-LGN-13-signed-out.html'},
                   'shell': {'users': {'10001': {'n': 'Demo User', 'd': 'Department · Designation', 'roles': ['Role']}}, 'defaultUser': '10001', 'workspaces': {}}},
                  open(p, 'w', encoding='utf-8'), indent=1)
        print('created', p)
    print('\nNext: map assets/hf-tokens.css to the design system; fill hf-project.json (users = demo accounts, same as the login set);'
          '\nthen plan_from_handover.py <hf-handover.json> --write', a.build, '--folders "V01=01-Login,..."')


if __name__ == '__main__':
    main()
