"""
install_review_api.py - put the review service next to the published site (screen-mockups skill).

    python3 install_review_api.py <site root>

Copies api/review.js into <site root>/api/ and adds @vercel/blob to <site root>/package.json (created when missing,
other entries kept). Deploy the site folder with the Vercel CLI or from Git afterwards - a folder uploaded by drag and
drop has no functions. Set-up of the store and the passcodes: reference/review.md.
"""
import os, sys, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', 'assets', 'review-api'))


def install(site):
    os.makedirs(os.path.join(site, 'api'), exist_ok=True)
    shutil.copyfile(os.path.join(SRC, 'api', 'review.js'), os.path.join(site, 'api', 'review.js'))
    want = json.load(open(os.path.join(SRC, 'package.json')))
    pj = os.path.join(site, 'package.json')
    have = json.load(open(pj)) if os.path.exists(pj) else {k: want[k] for k in ('name', 'private', 'description')}
    have.setdefault('dependencies', {}).update(want['dependencies'])
    have.setdefault('engines', want['engines'])
    json.dump(have, open(pj, 'w'), indent=2); open(pj, 'a').write('\n')
    ign = os.path.join(site, '.vercelignore')
    if os.path.exists(ign):
        lines = open(ign).read().splitlines()
        bad = [l for l in lines if l.strip().rstrip('/') in ('api', 'package.json')]
        if bad: print('WARNING: .vercelignore excludes', bad, '- the review service would not be deployed')
        if 'node_modules/' not in lines and 'node_modules' not in lines: open(ign, 'a').write('\nnode_modules/\n')
    print(f'review service installed in {site}/api/review.js; package.json lists @vercel/blob {want["dependencies"]["@vercel/blob"]}')


if __name__ == '__main__':
    install(sys.argv[1])
