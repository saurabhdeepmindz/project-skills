"""Admin-console wireframes: screen list, specs and the JSX of each drawn screen (single source).
stage3.py writes wireframes-src/screens/WF-nn.jsx from here and adds the items to the master."""

INP = "{label: '%s', value: '%s'}"

# helper snippets reused in the JSX strings (plain text, inserted by .replace)
FIELD = """function Field({label, value, hint, mark, style, mono}) {
  return <label style={{display: 'flex', flexDirection: 'column', gap: 4, minWidth: 150, ...style}}>
    <span style={{fontSize: 12.5, color: 'var(--wf-muted)'}}>{label}{mark}</span>
    <span style={{display: 'flex', alignItems: 'center', minHeight: 40, padding: '0 10px', border: '1px solid var(--wf-border-strong)', borderRadius: 'var(--wf-radius-field)',
      background: 'var(--wf-surface)', fontSize: 14, color: value ? 'var(--wf-ink)' : 'var(--wf-muted)', fontFamily: mono ? 'var(--wf-font-mono)' : undefined}}>{value || hint}</span></label>;
}
"""

WFS = []


def wf(id, title, ia, access, fr, group, url, headline, intro, items, missing, jsx, stated=('A1',), status='analyst', batch=1):
    WFS.append(dict(id=id, title=title, ia=ia, access=access, fr=fr, group=group, url=url, headline=headline, intro=intro,
                    items=items, missing=missing, jsx=jsx, stated=list(stated), status=status, batch=batch))


I = lambda n, label, ref, control, description, **k: dict(n=n, label=label, ref=ref, control=control, description=description, **k)

# ------------------------------------------------------------------ WF-01 login
wf('WF-01', 'Admin Login', [['*', '#login']], {'A1': 'Full', 'A2': 'Full'}, ['FR-005', 'FR-006'], 'Sign in', 'login',
   'Sign in with username, password and a second code',
   'Both administrator types sign in on the same page. After the password, the person enters the code from the phone app (second factor). The role decides which menu is shown afterwards.',
   [I(1, 'Username and password', 'FR-005.1', 'Inputs', 'The first step of sign-in for platform and tenant administrators.'),
    I(2, 'Second factor code', 'FR-005.1', 'Code input', 'Six-digit code from the phone app; a recovery route is the administrator-approved process of FR-006.4.'),
    I(3, 'Locked account message', 'FR-005.3', 'Message', 'After five failed attempts the account locks; limit to be configurable.', tone='open', query={'text': 'Lock limit and inactivity period - see CQ-02.', 'ref': 'CQ-02'})],
   {'states': ['Forgot password', 'First-time second-factor set-up', 'Session expired'], 'detail': ['Exact wording of messages'], 'most': 'The first-time registration of the second factor.'},
   FIELD + """
function Screen() {
  const {size} = useWF();
  return <div style={{minHeight: size === 'mobile' ? 620 : 560, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 20, background: 'var(--wf-page)'}}>
    <div style={{width: '100%', maxWidth: 420, background: 'var(--wf-surface)', border: '1px solid var(--wf-border)', borderTop: '4px solid var(--wf-accent)', padding: 24}}>
      <div style={{font: '700 22px var(--wf-font-display)', color: 'var(--wf-heading)'}}>FaceDetectAPI</div>
      <div style={{color: 'var(--wf-muted)', fontSize: 14, margin: '2px 0 18px'}}>Administrator console</div>
      <div style={{display: 'grid', gap: 12}}>
        <Field label="Username" value="a.sharma" mark={<Mark n={1}/>}/>
        <Field label="Password" value="••••••••••"/>
        <Ask id="CQ-02"><Field label="Second factor code" value="482 913" mark={<Mark n={2} open/>} mono/></Ask>
        <Note tone="warn">Locked after repeated failed attempts. <Mark n={3}/></Note>
        <Btn variant="primary" block icon="log-in">Sign in</Btn>
        <div style={{fontSize: 13, textAlign: 'center', color: 'var(--wf-muted)'}}>Forgot password? Contact your administrator.</div>
      </div></div></div>;
}
WFScreen('WF-01', Screen);
""")

# ------------------------------------------------------------------ WF-02 platform overview
wf('WF-02', 'Platform Overview', [['V05', '#dashboard']], {'A1': 'Full'}, ['FR-002', 'FR-004'], 'Platform Overview', 'platform/overview',
   'Platform Overview - tenants and usage at a glance',
   'The landing page of the platform administrator: how many tenants are in each state, checks this month, and tenants close to their allowance.',
   [I(1, 'Tenant status tiles', 'FR-002.1', 'Tiles', 'Active, suspended and offboarded tenant counts.'),
    I(2, 'Checks this month', 'FR-004.1', 'Tile + list', 'Total checks and the busiest tenants.'),
    I(3, 'Near allowance', 'FR-003.4', 'List', 'Tenants that have used 80% or more of the monthly allowance.')],
   {'states': ['No tenants yet'], 'detail': ['Chart styles'], 'most': 'The landing page was not discussed; contents are our suggestion.'},
   """
function Screen() {
  const {size} = useWF();
  return <AppShell active="WF-02" title="Platform overview" subtitle="Sample data - Fri, 4 Dec 2026, 17:30 IST">
    <Stats items={[{label: 'Active tenants', value: '12', tone: 'ok', mark: <Mark n={1}/>}, {label: 'Suspended', value: '1', tone: 'warn'}, {label: 'Offboarded', value: '2'},
      {label: 'Checks this month', value: '412,880', mark: <Mark n={2}/>}]}/>
    <Panel title={<span>Tenants near their monthly allowance <Mark n={3}/></span>} pad={false}>
      <DataTable cardTitle="tenant" columns={[{key: 'tenant', label: 'Tenant'}, {key: 'used', label: 'Checks used', mono: true}, {key: 'allow', label: 'Allowance', mono: true}, {key: 'pct', label: 'Used'}]}
        rows={[{tenant: 'ABC Industries', used: '256,400', allow: '300,000', pct: <Pill tone="warn">85%</Pill>}, {tenant: 'Delta Logistics', used: '47,900', allow: '50,000', pct: <Pill tone="bad">96%</Pill>}]}/>
    </Panel></AppShell>;
}
WFScreen('WF-02', Screen);
""", status='analyst')

# ------------------------------------------------------------------ WF-03 tenant dashboard
wf('WF-03', 'Tenant Dashboard', [['V06', '#dashboard'], ['V06', 'KPI Dashboard']], {'A2': 'Full'}, ['FR-024', 'FR-010'], 'Tenant Dashboard', 'dashboard',
   'Tenant Dashboard - how the gates are performing',
   'The landing page of the tenant administrator and the KPI view in one: checks, refusals by reason, spoof attempts stopped, response time and allowance used. The KPI Dashboard screen of the IA is merged here because it shows the same figures.',
   [I(1, 'Period', 'FR-024.1', 'Date range', 'Today, week or month.'),
    I(2, 'Checks and spoofs blocked', 'FR-024.1', 'Tiles', 'Number of checks and photo or screen attempts stopped.'),
    I(3, 'Response time (p95)', 'FR-024.1', 'Tile', 'The response time that 95 out of 100 checks beat; see FR-043 table.'),
    I(4, 'Refusals by reason', 'FR-024.2', 'Bar list', 'Share per reason code, for example HEAD_TURNED_AWAY.'),
    I(5, 'Allowance used', 'FR-010.1', 'Meter', 'Checks so far against the monthly allowance.')],
   {'states': ['No data yet'], 'detail': ['Chart type', 'Refresh interval'], 'most': 'Which figures the ABC administrator wants first.'},
   """
function Screen() {
  const {size} = useWF();
  const bars = [['HEAD_TURNED_AWAY', 38], ['TOO_BLURRY', 24], ['ROAMING_TOO_FAR', 21], ['FACE_OFF_CENTER', 12], ['TOO_DARK', 5]];
  return <AppShell active="WF-03" title="Dashboard" subtitle="Gate performance, sample data"
    actions={<Select label="" value="Today, Fri 4 Dec 2026" mark={<Mark n={1}/>}/>}>
    <Stats items={[{label: 'Checks today', value: '9,842', mark: <Mark n={2}/>}, {label: 'Spoofs blocked', value: '17', tone: 'warn'}, {label: 'Response time (p95)', value: '212', unit: 'ms', tone: 'ok', mark: <Mark n={3}/>}, {label: 'Allowance used', value: '85', unit: '%', mark: <Mark n={5}/>}]}/>
    <Panel title={<span>Refusals by reason <Mark n={4}/></span>}>
      {bars.map(([k, v]) => <div key={k} style={{display: 'grid', gridTemplateColumns: size === 'mobile' ? '120px 1fr 36px' : '200px 1fr 40px', gap: 10, alignItems: 'center', margin: '6px 0', fontSize: 13.5}}>
        <span style={{fontFamily: 'var(--wf-font-mono)'}}>{k}</span><span style={{background: 'var(--wf-sunken)', height: 12}}><i style={{display: 'block', height: 12, width: v + '%', background: 'var(--wf-accent)'}}/></span><span>{v}%</span></div>)}
    </Panel></AppShell>;
}
WFScreen('WF-03', Screen);
""", stated=['A2'], status='analyst')

# ------------------------------------------------------------------ WF-04 tenant list
wf('WF-04', 'Tenant List and Status', [['V05', 'Tenant List and Status']], {'A1': 'Full'}, ['FR-002'], 'Tenants', 'platform/tenants',
   'Tenant List - see every tenant and change its state',
   'The platform administrator sees all tenants with their status and suspends, reactivates or offboards one. Every change asks for a reason and is recorded.',
   [I(1, 'Search and status filter', 'FR-002.1', 'Search, dropdown', 'Find a tenant by name or code; filter by Active, Suspended, Offboarded.'),
    I(2, 'Tenant table', 'FR-002.1', 'Table', 'Name, code, deployment type, status and last activity.'),
    I(3, 'Suspend / Reactivate', 'FR-002.2', 'Row action', 'Suspending stops all API calls at once without deleting data.'),
    I(4, 'Offboard', 'FR-002.3', 'Row action + confirmation', 'Deletes face templates and keys after a confirmation; usage record kept for the agreed period.', tone='open', query={'text': 'How long the usage record is kept - see CQ-03.', 'ref': 'CQ-03'}),
    I(5, 'Reason', 'FR-002.4', 'Text', 'Who, when and why is recorded for every change.')],
   {'states': ['Empty list', 'Confirm dialogs'], 'detail': ['Bulk actions'], 'most': 'The retention period after offboarding.'},
   """
function Screen() {
  return <AppShell active="WF-04" title="Tenants" subtitle="All customers on the platform (sample data)" actions={<Btn variant="primary" icon="plus">Create tenant</Btn>}>
    <FilterBar search="Search tenant name or code" filters={[{label: 'Status', value: 'All'}, {label: 'Deployment', value: 'All'}]} count={0}/><Mark n={1}/>
    <Panel pad={false} title={<span>12 tenants <Mark n={2}/></span>}>
      <DataTable cardTitle="name" cardSub="code" columns={[{key: 'name', label: 'Tenant'}, {key: 'code', label: 'Code', mono: true}, {key: 'dep', label: 'Deployment', hide: 'mobile'}, {key: 'st', label: 'Status'}, {key: 'last', label: 'Last activity', hide: 'tablet'}, {key: 'act', label: 'Actions'}]}
        rows={[{name: 'ABC Industries', code: 'ABC01', dep: 'Cloud-hosted', st: <Pill tone="ok">Active</Pill>, last: 'Fri 4 Dec, 17:12', act: <span style={{display: 'flex', gap: 6}}><Btn small>Suspend</Btn><Mark n={3}/></span>},
          {name: 'Delta Logistics', code: 'DLT02', dep: 'Cloud-hosted', st: <Pill tone="warn">Suspended</Pill>, last: 'Tue 1 Dec, 09:40', act: <Btn small>Reactivate</Btn>},
          {name: 'Orion Works', code: 'ORN03', dep: 'On-premise', st: <Pill>Offboarded</Pill>, last: 'Mon 2 Nov, 11:02', act: '-'}]}/>
    </Panel>
    <Ask id="CQ-03"><Note tone="warn" icon="trash-2">Offboarding deletes face templates and keys. The usage record is kept. <Mark n={4} open/> Reason is required. <Mark n={5}/></Note></Ask>
  </AppShell>;
}
WFScreen('WF-04', Screen);
""")

# ------------------------------------------------------------------ WF-05 create tenant
wf('WF-05', 'Create Tenant', [['V05', 'Create Tenant']], {'A1': 'Full'}, ['FR-001'], 'Tenants', 'platform/tenants/new',
   'Create Tenant - onboard a new customer',
   'The platform administrator enters the company details, chooses cloud-hosted or on-premise delivery and sets the starting limits. The first tenant administrator receives a one-time invitation.',
   [I(1, 'Company, short code, contact', 'FR-001.1', 'Inputs', 'Company name, short code and primary contact.'),
    I(2, 'Deployment type and region', 'FR-001.1', 'Dropdowns', 'Cloud-hosted or on-premise; region for cloud-hosted.'),
    I(3, 'Starting limits', 'FR-001.4', 'Inputs', 'Requests per minute per key and monthly check allowance.'),
    I(4, 'First administrator', 'FR-001.2', 'Inputs', 'Name and e-mail; a one-time invitation sets the password and registers the second factor.'),
    I(5, 'Create', 'FR-001.2', 'Button', 'Issues the unique tenant identifier.')],
   {'states': ['Validation errors', 'Duplicate short code'], 'detail': ['Region list'], 'most': 'Region options for cloud-hosted tenants.'},
   FIELD + """
function Screen() {
  const {size} = useWF(); const g = {display: 'grid', gridTemplateColumns: size === 'mobile' ? '1fr' : '1fr 1fr', gap: 12};
  return <AppShell active="WF-05" title="Create tenant" subtitle="Onboard a new customer" actions={<><Btn icon="x">Cancel</Btn><Btn variant="primary" icon="check">Create tenant</Btn><Mark n={5}/></>}>
    <Panel title={<span>Company <Mark n={1}/></span>}><div style={g}><Field label="Company name *" value="Delta Logistics Pvt Ltd"/><Field label="Short code *" value="DLT02" mono/><Field label="Primary contact *" value="R. Menon"/><Field label="Contact e-mail *" value="r.menon@delta.example"/></div></Panel>
    <Panel title={<span>Delivery <Mark n={2}/></span>}><div style={g}><Select label="Deployment type" value="Cloud-hosted (SaaS)"/><Select label="Region" value="Mumbai"/></div></Panel>
    <Panel title={<span>Starting limits <Mark n={3}/></span>}><div style={g}><Field label="Requests per minute per key" value="120" mono/><Field label="Monthly check allowance" value="50,000" mono/></div></Panel>
    <Panel title={<span>First administrator <Mark n={4}/></span>}><div style={g}><Field label="Name *" value="S. Iyer"/><Field label="E-mail *" value="s.iyer@delta.example"/></div>
      <div style={{marginTop: 10}}><Note>A one-time invitation is sent so the administrator sets a password and registers a second factor.</Note></div></Panel>
  </AppShell>;
}
WFScreen('WF-05', Screen);
""")

# ------------------------------------------------------------------ WF-06 limits
wf('WF-06', 'Tenant Limits and Features', [['V05', 'Tenant Limits and Features']], {'A1': 'Full'}, ['FR-003'], 'Tenants', 'platform/tenants/limits',
   'Tenant Limits and Features - what each tenant may use',
   'The platform administrator sets request limits and the monthly allowance and switches optional capabilities on or off for one tenant.',
   [I(1, 'Request limit per minute', 'FR-003.1', 'Input', 'Limit per API key; over the limit the reply is 429 RATE_LIMIT_EXCEEDED (FR-003.2).'),
    I(2, 'Monthly allowance', 'FR-003.1', 'Input', 'Checks per month for the tenant.'),
    I(3, 'Optional capabilities', 'FR-003.3', 'Switches', 'For example the infrared check and the standalone live-person check.'),
    I(4, '80% warning', 'FR-003.4', 'Info', 'The tenant administrator is warned at 80% of the allowance.')],
   {'states': ['Unsaved changes'], 'detail': ['Change history view'], 'most': 'The full list of optional capabilities.'},
   FIELD + """
function Switch({on, label}) { return <div style={{display: 'flex', alignItems: 'center', gap: 10, minHeight: 44}}><span style={{width: 40, height: 22, borderRadius: 12, background: on ? 'var(--wf-accent)' : 'var(--wf-border-strong)', position: 'relative', display: 'inline-block'}}><i style={{position: 'absolute', top: 3, left: on ? 21 : 3, width: 16, height: 16, borderRadius: '50%', background: '#fff'}}/></span><span style={{fontSize: 14}}>{label}</span></div>; }
function Screen() {
  const {size} = useWF(); const g = {display: 'grid', gridTemplateColumns: size === 'mobile' ? '1fr' : '1fr 1fr', gap: 12};
  return <AppShell active="WF-06" title="Limits and features" subtitle="ABC Industries (ABC01)" actions={<Btn variant="primary" icon="save">Save</Btn>}>
    <Panel title="Limits"><div style={g}><Field label="Requests per minute per key" value="120" mono mark={<Mark n={1}/>}/><Field label="Monthly check allowance" value="300,000" mono mark={<Mark n={2}/>}/></div>
      <div style={{marginTop: 10}}><Note>The tenant administrator is warned at 80% of the allowance. <Mark n={4}/></Note></div></Panel>
    <Panel title={<span>Optional capabilities <Mark n={3}/></span>}><Switch on label="Infrared check"/><Switch label="Standalone live-person check"/><Switch on label="Identification (1:N)"/></Panel>
  </AppShell>;
}
WFScreen('WF-06', Screen);
""")

# ------------------------------------------------------------------ WF-07 platform usage
wf('WF-07', 'Platform Usage Report', [['V05', 'Platform Usage Report']], {'A1': 'Full'}, ['FR-004'], 'Usage', 'platform/usage',
   'Platform Usage Report - checks per tenant',
   'The platform administrator sees how many checks each tenant made in a period, split by outcome, and exports the figures. Invoicing happens outside the product.',
   [I(1, 'Period and tenant', 'FR-004.2', 'Date range, dropdown', 'Any period, one tenant or all.'),
    I(2, 'Usage table', 'FR-004.1', 'Table', 'Checks per tenant, with matched, not matched, refused and spoof counts (FR-004.3).'),
    I(3, 'Photos received', 'FR-004.4', 'Column', 'Checks of several photos count once; photos received are also shown.', tone='open', query={'text': 'What counts as a billable check - see CQ-04.', 'ref': 'CQ-04'}),
    I(4, 'Export', 'FR-004.2', 'Button', 'Downloads the figures.')],
   {'states': ['No data for period'], 'detail': ['Export format'], 'most': 'What counts as one billable check.'},
   """
function Screen() {
  return <AppShell active="WF-07" title="Usage" subtitle="Checks per tenant" actions={<><Btn icon="download">Export</Btn><Mark n={4}/></>}>
    <FilterBar filters={[{label: 'Period', value: 'Nov 2026'}, {label: 'Tenant', value: 'All'}]}/><Mark n={1}/>
    <Panel pad={false} title={<span>Checks by tenant <Mark n={2}/></span>}>
      <DataTable cardTitle="t" columns={[{key: 't', label: 'Tenant'}, {key: 'c', label: 'Checks', mono: true, align: 'right'}, {key: 'm', label: 'Matched', mono: true, align: 'right', hide: 'mobile'}, {key: 'n', label: 'Not matched', mono: true, align: 'right', hide: 'tablet'}, {key: 'r', label: 'Refused', mono: true, align: 'right', hide: 'tablet'}, {key: 's', label: 'Spoof', mono: true, align: 'right', hide: 'tablet'}, {key: 'p', label: <span>Photos <Mark n={3} open/></span>, mono: true, align: 'right', hide: 'mobile'}]}
        rows={[{t: 'ABC Industries', c: '256,400', m: '231,010', n: '9,850', r: '15,300', s: '240', p: '769,200'}, {t: 'Delta Logistics', c: '47,900', m: '44,120', n: '1,200', r: '2,540', s: '40', p: '143,700'}]}/>
    </Panel><Ask id="CQ-04"><Note>One check of three photos counts as one check; photos received are shown too.</Note></Ask></AppShell>;
}
WFScreen('WF-07', Screen);
""")

# ------------------------------------------------------------------ WF-08 platform admin users
wf('WF-08', 'Platform Administrator Users', [['V05', 'Platform Administrator Users']], {'A1': 'Full'}, ['FR-005'], 'Administration', 'platform/users',
   'Platform Administrator Users - who can run the platform',
   'The Super Administrator creates platform administrators with a role and sees whether each has registered the second factor or is locked.',
   [I(1, 'User table', 'FR-005.2', 'Table', 'Name, role, second-factor state and locked state.'),
    I(2, 'Role', 'FR-005.2', 'Dropdown', 'Super Administrator or View-only Support.'),
    I(3, 'Locked state', 'FR-005.3', 'Status', 'Locked after repeated failed sign-ins; an administrator can unlock.'),
    I(4, 'Add user', 'FR-005.2', 'Button', 'Invites a new platform administrator.'),
    I(5, 'Action record', 'FR-005.4', 'Note', 'Every action is recorded with user, time and action.')],
   {'states': ['Invite pending'], 'detail': ['Unlock dialog'], 'most': 'Whether more roles than two are needed.'},
   """
function Screen() {
  return <AppShell active="WF-08" title="Platform administrators" subtitle="Sample data" actions={<><Btn variant="primary" icon="user-plus">Add user</Btn><Mark n={4}/></>}>
    <Panel pad={false} title={<span>3 users <Mark n={1}/></span>}>
      <DataTable cardTitle="n" columns={[{key: 'n', label: 'Name'}, {key: 'role', label: <span>Role <Mark n={2}/></span>}, {key: 'mfa', label: 'Second factor', hide: 'mobile'}, {key: 'st', label: <span>State <Mark n={3}/></span>}]}
        rows={[{n: 'A. Sharma', role: 'Super Administrator', mfa: <Pill tone="ok">Registered</Pill>, st: <Pill tone="ok">Active</Pill>}, {n: 'P. Nair', role: 'View-only Support', mfa: <Pill tone="ok">Registered</Pill>, st: <Pill tone="bad">Locked</Pill>}, {n: 'K. Rao', role: 'View-only Support', mfa: <Pill tone="warn">Pending</Pill>, st: <Pill>Invited</Pill>}]}/>
    </Panel><Note>Every action of a platform administrator is recorded. <Mark n={5}/></Note></AppShell>;
}
WFScreen('WF-08', Screen);
""")

# ------------------------------------------------------------------ WF-09 employee list
wf('WF-09', 'Employee List', [['V06', 'Employee List']], {'A2': 'Full'}, ['FR-013'], 'Employees', 'employees',
   'Employee List - find and manage enrolled employees',
   'The tenant administrator searches enrolled employees, edits their details and deactivates or reactivates them. Face templates are never shown.',
   [I(1, 'Search and group filter', 'FR-013.1', 'Search, dropdown', 'By ID, name or group.'),
    I(2, 'Employee table', 'FR-013.1', 'Table', 'ID, name, group, state; face data is never shown.'),
    I(3, 'Edit', 'FR-013.2', 'Row action', 'Name, groups and custom details.'),
    I(4, 'Deactivate / reactivate', 'FR-013.3', 'Row action', 'A deactivated employee is not recognised.'),
    I(5, 'Delete face data', 'FR-013.4', 'Row action', 'Permanent removal is governed by FR-027.')],
   {'states': ['Empty list', 'Delete confirmation'], 'detail': ['Custom-detail fields'], 'most': 'Which custom details ABC keeps per employee.'},
   """
function Screen() {
  return <AppShell active="WF-09" title="Employees" subtitle="Enrolled employees of ABC Industries (sample data)" actions={<Btn variant="primary" icon="upload">Upload photos</Btn>}>
    <FilterBar search="Search ID, name or group" filters={[{label: 'Group', value: 'All'}, {label: 'State', value: 'All'}]}/><Mark n={1}/>
    <Panel pad={false} title={<span>1,248 employees <Mark n={2}/></span>}>
      <DataTable cardTitle="name" cardSub="id" columns={[{key: 'id', label: 'Employee ID', mono: true}, {key: 'name', label: 'Name'}, {key: 'grp', label: 'Group', hide: 'mobile'}, {key: 'st', label: 'State'}, {key: 'act', label: 'Actions'}]}
        rows={[{id: 'E1001', name: 'Meera Joshi', grp: 'Gate 1', st: <Pill tone="ok">Active</Pill>, act: <span style={{display: 'flex', gap: 6}}><Btn small>Edit</Btn><Mark n={3}/></span>},
               {id: 'E1002', name: 'Imran Khan', grp: 'Gate 1, Plant', st: <Pill tone="warn">Deactivated</Pill>, act: <span style={{display: 'flex', gap: 6}}><Btn small>Reactivate</Btn><Mark n={4}/></span>},
               {id: 'E1003', name: 'Anita D\\'Souza', grp: 'Gate 2', st: <Pill tone="ok">Active</Pill>, act: <span style={{display: 'flex', gap: 6}}><Btn small icon="trash-2">Delete face data</Btn><Mark n={5}/></span>}]}/>
    </Panel></AppShell>;
}
WFScreen('WF-09', Screen);
""", stated=['A2'])

# ------------------------------------------------------------------ WF-10 photo upload
wf('WF-10', 'Employee Photo Upload', [['V06', 'Employee Photo Upload']], {'A2': 'Full'}, ['FR-012'], 'Employees', 'employees/upload',
   'Employee Photo Upload - add one employee or many',
   'The tenant administrator enrols one employee with a photo, or uploads a set of photos with a list for many. Every photo passes the same quality and live-person check, and a report lists each result.',
   [I(1, 'Single or bulk', 'FR-012.1', 'Tabs', 'One employee, or many from photos and a list.'),
    I(2, 'Employee details', 'FR-012.1', 'Inputs', 'Employee ID, name and group.'),
    I(3, 'Photo', 'FR-012.1', 'File drop', 'The photo is processed in memory and not kept (FR-012.4).', tone='open', query={'text': 'Accepted file types and the largest bulk upload - see CQ-01.', 'ref': 'CQ-01'}),
    I(4, 'Bulk list', 'FR-012.2', 'File drop', 'A list of employee ID, name and group with the photos.'),
    I(5, 'Result report', 'FR-012.3', 'Table', 'Each employee accepted or refused, with the reason.')],
   {'states': ['Upload in progress', 'Large upload'], 'detail': ['List template'], 'most': 'Largest bulk upload and accepted file types.'},
   FIELD + """
function Screen() {
  const {size} = useWF(); const [tab, setTab] = React.useState('bulk');
  const drop = (t) => <div style={{border: '2px dashed var(--wf-border-strong)', padding: 22, textAlign: 'center', color: 'var(--wf-muted)', fontSize: 14, background: 'var(--wf-sunken)'}}><Ic name="upload" size={20}/><div>{t}</div></div>;
  return <AppShell active="WF-10" title="Upload employee photos" subtitle="Add employees to the face system">
    <Tabs value={tab} onChange={setTab} tabs={[{id: 'one', label: 'One employee', mark: <Mark n={1}/>}, {id: 'bulk', label: 'Bulk upload'}]}/>
    {tab === 'one' ? <Panel title="Employee"><div style={{display: 'grid', gridTemplateColumns: size === 'mobile' ? '1fr' : '1fr 1fr 1fr', gap: 12}}><Field label="Employee ID *" value="E1010" mono mark={<Mark n={2}/>}/><Field label="Name *" value="Rahul Verma"/><Field label="Group *" value="Gate 1"/></div>
      <div style={{marginTop: 12}}><Ask id="CQ-01">{drop('Drop the photo here, or browse')}</Ask><Mark n={3} open/></div></Panel> :
    <Panel title="Bulk upload"><div style={{display: 'grid', gridTemplateColumns: size === 'mobile' ? '1fr' : '1fr 1fr', gap: 12}}><Ask id="CQ-01">{drop('Photos (many files)')}</Ask>{drop('List: employee ID, name, group')}</div><Mark n={4}/></Panel>}
    <Panel pad={false} title={<span>Result report <Mark n={5}/></span>}><DataTable cardTitle="id" columns={[{key: 'id', label: 'Employee ID', mono: true}, {key: 'r', label: 'Result'}, {key: 'why', label: 'Reason', hide: 'mobile'}]}
      rows={[{id: 'E1010', r: <Pill tone="ok">Accepted</Pill>, why: '-'}, {id: 'E1011', r: <Pill tone="bad">Refused</Pill>, why: 'TOO_BLURRY'}, {id: 'E1012', r: <Pill tone="bad">Refused</Pill>, why: 'MULTIPLE_FOREGROUND_FACES'}]}/></Panel>
  </AppShell>;
}
WFScreen('WF-10', Screen);
""", stated=['A2'])

# ------------------------------------------------------------------ WF-11 sites and groups
wf('WF-11', 'Sites and Groups', [['V06', 'Sites and Groups']], {'A2': 'Full'}, ['FR-007'], 'Sites and Keys', 'sites',
   'Sites and Groups - organise gates and locations',
   'The tenant administrator creates, renames and deactivates sites or groups. A search for "who is this?" only looks inside the group named in the request.',
   [I(1, 'Group table', 'FR-007.1', 'Table', 'Name, number of employees and state.'),
    I(2, 'Add group', 'FR-007.1', 'Button', 'Creates a site or group inside the tenant (the model is flat).'),
    I(3, 'Rename', 'FR-007.1', 'Row action', 'Changes the name only.'),
    I(4, 'Deactivate', 'FR-007.4', 'Row action', 'Stops checks against the group; employees are kept.')],
   {'states': ['Empty list'], 'detail': ['Delete rules'], 'most': 'None noted.'},
   """
function Screen() {
  return <AppShell active="WF-11" title="Sites and groups" subtitle="ABC Industries (sample data)" actions={<><Btn variant="primary" icon="plus">Add group</Btn><Mark n={2}/></>}>
    <Panel pad={false} title={<span>3 groups <Mark n={1}/></span>}><DataTable cardTitle="n" columns={[{key: 'n', label: 'Group'}, {key: 'e', label: 'Employees', mono: true, align: 'right'}, {key: 'st', label: 'State'}, {key: 'a', label: 'Actions'}]}
      rows={[{n: 'Gate 1', e: '640', st: <Pill tone="ok">Active</Pill>, a: <span style={{display: 'flex', gap: 6}}><Btn small>Rename</Btn><Mark n={3}/></span>}, {n: 'Gate 2', e: '410', st: <Pill tone="ok">Active</Pill>, a: <Btn small>Rename</Btn>}, {n: 'Old annexe', e: '198', st: <Pill tone="warn">Inactive</Pill>, a: <span style={{display: 'flex', gap: 6}}><Btn small>Activate</Btn><Mark n={4}/></span>}]}/>
    </Panel></AppShell>;
}
WFScreen('WF-11', Screen);
""", stated=['A2'])

# ------------------------------------------------------------------ WF-12 API keys
wf('WF-12', 'API Keys', [['V06', 'API Keys']], {'A2': 'Full'}, ['FR-008'], 'Sites and Keys', 'keys',
   'API Keys - let ABC\'s devices talk to the service',
   'The tenant administrator creates a key for a terminal or application, copies the secret once, and revokes keys that are lost or no longer needed.',
   [I(1, 'Key list', 'FR-008.2', 'Table', 'Key prefix, name, state and last used.'),
    I(2, 'Create key', 'FR-008.1', 'Button + dialog', 'Name and requests-per-minute limit.'),
    I(3, 'Secret shown once', 'FR-008.1', 'Dialog', 'The full secret appears once; only a scrambled form is stored.'),
    I(4, 'Revoke', 'FR-008.2', 'Row action', 'Takes effect at once.')],
   {'states': ['Empty list', 'Copy confirmation'], 'detail': ['Key naming rules'], 'most': 'None noted.'},
   """
function Screen() {
  return <AppShell active="WF-12" title="API keys" subtitle="Keys for terminals and applications (sample data)" actions={<><Btn variant="primary" icon="key-round">Create key</Btn><Mark n={2}/></>}>
    <Note tone="warn">The full secret is shown only once, when the key is created. <Mark n={3}/></Note>
    <Panel pad={false} title={<span>Keys <Mark n={1}/></span>}><DataTable cardTitle="nm" cardSub="pre" columns={[{key: 'pre', label: 'Key', mono: true}, {key: 'nm', label: 'Name'}, {key: 'st', label: 'State'}, {key: 'used', label: 'Last used', hide: 'mobile'}, {key: 'a', label: 'Action'}]}
      rows={[{pre: 'fd_live_8aK2…', nm: 'Gate 1 terminal', st: <Pill tone="ok">Active</Pill>, used: 'Fri 4 Dec, 17:12', a: <span style={{display: 'flex', gap: 6}}><Btn small>Revoke</Btn><Mark n={4}/></span>}, {pre: 'fd_live_Zq91…', nm: 'Gate 2 terminal', st: <Pill tone="ok">Active</Pill>, used: 'Fri 4 Dec, 17:10', a: <Btn small>Revoke</Btn>}, {pre: 'fd_live_Pp07…', nm: 'Old test key', st: <Pill tone="bad">Revoked</Pill>, used: 'Mon 23 Nov', a: '-'}]}/>
    </Panel></AppShell>;
}
WFScreen('WF-12', Screen);
""", stated=['A2'])

# ------------------------------------------------------------------ WF-13 policy
wf('WF-13', 'Match Strictness and Policy', [['V06', 'Match Strictness and Policy']], {'A2': 'Full'}, ['FR-009'], 'Policy', 'policy',
   'Match Strictness and Policy - tune the checks within limits',
   'The tenant administrator adjusts how strict face matching is, within limits set by the platform administrator, and sets presence limits and the live-person pass mark for the tenant or one group.',
   [I(1, 'Scope', 'FR-009.2', 'Dropdown', 'Whole tenant or one group.', tone='open', query={'text': 'Whether a different strictness is needed per group - see CQ-05.', 'ref': 'CQ-05'}),
    I(2, 'Match strictness', 'FR-009.1', 'Slider', 'Higher is stricter; allowed range set by the platform administrator.'),
    I(3, 'Presence limits', 'FR-009.3', 'Inputs', 'Minimum face size and head angle.'),
    I(4, 'Live-person pass mark', 'FR-009.3', 'Slider', 'How sure the live-person check must be.'),
    I(5, 'Change record', 'FR-009.4', 'Note', 'Who, when, old and new value is recorded.')],
   {'states': ['Value outside allowed range'], 'detail': ['Reset to default'], 'most': 'Whether per-group values are needed.'},
   FIELD + """
function Slide({label, v, lo, hi, mark}) { return <div style={{margin: '10px 0'}}><div style={{fontSize: 13, color: 'var(--wf-muted)'}}>{label}{mark} <b style={{color: 'var(--wf-ink)', fontFamily: 'var(--wf-font-mono)'}}>{v}</b></div><div style={{position: 'relative', height: 6, background: 'var(--wf-sunken)', margin: '12px 0'}}><i style={{position: 'absolute', left: 0, width: '62%', height: 6, background: 'var(--wf-accent)'}}/><i style={{position: 'absolute', left: '62%', top: -6, width: 16, height: 16, borderRadius: '50%', background: 'var(--wf-primary)'}}/></div><div style={{display: 'flex', justifyContent: 'space-between', fontSize: 12, color: 'var(--wf-muted)'}}><span>{lo}</span><span>{hi}</span></div></div>; }
function Screen() {
  const {size} = useWF();
  return <AppShell active="WF-13" title="Match strictness and policy" subtitle="ABC Industries" actions={<Btn variant="primary" icon="save">Save</Btn>}>
    <Ask id="CQ-05"><Select label="Applies to" value="Whole tenant" mark={<Mark n={1} open/>} style={{maxWidth: 320}}/></Ask>
    <div style={{height: 12}}/>
    <Panel title="Matching"><Slide label="Match strictness" v="0.62" lo="Looser (platform min 0.50)" hi="Stricter (platform max 0.80)" mark={<Mark n={2}/>}/></Panel>
    <Panel title={<span>Presence limits <Mark n={3}/></span>}><div style={{display: 'grid', gridTemplateColumns: size === 'mobile' ? '1fr' : '1fr 1fr', gap: 12}}><Field label="Minimum face size (% of frame height)" value="18" mono/><Field label="Largest head turn (degrees)" value="25" mono/></div></Panel>
    <Panel title="Live-person check"><Slide label="Pass mark" v="0.85" lo="Looser" hi="Stricter" mark={<Mark n={4}/>}/></Panel>
    <Note>Every change is recorded with who, when, old and new value. <Mark n={5}/></Note>
  </AppShell>;
}
WFScreen('WF-13', Screen);
""", stated=['A2'])

# ------------------------------------------------------------------ WF-14 audit log
wf('WF-14', 'Audit Log Viewer', [['V06', 'Audit Log Viewer']], {'A2': 'Full', 'A6': 'View'}, ['FR-023'], 'Monitoring', 'logs',
   'Audit Log Viewer - what happened at each gate',
   'The tenant administrator filters the record of every check by time, employee, gate, outcome and reason code. The auditor can view but not change anything.',
   [I(1, 'Filters', 'FR-023.2', 'Range, inputs, dropdowns', 'Date and time, employee ID, group, outcome and reason code.'),
    I(2, 'Log table', 'FR-023.1', 'Table', 'One row per check: time, key, group, outcome, reason, scores and timings.'),
    I(3, 'Retention note', 'FR-023.3', 'Note', 'Cloud-hosted logs are kept for 3 months; on-premise period to be agreed.', tone='open', query={'text': 'Retention for on-premise delivery - see CQ-06.', 'ref': 'CQ-06'})],
   {'states': ['No results', 'Detail panel for one check'], 'detail': ['Export'], 'most': 'Retention for on-premise delivery.'},
   """
function Screen() {
  return <AppShell active="WF-14" title="Audit logs" subtitle="Every check, Fri 4 Dec 2026 (sample data)">
    <FilterBar search="Employee ID" filters={[{label: 'Period', value: 'Today'}, {label: 'Group', value: 'All'}, {label: 'Outcome', value: 'All'}, {label: 'Reason code', value: 'Any'}]}/><Mark n={1}/>
    <Panel pad={false} title={<span>Checks <Mark n={2}/></span>}><DataTable cardTitle="t" cardSub="emp" columns={[{key: 't', label: 'Time (IST)', mono: true}, {key: 'emp', label: 'Employee', mono: true}, {key: 'g', label: 'Group', hide: 'mobile'}, {key: 'o', label: 'Outcome'}, {key: 'rc', label: 'Reason', hide: 'tablet', mono: true}, {key: 'ms', label: 'ms', align: 'right', mono: true, hide: 'tablet'}]}
      rows={[{t: '08:55:02', emp: 'E1001', g: 'Gate 1', o: <Pill tone="ok">Matched</Pill>, rc: '-', ms: '104'}, {t: '08:55:09', emp: '-', g: 'Gate 1', o: <Pill tone="warn">Refused</Pill>, rc: 'HEAD_TURNED_AWAY', ms: '31'}, {t: '08:55:31', emp: '-', g: 'Gate 2', o: <Pill tone="bad">Spoof</Pill>, rc: 'SPOOF_SCREEN', ms: '58'}]}/>
    </Panel><Ask id="CQ-06"><Note>Logs are kept for 3 months in the cloud-hosted service. <Mark n={3} open/></Note></Ask></AppShell>;
}
WFScreen('WF-14', Screen);
""", stated=['A2'])

# ------------------------------------------------------------------ WF-15 tenant usage
wf('WF-15', 'Tenant Usage', [['V06', 'Tenant Usage']], {'A2': 'Full'}, ['FR-010'], 'Monitoring', 'usage',
   'Tenant Usage - checks against the allowance',
   'The tenant administrator sees checks per day and month against the monthly allowance and exports the figures for a chosen period.',
   [I(1, 'Allowance meter', 'FR-010.1', 'Meter', 'Checks so far this month against the allowance.'),
    I(2, 'Checks per day', 'FR-010.1', 'Table', 'Daily counts using the same numbers as the platform usage report (FR-010.2).'),
    I(3, 'Export', 'FR-010.3', 'Button', 'Downloads the figures for a chosen period.')],
   {'states': ['No usage yet'], 'detail': ['Chart'], 'most': 'None noted.'},
   """
function Screen() {
  return <AppShell active="WF-15" title="Usage" subtitle="ABC Industries, Dec 2026 (sample data)" actions={<><Btn icon="download">Export</Btn><Mark n={3}/></>}>
    <Panel title={<span>Allowance used <Mark n={1}/></span>}><div style={{fontSize: 14, marginBottom: 6}}>256,400 of 300,000 checks (85%)</div><div style={{background: 'var(--wf-sunken)', height: 14}}><i style={{display: 'block', height: 14, width: '85%', background: 'var(--wf-warn)'}}/></div></Panel>
    <Panel pad={false} title={<span>Checks per day <Mark n={2}/></span>}><DataTable cardTitle="d" columns={[{key: 'd', label: 'Date'}, {key: 'c', label: 'Checks', mono: true, align: 'right'}, {key: 's', label: 'Spoofs stopped', mono: true, align: 'right', hide: 'mobile'}]}
      rows={[{d: 'Fri 4 Dec 2026', c: '9,842', s: '17'}, {d: 'Thu 3 Dec 2026', c: '10,211', s: '9'}, {d: 'Wed 2 Dec 2026', c: '9,977', s: '12'}]}/></Panel>
  </AppShell>;
}
WFScreen('WF-15', Screen);
""", stated=['A2'])

# ------------------------------------------------------------------ WF-16 tenant users
wf('WF-16', 'Tenant Users and Roles', [['V06', 'Tenant Users and Roles']], {'A2': 'Full'}, ['FR-006'], 'Users', 'users',
   'Tenant Users and Roles - who can use the console',
   'The tenant administrator invites colleagues of the same tenant as Administrator or Viewer. A user sees only their own tenant.',
   [I(1, 'User table', 'FR-006.2', 'Table', 'Name, role, second-factor state.'),
    I(2, 'Invite user', 'FR-006.2', 'Button + dialog', 'E-mail and role (Administrator or Viewer).'),
    I(3, 'Re-register second factor', 'FR-006.4', 'Row action', 'Administrator-approved reset of password or second factor.')],
   {'states': ['Invite pending'], 'detail': ['Remove user'], 'most': 'Whether more than two roles are needed.'},
   """
function Screen() {
  return <AppShell active="WF-16" title="Users and roles" subtitle="ABC Industries (sample data)" actions={<><Btn variant="primary" icon="user-plus">Invite user</Btn><Mark n={2}/></>}>
    <Panel pad={false} title={<span>3 users <Mark n={1}/></span>}><DataTable cardTitle="n" columns={[{key: 'n', label: 'Name'}, {key: 'r', label: 'Role'}, {key: 'm', label: 'Second factor', hide: 'mobile'}, {key: 'a', label: 'Action'}]}
      rows={[{n: 'S. Iyer', r: 'Administrator', m: <Pill tone="ok">Registered</Pill>, a: <span style={{display: 'flex', gap: 6}}><Btn small>Reset factor</Btn><Mark n={3}/></span>}, {n: 'M. Das', r: 'Viewer', m: <Pill tone="ok">Registered</Pill>, a: <Btn small>Reset factor</Btn>}, {n: 'L. Pillai', r: 'Viewer', m: <Pill tone="warn">Pending</Pill>, a: '-'}]}/>
    </Panel></AppShell>;
}
WFScreen('WF-16', Screen);
""", stated=['A2'])

QUERIES = [
    ('WF-10', 'Employee photos', 'Which photo file types may the administrator upload, and what is the largest number of photos in one bulk upload?', 'JPEG and PNG photos; up to 500 photos in one bulk upload.'),
    ('WF-01', 'Sign-in rules', 'How many wrong sign-in attempts should lock an account, and after how long without activity should a session end?', 'Five wrong attempts lock the account; a session ends after 15 minutes of inactivity.'),
    ('WF-04', 'Leaving customers', 'After a tenant is offboarded, for how long should ABC keep its usage record?', 'Usage record is kept for 12 months after offboarding.'),
    ('WF-07', 'Billable check', 'When a check is made of several photos, should it count as one billable check, with the photos received recorded as well?', 'One check of several photos counts as one check; photos received are recorded too.'),
    ('WF-13', 'Match strictness per group', 'Does any site or gate need its own match strictness, different from the rest of the tenant?', 'One strictness value for the whole tenant; a per-group value only if ABC asks.'),
    ('WF-14', 'Log retention on-premise', 'For an on-premise installation, how long must check records be kept?', 'Same 3 months as the cloud-hosted service until ABC says otherwise.'),
]
