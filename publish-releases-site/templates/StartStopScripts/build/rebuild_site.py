"""rebuild_site.py - rebuild {{SITE_DIR}} from the project documents. Pure Python (no bash needed).
1) the skill's build_documents_site.py builds {{SITE_DIR}}/{{DELIVERY_DIR}} from site-manifest.json and checks every link;
2) publish_sections.py copies the document sets named in site-menu.json into the site and writes the landing page (left menu, right panel of links).
Set SKILLS_DIR when the skills folder is not at the default place."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SKILLS = os.environ.get('SKILLS_DIR', r'{{SKILLS_DIR}}')
env = dict(os.environ, PYTHONIOENCODING='utf8')
os.chdir(ROOT)
for cmd in ([sys.executable, '-I', os.path.join(SKILLS, 'publish-releases-site', 'scripts', 'build_documents_site.py'), '--project', '.', '--manifest', 'site-manifest.json',
             '--render-md', os.path.join(SKILLS, 'create-epic-lld', 'scripts', 'render_md.py')],
            [sys.executable, os.path.join(HERE, 'publish_sections.py'), '.', '{{SITE_DIR}}']):
    if subprocess.run(cmd, env=env).returncode:
        sys.exit('REBUILD-FAILED')
print('REBUILD-DONE')
