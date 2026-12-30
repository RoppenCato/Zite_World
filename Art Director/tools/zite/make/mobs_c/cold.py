"""What the creatures of Frostfang share (Percy, AD's helper C): ice with an aurora in it, icicles, bands laid on a body, knitted wool, small flames, movements cut out of others. The game plays every blow so that it lands at .45 of its clip (mobs.gd `lands`) and lets `cast` go round: both are kept to here."""
from common import *
LAND = .45
AUR = ('#5a38e0', '#2f9cff', '#43f5b4', '#ff7cc9')      # ice from its root to its tip: violet, blue, aurora green, rose
SNOW, SHADE, ROSE, MINT, DEEP, WARM = '#fbf8ff', '#a9a4f2', '#ff9ed2', '#8dffd2', '#3b57c9', '#ff5a4a'
def grade(s, stops, t, k=1.0):
    """colours along a number each corner has: stops [(at, colour) ..]"""
    t = np.asarray(t, float); L = np.array([lab(C(c)) for _, c in stops]); z = [q for q, _ in stops]; s.c = mix(s.c, unlab(np.stack([np.interp(t, z, L[:, i]) for i in range(3)], 1)), np.broadcast_to(np.asarray(k, float), t.shape)); return s
def along(s): return np.arange(len(s.p)) / max(1, len(s.p) - 1)
def aurora(s, t, cols=AUR, a=(.75, .35), k=1.0):
    n = len(cols); grade(s, [(i / (n - 1), c) for i, c in enumerate(cols)], t, k); s.a = np.minimum(s.a, lerp(a[0], a[1], np.clip(t, 0, 1))); return s
def icicle(o, d, L, r, cols=AUR, bend_=(0, 0, 0), n=5, a=(.75, .35), seg=3, seed=0):
    """a spike of ice from o along d, its colour running through the aurora"""
    o, d, b = np.asarray(o, float), unit(d), np.asarray(bend_, float); s = horn([o - d * L * .10, o + d * L * .45 + b * L * .25, o + d * L + b * L], r, n, cols[0], seg, .02, 0, None, (0, 0, 1), .75); t = np.clip(((s.p - o) @ d) / L, 0, 1); s = aurora(s, t, cols, a); return crisp(s, 28)
def splinter(L, r, cols=AUR, n=5, a=(.70, .35), low=.30, seed=0, lean=.0, flat=1.0):
    """a broken piece of ice, sharp at both ends, standing on z, its middle at the nought"""
    g = rng(seed); A = np.arange(n) / n * TAU + g.uniform(0, 1); q = lambda k, z, tw: np.stack([np.cos(A + tw) * r * k * g.uniform(.82, 1.12, n), np.sin(A + tw) * r * k * flat * g.uniform(.82, 1.12, n), np.full(n, z) + g.uniform(-.05, .05, n) * L], 1)
    s = loft(np.array([q(.55, -L * (low - .10), 0), q(1.0, -L * .02, .1), q(.70, L * (.95 - low) * .58, .2)]), cols[0], (V(g.uniform(-.2, .2) * r, 0, -L * low), V(g.uniform(-.4, .4) * r + lean * L, 0, L * (1 - low)))); t = np.clip(s.p[:, 2] / L + low, 0, 1); s = aurora(s, t, cols, a); return crisp(s, 20)
def girdle(body, c, n, m=22, out=.012, w=.05, up=(0, 0, 1), arc=(0, 360), wide=16, only=None):
    """points of a band laid round a body: about c, in the plane across n; each lies `out` outside the skin"""
    c = np.asarray(c, float); n = unit(n); e = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)); f = np.cross(n, e); q = (body.p if only is None else body.p[only]) - c; h = q @ n; q = q[np.abs(h) < w]; x, y = q @ e, q @ f; an = np.degrees(np.arctan2(y, x)); r = np.hypot(x, y); o = []
    for a in np.linspace(*arc, m): k = np.abs((an - a + 180) % 360 - 180) < wide; z = np.quantile(r[k], .92) if k.any() else (o[-1][1] if o else .2); o.append((a, z + out))
    R_ = np.array([z for _, z in o]); R_ = np.convolve(np.r_[R_[-3:-1], R_, R_[1:3]] if abs(arc[1] - arc[0]) >= 359 else np.r_[R_[:1], R_[:1], R_, R_[-1:], R_[-1:]], [.1, .2, .4, .2, .1], 'valid'); return [c + (e * math.cos(math.radians(a)) + f * math.sin(math.radians(a))) * z for (a, _), z in zip(o, R_)]
def band(P, wid, thick, c, col, seg=None, sides=4): c = np.asarray(c, float); return lock(P, [wid] * len(P), [thick] * len(P), lambda p: p - c, col, None, seg or len(P) + 6, .05, sides)
def flame(h, r, cols=('#fff6b8', '#ffc33d', '#ff6a3a'), seed=0, n=8):
    """a small flame standing on the nought"""
    g = rng(seed); s = pipe([(0, 0, 0), (r * .10, 0, h * .25), (-r * .20, 0, h * .55), (r * .25, 0, h * .82), (r * .05, 0, h)], [r * .55, r, r * .72, r * .30, r * .03], n, 10, cols[0], None, (0, 0, 1), 0, ('round', 'tip')); grade(s, [(0, cols[0]), (.35, cols[1]), (1, cols[2])], np.clip(s.p[:, 2] / h, 0, 1)); s.a[:] = .06; return s
def knit(s, t, a, cols=(WARM, '#fff1d6', '#2fae9a'), rows=9, n=14):
    """wool: a pattern in rows over a skin; t 0..1 along it, a its angle in turns"""
    t, a = np.asarray(t, float), np.asarray(a, float); z = np.abs((a * n / 2) % 1 - .5) * 2; r = t * rows; s.c = np.broadcast_to(C(cols[0]), s.p.shape).copy(); dye(s, cols[1], (np.abs((r - z * .9) % rows - rows * .52) < .55) * 1.0); dye(s, cols[2], (np.abs(r - rows * .22) < .5) * 1.0); return s
def part(r, new, old, t0, t1, air=False):
    """a movement cut out of another (seconds); air: what it lifts itself is taken away, for the game lifts it"""
    Q, T = r.clips[old]; a, z = int(round(t0 * 30)), min(len(Q), int(round(t1 * 30)) + 1); r.clips[new] = (Q[a:z].copy(), T[a:z].copy())
    if air:
        T = r.clips[new][1]
        for f in range(len(T)): T[f, 0, 2] -= max(0.0, float(r.posed(new, f)[:, 2].min()))
    print('  %-10s %.2f s, cut out of %s' % (new, (z - a - 1) / 30, old))
def lands(r, *names, at_=LAND):
    for n in names: print('    %s lands at %.2f of %.2f s' % (n, at_ * (len(r.clips[n][0]) - 1) / 30, (len(r.clips[n][0]) - 1) / 30))
def frosted(s, z0, z1, snow=.55, seed=0, a=.80, cols=('#4a35d0', '#3f86f5', '#4fd0f5', '#8df5dc'), rose=.55, sun=(.75, -.35, .25)):
    """ice as a great mass: deep violet below, sea-green light above, rose where the low sun lies, snow on what looks up. Heights in metres (the thing stands where it will stand)"""
    n = s.n if s.n is not None else s.normals(); t = np.clip((s.p[:, 2] - z0) / (z1 - z0), 0, 1); v = noise(np.round(n[:, 0] * 3) * 2.1 + seed, np.round(n[:, 1] * 3) * 2.7, np.round(n[:, 2] * 3) * 3.3); grade(s, [(i / (len(cols) - 1), c) for i, c in enumerate(cols)], np.clip(t + (v - .5) * .42, 0, 1)); dye(s, '#ff8fd0', ss(.35, .95, n @ unit(sun)) * rose); s.a = np.minimum(s.a, a)
    if snow: up = ss(snow, snow + .22, n[:, 2]); dye(s, SNOW, up); s.a = np.maximum(s.a, up)
    return s
def berg(a, b, ra, rb, seed=0, tris=260, cuts=16, flat=1.0, over_=.12, up=(0, 0, 1), soft=.05):
    """a limb of ice hewn from a to b"""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); s = rock((2, 2, 2), seed, 'ice', tris, cuts, soft, sink=.5, edge=30); t = np.clip((s.p[:, 2] + 1) / 2, 0, 1); k = lerp(ra, rb, t); s.p = np.stack([s.p[:, 0] * k, s.p[:, 1] * k * flat, (t - .5) * L * (1 + over_)], 1); s.n = None; s = at(s, (a + b) / 2, aim(b - a, up)); return crisp(weld(s), 30)
def drift(c, r, tris=160, seed=0, col=SNOW):
    """a pillow of snow"""
    c, r = np.asarray(c, float), np.asarray(r, float); f = Field(c - r * 1.3, c + r * 1.3, r.max() / 11); f.ell(c, r); f.push(lambda X, Y, Z: r.min() * .30 * (noise(X * 2.2 / r.max() + seed, Y * 2.2 / r.max(), Z * 2.2 / r.max()) - .5) * 2); s = blob(f, tris, col); dye(s, SHADE, ss(.1, -.7, s.normals()[:, 2]) * .6); return s
def lantern(k=1.0):
    """a small lamp, its ring at the nought, .42 k high, warm"""
    q = [metal(pipe([(math.cos(a) * .040, 0, math.sin(a) * .040 - .04) for a in np.linspace(0, TAU, 9)], .010, 4, 8, 'brass'), 'brass'), metal(crisp(turn([(.115, -.16), (.120, -.145), (.05, -.095), (.018, -.08)], 6, 'iron'), 25), 'brass'), metal(crisp(turn([(.0, -.40), (.10, -.40), (.10, -.37), (.0, -.365)], 6, 'iron'), 25), 'brass')] + [metal(pipe([(math.cos(a) * .092, math.sin(a) * .092, -.38), (math.cos(a) * .100, math.sin(a) * .100, -.15)], .010, 4, 1, 'brass'), 'brass') for a in np.arange(6) / 6 * TAU + .5]; fl = flame(.19, .070, seed=2); return at(fuse(q + [at(fl, (0, 0, -.37))]), (0, 0, 0), (0, 0, 0), k)
def settle(m, name, secs, f, mask, u0, u1, at_=0.0, times=3):
    """a fall that ends with the BODY on the ground, whatever hangs on it: f(u, p, dz) is posed, the corners `mask` (of the whole skin) are measured, and dz (metres up) corrected; hands and feet set by hand keep their places"""
    n = int(round(secs * 30)) + 1; D_ = np.zeros(n); g_ = lambda u: float(np.interp(u * (n - 1), np.arange(n), D_))
    for t in range(times):
        m.clip(name, secs, lambda u, p: f(u, p, g_(u)), False)
        if t == times - 1: break
        N = len(m.clips[name][0]); z = np.array([np.quantile(m.posed(name, i)[mask, 2], .012) for i in range(N)]); k = np.array([float(ss(u0, u1, i / (N - 1))) for i in range(N)]); q = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, N), k * (at_ - z)); D_ = D_ + np.convolve(np.r_[q[:1], q[:1], q, q[-1:], q[-1:]], [.1, .2, .4, .2, .1], 'valid')
    q = m.posed(name, len(m.clips[name][0]) - 1); print('    %s: the body lies at %.2f, all from %.2f m' % (name, np.quantile(q[mask, 2], .012), q[:, 2].min()))
