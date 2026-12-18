from hfkit import *

main = crumbs(('Dashboard', '../02-Approver/HF-APR-20-dashboard.html'), 'Instructions I track') + head('Instructions I track', 'Given with approvals; you update them.') + \
    card('', table(['Instruction', 'Target', 'Status'], [['Review the vendor after 3 months', '28-Feb-2027', badge('Open', 'b-neutral')]]), pad=False)
page('HF-TRK-33-my-instructions.html', 'My instructions', 'trk', sid('33'), 's33-register.html', states(('list', 'My instructions')), main,
     desc='Instructions the user tracks.')
