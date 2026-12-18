# SAMPLE configuration for build_budgetary.py — customer-facing budgetary workbook (values copied, no links).
# Replace every text from the project's SOW / FRD / HLD. Workbook paths must point to RECALCULATED estimates.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
EST = os.environ.get('EST_DIR', os.path.join(HERE, 'output'))
W_BASE = os.path.join(EST, 'Deepmindz_Estimation_SampleCo_FieldService_Phase1_v1.xlsx')
W_OFFLINE = os.path.join(EST, 'Deepmindz_Estimation_SampleCo_FieldService_Phase1_v1-offline-option.xlsx')

META = dict(customer='SampleCo', customer_short='SampleCo', solution='Field Service Portal', version='v0.1', date='19 Nov 2026',
            prepared_for='SampleCo — Operations', prepared_by='Deepmindz Innovations Pvt. Ltd.',
            basis='SampleCo FRD v1.0, Deepmindz HLD v0.3 and the Deepmindz estimate v1', currencies=['INR (₹)', 'AED', 'USD'])

# Components. A mandatory platform carried inside the module estimate can be split out with split_rows (03/04 row codes)
# and split_integ (keywords of 05 endpoints); the split part also takes DevOps and security / performance engineering.
SPLIT = ['P1', 'P2', 'P3', 'P4', 'P6']
COMPONENTS = [
    dict(key='PF', name='Platform Foundation', selection='Mandatory', workbook=W_BASE, part='split', split_rows=SPLIT, split_integ=['SMS'],
         screens=8, features=3, go_live='With the portal', note='Identity, masters, workflow engine, documents, audit, cloud set-up and security'),
    dict(key='FSP', name='Field Service Portal', selection='Selectable', workbook=W_BASE, part='rest', split_rows=SPLIT, split_integ=['SMS'],
         screens=19, features=11, go_live='10 – 14 May 2027', note='Work orders, dispatch, technician mobile web, inventory, customer portal, reports'),
]
MIN_SELECTION = ['PF', 'FSP']
OPTIONS = [dict(name='Option — Offline mode for technicians', workbook=W_OFFLINE, base_workbook=W_BASE, note='Within the portal timeline')]
EXTRA_OPTIONS = [dict(name='Route optimisation solver', note='Estimated on selection')]

SCOPE = [
    ('Platform Foundation (mandatory)', '- Sign-in with one-time code; users and roles\n- Masters with Excel import\n- Workflow / rules engine\n- Documents, notifications, audit log\n- Cloud set-up, CI/CD, OWASP security', '—', '- Single sign-on\n- Multi-language user interface'),
    ('Field Service Portal', '- Work orders with SLA timers\n- Dispatch board and route view\n- Technician mobile web with checklist, photos and sign-off\n- Inventory and parts\n- Customer portal\n- Dashboard and six reports', 'Offline mode for technicians', '- Native mobile apps\n- Route optimisation\n- Legacy data migration'),
]
SIZING = [
    'A. What users see',
    ('Screens', ['8', '19'], 'Each screen in desktop, tablet and phone layouts'),
    ('User roles', ['Admin', 'Dispatcher, technician, supervisor, customer'], 'Who can do what'),
    ('Features (FRD IDs)', ['3', '11'], 'Traced to the FRD'),
    'B. Back end and integrations',
    ('External systems', ['SMS gateway', 'Maps and routing API; e-mail'], 'Each with a documented interface'),
    'C. Scale',
    ('Users', ['Up to 300 users, 100 concurrent', ''], 'Performance-tested'),
]
EFFORT_NOTES = ['Platform Foundation = identity, masters, workflow engine, documents, audit, the SMS interface, cloud infrastructure, CI/CD, security engineering and the security / performance tests; common design work is shared pro rata.']
MILESTONE_GROUPS = [('Platform + Portal', ['PF', 'FSP'])]
MILESTONES = {'auto': [W_BASE]}           # names, % and dates read from 15_Milestones_Payment of each group's workbook
COMMERCIAL_NOTES = ['Each component is invoiced against the milestones above. Optional lines are invoiced with the portal milestones. Hypercare (2 weeks) is included.']
TIMELINE_SUB = 'Indicative dates, assuming kick-off on 4 January 2027 and timely SampleCo inputs and sign-offs.'
TIMELINE = [{'name': 'Field Service Portal with the Platform Foundation', 'auto': W_BASE}]
TIMELINE_NOTES = ['Dates follow the working calendar of the development team (India); single public holidays are absorbed.']
HOLIDAY_TITLE = 'Holidays checked against the plan — India public holidays (development team)'
HOLIDAYS = [('Republic Day — Tue 26 Jan 2027', 'Sprint 1', 'One day', 'Absorbed'),
            ('Holi — Tue 23 Mar; Good Friday — Fri 26 Mar 2027', 'Incremental UAT 2 / Sprint 5', 'Two days in one week', 'Absorbed')]
HOLIDAY_NOTE = 'Rule: the plan moves only if a holiday block takes several working days out of a sprint, test or go-live week; single days are absorbed.'
TEAM_SHEETS = [
    dict(name='Portal-Team Loading', title='Team Loading — Field Service Portal with the Platform Foundation', sub='Planned Deepmindz team per week (FTE).',
         workbook=W_BASE, weeks=21, effort_keys=['PF', 'FSP']),
    dict(name='Portal-Offline Option', title='Team Loading — Portal with the Offline Option', sub='Team per week with the offline option; the extra people are shown separately.',
         workbook=W_OFFLINE, base_workbook=W_BASE, weeks=21, option='Option — Offline mode for technicians',
         total_note='"Effort" sheet: platform + portal + option, rounded'),
]
NOT_INCLUDED = [('Cloud hosting', 'Compute, database, storage and network for all environments', 'All'),
                ('SMS and maps usage', 'Per message / per request charges of the providers', 'All'),
                ('Taxes', 'GST / VAT, charged extra', 'All')]
NOT_INCLUDED_NOTE = 'On request, Deepmindz can provide an indicative monthly running-cost range.'
CLIENT_PROVIDES = [('Data', 'Masters and sample data for import', 'Sprint 1'), ('Cloud account', 'Environments and access for Deepmindz', 'Kick-off'),
                   ('People', 'Single point of contact, UAT users, timely sign-offs', 'Throughout')]
ASSUMPTIONS = ['Scope as described in the FRD v1.0; mock-ups are a reference for look and feel.', 'Responsive web only; no native app.',
               'Up to 300 users, 100 concurrent.', 'Until an open question is answered, the assumption shown against it applies.']
TERMS = [('Nature of the estimate', 'Budgetary and indicative; the fixed price is confirmed in the Statement of Work.'), ('Accuracy range', None),
         ('Validity', '[ 30 ] days from the date of this document.'), ('Taxes', 'Extra as applicable.'),
         ('Changes', 'Handled through a change request with an impact on price and dates.')]
ACCURACY = 0.15
DELIVERY = [('Kick-off and requirements (3 weeks)', 'PRD, HLD, screens list, wireframes, design system; sign-off before development'),
            ('Sprints (2 weeks)', 'Working software and a demo every sprint'), ('UAT and go-live', 'Incremental UATs, final UAT, go-live and 2 weeks of hypercare')]
QUERIES = dict(path=os.path.join(HERE, 'SampleCo_Queries_v1.xlsx'), sheet='Open questions', status='open', label='SampleCo_Queries_v1.xlsx · sheet Open questions',
               group_map={'Platform (all modules)': 'Platform Foundation', 'P2 Masters': 'Platform Foundation'},
               default_group='Field Service Portal', group_order=['Platform Foundation', 'Field Service Portal'],
               who=['SampleCo business', 'SampleCo technical team'])
SUMMARY_CONDITIONS = ['Budgetary estimate; the fixed price is confirmed in the Statement of Work after the open questions are answered.',
                      'Hosting, usage charges of third-party services and taxes are not included (sheet "Not included").']
LAST_GO_LIVE = '14 May 2027'
GANTT = os.path.join(EST, 'gantt.png')   # made by scripts/make_gantt.py (optional)
