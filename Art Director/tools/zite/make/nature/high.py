"""What the high and the cold zones share on top of grow.py (dragonspine, goldsands, frostfang).
    snow_on(skin, n, r, thick)      pillows of snow on all that looks up to the open sky; pillows([...]) the same, laid by hand
    conifer(seed, path, R, tiers)   a pine or fir: tiers of hanging needle boughs along a trunk that may lean and bow; heap: how much snow lies on them
    prism, cluster, lit_by          great crystals with bright edges; the light they throw on the stone round them
    fine                            cloud() with leaves a quarter smaller and a heart that shows less
    marmot, owl, fox, lizard, lantern, pick, straw_hat     what lives there and what somebody left behind"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow import *
SNOW = ('#8a96ee', '#b4c8fa', '#e6eeff', '#fff0e4')       # in the shade, low light, light, the sun's kiss
FROST = ('#7b78e6', '#82c6f8', '#d6e3fd', '#ffbbdb')
def full(c, s): return np.broadcast_to(C(c), s.p.shape)
def snowy(s, pal=SNOW, sun=(-.62, -.48, .62), kiss=.85):
    """the colours of snow by the way it looks: violet and blue in the shade, white, warm or pink where the low sun is"""
    if s.n is None: s.normals()
    q = s.n @ unit(sun); a, b, c, d = pal; s.c = mix(mix(mix(full(a, s), full(b, s), ss(-.60, .05, q)), full(c, s), ss(-.02, .50, q)), full(d, s), ss(.66, .98, q) * kiss); s.snow = True; return s
def pillows(E, tris, pal=SNOW, vox=None, k=None, w=0.0):
    """E: [(middle, (rx, ry, rz), turn or None)]: soft heaps melted into one skin"""
    if not E: return None
    c = np.array([e[0] for e in E], float); r = np.array([max(e[1]) for e in E]); lo, hi = (c - r[:, None]).min(0), (c + r[:, None]).max(0); vox = vox or max(float(np.median([min(e[1]) for e in E])) / 1.9, float(np.max(hi - lo)) / 170); f = Field(lo - vox * 4, hi + vox * 4, vox); k = k if k is not None else float(np.median([min(e[1]) for e in E])) * .7
    for p, z, M in E: f.ell(p, z, k, M)
    m = f.mesh(tris); m.relax(1, .4); snowy(m, pal); m.w[:] = w; m.k[:] = .5; return m
def snow_on(s, n, r=.5, thick=.2, seed=0, up=.62, z0=.1, tris=500, pal=SNOW, sky=True, gap=.85, flat=.6, vox=None, z1=1e9):
    """pillows of snow on all of a skin that looks up to the open sky"""
    T = s.p[s.f]; c = T.mean(1); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(fn, axis=1) + 1e-12; nn = fn / ar[:, None]; ok = (nn[:, 2] > up) & (c[:, 2] > z0) & (c[:, 2] < z1)
    if not ok.any(): return None
    g = rng(seed); cum = np.cumsum(ar * ok); hit = onto(s); P = []
    for _ in range(n * 16):
        if len(P) >= n: break
        i = min(int(np.searchsorted(cum, g.rand() * cum[-1])), len(c) - 1); a, b = math.sqrt(g.rand()), g.rand(); p = T[i, 0] * (1 - a) + T[i, 1] * a * (1 - b) + T[i, 2] * a * b
        if sky and hit(p + [0, 0, .04], (0, 0, 1)) is not None: continue
        if any(np.linalg.norm(p - q[0]) < r * gap for q in P): continue
        P.append((p, nn[i]))
    return pillows([(p - m * thick * .10, (r * g.uniform(.8, 1.2), r * g.uniform(.8, 1.2), thick * g.uniform(.8, 1.25)), aim(unit(m + [0, 0, flat]))) for p, m in P], tris, pal, vox)
# ================================================================ needles
def fine(puffs, cols, n, size, seed, **kw): return cloud(puffs, cols, n, size, seed, **{**dict(shape='kite', heart=.87, heartlit=.88, aspect=.62, sides=8), **kw})
def conifer(seed, path, R, tiers, cols, bark='bark', roots=6, reach=None, wood=520, snow=0.0, pal=SNOW, thick=.15, ragged=.16, sway=.40, more=None, light=None, dark=None, moss='#6f9f4c', mossy=.3, twigs=(), rise=.30, tint=0.0, tintcol='#dff2ff', lee=None, vox=None, sun=.24, rootth=.46, gnarl=.10, teeth=7, curl=.16, many=1.25, wide=1.12, broad=1.0, bend=0.0, hang=None):
    """tiers: [(where on the trunk 0..1, radius, how high the bough springs over its tip, how far the tip hangs[, (dx, dy)])]. Each tier is two rings of drooping boughs with toothed edges. snow: the share of boughs that carry a saddle of snow; lee: the yaw it does not reach; twigs: dead boughs [(t, yaw, up, length, r)]; tint: how much frost lies on the tips; bend: how far all tips are blown to +x"""
    g = rng(seed); P = np.asarray(path, float); w = Wood(seed); w.limb(np.concatenate([[P[0] - [0, 0, .5]], P]), [R[0], *R], n=max(10, len(P) * 4)); w.roots(roots, R[0], reach or R[0] * 2.6, seed, 1.0, g.uniform(0, 360), thick=rootth)
    for t, yaw, up, l, r in twigs: w.limb(bow(along(P, t), yaw, up, l, .1), [r, r * .7, r * .45, r * .2], r, 6)
    b = w.skin(wood, bark, light, dark, vox, moss=moss, mossy=mossy, sway=0, gnarl=gnarl); L = [b]; X = np.linspace(0, 1, len(cols)); K = np.array([lab(C(c)) for c in cols]); pick = lambda t: unlab(np.stack([np.interp(t, X, K[:, i]) for i in range(3)], 1)); suns = unit((-.45, -.45, .77)); z0, z1 = along(P, tiers[0][0])[2] - 1, along(P, tiers[-1][0])[2] + tiers[-1][2]; Z = V(0, 0, 1); BP, BN, BC, BW, BK, BF = [], [], [], [], [], []; SP, SF, SW, SK = [], [], [], []; m = 0; ms = 0
    lvl = lambda p, N, u: .02 + rise * (p[:, 2] - z0) / (z1 - z0) + .34 * ss(-.5, .95, N @ suns) + .34 * u
    for j, (t, r, H, drop, *o) in enumerate(tiers):
        c0 = along(P, t) + (V(*o[0], 0) if o else 0); ph = g.uniform(0, 360); n = max(5, int(round((r * 2.0 + 4.4) * many))); hu, li = g.uniform(-6, 6), g.uniform(.95, 1.05)
        A = np.arange(8) / 8 * TAU; hr = lambda u, z: c0 + np.stack([np.cos(A) * r * u, np.sin(A) * r * u, np.full(8, z)], 1); h = loft(np.array([hr(.62, -drop * .22), hr(.40, H * .30), hr(.12, H * .80)]), cols[0], (c0 + Z * H * .05, c0 + Z * H * .95)); h.normals(); h.c = tone(pick(np.clip(lvl(h.p, h.n, 0) * .62, 0, 1)), li, 1, hu); h.w[:] = sway * .25; h.k[:] = (j + .5) / len(tiers); L.append(h)
        for q in (0, 1):
            nn = n if q == 0 else max(4, n - 1)
            for i in range(nn):
                y = ph + (i + .5 * q + g.uniform(-.22, .22)) * 360 / nn; D = pol(y, 0); S = np.cross(Z, D); l = r * (1.0 if q == 0 else .74) * g.uniform(1 - ragged, 1 + ragged * .8); W = wide * max(.20, TAU * r * (1 if q == 0 else .80) / nn * .50) * g.uniform(.88, 1.14); h0 = H * (.62 if q == 0 else .98) * g.uniform(.92, 1.08); dr = drop * g.uniform(.80, 1.20) * (1 if q == 0 else .55); cu = curl * r * g.uniform(.4, 1.3); k = (j + .5) / len(tiers) + g.uniform(-.05, .05)
                rd = lambda t: c0 + np.outer(t, D) * l + np.outer(h0 * (1 - np.clip(t, 0, 1)) ** 1.25 - dr * t ** 2 + cu * t ** 4, Z) + np.outer(t ** 2 * bend * r, V(1, 0, 0)); prof = lambda t: np.interp(t, (0, .20, .48, .78, 1), (.30, .74, 1.0, .74, .16)); T = max(3, int(round(teeth * (.55 + .45 * min(1, r / 2))))) if q == 0 else max(3, int(round(teeth * .7 * (.6 + .4 * min(1, r / 2)))))
                i0 = np.arange(T); ta, tb = .06 + i0 / T * .86, np.minimum(1, .06 + (i0 + 2.1) / T * .86); tc = np.minimum(1.03, .06 + (i0 + 1.75) / T * .90); lift = np.outer(.012 * (T - i0), Z); pa, pb, pc = rd(ta) + lift, rd(tb) + lift, rd(tc); dq = unit(rd(np.array([.6])) - rd(np.array([.4])))[0]; Nn = unit(np.cross(dq, S)); Nn = Nn if Nn[2] > 0 else -Nn; Nn = unit(Nn + D * .25)
                for sd in (1, -1):
                    ou = W * prof(tc) * g.uniform(.84, 1.18, T); ap = pc + np.outer(ou * sd, S) - np.outer(ou * .42, Z); pts = np.stack([pa, pb, ap], 1).reshape(-1, 3); N = unit(np.stack([np.tile(Nn + S * sd * .10, (T, 1))] * 2 + [np.tile(Nn + S * sd * .55, (T, 1))], 1).reshape(-1, 3)); u = np.stack([ta, tb, tc + .10], 1).reshape(-1); BP.append(pts); BN.append(N); BC.append(tone(pick(np.clip(lvl(pts, N, u) - .10 * (q == 0) + np.repeat(g.normal(0, .035, T), 3), 0, 1)), li, 1, hu)); BW.append(sway * u ** 1.4); BK.append(np.full(len(pts), k)); BF.append(np.arange(T * 3).reshape(-1, 3) + m); m += T * 3
                tp = rd(np.array([.84, 1.14])); pts = np.array([tp[0] + S * W * .26 - Z * W * .08, tp[0] - S * W * .26 - Z * W * .08, tp[1], tp[0] + Z * .02]); N = np.tile(unit(Nn + D * .3), (4, 1)); BP.append(pts); BN.append(N); BC.append(tone(pick(np.clip(lvl(pts, N, np.array([.85, .85, 1.25, .8])), 0, 1)), li, 1, hu)); BW.append(sway * np.array([.75, .75, 1.1, .75])); BK.append(np.full(4, k)); BF.append(np.array([(0, 3, 2), (3, 1, 2)]) + m); m += 4
                far = lee is not None and math.cos(math.radians(y - lee)) > .45
                if g.rand() < snow * (.25 if far else 1) * (1.15 if q else .85):
                    t0 = g.uniform(.20, .40); ts = np.array([t0, lerp(t0, .93, .30), lerp(t0, .93, .72), g.uniform(.90, .97)]); e = rd(ts); hw = W * prof(ts) * g.uniform(.70, .96, 4) * np.array([.66, 1.0, 1.02, .62]) * broad; th = thick * (.62 + .28 * r) * g.uniform(.65, 1.3, 4) * np.array([.70, 1.05, 1.25, .85]); xs, ys = np.array([-1, -.62, 0, .62, 1.0]), np.array([-.30, .66, 1.08, .66, -.30]); v = (e[:, None] + np.einsum('i,j,k->ijk', hw, xs, S) - np.einsum('i,j,k->ijk', hw * .42, np.abs(xs), Z) + np.einsum('i,j,k->ijk', th, ys, Z)).reshape(-1, 3); ends = rd(np.array([ts[0] - .13, min(1.04, ts[3] + .07)])) + Z * th[0] * .1; v = np.concatenate([v, ends]); f = [((a_ * 5 + b_), (a_ * 5 + b_ + 5), (a_ * 5 + b_ + 6)) for a_ in range(3) for b_ in range(4)] + [((a_ * 5 + b_), (a_ * 5 + b_ + 6), (a_ * 5 + b_ + 1)) for a_ in range(3) for b_ in range(4)] + [(20, b_, b_ + 1) for b_ in range(4)] + [(21, 15 + b_ + 1, 15 + b_) for b_ in range(4)]
                    SP.append(v); SF.append(np.array(f) + ms); SW.append(sway * np.concatenate([np.repeat(ts ** 1.4, 5), [(ts[0] - .13) ** 1.4, 1.0]])); SK.append(np.full(22, k)); ms += 22
        if j == len(tiers) - 1:
            top = c0 + Z * H * .5; e = along(P, 1.0); up = e + unit(e - along(P, .94)) * r * .7 if hang is None else None; h = horn([top, lerp(top, up, .5), up] if up is not None else [top, *hang], r * .30, 6, cols[-2], 3); h.c = mix(np.broadcast_to(C(cols[-3]), h.p.shape), np.broadcast_to(C(cols[-1]), h.p.shape), ss(top[2], top[2] + H + .5, h.p[:, 2])); h.w[:] = sway * .5; h.k[:] = .9; L.append(h)
            if snow > .4: L.append(pillows([(lerp(top, up if up is not None else np.asarray(hang[-1]), .55), (r * .26, r * .26, r * .38), None)], 40, pal, r * .13, .05, sway * .5))
    bs = Skin(np.concatenate(BP), np.concatenate(BF)); bs.n = np.concatenate(BN); bs.c = np.concatenate(BC); bs.w = np.concatenate(BW); bs.k = np.clip(np.concatenate(BK), 0, 1); bs.a = np.full(len(bs.p), .88)
    if tint: bs.c = mix(bs.c, np.broadcast_to(C(tintcol), bs.c.shape), np.clip(tint * ss(.35, 1.1, bs.w / sway), 0, 1))
    L.append(bs)
    if SP:
        sn = Skin(np.concatenate(SP), np.concatenate(SF)); fn = np.cross(sn.p[sn.f[:, 1]] - sn.p[sn.f[:, 0]], sn.p[sn.f[:, 2]] - sn.p[sn.f[:, 0]]); sn.f = sn.f if fn[:, 2].sum() > 0 else sn.f[:, ::-1]; sn.normals(); snowy(sn, pal); sn.w = np.concatenate(SW); sn.k = np.clip(np.concatenate(SK), 0, 1); sn.a = np.full(len(sn.p), .95); L.append(sn)
    if more: L.append(more(b))
    s = fuse(L); s.hand = dict(sun=sun, ground=0.0); return s
# ================================================================ crystal
def prism(h, r, n=6, col='pink', light=None, tip=.30, seed=0, a=.36, foot=.3, bev=.17, base=.80, mid=.34):
    """a crystal standing on the nought: broad faces, each its own tone, their edges cut narrow and bright; about 14 n triangles"""
    g = rng(seed); A = (np.arange(n) + g.uniform(-.15, .15, n)) / n * TAU; Q = np.stack([np.cos(A), np.sin(A)], 1) * (g.uniform(.84, 1.12, n) * r)[:, None]; e = np.roll(Q, -1, 0) - Q; q = np.stack([Q + e * bev * .5, Q + e * (1 - bev * .5)], 1).reshape(-1, 2); dz = g.uniform(-.12, .12, n) * h * tip; dz = np.stack([dz, np.roll(dz, -1)], 1).reshape(-1); m = 2 * n; tz = h * (1 - tip); K = [(-foot, base), (h * mid, 1.02), (tz * .74, 1.05), (tz, .98)]; ring = [np.concatenate([q * k, (np.full(m, z) + (dz if i == 3 else 0))[:, None]], 1) for i, (z, k) in enumerate(K)]
    s = loft(np.array(ring), col, (False, V(g.uniform(-.3, .3) * r, g.uniform(-.3, .3) * r, h))).facet(); s.normals(); nq = (len(K) - 1) * m; t = np.arange(len(s.p) // 3); k = np.where(t < 2 * nq, t % m, (t - 2 * nq) % m); nar = np.repeat(k % 2 == 1, 3); fv = np.repeat(g.uniform(-.24, .24, n)[k // 2] + g.uniform(-.09, .09, len(t)) + np.where(t >= 2 * nq, .16, 0), 3); z = np.clip(s.p[:, 2] / h, 0, 1); c = C(col); lo, hi = tone(c, .60, 1.18, -16), C(light) if light is not None else tone(c, 1.24, .82, 16)
    l = np.clip(.10 + .62 * z + .30 * np.exp(-((z - .30) / .16) ** 2) + fv + nar * .42, 0, 1); s.c = np.where(l[:, None] < .5, mix(np.broadcast_to(lo, s.p.shape), np.broadcast_to(c, s.p.shape), np.clip(l * 2, 0, 1)), mix(np.broadcast_to(c, s.p.shape), np.broadcast_to(hi, s.p.shape), np.clip(l * 2 - 1, 0, 1))); s.a = np.clip(a + (1 - l) * .32 - nar * .12, .04, 1); return s
def cluster(L, seed=0, a=.36, foot=.35, light=None):
    """[(height, radius, (x, y[, z]), yaw it leans to, degrees it leans, colour[, sides])]"""
    return fuse([at(prism(h, r, (q[0] if q else 6), col, light, seed=seed * 17 + i, a=a, foot=foot * (.5 + .5 * h / L[0][0]) + r * .3), (*p, *([0] if len(p) == 2 else [])), aim(pol(yaw, 90 - tilt))) for i, (h, r, p, yaw, tilt, col, *q) in enumerate(L)])
def lit_by(s, P, col, r=1.2, k=.6, a=.72):
    """the light a crystal throws on the stone about it"""
    d = np.min([np.linalg.norm((s.p - np.asarray(p, float)) / (1, 1, 1.0), axis=1) for p in P], 0); q = np.exp(-(d / r) ** 2) * k; dye(s, col, q); s.a = np.minimum(s.a, 1 - (1 - a) * np.clip(q / max(k, .01), 0, 1)); return s
def standing_on(s, L, seed=0, a=.36, z=9, sink=.15):
    """crystals set where a line from above meets the skin: L as in cluster, their (x, y) looked up"""
    hit = onto(s); o = []; P = []
    for h, r, p, *rest in L:
        q = hit((p[0], p[1], p[2] if len(p) > 2 else z), (0, 0, -1))
        if q is not None: o.append((h, r, q[0] - [0, 0, sink * r], *rest)); P.append(q[0])
    return (cluster(o, seed, a, .3), P) if o else (None, [])
def out_of(s, L, seed=0, a=.32):
    """crystals that grow out of a wall: [(x, z, height, radius, colour, yaw aside, up)] seen from the front"""
    hit = onto(s); o = []; P = []
    for i, (x, z, h, r, col, yaw, up) in enumerate(L):
        q = hit((x, -40, z), (0, 1, 0))
        if q is None: continue
        d = unit(unit(q[1] * [1, 1, 0]) * .35 + pol(-90 + yaw, min(82, up + 24))); o.append(at(prism(h, r, 6 if r > .25 else 5, col, seed=seed * 13 + i, a=a, foot=r * 1.6), q[0], aim(d))); P.append(q[0])
    return (fuse(o), P) if o else (None, [])
# ================================================================ who lives there, and what somebody left
def still_(s, k=1.0): s = at(s, (0, 0, 0), (0, 0, 0), k); s.w[:] = 0; return s
def dots(P, r, col='ink'): return [ball(p, r, col, 5, 4) for p in P]
def marmot(k=1.0, col='#c98a52', belly='#f3d6a0'):
    """sits up on its hind legs at the nought and looks to -y; .55 high at k 1"""
    b = ball((0, .02, .20), (.135, .125, .21), col, 9, 7); dye(b, belly, ss(-.01, -.09, b.p[:, 1])); h = ball((0, -.03, .45), (.092, .10, .088), col, 9, 6); dye(h, belly, ss(-.06, -.11, h.p[:, 1]) * ss(.47, .42, h.p[:, 2])); L = [b, h, ball((0, -.13, .435), (.022, .016, .016), 'ink', 5, 4), at(box((.035, .012, .035), .004, 'cream'), (0, -.122, .395))] + dots([(x, -.108, .475) for x in (.045, -.045)], .015)
    for x in (1, -1): L += [ball((x * .072, .0, .525), (.026, .016, .028), dusky(C(col), .4), 5, 4), pipe([(x * .115, -.02, .31), (x * .12, -.11, .25), (x * .045, -.155, .27)], [.036, .030, .024], 5, 3, dusky(C(col), .15)), ball((x * .085, -.10, .03), (.045, .085, .03), dusky(C(col), .3), 6, 4)]
    return still_(fuse(L + [pipe([(0, .12, .06), (.03, .24, .05), (.08, .32, .09)], [.045, .045, .025], 5, 3, dusky(C(col), .35))]), k)
def owl(k=1.0, col='#b98a6a', face='#f7e6c8', iris='amber'):
    """sits at the nought, looks to -y; .32 high at k 1"""
    b = ball((0, 0, .15), (.115, .105, .165), col, 9, 7); dye(b, face, ss(-.03, -.08, b.p[:, 1]) * ss(.24, .16, b.p[:, 2]) * .8); L = [b]
    for x in (1, -1): d = ball((x * .046, -.088, .225), (.050, .026, .052), face, 8, 4); i = glow(ball((x * .046, -.113, .225), (.028, .010, .028), iris, 7, 4), iris, .35); L += [d, i, ball((x * .046, -.122, .225), (.013, .008, .015), 'ink', 5, 4), kites([(x * .055, -.03, .285)], [(x * .5, 0, 1)], [(0, -1, .2)], .05, .075, dusky(C(col), .3), col, .35, sway=0), kites([(x * .095, -.02, .22)], [(x * .10, .25, -1)], [(x, -.1, .2)], .13, .22, dusky(C(col), .15), dusky(C(col), .55), .4, sway=0)]
    return still_(fuse(L + [horn([(0, -.115, .205), (0, -.140, .185), (0, -.137, .168)], .015, 4, 'amber', 2)]), k)
def fox(k=1.0, col='#f4f7ff', tip='#ffd9ea', shade_='#a9b6ee'):
    """curled up asleep, its tail over its nose; .8 across at k 1"""
    T = np.linspace(-20, 235, 9); b = pipe([pol(t, 0, .20) + V(0, 0, .13) for t in T], [.10, .145, .165, .17, .165, .15, .13, .11, .09], 8, 12, col); h = ball(pol(-38, 0, .20) + V(0, 0, .17), (.095, .085, .078), col, 8, 6); m = horn([pol(-38, 0, .20) + V(.02, -.05, .155), pol(-62, 0, .30) + V(0, 0, .125)], .055, 6, col, 2, .2); tl = pipe([pol(t, 0, l) + V(0, 0, z) for t, l, z in ((228, .26, .12), (262, .36, .10), (292, .36, .10), (318, .32, .12), (336, .27, .15))], [.05, .085, .10, .085, .03], 7, 9, col); dye(tl, tip, ss(.05, .22, tl.p[:, 0])); L = [b, h, m, tl, ball(pol(-63, 0, .305) + V(0, 0, .13), .016, 'ink', 5, 4)]
    for s_ in (1, -1): e = pol(-38 + s_ * 16, 0, .185) + V(0, .01, .235); L.append(kites([e], [(s_ * .18, .15, 1)], [(.2, -1, .3)], .075, .10, col, tip, .3, sway=0)); L.append(kites([pol(-38 + s_ * 13, 0, .272) + V(0, 0, .185)], [(.8, -.3 * s_, -.12)], [(.3, -1, .6)], .012, .045, 'ink', 'ink', .5, sway=0))
    s = fuse(L); s.normals(); dye(s, shade_, ss(.2, -.7, s.n[:, 2]) * .7); return still_(s, k)
def lizard(k=1.0, col='turquoise', back='#ffb53a'):
    """lies in the sun, looks to -y; .5 long at k 1"""
    b = pipe([(0, -.13, .055), (0, -.06, .045), (.01, .03, .045), (-.02, .13, .03), (-.07, .22, .02), (-.03, .31, .018)], [.026, .038, .042, .026, .015, .006], 6, 10, col); dye(b, back, ss(.05, .085, b.p[:, 2])); h = ball((0, -.175, .065), (.036, .052, .030), col, 7, 5); L = [b, h] + dots([(x, -.19, .088) for x in (.024, -.024)], .011)
    for x, y in ((1, -.08), (-1, -.05), (1, .07), (-1, .09)): L.append(pipe([(x * .03, y, .045), (x * .085, y - .02, .05), (x * .105, y - .055, .008)], [.014, .012, .012], 4, 2, col))
    return still_(fuse(L), k)
def lantern(k=1.0, col='#ffcf6a', iron='#4a4272'):
    """hangs from the nought, .42 long at k 1, alight"""
    g_ = ball((0, 0, -.25), (.062, .062, .085), col, 7, 5); g_.a[:] = .05; f = [box((.15, .15, .025), .006, iron, at_=(0, 0, -.355)), at(turn([(.095, 0), (.075, .035), (.02, .075)], 6, iron), (0, 0, -.16)), pipe([(0, 0, -.09), (.028, 0, -.045), (0, 0, 0), (-.028, 0, -.045), (0, 0, -.09)], .008, 4, 6, iron)]; return still_(fuse([g_, f] + [pipe([(x * .06, y * .06, -.35), (x * .06, y * .06, -.15)], .009, 4, 1, iron, ends=(None, None)) for x in (1, -1) for y in (1, -1)]), k)
def pick(k=1.0, wood='wood', steel='steel'):
    """a dwarf's pick, its point at the nought, the shaft going up and back; 1 long at k 1"""
    h = crisp(fuse([horn([(0, 0, .03), (0, -.20, .0), (0, -.36, -.09)], .042, 5, 'steel', 4), horn([(0, 0, .03), (0, .18, .02), (0, .30, -.03)], .042, 5, 'steel', 4), box((.10, .11, .11), .015, 'steel', at_=(0, 0, .03))]), 30); metal(h, steel); s = fuse([h, pipe([(0, 0, -.06), (.01, 0, .5), (0, .02, .98)], [.024, .028, .030], 6, 4, wood), pipe([(0, .015, .80), (0, .02, .94)], .037, 6, 1, 'leather')]); return still_(at(s, (0, .36, .09)), k)
def axe(k=1.0, steel='steel', wood='wood'):
    """a woodcutter's axe, its edge down at the nought, the shaft slanting up to +x"""
    b = slab([(-.13, .0), (.13, .0), (.10, .10), (.055, .24), (-.045, .24), (-.09, .10)], .05, .018); b = crisp(b, 25); b.p[:, 1] *= np.clip(b.p[:, 2] / .10, .15, 1); b.normals(); metal(b, steel); s = fuse([b, pipe([(0, 0, .26), (.0, .02, .20)], .035, 5, 1, wood), pipe([(-.06, 0, .20), (.25, 0, .22), (.62, 0, .33), (.92, 0, .36)], [.026, .024, .024, .034], 6, 7, wood)]); return still_(s, k)
def straw_hat(k=1.0, band='#e8413f'):
    """its brim about the nought, .5 wide"""
    s = turn([(.27, -.012), (.29, .02), (.16, .035), (.145, .05), (.135, .13), (.09, .165), (0, .172)], 12, 'straw', bump=lambda a, z: .05 * np.sin(a * 3)); streaks(s, '#d99a3c', 3, 2, 14, .4, k=.6); return still_(fuse([s, turn([(.150, .045), (.150, .085)], 12, band)]), k)
