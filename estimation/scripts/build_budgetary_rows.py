"""Row look-ups shared by build_budgetary.py and make_gantt.py: rows of 12_Timeline_Gantt by their code in column A
(S1.., U1.., T1, T2, F, G, H; RA = the Requirement Analysis row) and the milestone rows of 15 - wherever the sizing
of the estimate (size_layout.py) put them."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from size_layout import Layout


def rows12(G):
    out = {}
    for r in range(1, G.max_row + 1):
        a, b = str(G.cell(r, 1).value or ''), str(G.cell(r, 2).value or '')
        if a and a not in out: out[a] = r
        if b.startswith('Requirement Analysis') and 'RA' not in out: out['RA'] = r
    return out


def milestone_rows(wb):
    return list(Layout(wb).rows('milestone', '15_Milestones_Payment'))
