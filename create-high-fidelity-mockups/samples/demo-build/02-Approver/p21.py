from hfkit import *

side = card('Path', timeline([('done', '✓', 'C. Iyer · Initiator', '02-Dec'), ('cur', '2', 'You', 'since today'), ('', '3', 'Final approver', 'next')]))
act = card('Your decision', f'''<form id="fA" novalidate style="display:grid;gap:12px">{fld('cm', 'Comment', 'Recommended.', req=False)}
<div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn btn-primary" type="button" id="go">Forward</button><button class="btn btn-outline" type="button" data-open="retM">Return</button></div></form>''')
main = crumbs(('Dashboard', 'HF-APR-20-dashboard.html'), 'GEN/26-27/00012') + views(
    act=f'<div class="ph-head"><h1>Office chairs, HO</h1>{badge("Urgent", "b-warning")}</div><p class="meta"><span class="mono">GEN/26-27/00012</span> · ₹4,20,000</p>' + split(act, side),
    returned=alert('warning', 'Returned to you by the final approver', 'Attach the second quotation.', 'undo') + '<div style="height:16px"></div>' + split(act, side))
modals = modal('retM', 'Return the proposal', f'<form id="fR" novalidate>{fld("rr", "Reason", "")}</form>',
               '<button class="btn btn-neutral" type="button" data-close="retM">Cancel</button><button class="btn btn-primary" type="button" id="retGo">Return</button>')
js = r"""$('go').onclick=function(){A.toast('success','Forwarded','Sent to the final approver.')};
$('retGo').onclick=function(){if(!A.validate($('fR')))return;A.close('retM');A.toast('success','Returned','The initiator is told.')};"""
page('HF-APR-21-proposal-action.html', 'Proposal action', 'inbox', sid('21'), 's21-proposal-action.html',
     states(('act', 'Act on the proposal'), ('ret', 'Return', 'act', 'retM'), ('returned', 'Returned to you')), main, modals, js,
     desc='Act on a proposal: forward, or return with a reason (dialog); the returned state.')
