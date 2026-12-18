# Rendering - Markdown conventions and scripts

The Markdown file is the **master**. Word and HTML are generated from it and are never edited by hand.

## Front matter (cover, header, footer)

```
---
product: <Product name>
document: High-Level Design (HLD)
document_short: HLD
subtitle: <one line: what the document covers>
client: <Client legal name>
vendor: <Vendor legal name>
system: <System short name>
source: <contract and requirement documents, with versions>
version: 0.1 - Draft
status: For Review
date: <DD Mon YYYY>
author: <team or person>
header_left: <Product - System>
header_right: High-Level Design (HLD)
footer_left: Confidential
colour_note: <black-text sentence> || [S] <suggestion-colour sentence>
avoid_words: <comma-separated words the document must not contain>
contract: <contract id or file>          (turns contract mode checks on in verify.py)
---
```

## Body conventions

| Element | Write it as |
|---|---|
| Section | `## 5. Detailed Component View` (number, full stop, fixed title) |
| Sub-section | `### 5.3 Services list` · third level `#### 7.6.1 Option A` |
| Field label | `**Overview** text...` (bold label, then the content) |
| Note | a paragraph starting `Note:` (rendered in the note colour) |
| Status | a paragraph starting `Not applicable - `, `Deferred - ` or `Not required - ` |
| Suggested item | `[S]` (or `[AI]` / `[DEFAULT]`) at the start of a paragraph, bullet or table cell marks the whole item |
| Suggested part | the marker inside an item marks the text from there to the next ` · ` separator or the end of the item (`**Data:** PostgreSQL · [S] Prisma · S3`) |
| Table | pipe table with a header row; `<br/>` for a line break inside a cell; `\|` for a literal bar |
| Folder tree | fenced block ```` ```text ```` |
| Diagram | `<!-- diagram: H01 | System context -->` on its own line, then a ```` ```mermaid ````, ```` ```bands ```` or ```` ```tierflow ```` block |
| Link | `[text](https://...)` or `[text](#s-<heading-slug>)`; give full URLs for anything outside the document |

Refer to a diagram as "Figure H01". Diagram IDs are free (H01, H02 ...) but must be unique.

## Scripts (Python 3.9+, `pip install python-docx pillow`; Graphviz `dot` on the PATH)

| Script | What it does |
|---|---|
| `render_diagrams.py MD --out diagrams` | Mermaid subset -> SVG + PNG (and `diagrams.json`) |
| `render_bands.py MD --out diagrams [--icons FOLDER]` | band views and tier flows -> one HTML page each, a PNG if a browser is found (and `bands.json`) |
| `render_bands.py --shoot diagrams` | take the PNG pictures later, on a machine that has Chrome, Chromium or Edge |
| `render_docx.py MD --out FILE.docx --diagrams diagrams [--style style.json]` | Word file: cover, contents with links, list of figures, headings, tables, trees, figures, header/footer |
| `render_html.py MD --out FILE.html` | one HTML page with a contents rail |
| `render_html.py MD --site FOLDER --download FILE.docx [--back-url URL --back-label TEXT]` | menu site: `index.html`, `home.html`, the document, one page per diagram, downloads |
| `verify.py MD [--docx F --html F] [--link-map URL=LOCALDIR]` | structure, leftovers, status wording, diagrams, tables, links, marker leaks -> `RESULT: PASS/FAIL` |
| `build.sh MD [SITE]` | all of the above in order |

## House style

Defaults: Arial; navy `1B3A5C` headings and table headers; `2E6DA4` sub-title; suggestion / note colour
`1565C0`; grey `555555`; Letter page; every section starts on a new page. To change it, pass
`--style style.json` with any of the keys in `DEFAULT_STYLE` at the top of `render_docx.py`
(for example `{"navy": "00646B", "page_w_cm": 21.0, "page_h_cm": 29.7}`).

## Diagram drawing notes

Graphviz lays the Mermaid out; it is not pixel-identical to Mermaid's own renderer.
- Keep each `subgraph` to 2-6 boxes; wide rows make small text in Word.
- `graph TD` for layered views, `flowchart LR` for flows and sequences (number the edge labels: `1 submit`).
- Classes: `class X,Y ext` (outside the system), `store`, `actor`, `accent`, `suggest`, `muted`.
- Shapes: `[Box]` `(Rounded)` `([Pill])` `[(Store)]` `{Decision}`.
- After rendering, **look at the PNGs**. If text is small, split the diagram or switch direction.

## Band views (```` ```bands ````)

One line per element. `|` separates the parts of a line.

| Line | Meaning |
|---|---|
| `title: text` | heading inside the card |
| `band: Title \| colour \| cols=4 \| note=text \| outer \| dashed \| shade` | starts a band. Colours: blue, purple, green, amber, red, pink, teal, grey, white. `outer` / `dashed` draw a border round the band; `shade` gives the light panel used for icon tiles |
| `tile: Name \| sub-line \| badge=1 \| icon=NAME \| wide \| colour=red` | a tile in the current band. With `icon=` the tile is white with the icon on the left |
| `chips: Label: a, b, c` | a row of small pills under the tiles (actors, tags) |
| `connector` | the short dashed line between two bands |
| `group: Title \| note=text` ... `endgroup` | a bordered box round several bands (the product boundary) |
| `legend: 1=text; 2=text; 3=text` | explains the badge numbers |
| `caption: text` | small note at the bottom |

Suggested band colours, so documents look alike: access = blue, platform / core infrastructure = purple, business
modules = green, integration = amber, external systems = red (dashed), AI = pink, data = blue, edge / platform = grey.
Keep 3-5 tiles per row and sub-lines under about 40 characters. A band with nothing in this project keeps one tile
saying "Not applicable" with the reason and a badge.

## Flows in tier columns (```` ```tierflow ````)

| Line | Meaning |
|---|---|
| `title: text` / `caption: text` | heading and the note under the drawing (put the numbered steps here) |
| `tiers: Client \| User interface \| Compute \| Async and events \| Data store` | the columns, left to right |
| `node: id \| Label \| tier=3 \| row=2 \| icon=NAME` | a box in a column; `row` fixes its height in the column |
| `edge: a -> b \| 1 label` | an arrow. Keep labels to a number or one short word; explain them in the caption |

Arrows to the next column are drawn directly. Arrows that skip a column run along the gap between two rows, so put
boxes that talk to each other in neighbouring rows where you can. Look at the picture and move `row=` values until no
line hides behind a box.

## Icons

`icon=NAME` is looked up in the folder given with `--icons` (file name with or without the `_48` size suffix). Use a
vendor's official architecture icon pack for that vendor's services, unchanged and only for the service it stands for,
and add a caption line saying so. Everything else gets a plain built-in icon: `gen:user`, `gen:browser`, `gen:server`,
`gen:db`, `gen:queue`, `gen:store`, `gen:shield`, `gen:mail`, `gen:key`, `gen:gear`, `gen:doc`, `gen:pipe`, `gen:net`.
Do not draw a vendor's icons yourself and do not copy an icon pack into the skill.

## Pictures for Word

Band views and tier flows are HTML. For Word they are photographed with a headless browser (Chrome, Chromium or Edge;
set `HLD_CHROME` if it is not found). A picture taller than a page is cut at a white row between tile rows.
With `site_url:` in the front matter every such figure also gets a link to its HTML page; if there is no picture, the
link is shown alone. Pictures of unchanged pages are kept, so `render_bands.py` can be re-run without a browser.
