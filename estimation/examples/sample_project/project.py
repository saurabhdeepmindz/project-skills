# SAMPLE project data for build_estimate.py — a fictional "Field Service Portal" for "SampleCo".
# Copy this file per project, replace every value from the FRD / HLD / screens / mock-ups, and keep page references.
import datetime

PROJECT = dict(customer='SampleCo', project='Field Service Portal', phase='Phase 1', version='v1', date='19 Nov 2026',
               short='SampleCo — Field Service Portal, responsive web on the customer cloud')
KEY = ('Key: SRC1 = SampleCo FRD v1.0 (Oct 2026) · SRC2 = Deepmindz HLD v0.3 · SRC3 = screen mock-ups v2 · p = page · '
       'A## = assumption in 16 · Q## = query in 17 (copied from SampleCo_Queries_v1.xlsx).')
README_NOTES = ['v1 (19 Nov 2026): built from Toolkit Template v5 (sized to the project) for SampleCo Field Service Portal Phase 1 from SRC1–SRC3. Rates unchanged.',
                'Methodology: PM 10 %, QA Lead 2 %, Architect 2 %; fixed-bid buffer 10 % under its own heading; Testing / UAT / Go-live 25 / 10 / 5 % of FE + BE.']

KICKOFF = datetime.datetime(2027, 1, 4)
KICKOFF_NOTE = 'Kick-off Monday 4 Jan 2027 (to be confirmed)'
TIMELINE = {136: 3, 137: 2, 138: 6, 139: 1, 140: 1, 141: 1, 142: 1, 143: 2, 144: 1, 145: 2, 146: 0}
TIMELINE_NOTES = {136: 'PRD/FRD, NFR, HLD, screens list, wireframes, design system', 138: '6 sprints for 27 screens'}
HOLIDAY = dict(weeks=0, after_sprint=1, note='No multi-day break of the development team (India) between Jan and Jul 2027; single public holidays are absorbed.')

# Modules: as many rows as the project has (the workbook is sized to the lists). Each row:
# (name starting with its code, web screens, FE, BE, AI, Integ, addl BE units, UX, notes with source refs)
# 01A requirements baseline (template v4): what SampleCo delivered before kick-off. Rows not listed stay 'Not done' /
# 'In this estimate'. Status sets the effort %; 'Separate agreement' = 0 hours (costed elsewhere).
BASELINE = {
    'RB-01': dict(status='Done, awaiting sign-off', evidence='SRC1 SampleCo FRD v1.0 (Oct 2026)', notes='Consolidation and sign-off only'),
    'RB-08': dict(status='Partly done', evidence='SRC3 screen mock-ups v2', notes='Wireframes exist for most screens'),
    'RB-15': dict(status='Partly done', evidence='SRC3 screen mock-ups v2 (screen list)', notes='Navigation map and role-screen matrix still to do'),
}
BASELINE_PARAMS = dict(awaiting=0.2, statecharts=1, roles=4, workflows=6)

BUSINESS = [
    ('B1 Work Orders', 4, 'Medium', 'Medium', 'None', 'Low', 1, 'Medium', 'SRC1 p4-7: create, assign, track, close work orders; SLA timers (+1 BE unit). A10'),
    ('B2 Scheduling & Dispatch', 3, 'High', 'Medium', 'None', 'Medium', 2, 'High', 'SRC1 p8-9: dispatch board (drag and drop), route view (maps API). +2 BE units: auto-assignment rules. A11'),
    ('B3 Technician Mobile Web', 3, 'Medium', 'Low', 'None', 'Low', 0, 'Medium', 'SRC1 p10: job list, job detail with checklist and photos, sign-off. Responsive web, no native app. A02'),
    ('B4 Inventory & Parts', 3, 'Medium', 'Medium', 'None', 'Low', 0, 'Medium', 'SRC1 p11-12: stock by van and warehouse, parts used per job, reorder alerts'),
    ('B5 Customer Portal', 2, 'Low', 'Low', 'None', 'Low', 0, 'Low', 'SRC1 p13: raise a request, track status'),
    ('B6 Reports & Dashboards', 2, 'Medium', 'Medium', 'None', 'Low', 0, 'Medium', 'SRC1 p14: SLA and productivity dashboards; 6 standard reports. A12'),
]
PLATFORM = [
    ('P1 Workflow / Rules Engine', 1, 'Low', 'Low', 'None', 'Low', 3, 'Low', 'Work-order states, SLA rules. +3 BE units'),
    ('P2 Masters & Excel Import', 3, 'Low', 'Low', 'None', 'Low', 1, 'Low', 'Customers, sites, parts masters + import wizard. +1 BE unit'),
    ('P3 Identity, Users & RBAC', 3, 'Low', 'Low', 'None', 'Low', 1, 'Low', 'Login, users, roles. +1 BE unit: OTP / session'),
    ('P4 Documents & Attachments', 1, 'Low', 'Low', 'None', 'Low', 1, 'Low', 'Photos and signed job sheets. +1 BE unit: storage'),
    ('P5 Notifications', 1, 'Low', 'Low', 'None', 'Low', 1, 'Low', 'SMS / e-mail templates. +1 BE unit'),
    ('P6 Audit Trail', 1, 'Low', 'Low', 'None', 'Low', 1, 'Low', 'Audit log viewer. +1 BE unit'),
]
ENDPOINTS = [('P5', 'SMS gateway (one-time codes, job alerts)', 'REST API', 'Low', 'A08'),
             ('B2', 'Maps and routing API', 'REST API', 'Medium', 'A08'),
             ('P5', 'E-mail delivery (customer SMTP relay)', 'SMTP', 'Low', 'A08')]
SCREENS = [  # (module, screen, source, assumption, sprint)
    ('P3', 'Login', 'SRC3 #1', 'A04', 1), ('P3', 'User management', 'SRC3 #2', 'A04', 1), ('P3', 'Roles and permissions', 'Assumed', 'A04', 1),
    ('P2', 'Customer and site master', 'SRC1 p15', 'A05', 1), ('P2', 'Parts master', 'SRC1 p15', 'A05', 2), ('P2', 'Excel import wizard', 'Assumed', 'A05', 2),
    ('B1', 'Work-order list', 'SRC3 #3', 'A10', 2), ('B1', 'Create / edit work order', 'SRC3 #4', 'A10', 2), ('B1', 'Work-order detail', 'SRC3 #5', 'A10', 3), ('B1', 'SLA board', 'SRC1 p7', 'A10', 3),
    ('B2', 'Dispatch board', 'SRC3 #6', 'A11', 3), ('B2', 'Route view', 'SRC3 #7', 'A11', 4), ('B2', 'Technician calendar', 'SRC1 p9', 'A11', 4),
    ('B3', 'My jobs (technician)', 'SRC3 #8', 'A02', 4), ('B3', 'Job detail with checklist and photos', 'SRC3 #9', 'A02', 4), ('B3', 'Customer sign-off', 'SRC3 #10', 'A02', 5),
    ('B4', 'Stock by location', 'SRC1 p11', None, 5), ('B4', 'Parts used per job', 'SRC1 p12', None, 5), ('B4', 'Reorder alerts', 'SRC1 p12', None, 5),
    ('B5', 'Raise a service request', 'SRC3 #11', None, 5), ('B5', 'Track my requests', 'SRC3 #12', None, 6),
    ('B6', 'SLA dashboard', 'SRC1 p14', 'A12', 6), ('B6', 'Reports', 'SRC1 p14', 'A12', 6),
    ('P1', 'Workflow configuration', 'Assumed', None, 2), ('P4', 'Attachment manager', 'Assumed', None, 3), ('P5', 'Notification templates', 'Assumed', None, 6), ('P6', 'Audit log', 'Assumed', None, 6),
]
SPRINTS = {1: ('Foundation, identity and masters', 'App shell, RBAC, OTP, masters API'), 2: ('Work orders and import', 'Work-order API, workflow engine, import'),
           3: ('Dispatch and SLA', 'Auto-assignment rules, SLA timers, storage'), 4: ('Routing and technician', 'Maps integration, mobile-web job flow'),
           5: ('Inventory and customer portal', 'Stock movements, portal API'), 6: ('Reports, notifications and hardening', 'Dashboards, SMS / e-mail, audit')}
MILESTONES = [  # (id, name, deliverables, payment %, the 12_Timeline row whose end week it takes) - as many as agreed
    ('M0', 'Project kick-off / advance', 'Signed SOW / PO; kick-off', 0.15, 'Kick-off'),
    ('M1', 'Requirement Analysis sign-off', 'PRD incl. FRD & NFR; HLD; screens list; wireframes; design system — signed off', 0.15, 'RA'),
    ('M2', 'Release 1 — Sprints 1–2 + UAT 1', 'Identity, masters, work orders — deployed to UAT', 0.15, 'UAT 1'),
    ('M3', 'Release 2 — Sprints 3–4 + UAT 2', 'Dispatch, SLA, routing, technician mobile web — deployed to UAT', 0.15, 'UAT 2'),
    ('M4', 'Release 3 — Sprints 5–6 + UAT 3', 'Inventory, customer portal, reports, notifications — deployed to UAT', 0.10, 'UAT 3'),
    ('M5', 'Security & performance testing', 'Security and performance test reports accepted', 0.10, 'Performance'),
    ('M6', 'Final UAT sign-off', 'End-to-end UAT completed', 0.10, 'Final UAT'),
    ('M7', 'Go-Live', 'Production go-live; source code and runbooks handed over', 0.10, 'Go-Live'),
]
ASSUMPTIONS = [('A01', 'Technology', 'Next.js front end, NestJS services, PostgreSQL, customer cloud', '-', None),
               ('A02', 'NFR', 'Responsive web for desktop, tablet and mobile; no native app', 'Native apps add effort', None),
               ('A04', 'Users', 'Up to 300 users, OTP sign-in', 'SSO adds an endpoint', 'Q05'),
               ('A05', 'Masters', 'Up to 10 masters with Excel import', 'More masters add screens', 'Q03'),
               ('A08', 'Integrations', 'Three external endpoints as listed in 05', 'Each new system is a change request', 'Q04'),
               ('A10', 'Scope', 'Work orders follow one workflow with up to 3 approval levels', '-', 'Q02'),
               ('A11', 'Scope', 'Dispatch uses rule-based assignment (no optimisation solver)', 'Route optimisation is Phase 2', None),
               ('A12', 'Reports', 'Six standard reports and one dashboard', 'More reports add effort', 'Q01')]
OUT_OF_SCOPE = [('Native mobile apps', 'Responsive web only', 'CR'), ('Route optimisation solver', 'Rule-based assignment in Phase 1', 'Phase 2'),
                ('Legacy data migration', 'Customer loads masters through the import wizard', 'CR')]
AI_IDEAS = [('Smart job summaries', 'Summarise technician notes and photos', 'B3', 'Faster closure', 'Low')]
DEVOPS = [  # 06 Table 1: (label, complexity, design, implementation, validation, runbook) - as many workstreams as the
            # project needs; the LAST row is production cutover. Keep DevOps 2–5 % of the grand total.
    ('Cloud Infrastructure (AWS: VPC, 3 envs, RDS PostgreSQL, S3, ALB — Terraform)', 'Low', 8, 40, 12, 4),
    ('CI/CD Pipeline (GitHub Actions, SAST & dependency scan)', 'Low', 4, 20, 6, 2),
    ('Containers (Docker + Amazon ECS Fargate)', 'Low', 4, 16, 4, 2),
    ('Monitoring & Logging (Amazon CloudWatch, alarms)', 'Low', 2, 16, 3, 1),
    ('Backup & Recovery (RDS snapshots, S3 versioning, cross-region copy)', 'Low', 2, 8, 2, 1),
    ('Production Cutover & Go-Live Infrastructure Support', 'Low', 4, 24, 6, 2),
]
ARCH_TASKS = [('Sprint design reviews & technical grooming', '6 sprints × 2h', 'Review designs for the sprint backlog', 12),
              ('Code reviews on critical components', '6 sprints × 2h', 'Workflow engine, dispatch rules, integrations', 12),
              ('Technical spikes', 'Maps and SMS', 'Connectivity proofs', 12),
              ('Security architecture & control sign-off', '1 review cycle', 'Threat model, OWASP controls', 6),
              ('NFR / performance review', '1 review', 'Performance and scalability plan', 4),
              ('Change-impact assessments', '~2 × 2.5h', 'Impact of customer answers', 5),
              ('UAT & cutover technical escalations', '3 UAT windows + cutover', 'Architecture-level issues', 8),
              ('Go-live readiness review', '1 review', 'Production architecture check', 2),
              ('Technical sync with customer IT', '~10 × 0.5h', 'Fortnightly coordination', 5)]
QA_TASKS = [('Test strategy & master test plan', 'once', 'Scope, levels, tools', 8), ('Test environment & test data strategy', 'once', 'UAT readiness', 2),
            ('Entry / exit criteria & quality gates', 'once', 'Definition of done', 2), ('UAT coordination with the customer', '3 × 4h + final 12h', 'UAT plans and triage', 24),
            ('Milestone test summary reports', '5 × 2h', 'M2–M6 summaries', 10), ('Release quality sign-off', '~5 × 1.5h', 'Release sign-offs', 8),
            ('QA status reporting', '~10 × 1h', 'Weekly quality metrics', 10)]
