# create-hld - portable HLD skill for Claude Code (v2.2)

Generates a 20-section High-Level Design (diagrams, a services list, hosting options, workflow engine design, data
architecture and a gaps register) for any project, as a Markdown master plus a Word file and an HTML site.
The first 17 sections keep the structure of the Tax Compass HLD from the BA Tool; v2 adds two sections and several
sub-sections (see `CHANGELOG.md`). All inputs are optional - the skill asks a few short questions
and uses documented defaults for anything you skip.

## Install (copy the folder - no other dependencies)

Copy the whole `create-hld` folder so that `SKILL.md` sits directly inside a folder named `create-hld`:

| Scope | Destination |
|---|---|
| All your projects (recommended) | Windows: `%USERPROFILE%\.claude\skills\create-hld\`  ·  macOS/Linux: `~/.claude/skills/create-hld/` |
| One project only | `<project>/.claude/skills/create-hld/` (commit it to share with the team) |

PowerShell:
```powershell
Copy-Item -Recurse .\create-hld "$env:USERPROFILE\.claude\skills\create-hld"
```
macOS / Linux:
```bash
cp -r ./create-hld ~/.claude/skills/create-hld
```
Restart Claude Code (or start a new session). Check it is picked up by typing `/create-hld`.

## Use

```
/create-hld                                   # asks 3-4 quick questions, then generates
/create-hld defaults                          # no questions, everything default
/create-hld prd=docs/PRD.md cloud=azure depth=full
/create-hld stack="Angular 17, Spring Boot 3, Oracle 19c" structure=repo
/create-hld style=modular-monolith ai=no tenancy=single out=docs/HLD.md
/create-hld contract=docs/SOW.docx prd=docs/FRD.docx existing=docs/arch/ hosting2=onprem cicd=jenkins alt=github-actions depth=full datamodel=tables
```
Or just say: "Create an HLD for this project on GCP using Python/Django".

## What you can control (all optional)

| Input | Options | Default |
|---|---|---|
| prd | file / pasted / interview | auto-discover PRD/FRD in the repo |
| stack | default / your text / derive from PRD | PRD tech section, else default stack |
| cloud | aws / azure / gcp / onprem / agnostic | aws |
| structure | default / your tree / derive from repo | default monorepo (Template-v3) |
| style | auto / modular-monolith / microservices / serverless / event-driven | auto (decision matrix) |
| ai, tenancy | auto / yes-no, auto / single-multi-multi-company | auto-detect from PRD |
| contract | contract / SOW the HLD must respect | none; when given, contract values win over defaults |
| existing | work the team has already done | none; when given, it is used as it is |
| hosting2 | second hosting option | none |
| cicd, alt | CI/CD standard and alternative | GitHub Actions |
| workflow, datamodel | auto / yes-no, groups / tables | auto, groups |
| labels | internal / customer | internal; customer with a contract |
| depth | lite / standard / full | standard |
| format, out | md, md+docx, md+docx+html (+json), file path | md+docx+html, `ProjectArtifacts/05-HLD/HLD-v1.md` or `docs/HLD-v1.md` |

## What you get
One Markdown master (20 sections, diagrams inside their sections, **Gaps & Assumptions** in four lists), a Word file
in the house style, and an HTML site (menu, document, one page per diagram, downloads). Inferred items are tagged
`[AI]`, skill defaults `[DEFAULT]`, and §1 lists every default applied - so a reviewer can see what is real
versus assumed.

## Customising the defaults for your organisation
Edit `references/defaults.md` (stack, cloud map, project structure, naming, NFR targets). Edit
`references/band-views.md` to change a view's layout. Nothing else needs to change.

## Folder contents
```
create-hld/
├── SKILL.md                      workflow + rules (what Claude reads first)
├── README.md                     this file
├── references/
│   ├── intake.md                 inputs, questions, args
│   ├── section-spec.md           the 20 sections + diagram rules + JSON export
│   ├── contract-mode.md          contract baseline, existing work, customer labels, hosting options
│   ├── rendering.md              Markdown conventions, scripts, house style
│   ├── band-views.md             exact layouts for §3 §4 §5 §6 §7 §13 §17 §18 §19
│   ├── defaults.md               default stack / cloud map / structure / naming / NFR
│   └── quality-checklist.md      pre-write self-review
├── scripts/
│   ├── hld_md.py                 Markdown reader shared by the scripts
│   ├── render_diagrams.py        Mermaid subset -> SVG + PNG (Graphviz)
│   ├── render_bands.py           band views and tier-column flows -> HTML pages + pictures
│   ├── render_docx.py            Word file in the house style
│   ├── render_html.py            HTML page and menu site
│   ├── verify.py                 checks; prints RESULT: PASS / FAIL
│   └── build.sh                  runs all of the above
├── templates/HLD-template.md     output skeleton
├── CHANGELOG.md                  what changed in v2
└── examples/tax-compass-excerpt.md  worked example (delete if you do not want it to ship)
```

## Rendering needs
Python 3.9+ with `python-docx` and `pillow`, and Graphviz (`dot`). Pictures of the band views for Word also need Chrome,
Chromium or Edge; without one the Word file links to the HTML version. Vendor icons are optional: pass the folder of the
vendor's official icon pack with `--icons`. Without them the skill still writes the Markdown.

## Notes
- v1 (17 sections, Markdown only) is kept beside this folder as `create-hld-v1`.
- The skill reads your PRD/FRD but never sends anything anywhere; it only writes the HLD file.
- Works best with a PRD that has an FRD/functional section. Without one it runs a 6-question mini-interview.
- Optional hand-off: `format=md+json` writes a section-keyed JSON that matches the BA Tool's HLD model.

## What to have ready for the new project

| Input | Needed? | Notes |
|---|---|---|
| PRD or FRD | Yes, or a short summary | Without one, the skill asks six questions |
| Contract or SOW | Optional | If given, its values win over the skill's defaults and differences are listed for an addendum |
| Existing team work | Optional | Repository structure notes or an earlier HLD are used as they are |
| Hosting | Optional | Main option, and a second option if the customer has not decided |
| Icon pack | Optional | Your AWS pack at `Skills\Amazon-icon-package\Icon-package` can be reused |
| Website address | Optional | Gives the links under the pictures in Word |

## What the other machine needs

- Python with `python-docx` and `pillow`, and Graphviz, for Word and the arrow diagrams.
- Chrome or Edge for the band-diagram pictures. Without it, Word shows a link to the HTML page.

One thing to expect: the Word and HTML output uses the navy FRD look by default. For a different look, pass a small style file, as described in `references\rendering.md`.
