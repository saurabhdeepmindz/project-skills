"""
frd_images.py - extract, deduplicate and crop screenshots from a meeting transcript.

Works on .pdf transcripts (Tactiq/Teams/Zoom exports) and .docx transcripts.

Three jobs, in order:
  1. EXTRACT   every embedded image
  2. DEDUPLICATE near-identical frames, keeping the single best frame per distinct board
  3. CROP      to the shared screen content only, discarding meeting and desktop chrome

Usage:
    python3 frd_images.py <transcript.pdf|transcript.docx> [outdir] [--box L T R B] [--hamming N]

    --box      hash and crop ONLY this region of each frame. Use it whenever the shared
               screen is a window inside a larger layout (a recording being replayed, a
               meeting client with a big participant strip). Find the box once by viewing
               one raw frame; record it in the master's session entry.
    --hamming  grouping threshold (default 10); lower = more boards kept.

Outputs into <outdir>/ (default: img/):
    raw/          every extracted frame
    distinct/     one best frame per distinct board, named board_01.png ...
    sheets/       contact sheets for visual review
    report.txt    what was found, what was dropped and why

Requires: pymupdf, pillow, numpy  (python-docx only for .docx input)
    pip install pymupdf pillow numpy python-docx --break-system-packages
"""
import os, sys, zipfile, shutil
from collections import defaultdict

import numpy as np
from PIL import Image, ImageChops

# --------------------------------------------------------------------------
# tuning
HASH_SIZE      = 12      # perceptual hash grid; higher = stricter
HAMMING_MAX    = 10      # frames within this distance are treated as the same board
MIN_PIXELS     = 200_000 # ignore icons, avatars, logos
SHEET_COLS     = 2
SHEET_ROWS     = 3


# --------------------------------------------------------------------------
# 1. EXTRACT
def extract(path, raw_dir):
    os.makedirs(raw_dir, exist_ok=True)
    out = []
    ext = os.path.splitext(path)[1].lower()

    if ext == '.pdf':
        import pymupdf
        doc = pymupdf.open(path)
        for pno, page in enumerate(doc, 1):
            for j, im in enumerate(page.get_images(full=True)):
                b = doc.extract_image(im[0])
                if b['width'] * b['height'] < MIN_PIXELS:
                    continue
                fn = os.path.join(raw_dir, f'p{pno:03d}_{j}.{b["ext"]}')
                with open(fn, 'wb') as f:
                    f.write(b['image'])
                out.append(fn)

    elif ext == '.docx':
        with zipfile.ZipFile(path) as z:
            media = [n for n in z.namelist() if n.startswith('word/media/')]
            for i, n in enumerate(sorted(media), 1):
                data = z.read(n)
                fn = os.path.join(raw_dir, f'm{i:03d}{os.path.splitext(n)[1]}')
                with open(fn, 'wb') as f:
                    f.write(data)
                try:
                    im = Image.open(fn)
                    if im.width * im.height < MIN_PIXELS:
                        os.remove(fn)
                        continue
                except Exception:
                    os.remove(fn)
                    continue
                out.append(fn)
    else:
        raise SystemExit(f'unsupported input: {ext} (expected .pdf or .docx)')
    return out


# --------------------------------------------------------------------------
# 2. DEDUPLICATE
def phash(img):
    """difference hash on a grayscale downsample - robust to compression noise"""
    g = img.convert('L').resize((HASH_SIZE + 1, HASH_SIZE), Image.LANCZOS)
    a = np.asarray(g, dtype=np.int16)
    return (a[:, 1:] > a[:, :-1]).flatten()


def sharpness(img):
    """variance of the Laplacian - a blurred or part-drawn frame scores lower"""
    g = np.asarray(img.convert('L').resize((320, 180)), dtype=np.float32)
    lap = (g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:] - 4 * g[1:-1, 1:-1])
    return float(lap.var())


def cluster(paths, box=None, hamming=None):
    """
    group near-identical frames; return [[path, ...], ...] in first-seen order.
    box: (l, t, r, b) - hash ONLY this region. Mandatory for playback captures, where the
    shared screen is a small window inside a static meeting layout and a whole-frame hash
    cannot tell two different screens apart (160 frames once collapsed to 7 boards; with
    the box they gave 20+).
    """
    hmax = HAMMING_MAX if hamming is None else hamming
    sigs = []
    for p in paths:
        try:
            im = Image.open(p)
            if box: im = im.crop(box)
            sigs.append((p, phash(im)))
        except Exception:
            pass
    groups = []
    for p, h in sigs:
        placed = False
        for g in groups:
            if np.count_nonzero(h != g['hash']) <= hmax:
                g['members'].append(p)
                placed = True
                break
        if not placed:
            groups.append({'hash': h, 'members': [p]})
    return [g['members'] for g in groups]


def best_of(members):
    """pick the clearest frame in a group - sharpest, tie-broken by file size"""
    scored = []
    for p in members:
        try:
            im = Image.open(p)
            scored.append((sharpness(im), os.path.getsize(p), p))
        except Exception:
            pass
    scored.sort(reverse=True)
    return scored[0][2] if scored else members[0]


# --------------------------------------------------------------------------
# 3. CROP to the shared screen
def content_box(img, bg_tol=12, pad=2):
    """
    Find the bounding box of actual content by trimming uniform borders.
    Catches the black letterboxing a screen share leaves around the shared area.
    """
    g = img.convert('RGB')
    bg = g.getpixel((0, 0))
    diff = ImageChops.difference(g, Image.new('RGB', g.size, bg))
    bbox = diff.convert('L').point(lambda v: 255 if v > bg_tol else 0).getbbox()
    if not bbox:
        return (0, 0, img.width, img.height)
    l, t, r, b = bbox
    return (max(0, l - pad), max(0, t - pad),
            min(img.width, r + pad), min(img.height, b + pad))


def trim_uniform_bands(img, tol=6, max_frac=0.45):
    """
    Remove rows/columns at the edges whose pixels are near-uniform - meeting
    toolbars, side rails, taskbars and transcript sidebars are flat bands.
    Never removes more than max_frac from any one side.
    """
    a = np.asarray(img.convert('RGB'), dtype=np.int16)
    h, w, _ = a.shape

    def flat_rows(arr):
        return arr.reshape(arr.shape[0], -1, 3).std(axis=1).mean(axis=1) < tol

    rows = flat_rows(a)
    cols = flat_rows(a.transpose(1, 0, 2))

    def lead(mask, limit):
        i = 0
        while i < limit and mask[i]:
            i += 1
        return i

    top = lead(rows, int(h * max_frac))
    bot = h - lead(rows[::-1], int(h * max_frac))
    lft = lead(cols, int(w * max_frac))
    rgt = w - lead(cols[::-1], int(w * max_frac))
    if bot - top < h * 0.2 or rgt - lft < w * 0.2:
        return (0, 0, w, h)
    return (lft, top, rgt, bot)


def dark_panel_edge(img, thr=110, min_run=60, smooth=31):
    """
    Find a sustained dark vertical panel hugging the right edge - the live
    transcript / chat sidebar that Tactiq, Teams and Zoom exports leave in.
    Returns the x where it starts, or the full width if there is none.
    """
    a = np.asarray(img.convert('L'), dtype=np.float32)
    w = a.shape[1]
    col = a.mean(axis=0)
    sm = np.convolve(col, np.ones(smooth) / smooth, mode='same')
    runs, cur = [], None
    for i, v in enumerate(sm < thr):
        if v and cur is None:
            cur = i
        elif not v and cur is not None:
            if i - cur > min_run:
                runs.append((cur, i))
            cur = None
    if cur is not None and w - cur > min_run:
        runs.append((cur, w))
    if runs and runs[-1][1] > w * 0.92 and runs[-1][0] > w * 0.5:
        return runs[-1][0]
    return w


# Crop presets that have worked on 1680x839 Teams/Tactiq exports.
# Re-measure for a new customer - window layouts differ per presenter.
PRESETS = {
    'board':      (80, 138, 1190, 742),    # wireframe board shared full screen
    'board_notes': (80, 138, 1190, 800),   # same, keeping the notes strip below
    'word':       (225, 262, 1045, 620),   # a Word document, tightened to the text column
    'ppt':        (310, 250, 1195, 700),   # a PowerPoint slide, excluding the thumbnail rail
    'ppt_wide':   (5, 92, 1270, 800),      # a slide shown nearly full width
}


def auto_crop(path, out_path, preset=None):
    """
    Crop toward the shared screen only.

      preset given -> use that fixed box, then tighten
      otherwise    -> drop any dark side panel, trim flat chrome bands,
                      then tighten to the content box

    This is a STARTING POINT, never an answer. The automatic pass cannot tell a
    PowerPoint ribbon from the slide below it. Always look at the result.
    """
    im = Image.open(path).convert('RGB')
    if preset and preset in PRESETS:
        im = im.crop(PRESETS[preset])
    else:
        edge = dark_panel_edge(im)
        if edge < im.width:
            im = im.crop((0, 0, edge, im.height))
        im = im.crop(trim_uniform_bands(im))
    im = im.crop(content_box(im))
    im.save(out_path)
    return im.size


def recrop(src, out_path, box=None, preset=None):
    """
    Re-crop one frame by hand after reviewing it.
        python3 frd_images.py crop img/raw/p016_0.jpeg out.png 80 138 1190 742
        python3 frd_images.py crop img/raw/p016_0.jpeg out.png ppt
    """
    im = Image.open(src).convert('RGB')
    if preset:
        im = im.crop(PRESETS[preset])
    elif box:
        im = im.crop(tuple(box))
    im.save(out_path)
    return im.size


# --------------------------------------------------------------------------
def contact_sheets(paths, sheet_dir, tile=(620, 330)):
    os.makedirs(sheet_dir, exist_ok=True)
    per = SHEET_COLS * SHEET_ROWS
    made = []
    for s in range(0, len(paths), per):
        chunk = paths[s:s + per]
        sheet = Image.new('RGB', (tile[0] * SHEET_COLS, tile[1] * SHEET_ROWS), 'white')
        for k, p in enumerate(chunk):
            try:
                sheet.paste(Image.open(p).convert('RGB').resize(tile),
                            ((k % SHEET_COLS) * tile[0], (k // SHEET_COLS) * tile[1]))
            except Exception:
                pass
        fn = os.path.join(sheet_dir, f'sheet_{s // per + 1:02d}.png')
        sheet.save(fn)
        made.append(fn)
    return made


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)

    if sys.argv[1] == 'crop':                      # manual re-crop mode
        src, dst = sys.argv[2], sys.argv[3]
        rest = sys.argv[4:]
        if len(rest) == 1:
            print(recrop(src, dst, preset=rest[0]))
        else:
            print(recrop(src, dst, box=[int(x) for x in rest]))
        return

    args = [a for a in sys.argv[1:]]
    box = None; hamming = None
    if '--box' in args:
        i = args.index('--box'); box = tuple(int(x) for x in args[i + 1:i + 5]); del args[i:i + 5]
    if '--hamming' in args:
        i = args.index('--hamming'); hamming = int(args[i + 1]); del args[i:i + 2]
    src = args[0]
    out = args[1] if len(args) > 1 else 'img'
    raw, dist, sheets = (os.path.join(out, d) for d in ('raw', 'distinct', 'sheets'))
    for d in (raw, dist, sheets):
        shutil.rmtree(d, ignore_errors=True)

    frames = extract(src, raw)
    groups = cluster(frames, box=box, hamming=hamming)

    os.makedirs(dist, exist_ok=True)
    chosen, lines = [], []
    for i, members in enumerate(groups, 1):
        pick = best_of(members)
        target = os.path.join(dist, f'board_{i:02d}.png')
        if box:
            im = Image.open(pick).convert('RGB').crop(box); im.save(target); size = im.size
        else:
            size = auto_crop(pick, target)
        chosen.append(target)
        lines.append(f'board_{i:02d}  from {os.path.basename(pick)}  '
                     f'({len(members)} near-identical frames collapsed)  cropped to {size[0]}x{size[1]}')

    made = contact_sheets(chosen, sheets)
    report = [
        f'source              : {src}',
        f'hash region         : {box or "whole frame"}  hamming <= {hamming if hamming is not None else HAMMING_MAX}',
        f'frames extracted    : {len(frames)}',
        f'distinct boards     : {len(groups)}',
        f'duplicates dropped  : {len(frames) - len(groups)}',
        '', 'BOARDS', *lines, '',
        'contact sheets: ' + ', '.join(os.path.basename(m) for m in made),
        '',
        'NEXT STEP - MANDATORY: open every contact sheet and every board image and look at it.',
        'The crop is automatic and will sometimes keep a ribbon or clip a panel edge.',
        'Re-crop by hand where it is wrong. Never embed a frame you have not viewed.',
    ]
    with open(os.path.join(out, 'report.txt'), 'w') as f:
        f.write('\n'.join(report) + '\n')
    print('\n'.join(report))


if __name__ == '__main__':
    main()
