"""
new_project.py - a standalone project file for screen mockups, when there is no FRD master.

    python3 new_project.py <Project>.mockups.json --project "Acme OMS" --vendor "Acme Consulting"

Gives the empty shape (see project.py). Then add the roles (structure.actors), one Information Architecture per
role (structure.visuals, kind 'ia': login, landing page, menu groups and their screens) and the wireframes with
Project.add_item('wireframes', ...). An FRD master made by another tool already has all of this - use it directly.
"""
import json, argparse

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--project', required=True); ap.add_argument('--vendor', default=''); ap.add_argument('--version', default='0.1')
a = ap.parse_args()
d = {'meta': {'project': a.project, 'vendor': a.vendor, 'version': a.version}, 'sections': [], 'open_issues': [],
     'structure': {'actors': [], 'modules': [], 'workflows': [], 'visuals': [], 'wireframes': [], 'customer_queries': [],
                   'wireframe_pages': {'base_url': 'wireframes', 'src': 'wireframes-src', 'product': {'name': a.project, 'sub': '', 'host': ''},
                                       'chips': ['Responsive web app'], 'review': {'api': '/api/review'}}}}
json.dump(d, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('written', a.out)
