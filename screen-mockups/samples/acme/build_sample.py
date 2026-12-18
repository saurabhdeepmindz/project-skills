"""Fictional sample: a standalone project (no FRD master) with two clickable screens - Acme OMS order desk.
    python3 build_sample.py [out folder]     -> <out>/wireframes (open index.html or wf-02-orders.html)"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.normpath(os.path.join(HERE, '..', '..', 'scripts'))
sys.path.insert(0, S)
from project import Project
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'out')
P = os.path.join(HERE, 'Acme.mockups.json')
subprocess.run([sys.executable, os.path.join(S, 'new_project.py'), P, '--project', 'Acme OMS', '--vendor', 'Acme Consulting'], check=True)
m = Project.load(P); st = m.structure()
st['actors'] = [{'id': 'A1', 'name': 'Order desk clerk'}, {'id': 'A2', 'name': 'Warehouse supervisor'}]
st['modules'] = [{'id': 'M001', 'name': 'Sales orders'}]
st['visuals'] = [{'id': 'V01', 'kind': 'ia', 'title': 'Information architecture - Order desk', 'role': 'A1', 'roles': ['A1', 'A2'], 'page': '',
                  'spec': {'login': 'Login', 'dashboard': {'title': 'Today'},
                           'groups': [{'name': 'Sales Order Desk', 'screens': [{'name': 'Orders', 'functions': ['Find an order', 'Take a new order', 'Cancel an order']}]}]}}]
st['wireframe_pages'].update({'product': {'name': 'Acme OMS', 'sub': 'Order desk', 'host': 'oms.acme.example'}, 'group_icons': {'Sales Order Desk': 'clipboard-list'}})
m.add_item('wireframes', {'id': 'WF-01', 'title': 'Login', 'ia': [['*', '#login']], 'access': {'A1': 'Full', 'A2': 'Full'}})
m.add_item('wireframes', {'id': 'WF-02', 'title': 'Orders', 'module': 'M001', 'ia': [['V01', 'Orders'], ['V01', '#dashboard']], 'access': {'A1': 'Full', 'A2': 'View'},
    'access_stated': ['A1'], 'spec': {'group': 'Sales Order Desk', 'url': 'orders', 'headline': 'Orders - find one, or take a new one while the customer waits',
        'intro': 'The list, the new-order form and an order, as one screen with three views.',
        'items': [{'n': 1, 'label': 'Search and status', 'control': 'Filters', 'description': 'Find an order by reference or customer.'},
                  {'n': 2, 'label': 'Delivery date', 'control': 'Date', 'tone': 'open', 'description': 'Required.', 'query': {'text': 'Can the delivery date be today? (CQ-01)', 'ref': 'CQ-01'}}],
        'missing': {'states': ['Order on hold'], 'detail': ['Order lines'], 'most': 'Order lines are not drawn.'},
        'flows': [{'action': 'New order', 'view': 'Form (#new)', 'note': 'Save returns to the list with the order highlighted'},
                  {'action': 'Cancel order (row menu)', 'view': 'Dialog'}, {'action': 'Sign out', 'to': 'WF-01'}]}}, status='stated')
m.add_query({'wf': 'WF-02', 'area': 'Same-day delivery', 'question': 'Can an order be delivered on the day it is taken?', 'assumption': 'No - tomorrow at the earliest.'})
m.save()
subprocess.run([sys.executable, os.path.join(S, 'render_mockups.py'), P, os.path.join(OUT, 'wireframes')], check=True)
subprocess.run([sys.executable, os.path.join(S, 'check_mockups.py'), P, os.path.join(OUT, 'wireframes')], check=True)
