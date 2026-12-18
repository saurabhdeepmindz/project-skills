"""Stage 4 (Session 05): workflows and wireframes follow the Information Architecture (IA).
Each IA (role) gets its own workflow page and its own wireframe index; every IA screen is used by a workflow step."""
import sys
sys.path.insert(0, r'D:\Saurabh Verma\NewPresales\Skills\Project-Skills\FRD-Template\frd-from-transcript-v2\scripts')

S5 = 'Fri, 4 Dec 2026, 21:00 IST'
ADM = [('a', 'Administrator', 'actor'), ('s', 'FDAPI platform', 'engine'), ('d', 'Data and systems', 'data')]
ADM1 = [('a', 'Platform Super Admin', 'actor'), ('s', 'FDAPI platform', 'engine'), ('d', 'Data and systems', 'data')]
ADM2 = [('a', 'Tenant Admin', 'actor'), ('s', 'FDAPI platform', 'engine'), ('d', 'Data and systems', 'data')]
G1, G2 = 'IA01', 'IA02'
F1, F2 = 'workflows/ia-ia01.html', 'workflows/ia-ia02.html'
IA1 = ['W1', 'W2', 'W13', 'W14']
IA2 = ['W3', 'W4', 'W9', 'W10', 'W11', 'W15', 'W16']


def apply(m):
    import render_wireframes as rw
    st = m.structure()
    m.add_session({'id': '05', 'kind': 'document', 'date': S5, 'meeting_date': S5, 'span': 'Workflows and wireframes organised by information architecture',
                   'source': 'Product owner request (chat): wireframes and workflows follow the IA, as in the earlier IPL project',
                   'speakers': 'Product owner, Deepmindz; Deepmindz presales'})

    def wf(wid, mod, title, actors, frs, desc, trig, pre, out, main, alts, lanes, rows, grp):
        o = {'id': wid, 'kind': 'module', 'module': mod, 'title': title, 'actors': actors, 'fr_ids': frs, 'description': desc, 'trigger': trig,
             'preconditions': pre, 'outcome': out, 'main_path': main, 'alternatives': [{'text': a} for a in alts]}
        m.add_item('workflows', o, status='analyst', session='05')
        m.set_swimlane(wid, lanes, rows, session='05', ts=S5, reason='Added so that every screen of the information architecture is used by a workflow.')

    wf('W13', 'M001', 'Sign in to the administrator console', ['A1', 'A2'], ['FR-005.1', 'FR-005.3', 'FR-006.1'],
       'Every administrator signs in with a username, a password and a second code from the phone. The role decides which menu is shown.',
       'An administrator opens the console.', 'The administrator has an account and a registered phone app.', 'The administrator is signed in and sees the menu of the role.',
       ['Administrator enters username and password', 'System asks for the second code', 'Administrator enters the code', 'System opens the menu of the role'],
       ['Five wrong attempts lock the account until an administrator unlocks it (FR-005.3).'], ADM, [
        ('a', 'start', 'Administrator opens the console', ''), ('a', 'human', 'Enters username and password', 'Admin Login · WF-01 · FR-005.1'),
        ('s', 'auto', 'Checks the password and asks for the second code', 'FR-005.1'), ('a', 'human', 'Enters the code from the phone app', 'Admin Login · WF-01 · FR-006.1'),
        ('s', 'auto', 'Opens the menu of the role and records the sign-in', 'FR-005.4'), ('a', 'end', 'Signed in and on the landing page', '')], G1)
    wf('W14', 'M001', 'Review platform usage, limits and administrators', ['A1'], ['FR-003.1', 'FR-004.2', 'FR-005.2'],
       'The platform administrator checks which tenants are close to their allowance, reads and exports usage, changes a tenant\'s limits and adds platform administrators.',
       'A month-end review, a tenant near its allowance or a new support colleague.', 'Tenants exist and have made checks.', 'Usage is known, limits are right and the right people have access.',
       ['Administrator opens the platform overview', 'Administrator reads usage per tenant and exports it', 'Administrator changes a tenant\'s limits', 'Administrator adds a platform administrator with a role'],
       ['A platform administrator is locked after repeated failed sign-ins and must be unlocked (FR-005.3).'], ADM1, [
        ('a', 'start', 'A review is due or a tenant is near its allowance', ''), ('a', 'human', 'Opens the platform overview', 'Platform Overview · WF-02 · FR-004.1'),
        ('a', 'human', 'Reads checks per tenant and exports them', 'Platform Usage Report · WF-07 · FR-004.2'),
        ('a', 'human', 'Changes the limits of a tenant', 'Tenant Limits and Features · WF-06 · FR-003.1'), ('s', 'auto', 'Saves the limits and applies them at once', 'FR-003.1'),
        ('a', 'human', 'Adds a platform administrator with a role', 'Platform Administrator Users · WF-08 · FR-005.2'), ('s', 'auto', 'Sends the invitation and records the action', 'FR-005.4'),
        ('a', 'end', 'Usage, limits and access are up to date', '')], G1)
    wf('W15', 'M003', 'Find and look after enrolled employees', ['A2'], ['FR-013.1', 'FR-013.2', 'FR-013.3'],
       'The tenant administrator searches for an employee, corrects the details, or deactivates and reactivates the employee.',
       'An employee changes group, leaves for a while, or comes back.', 'Employees are enrolled.', 'The employee record is correct and in the right state.',
       ['Administrator searches the employee list', 'Administrator edits the details or changes the state', 'System saves and records the change'],
       ['A deactivated employee is not recognised until reactivated (FR-013.3).'], ADM2, [
        ('a', 'start', 'An employee changes group or leaves for a while', ''), ('a', 'human', 'Searches for the employee', 'Employee List · WF-09 · FR-013.1'),
        ('a', 'human', 'Edits the details or deactivates / reactivates', 'Employee List · WF-09 · FR-013.3'), ('s', 'auto', 'Saves the change and records it', 'FR-013.2'),
        ('a', 'end', 'Record correct and in the right state', '')], G2)
    wf('W16', 'M002', 'Invite colleagues and read the dashboard', ['A2'], ['FR-006.2', 'FR-024.2', 'FR-010.1'],
       'The tenant administrator invites colleagues as Administrator or Viewer and reads the dashboard to see how the gates are performing.',
       'A new colleague needs access, or the start of a working day.', 'The tenant is active.', 'Colleagues have the right access and the administrator knows how the gates are doing.',
       ['Administrator opens the dashboard', 'Administrator invites a colleague with a role', 'System sends the invitation'],
       ['A user of one tenant can never see another tenant\'s data (FR-006.3).'], ADM2, [
        ('a', 'start', 'A new colleague needs access, or a new day starts', ''), ('a', 'human', 'Reads checks, refusals and response time', 'Tenant Dashboard · WF-03 · FR-024.2'),
        ('a', 'human', 'Invites a colleague as Administrator or Viewer', 'Tenant Users and Roles · WF-16 · FR-006.2'), ('s', 'auto', 'Sends the invitation and records it', 'FR-006.2'),
        ('a', 'end', 'Colleague can sign in', '')], G2)

    for wid in IA1 + IA2:
        w = m.item('workflows', wid)
        g = G1 if wid in IA1 else G2
        w['ia_group'] = g
        w['relation'] = 'Own page of this IA' if wid not in ('W13', 'W14', 'W15', 'W16') else 'New (added for the IA)'
        w['page'] = (F1 if g == G1 else F2) + '#' + wid
        w['screens'] = ', '.join(sorted({x['id'] for x in m.wireframes() for y in rw.mapping(m, x)['workflows'] if y['id'] == wid}))
    for ib, add in (('IBW1', ['W13']), ('IBW2', ['W16']), ('IBW3', ['W15']), ('IBW4', ['W13', 'W14'])):
        it = m.item('workflows', ib); it['uses'] = list(dict.fromkeys(it.get('uses', []) + add))
    st['ia_workflows'] = {'groups': [
        {'id': G1, 'title': 'IA 01 - Platform Super Admin', 'visual': 'V05', 'url': F1, 'shared': [],
         'note': 'Vendor staff: onboarding, lifecycle, limits, usage and platform administrators.'},
        {'id': G2, 'title': 'IA 02 - Tenant Admin', 'visual': 'V06', 'url': F2,
         'shared': [{'id': 'W13', 'title': 'Sign in to the administrator console (shared)', 'see': 'W13', 'screens': 'WF-01', 'page': F1 + '#W13'}],
         'note': "ABC's administrator: employees, sites and keys, policy, monitoring and users."}]}
    for vid, fn in (('V05', 'wireframes/ia-v05.html'), ('V06', 'wireframes/ia-v06.html')):
        m.item('visuals', vid)['page_url'] = fn
    m.bump_version('05', 'Workflows and wireframes now follow the Information Architecture: IA 01 (Platform Super Admin) and IA 02 (Tenant Admin) each have a workflow page '
                         'and a screen index; W1 to W4, W9 to W11 moved into their IA and W13 to W16 added so that every screen is used by a workflow.', date=S5)
