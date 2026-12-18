"""Copies the publishable FRD site into SOW-HTML/FRD (no build sources, no master JSON, no Word verification copy).
Run after the FRD build:  python SOW-HTML/publish.py"""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, '..', 'FRD'))
DST = os.path.join(HERE, 'FRD')
SKIP = {'wireframes-src', '_build', '_work', '__pycache__', 'FDAPI_FRD.master.json', 'project-status.md'}
if os.path.isdir(DST): shutil.rmtree(DST)
shutil.copytree(SRC, DST, ignore=lambda d, names: [n for n in names if n in SKIP or n.endswith('.pyc')])
shutil.copy2(os.path.join(SRC, 'index.html'), os.path.join(HERE, 'FRD', 'index.html'))
print('published', sum(len(f) for _, _, f in os.walk(DST)), 'files to', DST)
