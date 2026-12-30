"""Both hero files made anew: python tools/zite/bl.py tools/zite/make/hero/export.py [parts..] [clips=all] [to=folder]
    no parts named: nothing is modelled, the parts kept in work/hero/parts/ are put together with every movement man.names() gives (about 20 s): run this when lend/more.npz has come or changed
    m.hair_3 f.head_1 m.beard_* f.* all      these are modelled anew first (head_1 is face_1, eyes_1, iris_1, brows_1 together). What was never made is always made
    clips=idle,run     only these (for a quick look);   to=work/hero   somewhere else than out/game/models/hero"""
import sys, os, time, fnmatch; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hair import *; from under import under; import man
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')); KEEP = os.path.join(ROOT, 'work', 'hero', 'parts'); os.makedirs(KEEP, exist_ok=True)
A = args(); K = dict(q.split('=', 1) for q in A if '=' in q); ask = ['*' if q == 'all' else q for q in A if '=' not in q]; to = os.path.join(ROOT, K.get('to', 'out/game/models/hero')); os.makedirs(to, exist_ok=True)
PARTS = {'m': ['body', 'under'] + ['head_%d' % i for i in range(1, 5)] + ['hair_%d' % i for i in range(1, 7)] + ['beard_%d' % i for i in range(1, 5)], 'f': ['body', 'under'] + ['head_%d' % i for i in range(1, 5)] + ['hair_%d' % i for i in range(1, 7)]}
def keep(sex, n, s, W): s.n is None and s.normals(); np.savez_compressed(os.path.join(KEEP, '%s_%s.npz' % (sex, n)), p=s.p, f=s.f, c=s.c, a=s.a, w=s.w, k=s.k, n=s.n, W=W.astype(np.float32))
def kept(sex, n):
    z = np.load(os.path.join(KEEP, '%s_%s.npz' % (sex, n))); s = Skin(z['p'], z['f']); s.c, s.a, s.w, s.k, s.n = z['c'], z['a'], z['w'], z['k'], z['n']; return s, z['W'].astype(float)
def names_of(n): return [k + n[4:] for k in ('face', 'eyes', 'iris', 'brows')] if n[:4] == 'head' else [n]
def make(m, n):
    sex = m.sex; t = time.time()
    if n == 'body':
        s, W = flesh(sex); q = s.p; k = ss(1.47, 1.55, q[:, 2]) * ss(.135, .100, np.abs(q[:, 0])); q[:, :2] = V2 + (q[:, :2] - V2) * (1 - (.14 if sex == 'm' else .02) * k)[:, None]      # the throat drawn in beneath the jaw, so that the jaw has an edge (armour does not reach there)
        finish(s, brush=.3); dye(s, '#c4857c', (.60 if sex == 'm' else .40) * ss(1.500, 1.560, q[:, 2]) * ss(.05, -.01, q[:, 1]) * ss(.11, .07, np.abs(q[:, 0]))); keep(sex, n, s, W)
    elif n == 'under': keep(sex, n, *under(m))
    elif n[:4] == 'head': h = head(sex, int(n[5:])); [keep(sex, k + n[4:], h[k], m.solid(h[k], 'Head')) for k in ('face', 'eyes', 'iris', 'brows')]
    elif n[:4] == 'hair': keep(sex, n, *hair(m, int(n[5:])))
    elif n[:5] == 'beard': keep(sex, n, *beard(m, int(n[6:])))
    print('  made %s %s  %.0f s' % (sex, n, time.time() - t), flush=True)
V2 = np.array([0, .015]); bad = []
for sex in 'mf':
    m = hero(sex)
    for n in PARTS[sex]:
        if any(fnmatch.fnmatch(sex + '.' + n, q) for q in ask) or not all(os.path.exists(os.path.join(KEEP, '%s_%s.npz' % (sex, k))) for k in names_of(n)):
            try: make(m, n)
            except Exception as e: import traceback; bad.append(sex + '.' + n); print('FAULT in', sex, n); print(''.join(traceback.format_exc().splitlines(True)[-6:])[:1500])
    for n in PARTS[sex]:
        for k in names_of(n):
            if os.path.exists(os.path.join(KEEP, '%s_%s.npz' % (sex, k))): s, W = kept(sex, k); m.add(k, s, W); print('   %s %-8s %5d' % (sex, k, len(s.f)))
    for c in (man.names() if K.get('clips', 'all') == 'all' else K['clips'].split(',')): m.lend(c)
    m.save(os.path.join(to, 'hero_%s.glb' % sex))
if bad: print('NOT MADE:', bad)
