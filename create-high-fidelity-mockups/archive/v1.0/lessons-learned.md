# Lessons learned (first project, ten IAs)

Each of these cost time once. The skill's rules and scripts now prevent them; keep the list when adding new ones.

1. **A shared wireframe copy missing from one IA folder broke a deploy.** The mapping page linked a wireframe that only
   existed in another IA's folder. -> `check_links.py` across all folders after every build.
2. **Two reviews answered the same rule differently** (a processor approval "without DSC" in one, "with DSC" in another).
   -> Phase B step 1: conflicts are stopped and asked, never resolved silently; the choice is recorded with a TODO to
   confirm with the customer.
3. **"Accepted - with one refinement" did not say what the refinement was.** -> `check` flag; build the accepted part,
   TODO to ask.
4. **A decision in one IA changed text in three others** (delegation now covers instructions; Out-of-office pages said
   it did not). -> the knock-on list before building.
5. **The IA was not always one role**: one IA for two roles, two IAs for one role, capability IAs reached from other
   menus. -> the IA <-> role map first; variants and capabilities are config, not copies.
6. **Wireframes without numbered states** made every HF state a guess. -> states per screen in the wireframe skill
   (v2.4) and the same ids in HF.
7. **Codes nobody outside the team could read** (K-02, HF-RPT) in the tracker. -> "Source — what it means" and
   "Action Description-Layman" columns, a Glossary sheet; `tracker.py` refuses a TODO without them.
8. **Writing tracker cells by position** put notes in the wrong column when a column was added. -> by column name only.
9. **Sample data drifted between roles** (one FC number with two dates). -> one set of people, numbers and dates per
   project; check it in the review of each new set.
10. **Inline `<b>` inside an alert rendered as a block** (the alert title style). -> `<strong>` for inline emphasis.
11. **Quotes and angle brackets in descriptions** broke a string or rendered as tags. -> keep descriptions plain; the kit
    escapes meta text.
12. **Regenerating another IA's page would have wiped the user's edits.** -> patch other IAs' files in place after a
    backup; mtime check before writing.
13. **Reports for roles that only sometimes have them** (Reports only with the Report Viewer role). -> menu items with
    `need` (a role), not separate shells.
14. **The demo date mattered**: "today" in notifications and due states must agree across sets. -> `today` in
    `hf-project.json`.
