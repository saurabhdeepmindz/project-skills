from hfkit import *

A21 = 'HF-APR-21-proposal-action.html'
rows = [[f'<a class="mono" href="{A21}">GEN/26-27/00012</a><small>Office chairs, HO</small>', 'C. Iyer', badge('Today', 'b-neutral', True), f'<a class="btn btn-primary sm" href="{A21}">Open</a>'],
        [f'<a class="mono" href="{A21}#returned">GEN/26-27/00009</a><small>Printer AMC</small>', 'D. Nair', badge('2 · overdue', 'b-danger', True), f'<a class="btn btn-outline sm" href="{A21}#returned">Open</a>']]
main = crumbs('Dashboard') + views(
    dash=head(f'Good morning, <span data-me></span>', 'Proposals waiting for you, oldest first.') +
         tiles(kpi('Waiting for me', '3', '1 overdue', 'inbox', href='#inbox'), kpi('Overdue', '1', 'GEN/26-27/00009', 'clock', 'err'),
               kpi('Approved this month', '14', 'FY 2026-27', 'checkC', 'ok'), kpi('Instructions I track', '1', 'open', 'layers', href='../05-Tracker/HF-TRK-33-my-instructions.html')) +
         card('Pending for you', table(['Proposal', 'From', 'num:Days', 'act:'], rows), pad=False, right=badge('2', 'b-danger')),
    inbox=head('Inbox', 'Everything sent to you.') + card('', table(['Proposal', 'From', 'num:Days', 'act:'], rows), pad=False),
    empty=head('Inbox', '') + card('', '<p class="muted" style="margin:0">Nothing is waiting for you.</p>'))
js = r"""document.querySelectorAll('[data-me]').forEach(function(e){e.textContent=A.user.n});"""
page('HF-APR-20-dashboard.html', 'Dashboard', 'dash', sid('20'), 's20-inbox-dashboard.html',
     states(('dash', 'Dashboard'), ('inbox', 'Inbox'), ('empty', 'Nothing pending')), main, js=js,
     desc='Landing page: what waits for the approver, overdue first; inbox; empty state.')
