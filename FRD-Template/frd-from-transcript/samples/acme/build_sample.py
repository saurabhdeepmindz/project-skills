"""
build_sample.py - a fictional three-session FRD that exercises every feature of the
model: first run, append with an override and a rejected alternative, a revert,
a resolved open issue, a verbal-only session, and one figure.

    python3 build_sample.py          # writes Acme_FRD.master.json + img/ and renders docx/html
"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'scripts'))
from frd_model import Master
from PIL import Image, ImageDraw

os.makedirs(os.path.join(HERE, 'img'), exist_ok=True)

# ---- a fictional wireframe so the figure pipeline is exercised without any client material
im = Image.new('RGB', (1300, 640), 'white'); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 1300, 60), fill='#1B3A5C'); d.text((20, 22), 'Acme OMS  >  Order Capture', fill='white')
for i, lab in enumerate(['Customer reference *', 'Delivery date *', 'Purchase order no.', 'Site contact', 'Delivery window']):
    y = 110 + i * 80
    d.text((60, y), lab, fill='black'); d.rectangle((320, y - 10, 900, y + 30), outline='#888')
d.rectangle((320, 520, 470, 570), fill='#2E6DA4'); d.text((355, 538), 'Save order', fill='white')
im.save(os.path.join(HERE, 'img', 'fig_3_1a.png'))

# ================================================================= Session 01 - first run
m = Master.new({
    'project': 'Acme', 'module': 'Order Management Module',
    'module_long': 'Enterprise Order Management - Order Capture and Fulfilment',
    'system': 'Acme OMS (Vendor / Acme)', 'client': 'Acme', 'vendor': 'Vendor',
    'author': 'Jane Analyst, Vendor', 'layman': True, 'date': '12 Aug 2026',
    'jargon_terms': ['OMS', 'SLA', 'ERP', 'OTIF'],
}, path=os.path.join(HERE, 'Acme_FRD.master.json'))

m.add_session({'id': '01', 'date': '12 Aug 2026, 42 min', 'meeting_date': '12 Aug 2026', 'source': 'Requirements Discussion - Session 01 (Teams/Tactiq PDF)',
               'speakers': 'R. Mehta (Acme, sales ops); J. Analyst (Vendor)'})
m.d['history'].append({'version': '0.1', 'date': '12 Aug 2026', 'author': 'Jane Analyst, Vendor',
                       'summary': 'Initial draft from Session 01: Order Capture screen, mandatory fields, account configuration.', 'session': '01'})
m.d['intro'] = {
    'purpose': 'This document records the functional requirements for the Order Management Module of Acme OMS as agreed between Acme and Vendor in the requirements discussions.',
    'notes': ['Note: Session 01 covered the Order Capture screen only. Fulfilment and invoicing will be added as further sessions are processed.'],
    'scope': ['Order Capture - recording a customer order at the point of entry (Section 3).',
              'Out of scope for this version: picking, dispatch, invoicing.'],
    'source_note': '',
}
m.add_definition('Order reference', 'The unique number Acme OMS issues when an order is saved, in the form ORD-NNNN.', '01')
m.add_definition('Trade account', 'A business customer with agreed credit terms, as opposed to a retail (cash) customer.', '01')

m.add_section({
    'no': 3, 'fr_ids': ['FR-001'], 'title': 'Order Capture',
    'overview': [
        {'text': 'Orders are taken on the phone and keyed later, which loses detail and delays stock reservation (S01 04:10). The Order Capture screen records the order once, while the customer is on the call, and issues the order reference immediately. Only the customer reference and the delivery date are mandatory; all other fields are configured per customer account (S01 06:30-09:45).'},
        {'kind': 'note', 'text': 'Note: Field layout in Figure 3.1a is the analyst\'s reading of the whiteboard sketch shared in the session, not a final design.'},
    ],
    'figures': [{'id': '3.1a', 'file': 'img/fig_3_1a.png', 'caption': 'Order Capture screen as sketched in the session - two mandatory fields and three account-configured fields.',
                 'session': '01', 'width_emu': 5943600}],
    'layman': [
        {'lead': 'Order Capture - ',
         'explanation': 'Most sales desks still take an order on a notepad and type it into the system afterwards. That gap is where mistakes creep in: a quantity misread, a delivery date forgotten, stock promised twice. This screen records the order once, at the moment the customer is on the phone, and hands back an order number straight away so both sides have something to quote. It is built this way because the order number is what every later step - picking, dispatch, invoice - hangs off, and issuing it immediately means stock can be reserved before the next caller asks for the same pallet. Nothing is re-keyed later, so what the customer said is what the warehouse sees.',
         'example': 'A customer rings at 9:40 am for 50 units of part AX-200 for next Tuesday. The clerk enters the customer reference and the delivery date and saves; the system issues ORD-1042 and the clerk reads it back before hanging up. Three days later the customer asks about "order 1042" and the warehouse finds it instantly - no notepad, no second keying.'},
        {'lead': 'Mandatory Fields - ',
         'explanation': 'Only two things must be filled in before an order can be saved: who it is for and when they need it. Everything else - address, purchase order number, contact - can be completed later. The reason is operational: customers often ring to reserve stock before they have their own paperwork ready, and forcing the clerk to invent a purchase order number just to get past the form produces bad data that someone has to clean up afterwards. Two mandatory fields make the save fast and honest; the account settings (next capability) decide what else is asked for once the basics are in.',
         'example': 'A customer is unsure of the delivery address but needs 200 units held today. The clerk saves ORD-1043 with just the customer reference and Friday\'s date. Stock is reserved at once. On Thursday the customer confirms the site address and the clerk adds it to the same order; nothing had to be faked to get the order in.'},
        {'lead': 'Account Configuration - ',
         'explanation': 'Which of the remaining fields appear, and which of them are compulsory, is set per customer account rather than fixed for everyone. A large trade customer wants its purchase order number and a site contact captured every time, because its own accounts department will reject an invoice without them; a retail customer paying by card has neither and should not be asked. Configuring this per account keeps the screen short for the people who need it short and complete for the people who need it complete, instead of one long form that everyone half-fills.',
         'example': 'The trade account "Northgate Builders" is set to require a purchase order number and a site contact. The retail account "Walk-in cash sales" requires neither and instead shows a delivery-window field. The same clerk, taking two calls in a row, sees two different forms, and the Northgate order cannot be saved until PO 4471 is typed in.'},
    ],
    'requirements': [
        {'id': 'FR-001.1', 'text': 'The system shall issue a unique order reference in the form ORD-NNNN on creation of an order (S01 05:02).', 'session': '01', 'ts': '05:02'},
        {'id': 'FR-001.2', 'text': 'Customer reference and delivery date shall be the only mandatory fields on the Order Capture screen (S01 06:30).', 'session': '01', 'ts': '06:30'},
        {'id': 'FR-001.3', 'text': 'The remaining fields shown, and whether each is mandatory, shall be configurable per customer account (S01 08:15-09:45).', 'session': '01', 'ts': '08:15'},
        {'id': 'FR-001.4', 'text': 'Saving an order should reserve stock for its lines immediately; this was implied by the discussion of reservation (S01 04:10) but not stated as a rule.', 'kind': 'blue', 'session': '01', 'ts': '04:10'},
    ],
    'tables': [{
        'title': 'Screen Field Reference - Order Capture',
        'note': 'Note: The Order Capture screen exists to get an order on record while the customer is on the line. Field descriptions in blue italic are analyst-generated.',
        'headers': ['Field', 'Control Type', 'Description'],
        'rows': [['Customer reference', 'Lookup', 'Selects the customer account; drives which further fields appear.'],
                 ['Delivery date', 'Date picker', 'Requested delivery date; mandatory.'],
                 ['Purchase order no.', 'Text', 'Customer\'s own PO number; mandatory only where the account requires it.'],
                 ['Site contact', 'Text', 'Name and phone for the delivery site; account-configured.'],
                 ['Delivery window', 'Dropdown', 'AM / PM / any; shown for retail accounts.']],
        'widths': [2600, 2800, 4680], 'col_styles': ['black', 'black', 'blue'],
    }],
})
m.add_issue({'id': 'OI-001', 'priority': 'High', 'description': 'Whether saving an order reserves stock immediately (FR-001.4) was implied but not decided. Acme to confirm; bears on the fulfilment sessions.', 'owner': 'Acme - R. Mehta', 'session': '01'})
m.add_issue({'id': 'OI-002', 'priority': 'Low', 'description': 'The order reference format ORD-NNNN gives 10,000 numbers; Acme to confirm expected annual volume so the width can be set.', 'owner': 'Acme - R. Mehta', 'session': '01'})
m.save()

# ================================================================= Session 02 - append: override + rejected alternative, verbal only
m.add_session({'id': '02', 'date': '19 Aug 2026, 28 min', 'meeting_date': '19 Aug 2026', 'source': 'Requirements Discussion - Session 02 (Teams/Tactiq PDF; no screen shared)',
               'speakers': 'R. Mehta, P. Iyer (Acme); J. Analyst (Vendor)'})
m.override('FR-001.1', 'The system shall issue a unique order reference in the form ORD-YY-NNNNN on creation of an order, resetting the sequence each year (S02 03:40).',
           session='02', ts='03:40', reason='Acme expects ~30,000 orders a year; a four-digit sequence would run out within months.')
m.reject_alternative('FR-001.1', 'Use the customer\'s own purchase order number as the order reference.', session='02', ts='05:10',
                     reason='Rejected in the same discussion: retail customers have no PO number and trade customers reuse theirs across deliveries.')
m.resolve_issue('OI-002', session='02', resolution='Format changed to ORD-YY-NNNNN (FR-001.1 rev 1); volume confirmed at ~30,000 per year.')
m.add_issue({'id': 'OI-003', 'priority': 'Medium', 'description': 'The Order Capture screen was discussed but not shown in Session 02; the delivery-window options for retail accounts (AM / PM / any) are from the Session 01 sketch and need confirming on a live screen.', 'owner': 'Vendor - J. Analyst', 'session': '02'})
m.add_action_item({'id': 'AI-001', 'task': 'Send the expected annual order volume by site so the reference width can be set', 'owner': 'Acme - R. Mehta', 'session': '02', 'ts': '04:10', 'due': '22 Aug 2026'})
m.add_amendment(3, '02', 'FR-001.1 revised: the order reference format changed from ORD-NNNN to ORD-YY-NNNNN with a yearly reset, because the expected volume of about 30,000 orders a year exceeds a four-digit sequence. See Appendix A.')
m.override_definition('Order reference', 'The unique number Acme OMS issues when an order is saved, in the form ORD-YY-NNNNN; the sequence resets each year.', '02', 'Format changed in Session 02 (see FR-001.1).')
m.bump_version('02', 'Session 02 incorporated (verbal only): order reference format revised, OI-002 resolved, OI-003 raised.', date='19 Aug 2026')
m.save()

# ================================================================= Session 03 - append: a revert
m.add_session({'id': '03', 'date': '26 Aug 2026, 35 min', 'meeting_date': '26 Aug 2026', 'source': 'Requirements Discussion - Session 03 (Teams/Tactiq PDF)',
               'speakers': 'R. Mehta (Acme); J. Analyst (Vendor)'})
m.override('FR-001.1', 'The system shall issue a unique order reference in the form ORD-NNNN on creation of an order (S01 05:02).',
           session='03', ts='11:05', reason='Acme\'s finance system cannot accept a reference longer than eight characters; volume to be handled by a six-digit sequence in a later change.')
m.close_action_item('AI-001', session='03', outcome='Volumes received (about 30,000 a year); superseded by the finance-system limit.')
m.add_action_item({'id': 'AI-002', 'task': 'Confirm with finance whether the eight-character limit can be lifted', 'owner': 'Acme - R. Mehta', 'session': '03', 'ts': '12:30'})
m.add_amendment(3, '03', 'FR-001.1 reverted to the Session 01 wording: the finance system limits references to eight characters, so the year prefix was dropped. See Appendix A.')
m.bump_version('03', 'Session 03 incorporated: FR-001.1 reverted to the ORD-NNNN format pending a finance-system change.', date='26 Aug 2026')
m.save()

print('master written:', m.path)
S = os.path.join(HERE, '..', '..', 'scripts')
subprocess.run([sys.executable, os.path.join(S, 'render_docx.py'), m.path, os.path.join(HERE, 'Acme_FRD-v3.docx')], check=True)
subprocess.run([sys.executable, os.path.join(S, 'render_html.py'), m.path, os.path.join(HERE, 'Acme_FRD-v3.html')], check=True)
subprocess.run([sys.executable, os.path.join(S, 'verify.py'), m.path, os.path.join(HERE, 'Acme_FRD-v3.docx'), os.path.join(HERE, 'Acme_FRD-v3.html')])
