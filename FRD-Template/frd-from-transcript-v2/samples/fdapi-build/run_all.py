"""Full rebuild: master -> renumber -> excel -> visuals -> workflows -> docx (verification copy) -> html -> site -> verify."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..'))
S = r'D:\Saurabh Verma\NewPresales\Skills\Project-Skills\FRD-Template\frd-from-transcript-v2\scripts'
P = os.path.join(OUT, 'FDAPI_FRD.master.json')
os.chdir(OUT)
os.makedirs('_work', exist_ok=True)


def run(*a, check=True):
    print('>', os.path.basename(a[0]), *[x for x in a[1:] if not x.startswith(OUT)][:3])
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding='utf-8', errors='replace')
    tail = (r.stdout + r.stderr).strip().splitlines()
    print('\n'.join('   ' + l[:220] for l in tail[-int(os.environ.get('TAIL', 6)):]))
    if check and r.returncode: sys.exit(f'FAILED: {a[0]}')
    return r


run(os.path.join(HERE, 'build.py'))
run(os.path.join(S, 'renumber.py'), P, '--relabel', '--img-dir', OUT)
run(os.path.join(HERE, 'make_queries_xlsx.py'))
run(os.path.join(S, 'render_visuals.py'), P, os.path.join(OUT, 'visuals'), '--png')
run(os.path.join(S, 'render_workflows.py'), P, os.path.join(OUT, 'workflows'))
run(os.path.join(S, 'render_wireframes.py'), P, os.path.join(OUT, 'wireframes'))
run(os.path.join(S, 'render_docx.py'), P, os.path.join('_work', 'FDAPI_FRD-v1.docx'), '--img-dir', OUT)
run(os.path.join(S, 'render_html.py'), P, 'FDAPI_FRD-v1.html', '--img-dir', OUT)
run(os.path.join(S, 'render_site.py'), P, OUT, '--frd', 'FDAPI_FRD-v1.html')
os.environ['TAIL'] = '40'
run(os.path.join(S, 'verify.py'), P, os.path.join('_work', 'FDAPI_FRD-v1.docx'), 'FDAPI_FRD-v1.html', check=False)
