"""copy_wireframes.py - put the wireframe pages once next to the IA folders and point the review strips and mapping pages at them.

    python copy_wireframes.py <HF root> <wireframes source folder>

build.py writes links of the form wireframes/<page>.html relative to each IA folder. Copying the wireframes into every IA folder
multiplies a few megabytes; this copies them once to <HF root>/wireframes and rewrites the links to ../wireframes/. Run it after
every build of the IA folders. hf-handover.json is not copied. Then run check_links.py.
"""
import glob, os, shutil, sys

root, src = sys.argv[1], sys.argv[2]
dst = os.path.join(root, 'wireframes')
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('hf-handover.json'))
n = 0
for f in glob.glob(os.path.join(root, '*', '*.html')) + glob.glob(os.path.join(root, '*', 'assets', '*.js')):
    if os.sep + 'wireframes' + os.sep in f:
        continue
    t = open(f, encoding='utf-8').read()
    u = t.replace('"wireframes/', '"../wireframes/').replace("'wireframes/", "'../wireframes/")
    if u != t:
        open(f, 'w', encoding='utf-8').write(u); n += 1
print('wireframes copied; files patched:', n)
