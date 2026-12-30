"""python tools/zite/bl.py tools/zite/make/armor_m/run.py 00,01 [m|f|mf] [try] [only=chest,legs]     each tier is a file cloth_00.py .. cloth_12.py with a function for every piece: head(c) shoulders(c) chest(c) hands(c) legs(c) feet(c), c the Cut of him or her; it gives a list of parts.
Both bodies go into one file, out/game/models/armor/magician_XX.glb (try: work/armor_m/try/). HIDES in a tier says what of hair and beard is hidden: heads.json. LIMIT=600 for more than one tier."""
import os, sys, json, importlib, traceback, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sew import *
A = args(); tiers = A[0].split(','); sexes = next((a for a in A[1:] if a in ('m', 'f', 'mf')), 'mf'); only = next((a[5:].split(',') for a in A if a.startswith('only=')), PIECES); out = os.path.join(WORK, 'try') if 'try' in A else OUTM; os.makedirs(out, exist_ok=True); bad = 0
for t in tiers:
    mod = importlib.import_module('cloth_' + t); cuts = []; t0 = time.time()
    try:
        for sx in sexes:
            c = Cut(sx); c.tier = int(t)
            for n in PIECES:
                if n in only and hasattr(mod, n): c.piece(n, getattr(mod, n)(c), **getattr(mod, 'HOW', {}).get(n, {}))
            cuts.append(c); print('  magician_%s %s: %d triangles   %s   (%.0f s)' % (t, sx, sum(c.done.values()), ' '.join('%s %d' % (k[:-2], v) for k, v in c.done.items()), time.time() - t0))
        r = cuts[0].m; [r.parts.append(p) for c in cuts[1:] for p in c.m.parts]; r.parts.sort(key=lambda p: (PIECES.index(p[0][:-2]), p[0][-1] != 'm')); r.save(os.path.join(out, 'magician_%s.glb' % t))
        if 'try' not in A:
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heads.json'); j = json.load(open(p)) if os.path.exists(p) else {}; j['magician_' + t] = getattr(mod, 'HIDES', {'hides_hair': False, 'hides_beard': False}); json.dump(dict(sorted(j.items())), open(p, 'w'), indent=1)
    except Exception: print('FAULT', t); print('\n'.join(traceback.format_exc().splitlines()[-9:])); bad = 1
sys.exit(bad)
