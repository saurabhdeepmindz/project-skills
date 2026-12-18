# SAMPLE option twin: same project + the optional "offline mode for technicians" line.
# Pattern: a full copy of the base estimate with the option's extra effort; the option price = difference of the grand totals.
import os, runpy
globals().update({k: v for k, v in runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'project.py')).items() if k.isupper()})
PROJECT = dict(PROJECT, version='v1', short=PROJECT['short'] + ' + offline option')
BUSINESS = [b if not b[0].startswith('B3 ') else
            ('B3 Technician Mobile Web', 3, 'High', 'Low', 'None', 'Medium', 3, 'Medium',
             'SRC1 p10 + optional offline mode: local cache, sync and conflict handling (+3 BE units, FE High, Integ Medium)') for b in BUSINESS]
README_NOTES = ['v1 (19 Nov 2026): option twin — offline mode for technicians (B3). The option price is the difference between this grand total and the base.'] + README_NOTES
