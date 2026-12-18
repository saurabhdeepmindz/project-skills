"""
build_sample_v4.py - the v1.5 module layout on the fictional Acme sample (run build_sample.py first).

Exercises: a fictional SOW imported through import_sow.py (extract + apply) - actors, modules, features,
screens, integrations, use-case / integration / business workflows; the restructure step (requirement
section FR-001 placed inside module M001, renumber.py --relabel moves every number and reference);
SOW features mapped to the FR family; one SOW feature that a session changed (Appendix D, possible
Change Request); swimlanes; data codes; the companion workflow pages.

    python3 build_sample_v4.py      # writes restructured/ (master, img, docx, html, workflows/)
"""
import os, sys, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, '..', '..', 'scripts')
sys.path.insert(0, S)
from docx import Document
from frd_model import Master

OUT = os.path.join(HERE, 'restructured')
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(os.path.join(OUT, 'img'))
shutil.copy(os.path.join(HERE, 'Acme_FRD.master.json'), os.path.join(OUT, 'Acme_FRD.master.json'))
shutil.copy(os.path.join(HERE, 'img', 'fig_3_1a.png'), os.path.join(OUT, 'img', 'fig_3_1a.png'))
P = os.path.join(OUT, 'Acme_FRD.master.json')
run = lambda *a: subprocess.run([sys.executable, *a], check=True)


def tab(doc, headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    for i, h in enumerate(headers): t.rows[0].cells[i].text = h
    for r in rows:
        c = t.add_row().cells
        for i, v in enumerate(r): c[i].text = v


# ---- 1. a fictional SOW with the usual sections
sow = Document()
sow.add_heading('4. Solution Overview', 1)
sow.add_heading('4.2 Actors', 2)
tab(sow, ['Ref', 'Actor', 'Type', 'Notes'], [('A1', 'Order desk clerk', 'User', 'Takes customer orders by phone.'),
                                              ('A2', 'Warehouse supervisor', 'User', 'Picks and dispatches.'),
                                              ('A3', 'Finance system', 'System', 'Receives the order reference for invoicing.')])
sow.add_heading('4.3 Modules', 2)
tab(sow, ['Ref', 'Module', 'Purpose', 'Scope'], [('M001', 'Sales Order Desk', 'Take and record customer orders.', 'In scope'),
                                                 ('M002', 'Fulfilment', 'Pick, pack and dispatch saved orders.', 'Later phase')])
sow.add_heading('5. Module M001 - Sales Order Desk', 1)
sow.add_heading('5.2 Features', 2)
tab(sow, ['Feature ID', 'Feature', 'Full Description & Behaviour'],
    [('M1.1', 'Order entry', 'Clerk records an order while the customer is on the call.'),
     ('M1.2', 'Order reference', 'The system issues a reference ORD-YYYY-NNNN when the order is saved.'),
     ('M1.3', 'Account field set', 'Optional fields shown per customer account.'),
     ('M1.4', 'Repeat order', 'Copy a previous order of the same customer.')])
sow.add_heading('5.3 Screens', 2)
tab(sow, ['ID', 'Screen', 'Purpose'], [('S01', 'Order Capture', 'Enter a phone order and get its reference.'),
                                       ('S02', 'Order Search', 'Find an order by reference or customer.')])
sow.add_heading('5.4 Integrations', 2)
tab(sow, ['ID', 'System', 'Direction', 'Data'], [('I01', 'Finance system', 'Out', 'Order reference and customer account on save.')])
sow.add_heading('6. Workflows', 1)
sow.add_heading('6.1 Use-Case Workflows', 2)
tab(sow, ['#', 'Workflow', 'Steps', 'Actor'], [('W1', 'Capture a phone order', 'Call -> enter reference and date -> save -> reference read back', 'Order desk clerk'),
                                               ('W2', 'Reserve stock for an order', 'Order saved -> stock reserved per line', 'System')])
sow.add_heading('6.2 Business Workflows', 2)
tab(sow, ['ID', 'Business workflow', 'Scenario', 'Module workflows used'],
    [('IBW1', 'Phone order to invoiced reference', 'A trade customer phones in an order for next week.', 'W1, W2, W3')])
sow.add_heading('6.3 Integration Workflows', 2)
tab(sow, ['#', 'Workflow', 'Steps', 'Actor'], [('W3', 'Send the order reference to finance', 'Order saved -> reference and account sent -> acknowledged', 'Finance system')])
sow.save(os.path.join(OUT, 'Acme_SOW_v1.docx'))

# ---- 2. import: extract to a review file, then apply (in a real run the user approves the review first)
run(os.path.join(S, 'import_sow.py'), 'extract', os.path.join(OUT, 'Acme_SOW_v1.docx'), '--doc-id', 'SOW', '--title', 'Acme OMS SOW v1',
    '--out', os.path.join(OUT, 'sow'), '--map', 'actors=4.2 modules=4.3 features=5.2:M001 screens=5.3:M001 integrations=5.4:M001 '
    'workflows=6.1:M001 integration=6.3:M001 integrated=6.2')
run(os.path.join(S, 'import_sow.py'), 'apply', P, os.path.join(OUT, 'sow.review.json'))

# ---- 3. restructure: requirement section FR-001 goes inside module M001; numbers move once
m = Master.load(P)
st = m.structure()
st['bands'] = [{'id': 'B1', 'name': 'Order desk', 'scope': 'In scope', 'note': 'Everything the clerk does while the customer is on the phone.'},
               {'id': 'B2', 'name': 'Warehouse', 'scope': 'Later phase', 'note': 'Picking and dispatch - not yet discussed.'}]
m.item('modules', 'M001')['band'] = 'B1'; m.item('modules', 'M002')['band'] = 'B2'
m.confirm_item('modules', 'M001', '01', '02:00')
m.section(3)['module'] = 'M001'
m.meta['layout'] = 'modules'
m.save()
run(os.path.join(S, 'renumber.py'), P, '--relabel', '--img-dir', OUT)

m = Master.load(P)
st = m.structure()
fig = m.section(3)['figures'][0]['id']                       # now 5.3.1a
# SOW features are sub-features of the FR family FR-001
for f in ('M1.1', 'M1.3'): m.map_feature(f, 'FR-001'); m.confirm_item('features', f, '01', '06:30')
m.map_feature('M1.2', 'FR-001')
m.add_issue({'id': 'OI-004', 'priority': 'Medium', 'session': '03', 'owner': 'Acme - R. Mehta',
             'description': 'The SOW (M1.2) specifies order references as ORD-YYYY-NNNN; Session 03 settled on ORD-NNNN because of the '
                            'finance-system limit. Confirm whether this changes the agreed scope (possible Change Request).'})
m.mark_differs('features', 'M1.2', {'text': 'The system issues a reference ORD-NNNN when the order is saved (finance system limit).'},
               '03', '11:05', 'Finance system accepts at most eight characters (FR-001.1).', 'OI-004')
for a in ('A1', 'A2'): m.confirm_item('actors', a, '01', '02:00')
m.update_item('screens', 'S01', {'figures': [fig], 'features': ['FR-001']}, '01', '06:30', 'Shown as a sketch in Session 01.')
m.confirm_item('screens', 'S01', '01', '06:30')
m.update_item('integrations', 'I01', {'trigger': 'Order saved', 'workflows': ['W3']}, '03', '11:05', 'Reference length limit raised in Session 03.',
              status='depends')
m.item('integrations', 'I01')['oi'] = 'OI-004'

m.update_item('workflows', 'W1', {
    'actors': ['A1'], 'fr_ids': ['FR-001.1', 'FR-001.2', 'FR-001.3'], 'features': ['FR-001'],
    'description': 'The clerk records the order during the call; the system issues the reference, which the clerk reads back.',
    'trigger': 'A customer phones in an order.', 'preconditions': 'Customer account exists.', 'outcome': 'Order saved with a reference.',
    'lanes': [{'id': 'c', 'label': 'Order desk clerk', 'kind': 'actor'}, {'id': 's', 'label': 'Acme OMS', 'kind': 'engine'},
              {'id': 'd', 'label': 'Data and systems', 'kind': 'data'}],
    'steps': [
        {'id': 's1', 'col': 1, 'lane': 'c', 'kind': 'start', 'text': 'Customer calls with an order', 'next': [{'to': 's2'}]},
        {'id': 's2', 'col': 2, 'lane': 'c', 'kind': 'human', 'text': 'Enters customer reference and delivery date', 'refs': 'S01 · FR-001.2', 'next': [{'to': 's3'}]},
        {'id': 's3', 'col': 3, 'lane': 's', 'kind': 'decision', 'text': 'Mandatory fields complete?', 'next': [{'to': 's4', 'label': 'Yes'}, {'to': 's2', 'label': 'No'}]},
        {'id': 's4', 'col': 4, 'lane': 's', 'kind': 'auto', 'text': 'Saves the order and issues ORD-NNNN', 'refs': 'FR-001.1', 'next': [{'to': 's5'}]},
        {'id': 's5', 'col': 5, 'lane': 'c', 'kind': 'end', 'text': 'Reads the reference back to the customer'},
        {'id': 'd3', 'col': 3, 'lane': 'd', 'kind': 'data', 'text': 'reads M1 account field set'},
        {'id': 'd4', 'col': 4, 'lane': 'd', 'kind': 'data', 'text': 'writes T1 order'}],
    'main_path': ['Clerk enters the customer reference and delivery date', 'System checks the mandatory fields',
                  'System saves the order and issues ORD-NNNN', 'Clerk reads the reference back'],
    'alternatives': [{'text': 'A mandatory field is missing - the clerk is asked for it before saving.'}],
    'examples': [{'title': 'Worked example', 'rows': [['Call', 'Customer rings at 9:40 for 50 units of AX-200 for Tuesday.'],
                                                      ['Save', 'System issues ORD-1042; clerk reads it back.']]}]},
    '01', '05:02', 'Detailed from Session 01.')
m.confirm_item('workflows', 'W1', '01', '05:02')
m.update_item('workflows', 'W2', {
    'actors': ['A3'], 'fr_ids': ['FR-001.4'], 'features': ['FR-001'], 'description': 'Saving an order reserves stock for each line.',
    'lanes': [{'id': 's', 'label': 'Acme OMS', 'kind': 'engine'}, {'id': 'd', 'label': 'Data and systems', 'kind': 'data'}],
    'steps': [{'id': 'a1', 'col': 1, 'lane': 's', 'kind': 'start', 'text': 'Order saved (W1)', 'next': [{'to': 'a2'}]},
              {'id': 'a2', 'col': 2, 'lane': 's', 'kind': 'auto', 'text': 'Reserves stock per line', 'refs': 'FR-001.4', 'next': [{'to': 'a3'}]},
              {'id': 'a3', 'col': 3, 'lane': 's', 'kind': 'end', 'text': 'Stock held for the order'},
              {'id': 'b2', 'col': 2, 'lane': 'd', 'kind': 'data', 'text': 'writes T2 reservation', 'dashed': True}]},
    '01', '04:10', 'Implied in Session 01; to be confirmed.', status='analyst')
m.update_item('workflows', 'W3', {
    'actors': ['A3'], 'fr_ids': ['FR-001.1'], 'description': 'On save the order reference and customer account go to the finance system.',
    'lanes': [{'id': 's', 'label': 'Acme OMS', 'kind': 'engine'}, {'id': 'x', 'label': 'Finance system', 'kind': 'external'}],
    'steps': [{'id': 'f1', 'col': 1, 'lane': 's', 'kind': 'start', 'text': 'Order saved (W1)', 'next': [{'to': 'f2'}]},
              {'id': 'f2', 'col': 2, 'lane': 's', 'kind': 'auto', 'text': 'Sends reference and account', 'refs': 'I01', 'next': [{'to': 'f3'}]},
              {'id': 'f3', 'col': 3, 'lane': 'x', 'kind': 'optional', 'text': 'Accepts references up to 8 characters', 'refs': 'X1 · OI-004', 'next': [{'to': 'f4'}]},
              {'id': 'f4', 'col': 4, 'lane': 's', 'kind': 'end', 'text': 'Acknowledgement logged'}]},
    '03', '11:05', 'Finance limit discussed in Session 03.', status='depends')
m.item('workflows', 'W3')['oi'] = 'OI-004'
m.update_item('workflows', 'IBW1', {
    'actors': ['A1', 'A3'], 'trigger': 'A trade customer phones in an order for next week.', 'preconditions': 'Account and stock records loaded.',
    'outcome': 'Order saved, reference given, stock reserved, finance informed.',
    'lanes': [{'id': 'c', 'label': 'Order desk clerk', 'kind': 'actor'}, {'id': 's', 'label': 'Acme OMS', 'kind': 'engine'},
              {'id': 'x', 'label': 'Finance system', 'kind': 'external'}],
    'steps': [{'id': 'i1', 'col': 1, 'lane': 'c', 'kind': 'start', 'text': 'Customer calls', 'next': [{'to': 'i2'}]},
              {'id': 'i2', 'col': 2, 'lane': 'c', 'kind': 'human', 'text': 'Captures the order', 'refs': 'W1', 'next': [{'to': 'i3'}]},
              {'id': 'i3', 'col': 3, 'lane': 's', 'kind': 'auto', 'text': 'Reserves stock', 'refs': 'W2', 'next': [{'to': 'i4'}]},
              {'id': 'i4', 'col': 4, 'lane': 'x', 'kind': 'optional', 'text': 'Receives the reference', 'refs': 'W3', 'next': [{'to': 'i5'}]},
              {'id': 'i5', 'col': 5, 'lane': 'c', 'kind': 'end', 'text': 'Customer has reference; stock held'}],
    'main_path': ['Clerk captures the order (W1)', 'System reserves stock (W2)', 'Reference goes to finance (W3)'],
    'alternatives': [{'text': 'Stock is short - the order is saved and the shortfall flagged (to be discussed).'}]},
    '01', '', 'Joined from W1, W2 and W3.', status='analyst')
st['codes'] = [{'code': 'M1', 'kind': 'Master', 'meaning': 'Account field set'}, {'code': 'T1', 'kind': 'Transaction', 'meaning': 'Order'},
               {'code': 'T2', 'kind': 'Transaction', 'meaning': 'Stock reservation'}, {'code': 'X1', 'kind': 'External', 'meaning': 'Finance system'}]
st['external_systems'] = [{'system': 'Finance system', 'direction': 'Out of OMS', 'workflows': ['W3'], 'integrated': ['IBW1'],
                           'dependency': 'Reference length limit (OI-004)'}]
st['workflow_pages'] = {'base_url': 'https://example.vercel.app/workflows', 'pages': {}}
# fixed template (v1.6): say explicitly why the Fulfilment module's parts are empty
m.add_issue({'id': 'OI-005', 'priority': 'Medium', 'session': '03', 'owner': 'Acme - R. Mehta',
             'description': 'Fulfilment (M002) is in the SOW but has not been discussed: its workflows and screens are to be walked through.'})
m.set_empty('M002', 'features', 'tbc', reason='fulfilment features are listed in the SOW summary only', oi='OI-005')
m.set_empty('M002', 'workflows', 'tbc', reason='picking and dispatch flows not yet discussed', oi='OI-005')
m.set_empty('M002', 'screens', 'tbc', reason='no fulfilment screen shown yet', oi='OI-005')
m.set_empty('M002', 'integrations', 'na', reason='fulfilment runs inside Acme OMS; the warehouse has no separate system.')
m.bump_version('03', 'Restructured into modules: Functional Landscape, Actors, module M001 (feature FR-001, workflows, screens, '
               'integrations) and M002, Overall Workflows; SOW features mapped to FR-001; M1.2 differs from the SOW (OI-004).', date='2 Sep 2026')
m.save()

run(os.path.join(S, 'render_workflows.py'), P, os.path.join(OUT, 'workflows'))
run(os.path.join(S, 'render_docx.py'), P, os.path.join(OUT, 'Acme_FRD-v4.docx'), '--img-dir', OUT)
run(os.path.join(S, 'render_html.py'), P, os.path.join(OUT, 'Acme_FRD-v4.html'), '--img-dir', OUT)
subprocess.run([sys.executable, os.path.join(S, 'verify.py'), P, os.path.join(OUT, 'Acme_FRD-v4.docx'), os.path.join(OUT, 'Acme_FRD-v4.html')])
