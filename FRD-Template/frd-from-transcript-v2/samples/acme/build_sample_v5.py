"""
build_sample_v5.py - v1.7 System Overview and Information Architecture on the fictional Acme sample
(run build_sample.py and build_sample_v4.py first).

Exercises: a functional landscape diagram (v1.12), a concept infographic, an ecosystem view and a UML state machine (System Overview), one
information architecture drawn for a login role, a login role marked Not applicable with its reason,
the companion pages (render_visuals.py), the new FRD sections, a swimlane drafted with swimlanes.scaffold and
redrawn with set_swimlane on the IA screens (v1.8), and the verifier checks.

    python3 build_sample_v5.py      # writes visuals_v5/ (master, docx, html, visuals/)
"""
import os, sys, shutil, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, '..', '..', 'scripts')
sys.path.insert(0, S)
from frd_model import Master

SRC = os.path.join(HERE, 'restructured')
OUT = os.path.join(HERE, 'visuals_v5')
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(os.path.join(SRC, 'img'), os.path.join(OUT, 'img'))
shutil.copy(os.path.join(SRC, 'Acme_FRD.master.json'), os.path.join(OUT, 'Acme_FRD.master.json'))
P = os.path.join(OUT, 'Acme_FRD.master.json')
run = lambda *a: subprocess.run([sys.executable, *a], check=True)

m = Master.load(P)
st = m.structure()
st['visual_pages']['base_url'] = ''
st['visual_pages']['frd_url'] = '../Acme_FRD-v5.html'   # v1.10: references in the diagrams link to the FRD          # pages not hosted yet: the FRD says "To be published (<page>)"

# ---- 1. concept infographic: how an order, its reference and the stock reservation connect
m.add_item('visuals', {
    'id': 'V01', 'kind': 'concept', 'title': 'How an order becomes a reference, a reservation and an invoice line',
    'purpose': 'The information an order starts from, what the system derives from it, and where the results go.',
    'fr_ids': ['FR-001.1', 'FR-001.2', 'FR-001.3', 'FR-001.4'],
    'spec': {
        'columns': [
            {'title': 'What comes in', 'items': [
                {'id': 'call', 'title': 'Customer call', 'lines': ['customer reference, delivery date, order lines']},
                {'id': 'acct', 'title': 'Customer account settings', 'lines': ['which optional fields show and are mandatory']}]},
            {'title': 'Order capture', 'tone': 'warn', 'items': [
                {'id': 'mand', 'title': 'Mandatory fields', 'style': 'key', 'lines': ['customer reference + delivery date only']},
                {'id': 'opt', 'title': 'Optional fields', 'lines': ['shown per customer account']}]},
            {'title': 'What the system derives', 'tone': 'formula', 'items': [
                {'id': 'ref', 'title': 'Order reference', 'style': 'formula', 'lines': ['ORD-NNNN, unique, issued on save', 'e.g. ORD-0427']},
                {'id': 'res', 'title': 'Stock reservation', 'style': 'dashed', 'lines': ['per order line, on save - to be confirmed']}]},
            {'title': 'Where it goes', 'tone': 'good', 'items': [
                {'id': 'fin', 'title': 'Finance system', 'lines': ['reference and customer account, for invoicing']},
                {'id': 'ful', 'title': 'Fulfilment (later phase)', 'style': 'dashed', 'lines': ['picks the reserved lines']}]}],
        'flows': [{'from': 'call', 'to': 'mand'}, {'from': 'acct', 'to': 'opt'}, {'from': 'mand', 'to': 'ref'},
                  {'from': 'opt', 'to': 'ref'}, {'from': 'mand', 'to': 'res', 'dashed': True},
                  {'from': 'ref', 'to': 'fin'}, {'from': 'res', 'to': 'ful', 'dashed': True}],
        'notes': [
            {'n': 1, 'on': 'mand', 'title': 'Only two fields are required', 'text': 'Customer reference and delivery date are the only mandatory fields on Order Capture (FR-001.2).'},
            {'n': 2, 'on': 'opt', 'title': 'Fields per account', 'text': 'Which other fields show, and whether each is mandatory, is set per customer account (FR-001.3).'},
            {'n': 3, 'on': 'ref', 'title': 'Reference format', 'text': 'ORD-NNNN is issued on creation (FR-001.1); the SOW says ORD-YYYY-NNNN and finance accepts eight characters - see OI-004.'},
            {'n': 4, 'on': 'res', 'title': 'Reservation is not confirmed', 'text': 'Reserving stock on save was implied, not stated (FR-001.4); see OI-001.'}]}},
    status='analyst')

# ---- 2. ecosystem: who takes part and how they interact
m.add_item('visuals', {
    'id': 'V02', 'kind': 'ecosystem', 'title': 'Order management ecosystem - who is involved and how they interact',
    'purpose': 'A logical view, not a workflow: each numbered arrow is an interaction between two parties, in the order an order lives.',
    'fr_ids': ['FR-001.1', 'FR-001.4'],
    'spec': {
        'zones': [
            {'id': 'zc', 'slot': 'left', 'tone': 'demand', 'title': 'Customers', 'parties': [
                {'id': 'cust', 'title': 'Customer', 'lines': ['phones the order desk; quotes the reference later']}]},
            {'id': 'zs', 'slot': 'top', 'tone': 'operator', 'title': 'Acme staff (sign in)', 'layout': 'row', 'parties': [
                {'id': 'clerk', 'title': 'Order desk clerk (A1)', 'lines': ['takes phone orders']},
                {'id': 'sup', 'title': 'Warehouse supervisor (A2)', 'lines': ['picks and dispatches - later phase'], 'dashed': True}]},
            {'id': 'zp', 'slot': 'center', 'tone': 'platform', 'title': 'Acme OMS', 'parties': [
                {'id': 'm1', 'title': 'M001 Sales Order Desk', 'lines': ['order capture, reference, search']},
                {'id': 'm2', 'title': 'M002 Fulfilment', 'lines': ['reservation, picking - later phase'], 'dashed': True}]},
            {'id': 'zx', 'slot': 'right', 'tone': 'external', 'title': 'Other systems', 'parties': [
                {'id': 'fin', 'title': 'Finance system (A3)', 'lines': ['invoices against the order reference']}]}],
        'interactions': [
            {'n': 1, 'from': 'cust', 'to': 'clerk', 'label': 'places an order', 'text': 'The customer phones the order desk with the lines and the delivery date.'},
            {'n': 2, 'from': 'clerk', 'to': 'm1', 'label': 'captures', 'text': 'The clerk enters the order on Order Capture; two fields are mandatory (FR-001.2).'},
            {'n': 3, 'from': 'm1', 'to': 'cust', 'label': 'reference read back', 'text': 'The reference ORD-NNNN is issued on save and read back to the customer (FR-001.1).'},
            {'n': 4, 'from': 'm1', 'to': 'fin', 'label': 'order reference', 'text': 'The reference and customer account go to the finance system for invoicing (W3; OI-004 on length).'},
            {'n': 5, 'from': 'm1', 'to': 'm2', 'label': 'reserve stock', 'dashed': True, 'text': 'Stock is reserved per line on save - to be confirmed (FR-001.4, OI-001).'},
            {'n': 6, 'from': 'sup', 'to': 'm2', 'label': 'picks', 'kind': 'goods', 'dashed': True, 'text': 'The supervisor picks and dispatches reserved lines (later phase, OI-005).'}]}},
    status='analyst')

# ---- 3. UML state machine of the order
m.add_item('visuals', {
    'id': 'V03', 'kind': 'statechart', 'title': 'State machine of an order (UML)',
    'purpose': 'The states an order passes through in this phase. Transitions read  event [guard] / effect.',
    'fr_ids': ['FR-001.1', 'FR-001.2', 'FR-001.4'],
    'spec': {
        'object': 'Order', 'context': 'one customer order', 'grid': {'col_w': 390, 'row_h': 190},
        'pseudo': [{'id': 'i0', 'type': 'initial', 'col': 0, 'row': 0, 'dx': -110},
                   {'id': 'c1', 'type': 'choice', 'col': 1, 'row': 0},
                   {'id': 'f0', 'type': 'final', 'col': 4, 'row': 1}],
        'states': [
            {'id': 'draft', 'name': 'Draft', 'col': 0, 'row': 0, 'dx': 40, 'w': 230, 'acts': ['do / clerk enters fields']},
            {'id': 'saved', 'name': 'Saved', 'col': 2, 'row': 0, 'tone': 'good', 'acts': ['entry / reference ORD-NNNN issued', 'entry / read back']},
            {'id': 'reserved', 'name': 'Reserved', 'col': 3, 'row': 0, 'tone': 'wait', 'acts': ['entry / stock held per line (OI-001)']},
            {'id': 'invoiced', 'name': 'Sent to finance', 'col': 3, 'row': 1, 'tone': 'good', 'acts': ['entry / reference sent (W3)']},
            {'id': 'held', 'name': 'Incomplete', 'col': 1, 'row': 1, 'tone': 'bad', 'acts': ['entry / missing field shown']}],
        'transitions': [
            {'from': 'i0', 'to': 'draft', 'label': 'call'},
            {'from': 'draft', 'to': 'c1', 'label': 'save'},
            {'from': 'c1', 'to': 'saved', 'label': '[mandatory fields given]'},
            {'from': 'c1', 'to': 'held', 'label': '[field missing]'},
            {'from': 'held', 'to': 'draft', 'label': 'clerk corrects', 'sides': ['l', 'b']},
            {'from': 'saved', 'to': 'reserved', 'label': '/ reserve lines'},
            {'from': 'reserved', 'to': 'invoiced', 'label': '/ send reference'},
            {'from': 'invoiced', 'to': 'f0'}],
        'notes': [{'n': 1, 'on': 'saved', 'text': 'Reference format ORD-NNNN (FR-001.1); the SOW and finance limit differ - OI-004.'},
                  {'n': 2, 'on': 'reserved', 'text': 'Reserving on save was implied, not stated (FR-001.4) - OI-001.'}],
        'plain': [{'state': 'Draft', 'text': 'The clerk is entering the order while the customer is on the call.'},
                  {'state': 'Incomplete', 'text': 'A mandatory field is missing; the order cannot be saved until it is given.'},
                  {'state': 'Saved', 'text': 'The order has its reference, read back to the customer.'},
                  {'state': 'Reserved / Sent to finance', 'text': 'Stock is held for the lines and finance has the reference for invoicing.'}]}},
    status='analyst')

# ---- 4. information architecture: drafted from the master, then edited by the analyst
from render_visuals import scaffold_ia
spec = scaffold_ia(m, 'A1')
spec['dashboard'] = {'title': 'Order Desk - Today', 'status': 'Assumed - confirm: landing page not discussed',
                     'items': ['Orders captured today', 'Orders incomplete (missing field)', 'Search by reference or customer']}
spec['groups'] = [g for g in spec['groups'] if g['name'] == 'Sales Order Desk']
spec['groups'][0]['screens'] = [
    {'name': 'Order Capture', 'status': 'Stated (S01)', 'functions': ['Enter customer reference and delivery date (mandatory)',
     'Optional fields per customer account', 'Save - reference ORD-NNNN read back'],
     'frd': ['Section 5.3 - FR-001.1, 001.2, 001.3'], 'screen': ['S01 Order Capture', 'Figure 5.3.1a']},
    {'name': 'Order Search', 'status': 'Assumed - confirm', 'functions': ['Find an order by reference or customer'],
     'frd': ['Section 5.3 - FR-001.1'], 'screen': ['S02 Order Search', 'Screen - not shown (to be designed)']}]
m.add_item('visuals', {'id': 'V04', 'kind': 'ia', 'role': 'A1', 'title': 'Information architecture - Order desk clerk',
                       'purpose': 'Menus and screens of the order desk clerk, with the FRD section behind each.',
                       'fr_ids': ['FR-001.1', 'FR-001.2', 'FR-001.3'], 'spec': spec}, status='analyst')
# ---- 4b. functional landscape diagram (v1.12): bands and modules come from the structure; the spec adds keywords, tags, caption
m.add_item('visuals', {'id': 'V05', 'kind': 'landscape', 'title': 'Functional landscape',
                       'purpose': 'The modules of Acme OMS in their bands, with their scope.',
                       'spec': {'taglines': {'M001': 'order capture · reference · reservation', 'M002': 'picking · dispatch'},
                                'caption': 'M001 takes the order while the customer is on the phone; M002 picks and dispatches it in a later phase.'}},
           status='analyst')
# A2 signs in, but only in the later phase - Not applicable, with the reason; A3 is a system and does not sign in
m.set_empty('A2', 'ia', 'na', reason='Fulfilment (M002) is a later phase; the supervisor\'s screens will be drawn when it is taken up.')
# ---- 5. swimlanes after the IA (v1.8): draft from the master, edit, apply
from swimlanes import scaffold
draft = scaffold(m, 'W1')                       # lanes from the actors, rows from the main path, IA screen per human step
print('draft W1:', [r[:4] for r in draft['rows']])
m.set_swimlane('W1', [('c', 'Order desk clerk', 'actor'), ('s', 'Acme OMS', 'engine'), ('d', 'Data and systems', 'data')], [
    ('c', 'start', 'Customer calls with an order', ''),
    ('c', 'human', 'Enters customer reference and delivery date', 'Order Capture · FR-001.2'),
    ('s', 'decision', 'Mandatory fields complete?', 'FR-001.2', 'reads M1 account field set', 2),
    ('s', 'auto', 'Saves the order and issues ORD-NNNN', 'FR-001.1', 'writes T1 order'),
    ('c', 'end', 'Reads the reference back to the customer', 'Order Capture')], session='03',
    reason='Redrawn after the Information Architecture: human steps name the IA screen.')
# ---- 6. wireframes after the workflows (v1.14): the screen list from the IA, one screen drawn with the generic kit
st['wireframe_pages'] = {'base_url': 'wireframes', 'src': '../wireframes-src', 'product': {'name': 'Acme OMS', 'sub': 'Order desk', 'host': 'oms.acme.example'},
                         'chips': ['Responsive web app'], 'group_icons': {'Sales Order Desk': 'clipboard-list'}}
m.add_item('wireframes', {'id': 'WF-01', 'title': 'Login', 'ia': [['*', '#login']], 'access': {'A1': 'Full'}}, status='analyst')
m.add_item('wireframes', {'id': 'WF-02', 'title': 'Order Capture', 'module': 'M001', 'ia': [['V04', 'Order Capture']], 'access': {'A1': 'Full'},
                          'access_stated': ['A1'], 'existing': ['S01'], 'batch': 1,
                          'spec': {'group': 'Sales Order Desk', 'url': 'orders/new', 'headline': 'Order Capture - take the order while the customer waits',
                                   'intro': 'The clerk enters the customer reference and delivery date; the optional fields depend on the account.',
                                   'items': [{'n': 1, 'label': 'Mandatory fields', 'ref': 'FR-001.2', 'control': 'Inputs', 'description': 'Customer reference and delivery date are required.'},
                                             {'n': 2, 'label': 'Optional fields', 'ref': 'FR-001.3', 'control': 'Multi-select', 'tone': 'open', 'description': 'Set per customer account.',
                                              'query': {'text': 'Which optional fields exist - see CQ-01.', 'ref': 'CQ-01'}},
                                             {'n': 3, 'label': 'Save', 'ref': 'FR-001.1', 'control': 'Button', 'description': 'Saves and issues the order reference.'}],
                                   'missing': {'states': ['Validation errors'], 'detail': ['Field lengths'], 'most': 'The list of optional fields per account.'}}}, status='stated')
m.add_item('wireframes', {'id': 'WF-03', 'title': 'Order Search', 'module': 'M001', 'ia': [['V04', 'Order Search']], 'access': {'A1': 'Full'}}, status='analyst')
m.add_query({'wf': 'WF-02', 'area': 'Optional fields per account', 'question': 'Which optional fields can an account switch on?',
             'assumption': 'Site contact and gate code.'})
m.bump_version('03', 'System Overview (concept infographic V01, ecosystem view V02, order state machine V03) and Information '
                     'Architecture (V04 order desk clerk; V05 functional landscape; warehouse supervisor not applicable this phase) added; W1 swimlane redrawn on the IA screens.', date='3 Sep 2026')
m.save()

run(os.path.join(S, 'renumber.py'), P, '--relabel', '--img-dir', OUT)
run(os.path.join(S, 'render_visuals.py'), P, os.path.join(OUT, 'visuals'), '--png')
run(os.path.join(S, 'render_workflows.py'), P, os.path.join(OUT, 'workflows'))
run(os.path.join(S, 'render_wireframes.py'), P, os.path.join(OUT, 'wireframes'))     # v1.14
run(os.path.join(S, 'render_docx.py'), P, os.path.join(OUT, 'Acme_FRD-v5.docx'), '--img-dir', OUT)
run(os.path.join(S, 'render_html.py'), P, os.path.join(OUT, 'Acme_FRD-v5.html'), '--img-dir', OUT)
run(os.path.join(S, 'render_site.py'), P, OUT, '--frd', 'Acme_FRD-v5.html')   # v1.9: left-menu website
subprocess.run([sys.executable, os.path.join(S, 'verify.py'), P, os.path.join(OUT, 'Acme_FRD-v5.docx'), os.path.join(OUT, 'Acme_FRD-v5.html')])
