"""The four cuts of the smith, and what several of the twelve share: coats, aprons, lamellar rows, large plate; collars, cuffs, boots, belts.     from cuts import *      brings the bench"""
from bench import *
PW = FO.PW
# ---------------------------------------------------------------- linen under everything
def under(u, col, sleeve=.62, tris=640, seed=3, hole=1.115, hid=None):
    """the linen or cloth beneath; hid: the colour of the hide over the trunk, so that nothing is seen where a wild swing pushes the cloth through it"""
    t = trunk(u, col, sleeve, tris, .97, .014, seed, .002, hole=hole); cloth_(t, col, seed, .35, 9); x, y, z = t.p.T
    if hid: dye(t, hid, ss(.185, .165, np.abs(x)) * ss(1.40, 1.36, z))
    u.add('chest', t)
def breeches(u, col, tris=560, seed=5, fat=.003, k=.35, bare='fork calf', seat=None): 
    t = trousers(u, col, tris, seed, .003, fat=fat + .005); n = t.n if t.n is not None else t.normals() or t.n; x, y, z = t.p.T; calf = ss(.35, .38, z) * ss(.50, .45, z); fork = ss(.70, .76, z) * ss(.94, .88, z) * ss(.15, .08, np.abs(x)) * ss(.10, .02, y); t.p = t.p + n * (calf * .007 + fork * .008)[:, None]      # more room behind the bent knee and in the fork, where a wide seat stretches it
    q = t.p * [1, 1, 1]; x = np.abs(q[:, 0]); m = q[:, 2] < .352; c = u.cen('leg', np.clip(q[:, 2], .03, .9)); d = np.stack([x - c[:, 0], q[:, 1] - c[:, 1]], 1); r = np.hypot(*d.T); an = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); r1 = np.minimum(r, u._r('leg', np.clip(q[:, 2], .03, .9), an, True) + .0190); k_ = np.where(m, r1 / np.maximum(r, 1e-4), 1); t.p[:, 0] = np.sign(q[:, 0]) * (c[:, 0] + d[:, 0] * k_); t.p[:, 1] = c[:, 1] + d[:, 1] * k_      # in the boots nothing of them is thicker than the boot allows
    cloth_(t, col, seed, k, 7)
    if seat: dye(t, seat, ss(.80, .84, t.p[:, 2]) * np.maximum(ss(-.03, .0, t.p[:, 1]), ss(.09, .12, np.abs(t.p[:, 0]))))      # under a long coat: where the seat pushes through it, it has the coat's own colour
    u.add('legs', t)
    if not bare: return
    f, W = B.flesh(u.sex); p = f.p; x, y, z = p.T; in_ = (('fork' in bare) & (z > .70) & (z < .95) & (np.abs(x) < .14) & (y < .10)) | (('calf' in bare) & (z > .28) & (z < .50) & (y > -.03)); m = in_[f.f].all(1); i, inv = np.unique(f.f[m], return_inverse=True); g = copy(f); g.normals() if g.n is None else None; N = np.zeros_like(p); fn = np.cross(p[f.f[:, 1]] - p[f.f[:, 0]], p[f.f[:, 2]] - p[f.f[:, 0]]); [np.add.at(N, f.f[:, j], fn) for j in range(3)]; key = np.unique(np.round(p / 1e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); S = np.zeros((key.max() + 1, 3)); np.add.at(S, key, N); N = unit(S[key]); s = Skin(p[i] + N[i] * .0045, inv.reshape(-1, 3)); s.n = N[i]; paint_(s, dusky(C(col), .35)); u.patch_ = len(s.f); u.add('legs', s, W[:, i])      # where bending bares it, the skin itself wears the cloth's colour: behind the knee, in the fork
# ---------------------------------------------------------------- B: the quilted coat
def coatS(u, off=.034, flare=.06, hem=.50, pow_=.9, wave=0.0, nw=7, back=0.0):
    """the coat's sheet: close above, over the hips' cloth, wider toward the hem; back: more room behind"""
    return bod(u, 'torso', lambda a, v: off + ss(1.02, .92, v) * .016 + (flare + back * ss(90, 180, np.abs((np.asarray(a) + 180) % 360 - 180) * 1.0 + 0) * 0 + back * ss(.1, -.9, np.cos(np.radians(a)))) * np.clip((1.0 - v) / (1.0 - hem), 0, 1.2) ** pow_ + wave * np.clip((1.0 - v) / (1.0 - hem), 0, 1) * np.cos(np.radians(a) * nw + .6))
def body_quilt(u, sh, na=18, nv=9, puff=.011, cols=('blue', 'navy'), low=.99, side=1.335, top=1.452, seed=0, **k):
    s = cells(sh, reg(0, 360, low, topline(side, top)), na, nv, puff, cols, seed=seed, **k); u.add('chest', s, u.coatw); return s
def tails(u, sh, hem, slit=(4, 24), top=1.0, na=18, nv=8, puff=.013, cols=('blue', 'navy'), lining='amber', seed=1, hemf=None, back=None, **k):
    """the coat from the belt down, open in front: slit (half angle at the belt, at the hem); back: the same behind"""
    op = lambda v, q=slit: q[0] + (q[1] - q[0]) * np.clip((top - v) / (top - hem), 0, 1) ** 1.2; H = hemf or hem
    parts = [reg(op, (lambda v: 360 - op(v)), hem, top)] if back is None else [reg(op, (lambda v: 180 - op(v, back)), hem, top), reg((lambda v: 180 + op(v, back)), (lambda v: 360 - op(v)), hem, top)]
    for i, g in enumerate(parts): u.add('chest', cells(sh, g, na if back is None else na // 2, nv, puff, cols, seed=seed + i, **k), u.coatw); l = sheet(sh, g, 16 if back is None else 8, 6, lining, out=-.015); N = l.n.copy(); l.f = l.f[:, ::-1]; l.n = -l.n; u.add('chest', l, lambda p, N=N: u.coatw(p + N * .015))
    return parts
def lapel(u, sh, hem, slit, top, w, col, thread=None, wt=0.0, nv=5, out=.014, seed=0):
    """the front corners of the tails turned back, so that the lining shows"""
    op = lambda v: slit[0] + (slit[1] - slit[0]) * np.clip((top - v) / (top - hem), 0, 1) ** 1.2; wd = lambda v: wt + (w - wt) * np.clip((top - v) / (top - hem), 0, 1); g = reg(op, lambda v: op(v) + wd(v), hem - .004, top); s = sheet(sh, g, 2, nv, col, out=out); o = [s]
    if thread: v = np.linspace(top - .06, hem, 9); o.append(stitch(sh, np.stack([op(v) + wd(v), v], 1), thread, .015, .034, .026, .007, out - .004, seed))
    u.add('chest', fuse(o), u.coatw, twin=True)
# ---------------------------------------------------------------- sleeves, collars, belts
def sleeve(u, cols, E=(.350, .388, .426, .464, .502), off=.012, puff=.014, n=10, k=2, w=None, **kw):
    sh = bod(u, 'arm', off); u.add('chest', ribs(sh, E, np.linspace(0, 360, n + 1), 'v', puff, cols, k, **kw), w, True)
def bracer(u, col, x0=.500, x1=.350, off=.012, n=10): u.add('chest', sheet(bod(u, 'arm', off), reg(0, 360, x0, x1), n, 3, col), None, True)
def collar_(u, h=.055, cols=('blue', 'navy'), n=16, puff=.010, rolls_=1, flare=.012, edge=None, thread=None, off=.0, metal=None, front=.75):
    s = neck(u, h, off, flare, front); o = [ribs(s, np.linspace(0, 1, rolls_ + 1), np.linspace(0, 360, n + 1), 'v', puff, cols, 3 if rolls_ == 1 else 2)] if not metal else [cells(s, reg(0, 360, 0, 1), 12, 2, -.002, metal=metal, kind='dia')]; i = sheet(s, reg(0, 360, 1.0, .45), n, 1, dusky(C(cols[1]), .5), out=-.004); i.f = i.f[:, ::-1]; i.n = -i.n; o.append(i)
    if edge: o.append(pipe_(s, ring(1.0, 18), .007, edge, n=16, closed=True))
    if thread: o.append(stitch(s, ring(.5, 18), thread, .012, .026, .020, .005, puff, 3))
    u.add('chest', fuse(o), 'Spine2'); return s
def beltS(off=.046): return lambda u: bod(u, 'torso', off)
def girdle(u, z=1.022, w=.060, off=.044, col='leather', thread=None, n=20, h=.010, edge=None, sag=0.0):
    sh = bod(u, 'torso', off); L = ring(lambda a: z - sag * max(0, math.cos(math.radians(a))), 24); u.add('chest', band(sh, L, w, h, col, n=n, closed=True, edge=edge), 'Hips')
    if thread: [u.add('chest', stitch(sh, ring(lambda a, q=q: z + q * w * .30 - sag * max(0, math.cos(math.radians(a))), 24), thread, .010, .028, .022, .005, h, 7 + int(q)), 'Hips') for q in (1, -1)]
    return sh.up(h)
# ---------------------------------------------------------------- hands
def cuffS(u, x0=.665, x1=.560, off=.020, flare=.030, bulge=.006): return bod(u, 'arm', lambda a, x: np.interp(-x, [-x0, -lerp(x0, x1, .45), -x1], [off + .001, off + bulge + flare * .28, off + flare]))
def gauntlet(u, glove_col='leather', x0=.665, x1=.560, off=.020, flare=.030, bulge=.006, col=None, rimc=None, thread=None, n=12, rim=.018, fat=.0065, tris=330, lip=.005):
    """a glove with a bell; gives the bell's sheet"""
    u.add('hands', glove(u, tris, fat, glove_col), 'LeftHand', True); u.add('hands', mat(cuff(u, x0, x1, off, flare, n, rim=rim, bulge=bulge, lip=lip), {0: col or glove_col, 1: rimc or col or glove_col}), 'LeftForeArm', True); s = cuffS(u, x0, x1, off, flare, bulge)
    if thread: u.add('hands', stitch(s, ring(x1 + rim + .012, 20), thread, .013, .030, .022, .006, .001, 5), 'LeftForeArm', True)
    return s
# ---------------------------------------------------------------- feet
def shaftS(u, z1=.395, off=.024, flare=.012, swell=.006): return bod(u, 'leg', lambda a, z: np.interp(z, [.10, .17, .26, z1], [off + .004, off + .002, off + swell, off + flare]))
def bootS(u, col='leather', sole='darkleather', z1=.385, off=.024, flare=.012, tris=290, toe=1.05, wide=1.0, long=1.0, n=16, rimc=None, more=None, cuffd=None, cuffc=None, thread=None, lip=.008, peak=0.0):
    """a boot: its foot, its leg, its turned-down edge. gives the leg's sheet"""
    u.add('feet', boot(u, tris, toe, col, .15, more, wide, long, sole), None, True); u.add('feet', mat(shaft(u, .10, z1, off, flare, n, rim=.02, cuff=cuffd, lip=lip, peak=peak), {0: col, 1: cuffc or rimc or col}), 'LeftLeg', True); s = shaftS(u, z1, off, flare)
    if thread: u.add('feet', stitch(s, ring(z1 - .045 - (cuffd or 0), 18), thread, .013, .030, .022, .006, .001, 9), 'LeftLeg', True)
    return s
def on_toe(u, s, x=0.0, up=.62, out=.010, r=(.080, .124, .070), spin=0): u.add('feet', onto(s, (.106 + x, -.118, .034), r, V(0, -math.cos(math.radians(up * 90)), math.sin(math.radians(up * 90))), out, spin, up=(0, .8, .5)), 'LeftToeBase', True)
def solid_marks(u, spots, k=1.0, kind='brass'):
    """the hammer on pieces: [(piece, sheet, a, v, out, w)]"""
    for piece, sh, a, v, out, w in spots: u.add(piece, put(sh, mark(k, kind), a, v, out, lx=None), w, piece in ('hands', 'feet', 'legs'))
# ---------------------------------------------------------------- leather, aprons (cut A)
def leather_(s, col, seed=0, k=.5): streaks(s, sunny(C(col), 1), seed, 2, 9, .42, .14, k); streaks(s, dusky(C(col), .7), seed + 5, 2, 8, .38, .14, k); return s
def both(u):
    """the coat's weights for a hide and its lining: the lining moves as the front does (its points follow the front's, one for one)"""
    def w(p): W = u.coatw(p[:len(p) // 2]); return np.concatenate([W, W], 1)
    return w
def hide(sh, g, na, nv, col, seed=0, back=None, out=0.0, k=.5, fine=False):
    s = sheet(sh, g, na, nv, col, out=out); leather_(s, col, seed, k)
    if back is not None: b = sheet(sh, g, na if fine else max(2, na // 2), nv if fine else max(2, nv // 2), back, out=(lambda a, v: out(a, v) - .009) if callable(out) else out - .009); b.f = b.f[:, ::-1]; b.n = -b.n; s = fuse([s, b])
    return s
def apron(u, sh, wtop, wbelt, whem, hem, col, thread='cream', back=None, top=1.405, belt_=1.02, edge=None, split=0.0, zs=.78, na=8, seed=0, st=(.017, .042, .034), mid=0, nv=7, inn=.022):
    """a leather apron: its bib (half angles at the top, at the belt), its skirt down to `hem`, with a slit below zs; stitched all round. mid: the angle it looks to (0 front, 180 behind). gives [bib, skirt parts]"""
    f = lambda v: np.interp(v, [belt_, lerp(belt_, top, .55), top], [wbelt, lerp(wbelt, wtop, .75), wtop]); G = []; edge = edge or dusky(C(col), .6)
    if wtop: g = reg(lambda v: mid - f(v), lambda v: mid + f(v), belt_ - .01, top); G.append(g); u.add('chest', hide(sh, g, na, 6, col, seed), u.coatw); u.add('chest', pipe_(sh, rim(sh, g, 0, 6, 'rtl'), .0095, edge, n=14), u.coatw); u.add('chest', stitch(sh, rim(sh, g, inn, 6, 'rtl'), thread, *st, out=.001, seed=seed), u.coatw)
    w = lambda v: np.interp(v, [hem, belt_], [whem, wbelt])
    if split: sp = lambda v: split * np.clip((zs - v) / (zs - hem), 0, 1) ** .8 + .01; H = [reg(lambda v: mid + sp(v), lambda v: mid + w(v), hem, belt_), reg(lambda v: mid - w(v), lambda v: mid - sp(v), hem, belt_)]
    else: H = [reg(lambda v: mid - w(v), lambda v: mid + w(v), hem, belt_)]
    for i, g in enumerate(H): u.add('chest', hide(sh, g, na // len(H) + 1, nv, col, seed + 1 + i, back or dusky(C(col), .9), fine=True), both(u)); s_ = 'brl' if not split else ('br' if i == 0 else 'lb'); s_ = 'rbl' if not split else s_; L = rim(sh, g, 0, 7, 'brtl'); u.add('chest', pipe_(sh, L, .010, edge, n=16, closed=True, full=True), u.coatw); u.add('chest', stitch(sh, rim(sh, g, inn, 7, 'brtl')[:int(7 * 4) + 1], thread, *st, out=.001, seed=seed + 3 + i), u.coatw); G.append(g)
    return G
def pocket(w=.13, h=.12, col='leather', thread='cream', flap=None, seed=0):
    """a pocket with its stitches and, if you like, a flap"""
    q = np.array([(-w / 2 * .92, -h / 2), (w / 2 * .92, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]); o = [poly(q, col, 0, .012, .10), stitch(FL, np.array([(w / 2 * .84, h * .42), (w / 2 * .78, -h * .40), (-w / 2 * .78, -h * .40), (-w / 2 * .84, h * .42)]), thread, .010, .024, .018, .005, .012, seed)]
    if flap: o.append(at(poly(np.array([(-w * .54, h * .52), (-w * .50, h * .18), (0, h * .06), (w * .50, h * .18), (w * .54, h * .52)]), flap, 0, .008, .12), (0, -.012, 0)))
    return fuse(o)
def tubes_(u, sh, n, low, col, puff=.010, top=1.452, side=1.335, seed=0, cols2=None, rows=5):
    """a padded shirt sewn in upright tubes; cols2: every other tube another cloth"""
    E = np.linspace(0, 360, n + 1); T = topline(side, top); g = lambda e: e
    o = []
    for i in range(n): a0, a1 = E[i], E[i + 1]; am = (a0 + a1) / 2; hi = float(T(am)); S = np.linspace(low, hi, rows); c = col if not cols2 or i % 2 == 0 else cols2; o.append(ribs(sh, (a0, a1), S, 'a', puff, c, 2, closed=False))
    s = fuse(o); u.add('chest', s, u.coatw); return s
# ---------------------------------------------------------------- C: boards laced in rows
def board(w, h, cols=('redwood', 'darkwood'), edge='cream', seed=0, nx=4, th=.014, ridge=.005, irr=.05, bev=.12, top=1.0, back=None, face=None, tilt=0.0):
    """a cut slab, its face in ridges and its sawn edge another colour; its middle is the nought"""
    r = rng(seed); xs = np.concatenate([[-1], np.linspace(-1 + bev * 2 * min(1, h / w), 1 - bev * 2 * min(1, h / w), nx), [1]]); bz = bev * 2 * min(1, w / h); zs = np.array([-1, -1 + bz, 0, 1 - bz, 1]); P = np.zeros((5, nx + 2, 3)); j = r.uniform(-1, 1, (5, nx + 2)) * irr; e = r.uniform(-1, 1, (nx + 2,)) * irr
    for a, z in enumerate(zs):
        for b, x in enumerate(xs): inn = 0 < a < 4 and 0 < b < nx + 1; k = lerp(1, top, (z + 1) / 2); P[a, b] = (x * w / 2 * k * (1 + .3 * j[a, 0 if x < 0 else -1]), -(th + (ridge * (1 if (b % 2) else -.6)) if inn else 0), z * h / 2 + (e[b] * h * .35 if abs(z) == 1 else 0) + (0 if inn else 0))
    t = np.ones((4, nx + 1)); t[1:3, 1:-1] = 0; s = net(P, t, False, None, None, None, 'stone', out=(0, -1, 0)); m = (np.abs(s.w) < .1); s = crisp(s, 24); m = np.abs(s.w) < .1; paint_(s, edge); q = s.p.copy()
    if face: kind_(s, face); dye(s, edge, (~m).astype(float)) if edge else None
    else: c = paint_(copy(s), cols[0]); streaks(c, cols[1], seed, 2, 16, .45, .10, .8); streaks(c, sunny(C(cols[0]), 1), seed + 3, 2, 14, .40, .10, .7); dye(c, cols[1], ss(-th, -th + ridge, q[:, 1]) * .55); s.c = np.where(m[:, None], c.c, s.c); dye(s, dusky(C(edge) if edge else C(cols[1]), .6), (~m) * ss(0, 1, noise(q[:, 0] * 60, q[:, 2] * 60, seed)) * .3)
    s.w[:] = 0
    if back: b = Skin(np.array([[P[0, 0, 0], .002, P[0, 0, 2]], [P[0, -1, 0], .002, P[0, -1, 2]], [P[-1, -1, 0], .002, P[-1, -1, 2]], [P[-1, 0, 0], .002, P[-1, 0, 2]]]), [(0, 2, 1), (0, 3, 2)]); b.normals(); paint_(b, back); s = fuse([s, b]); s.keep = True
    return s
def boards(u, sh, n, v, h, fill=.94, a0=0, a1=360, w=None, seed=0, out=0.0, rot_=0, alt=None, piece='chest', skip=(), bend=True, **k):
    """a row of slabs standing round, their middles at height v"""
    dA = (a1 - a0) / n; r = rng(seed + 40)
    for i in range(n):
        if i in skip: continue
        a = a0 + dA * (i + .5); _, _, _, _, da, _ = sh.fr(a, v); wd = da * dA * fill; kk = dict(k); 
        if alt: kk['cols'] = alt[i % len(alt)]
        b = board(wd, h * (1 + r.uniform(-.05, .05)), seed=seed + i, **kk); s = put(sh, b, a, v, out + .004 * (i % 2), spin=r.uniform(-1, 1) * rot_, stiff=not bend, cullit=False, lx=.085); u.add(piece, s, w(a, v) if w else u.coatw)
def skirtboards(u, L, z=1.0, off=.056, flare=.24, spin=2.0, seed=0):
    """stiff things that hang from the belt: L [(angle, skin made hanging from its nought)]"""
    r = rng(seed)
    for a, s in L: u.add('chest', *hangs(u, at(s, (0, 0, 0), (0, r.uniform(-spin, spin), 0)), a, z, off, flare))
def lace(sh, v, a0, a1, n, col, h=.05, w=.013, out=.012, cross=False, seed=0): return stitch(sh, np.stack([np.linspace(a0, a1, n + 1), np.full(n + 1, float(v))], 1), col, w, h, 0, .009, out, seed, .10, spin=90) if not cross else stitch(sh, np.stack([np.linspace(a0, a1, n + 1), np.full(n + 1, float(v))], 1), col, w, h, 0, .009, out, seed, .1, cross=True)
def points(sh, v, a0, a1, n, col, h=.05, w=.013, out=.012, seed=0, cross=False, piece=None):
    """n cords, one at each place round (evenly), upright or as crosses"""
    a = a0 + (a1 - a0) * (np.arange(n) + .5) / n; p, e1, N, e2, _, _ = sh.fr(a, np.full(n, float(v))); p = p + N * out; r = rng(seed); q = np.radians(r.uniform(-6, 6, n)); D = lambda b: unit(e2 * np.cos(b)[:, None] + e1 * np.sin(b)[:, None]); return fuse([padlets(p, N, D(q + x), w, h, .009 * (1 if x >= 0 else 1.3), col) for x in ((0,) if not cross else (.7, -.7))])
from bench import _pads as padlets
