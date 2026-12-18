# frd-from-transcript

A Claude skill that turns meeting transcripts into a versioned **Functional Requirements
Document**, one session at a time, and keeps the whole history as the discussion evolves.

Give it a Teams/Zoom transcript export (PDF or DOCX, with or without screenshots) and it
produces a Word document and an identical self-contained HTML page in a fixed house format:

- navy / black / blue / teal colour convention, so a reader can tell at a glance what the
  client said, what the analyst inferred, and what is a plain-language restatement
- numbered `FR-0NN.n` requirements with transcript timestamps
- a **Layman Description** per section - everyday-language explanation plus a worked example
  with real numbers - checked automatically for leaked jargon
- screen field tables, figures cropped to the shared content only
- open issues that are resolved, never deleted
- **traceability**: every section says which meetings it came from, and Appendix B lists every
  requirement with its session, meeting date and timestamp
- **action items**: tasks people committed to, with owners, in Appendix C - closed, never deleted
- a **revision trail**: every override of a requirement is logged (was → now → why), reverts
  are detected and named, and alternatives that were floated and dropped are recorded, so the
  client can see how the discussion navigated
- optional **functional view** (v1.5): Functional Landscape, Actors, a Module and Feature Catalogue,
  use-case and integrated business workflows with swimlane pages, importable from a SOW, with every
  item marked Stated / Assumed / Indicative / Differs - differences from the SOW are listed in
  Appendix D as possible Change Requests
- a **fixed template** (v1.6): no section disappears when it is empty - it says "None identified", "Not
  applicable - why" or "To be confirmed - see OI-0NN"
- **System Overview and Information Architecture** (v1.7): concept infographics, an ecosystem view, UML state
  machines and one information architecture per role, drawn from the master by `render_visuals.py` as companion
  HTML pages (zoomable SVG + PNG) and listed in the FRD with their links - "Not applicable - why" when a view does
  not fit the project
- **swimlanes the same way every time** (v1.8): drafted from the main path and the Information Architecture
  (`swimlanes.py scaffold`), edited against a short checklist, applied with `set_swimlane`
- **one website** (v1.9): `render_site.py` puts the FRD and every companion page behind a left menu, ready for
  Vercel or any static host

## How it works

```
transcript.pdf ──► Claude (reads, plans, you approve) ──► <Project>_FRD.master.json
                                                               │
                                        render_docx.py ◄───────┼───────► render_html.py
                                                               │
                                                          verify.py
```

The JSON master is the single source of truth; the `.docx` and `.html` are regenerated from
it every run. Four run modes: `first`, `append`, `consolidate` (whole-document review for
contradictions, duplicates, drift, answered issues), `final`.

Every run stops after the plan and waits for your approval before touching a file. After the
Word file is verified it asks whether to generate the HTML page now or only at the final run.

Bilingual meetings are supported: say `languages: hindi+english` and the transcript is read in
both languages (Devanagari, romanised and phonetically garbled Hindi alike), requirements are
written in English, the original phrase is kept beside any requirement where the translation
matters, and passages that cannot be settled become open issues instead of guesses.

At the consolidate / final run it also draws the views: a functional landscape diagram, System Overview
infographics (concept, ecosystem, UML state machine), one Information Architecture per role that signs in, and
swimlane workflows, then role-wise responsive wireframes drawn to the client's design system - pastel, clickable (references open the FRD), each with a full-page button - and
`render_site.py` puts the FRD and all views into one website with a left menu, in a warm or classic theme
(fonts bundled under `assets/fonts`, SIL Open Font License).

## Install

**claude.ai / Cowork (any plan):** zip this folder, then Customize → Skills → **+** → Upload a
skill. Turn on *Create and edit files* under Settings → Capabilities if it is off.

**Claude Code:** copy the folder to `~/.claude/skills/frd-from-transcript/` (or the project's
`.claude/skills/`).

**Team / Enterprise:** an organisation owner can provision it for everyone from Organization
settings → Plugins & skills → Upload a skill.

Python 3.10+ with `python-docx pymupdf pillow numpy`; LibreOffice and `pdftoppm` for the
render check.

## Use

> "Generate the FRD for the attached transcript. Project: Acme, module: Order Management,
> author: Jane Analyst, layman: yes."

Later: "Append this session to the Acme FRD" (attach the master JSON and `img/`).
"Consolidate the Acme FRD." "This is the final session."

`samples/acme/` contains a fictional three-session example that exercises every feature
(`python3 samples/acme/build_sample.py` rebuilds it).

## Layout

```
SKILL.md                     the procedure Claude follows
reference/                   content rules, transcript reading, screenshots, consolidation, status template
schema/frd-model.schema.json the JSON master model
scripts/
  frd_model.py               Master class: build, override (with trail), resolve, bump, index
  render_docx.py             master → Word (house format via fmt.py + frd_new.py)
  render_html.py             master → single-file HTML (same text, sticky TOC, print CSS)
  verify.py                  docx/html text equality, jargon, numbering, layman lengths
  frd_images.py              extract · deduplicate · crop transcript screenshots
  fmt.py, frd_new.py         the measured formatting specification
  render_visuals.py          landscape, System Overview and IA diagrams (SVG / PNG / page)
  render_workflows.py        workflow pages with swimlanes
  render_site.py             one website: left menu, page on the right
  web_theme.py               web look (warm / classic), fonts
  render_wireframes.py       role-wise wireframe pages, matrix, customer-inputs register
assets/wireframes/           wireframe runtime (WfKit.jsx, wf.css) and offline React / Babel / Lucide
assets/fonts/                Inter, Source Serif 4, JetBrains Mono (SIL Open Font License 1.1)
samples/acme/                fictional example
```

## Reusing the pieces elsewhere

`schema/`, `scripts/fmt.py`, `render_docx.py` and `render_html.py` have no dependency on
Claude. Any service that can produce the JSON master (for example a FastAPI endpoint calling
a model with the rules in `reference/`) can render identical documents with them.

## Licence

See `LICENSE`.


## v2.1
See CHANGELOG. New: make_queries_xlsx.py, assets/vercel-site/, samples/fdapi-build/.
