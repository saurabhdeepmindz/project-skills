# Consolidation and final runs

Run `consolidate` when the user asks for a review across sessions (typically before a draft
goes to the client), and `final` on the last transcript. Both begin with the plan-and-stop
gate: produce the findings list, propose a fix for each, and wait.

## The sweep

Read the whole master, not only the last session, and check:

1. **Contradictions** - two requirements, or a requirement and a table row or definition,
   that cannot both be true. Propose which wins (default: the later session) and the override.
2. **Duplicates** - the same rule stated in two places. Propose keeping one and
   cross-referencing from the other (edit the text via `override` with reason "deduplicated").
3. **Definition drift** - a term defined one way in Section 2 and used another way in the
   body. Propose `override_definition` or the body correction.
4. **Answered issues** - open issues that a later session resolved without anyone marking
   them. Propose `resolve_issue` with the session and resolution.
5. **Stale cross-references** - "Section X.Y" or "FR-00N.n" pointing at something renumbered
   or superseded. Propose the corrected reference.
6. **Superseded figures** - a board re-shared later in a changed state. Propose replacing the
   figure file (keep the id) and noting it in the amendment.
7. **Trail integrity** - every `[rev N]` marker has N entries in Appendix A; every amendment
   subsection has a matching trail entry.
8. **Layman consistency** - the same names and numbers across sections; no analogy used twice;
   jargon check clean.

What is *not* a finding: content no session contradicted. "I would have written it
differently" does not qualify. Consolidation re-reads; it does not re-litigate.

## Applying the fixes

All through `frd_model` - `override`, `override_definition`, `resolve_issue`,
`add_amendment` - so each lands in the trail with reason "consolidation". One
`bump_version('consolidation', summary)` at the end. Never delete.

## Final run additions

After the sweep and fixes: `m.finalise()` sets status Final (cover and header show it); add
to `intro.notes` a one-paragraph residual-issues summary (how many open, which are High); run
the jargon check a last time; render docx and html; verify; deliver with the full list of
what the sweep changed.
