# Screenshots - deduplicate, and crop to the shared screen only

This is the part that most often goes wrong, so it is specified exactly.

```bash
python3 $S/frd_images.py <transcript.pdf|.docx> img_work                     # live-call capture
python3 $S/frd_images.py <transcript.pdf|.docx> img_work --box L T R B       # playback / small shared window
```

**`--box` is mandatory for playback captures** (a recording replayed inside Meet/Teams, or any
layout where the shared screen is a window inside a static frame). Without it the hash sees
the whole frame, and different shared screens look identical: on one project 160 frames
collapsed to 7 boards and eight distinct screens (dropdown lists, a filter dialog, a formula
bar) were lost. View one raw frame, measure the shared-window box, pass it, and expect far
more boards (that project gave 43). Record the box in `sessions[].crop_boxes`.

The helper extracts every frame, collapses near-identical ones to one best frame per distinct
board, removes any dark transcript or chat sidebar, and writes contact sheets plus
`img_work/report.txt`.

## Review order - contact sheet first

Token cost is dominated by looking at images, so review in this order: (1) the contact
sheets in `img_work/sheets/` - every board as a thumbnail, usually one or two images for a
whole session; (2) from the sheets, list the boards that will become figures and the ones
you cannot judge at thumbnail size; (3) open only those at full size, crop, and view the crop
once more before embedding. Never page through boards one by one, and never re-open a board
you have already judged.

## Deduplication

A 30-minute session typically yields 20-40 frames of only 5-12 distinct boards. Work from
`img_work/distinct/`, never `raw/`. If the collapse ratio looks wrong (24 frames did not
reduce to roughly 8-14 boards), inspect the contact sheets before going further. Where
several frames show the same board, keep the most complete and least obscured one - no cursor
over a field, no popup, no half-drawn transition. A board already embedded in an earlier
session is cross-referenced by figure number, not embedded again.

## Crop to the shared content, and nothing else

The automatic crop cannot tell an application ribbon from the document beneath it. Finish by
hand, and **open every image you intend to embed and look at it** - the image, not the
contact sheet. None of the following may appear: meeting toolbar, call controls, participant
strip, reaction bar, Leave button; live transcript or chat sidebar, captions; presenter name
badge, "Unverified" tag, recording timer; OS taskbar, clock, tray, notifications;
application chrome (ribbon, tab bar, title bar, status bar, scroll bars, thumbnail rails);
window-preview popups from hovering the taskbar.

```bash
python3 $S/frd_images.py crop img_work/raw/p016_0.jpeg img/fig_3_1a.png 5 88 1310 795
python3 $S/frd_images.py crop img_work/raw/p016_0.jpeg img/fig_3_1a.png ppt      # named preset
```

View it again and repeat until only the shared content remains. Crop boxes shift with the
presenter's layout; record the boxes that worked in `sessions[].crop_boxes` in the master.

**Playback captures** (a Teams recording player on the presenter's screen) give a small inner
video. Crop to the inner document area, upscale x3 with LANCZOS, embed full width, and log a
`Low` issue that the figure is low-resolution and should be replaced by a direct capture.

## Which screenshots earn a figure

| Screenshot | Include? |
|---|---|
| A board not already embedded | Yes |
| A board already embedded in an earlier session | No - cross-reference the existing figure |
| The FRD itself merely being scrolled | No |
| The FRD with a passage shown and challenged, the defect highlighted | Yes - evidence for the correction |
| Zero frames (verbal-only session) | Nothing to embed; say so in the plan |

Figure ids are `X.1a`, `X.1b`... within the section's overview. Captions describe what the
board shows, not the section title; the renderer adds the `Figure X.1a - ` prefix. Widths in
EMU: full 5943600, half 5257800, phone 3200400 - narrower renders illegibly.
