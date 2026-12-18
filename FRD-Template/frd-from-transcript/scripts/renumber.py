"""
renumber.py - give sections new printed numbers and rewrite every cross-reference.

    python3 renumber.py <master.json> --relabel [--img-dir DIR] [--dry-run]
    python3 renumber.py <master.json> --shift 3 | --map 3:6,4:7 [--img-dir DIR] [--dry-run]     (legacy layout only)

--relabel (v1.5): compares the numbers last printed (meta.printed_labels; the legacy numbers when
absent) with the numbers the master now produces - for example after the restructure step put every
requirement section inside a module (meta.layout = 'modules') or a module was added - and rewrites:
figure ids (X.1a) and their image files; layman example refs (X.2a); "Section N", "Sections N-M",
"Sections N, M and K", "§N.k" in every text field. Then records the new numbers in meta.printed_labels.
Requirement ids (FR-0NN.n) never change. Prints every rewrite; --dry-run changes nothing.
References to OTHER documents are left alone when the document is named just before ("SOW §4.2", "PRD Section 3",
"Add. 07 §2") or just after ("Section 4 of the SOW"). Check the printed list for any other such reference
("Sections 3-4 of the old FRD") - those must not move; fix them by hand.
"""
import os, re, shutil, argparse
from frd_model import Master

SKIP = {'id', 'file', 'session', 'ts', 'version', 'type', 'kind', 'priority', 'status', 'resolved_in', 'reverts_to',
        'width_emu', 'crop_box', 'source_frame', 'no', 'fr_ids', 'widths', 'col_styles', 'ref', 'source_ref', 'uses',
        'lane', 'col', 'to', 'module', 'oi', 'confirmed_in', 'status_from', 'status_to', 'relation', 'family',
        'source_id', 'printed_labels', 'figures', 'features', 'workflows', 'section', 'former', 'page', 'role',
        'base_url', 'frd_url'}


def legacy_labels(m):
    lab = {f"sec:{s['no']}": str(s['no']) for s in m.d['sections']}
    lab['part:open_issues'] = str((max(s['no'] for s in m.d['sections']) + 1) if m.d['sections'] else 3)
    return lab


def is_int(x): return re.fullmatch(r'\d+', x) is not None


def compress(nums):
    nums = sorted(set(nums)); out = []; i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1: j += 1
        out.append(str(nums[i]) if i == j else f'{nums[i]}-{nums[j]}')
        i = j + 1
    return out


def join(parts):
    return parts[0] if len(parts) == 1 else ', '.join(parts[:-1]) + ' and ' + parts[-1]


class Rewriter:
    def __init__(self, L, F):
        self.L, self.F, self.log = L, F, []          # L: old printed label -> new;  F: old figure id -> new

    def lab(self, x):
        """Map a printed number with optional sub-section suffix by its longest known prefix: 3.4 -> 5.3.4."""
        parts = x.split('.')
        for k in range(len(parts), 0, -1):
            head = '.'.join(parts[:k])
            if head in self.L: return '.'.join([self.L[head]] + parts[k:])
        return x

    def text(self, t):
        if not isinstance(t, str): return t
        def figm(mm):
            label, kind, let = mm.group(1), mm.group(2), mm.group(3)
            if kind == '1':
                return self.F.get(f'{label}.1{let}', mm.group(0))
            return f'{self.L.get(label, label)}.2{let}'
        t = re.sub(r'(?<![\d.\w-])(\d{1,2}(?:\.\d{1,2})*)\.([12])([a-z])\b', figm, t)
        def secm(mm):
            word, span = mm.group(1), mm.group(2)
            toks = re.split(r'(\s*(?:,|and|–|-|to)\s*)', span)
            isnum = lambda x: re.fullmatch(r'\d+(?:\.\d+)*', x)
            nums = [x for x in toks if isnum(x)]
            seps = [x for x in toks if not isnum(x)]
            if any(s.strip() in ('-', '–', 'to') for s in seps) and len(nums) == 2 and all(map(is_int, nums)):
                mapped = [self.lab(str(k)) for k in range(int(nums[0]), int(nums[1]) + 1)]
                body = join(compress([int(x) for x in mapped])) if all(map(is_int, mapped)) else join(mapped)
                new = ('Sections' if word != '§' else '§') + ' ' + body
            else:
                new = word + ' ' + ''.join(self.lab(x) if isnum(x) else x for x in toks)
            if new != mm.group(0): self.log.append((mm.group(0), new))
            return new
        def guarded(mm):                                # v1.15.1: "SOW §4.2", "PRD Section 3" point at another document
            before = t[max(0, mm.start() - 14):mm.start()]
            after = t[mm.end():mm.end() + 14]
            if re.search(r'(?:\b(?:SOW|PRD|HLD|NFR|Add\.|Addendum(?: \d+)?)|\bthe (?:SOW|PRD))\s*$', before) or \
                    re.match(r'\s*of the (?:SOW|PRD|HLD|addendum|reference)', after, re.I):
                return mm.group(0)
            return secm(mm)
        return re.sub(r'(Sections?|§)\s*(\d+(?:\.\d+)*(?:\s*(?:,|and|–|-|to)\s*\d+(?:\.\d+)*)*)', guarded, t)

    def walk(self, o):
        if isinstance(o, dict): return {k: (v if k in SKIP else self.walk(v)) for k, v in o.items()}
        if isinstance(o, list): return [self.walk(x) for x in o]
        return self.text(o)


def apply_map(m, L, F, img_dir, dry):
    rw = Rewriter(L, F)
    moves = []
    for s in m.d['sections']:
        for f in s.get('figures', []):
            new_id = F.get(f['id'], f['id'])
            if f.get('file') and new_id != f['id']:
                nf = re.sub(r'fig_[\d_]+[a-z]', 'fig_' + new_id.replace('.', '_'), f['file'])
                if nf != f['file']: moves.append((f['file'], nf)); f['file'] = nf
            f['id'] = new_id
    for k in ('sections', 'open_issues', 'definitions', 'intro', 'structure', 'action_items'):
        if k in m.d: m.d[k] = rw.walk(m.d[k])
    for s in m.d['sections']:                         # screens point at figures by id
        pass
    for x in (m.d.get('structure') or {}).get('screens', []):
        x['figures'] = [F.get(f, f) for f in x.get('figures', [])]
    print('NUMBER MAP:', L)
    print('FIGURES:', {k: v for k, v in F.items() if k != v})
    print('REFERENCES REWRITTEN:', len(rw.log))
    for x, y in rw.log: print(f'   {x!r} -> {y!r}')
    if dry: print('dry run - nothing written'); return False
    tmp = []
    for src, dst in moves:
        t = os.path.join(img_dir, dst + '.tmp'); shutil.copy(os.path.join(img_dir, src), t); tmp.append((t, os.path.join(img_dir, dst)))
    for t, d in tmp: os.replace(t, d)
    print(f'{len(moves)} image files copied to their new names (old files left in place)')
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('master'); ap.add_argument('--relabel', action='store_true')
    ap.add_argument('--shift', type=int); ap.add_argument('--map')
    ap.add_argument('--img-dir'); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    m = Master.load(a.master)
    img_dir = a.img_dir or os.path.dirname(os.path.abspath(a.master))
    if a.relabel:
        old = m.meta.get('printed_labels') or legacy_labels(m)
        new = m.current_labels()
        L = {old[k]: new[k] for k in old if k in new and old[k] != new[k]}
        F = {}
        for s in m.d['sections']:
            o, n = old.get(f"sec:{s['no']}"), new[f"sec:{s['no']}"]
            for f in s.get('figures', []):
                if o and f['id'].startswith(o + '.1'): F[f['id']] = n + f['id'][len(o):]
        if apply_map(m, L, F, img_dir, a.dry_run):
            m.meta['printed_labels'] = m.current_labels(); m.save(); print('saved')
        return
    assert not m.module_layout(), '--shift / --map are for the legacy layout; use --relabel'
    nos = [s['no'] for s in m.d['sections']]
    S = {int(x.split(':')[0]): int(x.split(':')[1]) for x in a.map.split(',')} if a.map else {n: n + a.shift for n in nos}
    for n in nos: S.setdefault(n, n)
    oi = max(nos) + 1 if nos else 3
    S.setdefault(oi, max(S[n] for n in nos) + 1 if nos else oi)
    assert len({S[n] for n in nos}) == len(nos), 'two sections map to the same number'
    L = {str(k): str(v) for k, v in S.items() if k != v}
    F = {}
    for s in m.d['sections']:
        for f in s.get('figures', []):
            sec, rest = f['id'].split('.', 1); F[f['id']] = f'{S[int(sec)]}.{rest}'
    if apply_map(m, L, F, img_dir, a.dry_run):
        for s in m.d['sections']: s['no'] = S[s['no']]
        m.d['sections'].sort(key=lambda s: s['no'])
        m.meta['printed_labels'] = m.current_labels(); m.save(); print('saved')


if __name__ == '__main__':
    main()
