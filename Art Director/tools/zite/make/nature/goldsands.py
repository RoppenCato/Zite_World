"""nature/goldsands: coral and amber stone in the heat, palms round deep turquoise water, and what is left of a great realm in lapis and gold. python tools/zite/bl.py tools/zite/make/nature/goldsands.py [names or their beginnings] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from high import *
MAKE = {}
LAY = ('#a8506e', '#d0604f', '#ee8450', '#f7ab62', '#ffd08a')      # the stone's layers, from the foot up
SLIT, DUNE = '#ffe2a8', ('#c8708a', '#f09a5e', '#ffd18a', '#fff0c4')
OLD, LAPIS, GOLD, TURQ = '#f0b878', '#2747b8', 'gold', '#2fd8cc'
TUFT = ('#5f8a4a', '#d8c45a')
GREEN = ('#1f4a7a', '#1f7a6a', '#4aa84e', '#a0d04a', '#f0e070')
BARK = dict(bark='#a0623f', light='#eba868', dark='#6a3a62')
# ---------------------------------------------------------------- helpers
def stack(L, tris, vox=.10, rough=.05, light=SLIT, low=None, k=.05, gap=.0):
    """stone in layers, each its own colour and its own step: [(foot, height, half x, half y, (x, y), colour, seed[, turn, taper])]"""
    A = sum(q[1] * (q[2] + q[3]) + q[2] * q[3] for q in L); o = []
    for q in L:
        z, h, rx, ry, (x, y), col, sd, *m = q; t = m[0] if m else (0, 0, sd * 37 % 40 - 20); o.append(hewn([((x, y, z + h / 2), (rx, ry, h / 2 + .10), t, sd, m[1] if len(m) > 1 else 0)], max(50, int(tris * (h * (rx + ry) + rx * ry) / A)), col, vox, k, rough, light, None, .5, 30, None, sd, 9, low if z < 0 else None, (.88, 1.0)))
    return o
def drift(L, tris=160, vox=None): return pillows([((x, y, z), (a, b, c), R(0, 0, t)) for x, y, z, a, b, c, t in L], tris, DUNE, vox)
def gilt(s, a=30): s = crisp(s, a); metal(s, 'gold'); return s
def lapis(s, seed=0, k=.55): s.normals() if s.n is None else None; dye(s, '#5a86f0', ss(.2, .9, s.n[:, 2]) * .5); spots(s, '#ffd870', seed, 9, .12, .03, k); return s
def blk(w, d, h, p, col=OLD, seed=0, turn_=(0, 0, 0), bev=.05): g = rng(seed); s = box((w, d, h), bev, tone(C(col), g.uniform(.90, 1.07), g.uniform(.95, 1.12), g.uniform(-8, 6))); s.normals(); s = at(s, p, turn_); s.normals(); dye(s, SLIT, ss(.5, 1, s.n[:, 2]) * .5); dye(s, '#b8607a', ss(.1, -.9, s.n[:, 2]) * .5); return s
def hit_on(s, x, z, y=-40): return onto(s)((x, y, z), (0, 1, 0))
def sunny_(r, d=.05): return fuse([slab([(math.cos(a) * k, math.sin(a) * k) for j in range(20) for a in [j / 20 * TAU] for k in [(r if j % 2 else r * .66)]], d, .010, GOLD), at(turn([(r * .42, 0), (r * .36, .03), (0, .045)], 9, GOLD), (0, -d * .5, 0), (90, 0, 0))])      # the realm's sign: a sun of ten rays
# ---------------------------------------------------------------- palms
def pfrond(p, yaw, up, l, cols, seed, n=13, w=.17, fall=1.25, lf=.34, k=0.0, sway=.8, tw=0.0):
    """a palm's leaf: a rib that rises and falls, and leaflets on both sides that hang from it"""
    g = rng(seed); T = np.linspace(0, 1, 12); an = np.radians(up - fall * 85 * T ** 1.35); D0 = pol(yaw, 0); S = pol(yaw + 90 + tw, 0); st = l / 11; r = np.concatenate([[V(0, 0, 0)], np.cumsum(np.outer(np.cos(an[:-1]), D0) * st + np.outer(np.sin(an[:-1]), V(0, 0, 1)) * st, 0)]) + np.asarray(p, float); at_ = lambda t: np.stack([np.interp(t, T, r[:, i]) for i in range(3)], 1); t = np.linspace(.13, .97, n); q = at_(t); d = unit(at_(np.minimum(1, t + .03)) - at_(t - .03)); K = np.array([lab(C(c)) for c in cols]); pick = lambda t: unlab(np.stack([np.interp(t, np.linspace(0, 1, len(cols)), K[:, i]) for i in range(3)], 1)); L = []
    rib = ribbon([r[0], r[3], r[6], r[9], r[11]], [.10 * l / 3, .07, .05, .02], tone(C(cols[-1]), .82, 1.1, 14), cols[-2], S @ R(0, 0, 90).T * 0 + V(0, 0, 1) - D0 * .2, (0, sway), k, True); L.append(rib)
    for sd in (1, -1):
        ln = l * lf * np.interp(t, (0, .25, .55, .85, 1), (.45, .92, 1.0, .62, .34)) * g.uniform(.86, 1.12, n); D = unit(np.outer(np.full(n, sd), S) * (1.0 - .45 * t)[:, None] + d * (.45 + .85 * t)[:, None] - np.outer(.42 + .35 * t + g.uniform(-.1, .14, n), V(0, 0, 1))); N = unit(np.tile(V(0, 0, 1.0), (n, 1)) + np.outer(np.full(n, sd), S) * .55 - d * .2); lv = np.clip(.26 + .42 * t + g.normal(0, .07, n), 0, 1); L.append(kites(q, D, N, w * l / 3 * np.interp(t, (0, .5, 1), (.9, 1.1, .8)), ln, pick(lv * .75), pick(np.clip(lv + .28, 0, 1)), .35, .20, sway, None, k)); m = L[-1]; m.w = np.minimum(m.w, 1) * np.repeat(.25 + .75 * t, len(m.p) // n)
    return fuse(L)
def palm(P, r0, r1, n, l, seed, cols=GREEN, dates=0, dry=4, seg=15, nl=13, head_=None, lean=(0, 0)):
    g = rng(seed); P = [np.asarray(q, float) for q in P]; L = []; T = np.linspace(0, 1, seg + 1); Q = np.array([along(P, t) for t in T]); D = unit(np.gradient(Q, axis=0)); rr = lerp(r0, r1, T ** .7) + r0 * .55 * np.exp(-T / .05); rings = []; col = []; X = unit(np.cross(D, (0, 1, .01))); Y = np.cross(D, X); A = np.arange(7) / 7 * TAU
    for i in range(seg + 1):
        for j, (dz, k) in enumerate(((0, .86), (.80, 1.16))):
            if i == seg and j: continue
            c = Q[i] + (Q[min(seg, i + 1)] - Q[i]) * dz; a = A + (i % 2) * .22; rings.append(c + (np.outer(np.cos(a), X[i]) + np.outer(np.sin(a), Y[i])) * rr[i] * k * g.uniform(.96, 1.05)); col += [(.12, .78)[j]] * 7
    b = loft(np.array([Q[0] + (rings[0] - Q[0]) * 1.1 - [0, 0, .7]] + rings), '#a0623f', (False, True)); col = np.array(([.05] * 7 + col + [.8] * 7)[:len(b.p)] + [.8] * max(0, len(b.p) - len(col) - 14)); b.normals(); lit = ss(-.6, .9, b.n @ unit((-.5, -.5, .6))); b.c = mix(np.broadcast_to(C('#6a3a62'), b.p.shape), np.broadcast_to(C('#f0b070'), b.p.shape), np.clip(col * .62 + lit * .38, 0, 1)); b.w = .10 * ss(.3, 1, (b.p[:, 2]) / P[-1][2]); b.k[:] = .3; L.append(b); top = P[-1] + D[-1] * .10
    core = ball(top, (r1 * 1.5, r1 * 1.5, r1 * 1.8), cols[1], 7, 5); core.w[:] = .1; L.append(core)
    for i in range(n): f = i / n; L.append(pfrond(top + pol(i * 137.5, 0, r1 * .5), i * 137.5 + g.uniform(-9, 9), 78 - 74 * f ** .85 + g.uniform(-5, 5), l * g.uniform(.88, 1.08) * (.80 + .20 * math.sin(f * 3)), [cols[1], cols[2], cols[3], cols[4]] if f < .45 else cols[:4], seed + i, nl, fall=lerp(1.10, 1.35, f), k=g.rand()))
    for i in range(dry): L.append(pfrond(top - D[-1] * .25, i * 97 + 30 + g.uniform(-20, 20), -34 + g.uniform(-10, 10), l * .62, ('#a0566a', '#d08a54', '#f0bc6a', '#ffe29a'), seed + 50 + i, 7, .15, .62, .26, g.rand(), .4))
    for i in range(dates):
        a = i * 360 / dates + 40; c = top + pol(a, -30, r1 * 1.7); L.append(rope([top, c + V(0, 0, .12), c + pol(a, 0, .14) - V(0, 0, .35)], .025, '#f0a040', 3)); L[-1].w[:] = .15
        for j in range(9): q = c + pol(a, 0, .13) + g.normal(0, .10, 3) * [1, 1, .4] - V(0, 0, .22 + j * .075); m = ball(q, (.095, .095, .13), ('#f08a2a', '#d8503a', '#ffb347')[j % 3], 5, 4); m.w[:] = .15; L.append(m)
    if head_: L.append(head_(top))
    s = fuse(L); s.hand = dict(sun=.24); return s
def palm_a(): return palm([(0, 0, 0), (.9, 0, 2.6), (1.4, .1, 6.0), (.7, .1, 11.2)], .33, .19, 16, 4.4, 801, dates=3)      # long and slender, bowed like a drawn bow
MAKE['palm_a'] = palm_a
def palm_b():      # two sisters that have grown apart at the foot and lean away
    a = palm([(-.15, 0, 0), (-.75, .1, 2.4), (-1.7, .1, 5.6), (-3.1, .1, 9.0)], .29, .17, 13, 3.7, 811, dry=2, nl=11, seg=11); b = palm([(.2, -.1, 0), (.8, -.2, 1.8), (2.0, -.3, 3.9), (3.0, -.3, 6.4)], .26, .16, 12, 3.3, 821, dates=2, dry=2, nl=10, seg=9); s = fuse([a, b]); s.hand = a.hand; return s
MAKE['palm_b'] = palm_b
def palm_c():      # nearly fell once and thought better of it; somebody has hung a lantern there for the way home
    P = [(0, 0, 0), (1.3, 0, .75), (2.7, -.05, 1.9), (3.5, -.1, 4.4), (3.35, -.1, 7.6)]; s = palm(P, .36, .20, 15, 4.0, 831, dates=3); q = V(2.15, -.02, 1.22); r_ = pipe([q + V(0, -.32, .30), q + V(0, 0, .36), q + V(0, .32, .28)], .03, 4, 3, 'rope'); ln = at(lantern(1.25), q + V(0, -.42, .30)); hk = pipe([q + V(0, -.28, .30), q + V(0, -.42, .31)], .022, 4, 1, 'rope'); o = fuse([s, still_(fuse([ln, hk, r_]))]); o.hand = s.hand; return o
MAKE['palm_c'] = palm_c
# ---------------------------------------------------------------- acacias
def acrown(C_, cols, n, size, seed, **kw): return fine(C_, cols, int(n * 1.15), size, seed, low=-.88, droop=-.15, out=.45, tops=.10, sway=.45, sides=9, aspect=.56, mix_=kw.get('mix_'), share=kw.get('share', 0), hue=(-3, 6))
ACA = ('#2a3a80', '#1f6f66', '#5aa24a', '#a8c84a', '#f2dc6c')
def acacia_a():      # a table laid for the birds
    P = [(0, 0, 0), (.35, 0, 1.2), (.05, .1, 2.5), (.5, .1, 3.6), (.3, .1, 4.4)]; B = [(.55, 172, 38, 3.0, .20, (2.0, 1.6, .50)), (.68, 15, 40, 3.0, .18, (2.0, 1.6, .50)), (.85, 95, 48, 2.2, .15, (1.7, 1.4, .46)), (.92, -80, 46, 2.3, .15, (1.7, 1.45, .46)), (.80, -140, 44, 2.6, .13, (1.4, 1.2, .40))]; return tree(841, P, [.42, .33, .27, .22, .16], B, ACA, 1650, .44, BARK['bark'], 6, 1.3, 760, [(.3, .1, 6.75, 2.2, 1.9, .55)], light=BARK['light'], dark=BARK['dark'], moss=None, twist=1.2, crown_=acrown, lift=.42)
MAKE['acacia_a'] = acacia_a
def acacia_b():      # in flower after the rain; the weaver birds have moved in
    def nests(b, C_):
        o = []; g = rng(9)
        for i, (x, y, z) in enumerate(((-1.9, -1.0, 4.55), (-1.2, -1.45, 4.50), (1.6, -1.2, 5.0), (2.3, -.5, 5.05), (.35, -1.7, 5.1))):
            l = g.uniform(.35, .75); n = turn([(.05, -.34), (.09, -.30), (.10, -.14), (.20, -.02), (.22, .12), (.15, .26), (.02, .34)], 8, 'straw', bump=lambda a, z: .06 * np.sin(a * 3 + z * 14)); streaks(n, '#c98a3a', i, 0, 14, .5, k=.6); h = ball((0, 0, -.335), (.07, .07, .02), '#7a4636', 6, 4); q = fuse([at(n, (0, 0, -l - .3)), at(h, (0, 0, -l - .3)), pipe([(0, 0, .25), (0, 0, -l)], .016, 3, 1, 'rope')]); q.w[:] = .22 * ss(.2, -1.0, q.p[:, 2]) + .1; q.k[:] = i / 5; o.append(at(q, (x, y, z)))
        o.append(at(bird(1.5, '#ffd23a', '#fff2b0', '#4a3a72'), (.35, -1.86, 4.02), (0, 0, 20))); return fuse(o)
    P = [(0, 0, 0), (-.5, 0, 1.4), (-.2, .05, 2.8), (.5, .05, 3.9), (.6, 0, 4.7)]; B = [(.50, 188, 34, 2.7, .20, (1.8, 1.5, .55)), (.75, 5, 36, 2.6, .17, (1.8, 1.5, .55)), (.88, 92, 46, 2.0, .15, (1.6, 1.3, .5)), (.90, -86, 38, 2.2, .15, (1.6, 1.4, .5))]; return tree(851, P, [.40, .31, .26, .20, .14], B, ('#8a4a6a', '#c8803a', '#f2b02a', '#ffd840', '#fff49a'), 1450, .44, BARK['bark'], 6, 1.3, 700, [(.5, 0, 6.6, 2.0, 1.7, .60)], nests, light=BARK['light'], dark=BARK['dark'], moss=None, twist=1.2, crown_=lambda C_, cols, n, size, seed, **kw: acrown(C_, cols, n, size, seed, mix_='#7ab04a', share=.22), lift=.42)
MAKE['acacia_b'] = acacia_b
# ---------------------------------------------------------------- cactus
CG = ('#1f6a72', '#3fae72', '#a8e27a')
def ribbed(P, r, n=7, seg=8, cols=CG, deep=.13, ends=('flat', 'round'), spines=0, seed=0):
    """a cactus's limb: ribs with light edges, dark furrows between them"""
    m = n * 2; s = pipe(P, r, m, seg, cols[1], ends=ends, bump=lambda t, a: deep * np.cos(a * n)); s.normals(); d = np.arange(len(s.p)); ridge = np.zeros(len(s.p)); c = np.array([along(P, u) for u in np.linspace(0, 1, 40)]); q = np.linalg.norm(s.p[:, None] - c[None], axis=2); near = q.min(1); u = q.argmin(1) / 39; rad = np.interp(u, np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)); ridge = np.clip((near / rad - 1) / deep * .5 + .5, 0, 1); lit = ss(-.7, .9, s.n @ unit((-.5, -.45, .7))); l = np.clip(ridge * .55 + lit * .5, 0, 1); s.c = np.where(l[:, None] < .5, mix(np.broadcast_to(C(cols[0]), s.p.shape), np.broadcast_to(C(cols[1]), s.p.shape), l * 2), mix(np.broadcast_to(C(cols[1]), s.p.shape), np.broadcast_to(C(cols[2]), s.p.shape), np.clip(l * 2 - 1, 0, 1))); s.w[:] = 0
    if not spines: return s
    g = rng(seed); I = np.where((ridge > .8) & (s.p[:, 2] > .15))[0]; I = I[g.permutation(len(I))[:spines]]; N = s.n[I]; return fuse([s, kites(s.p[I], N + g.normal(0, .3, N.shape) + [0, 0, .3], np.cross(N, (.2, .3, 1)), .025, .11, '#fff2d0', '#ffffff', .2, 0, 0)])
def bloom(p, d, r=.13, kind='cup', col='#ff5fa8', heart='yellow', seed=0, n=6): h = at(head(kind, r, col, heart, seed, n=n), p, aim(d)); h.w[:] = .1; return h
def cactus_a():      # the old one; an owl rents a room
    b = [ribbed([(0, 0, -.4), (0, 0, .6), (.05, 0, 2.4), (.0, 0, 3.7), (0, 0, 4.0)], [.33, .38, .40, .34, .20], 8, 9, spines=30, seed=1), ribbed([(.25, 0, 1.5), (.75, -.05, 1.45), (1.02, -.08, 1.85), (1.02, -.08, 2.9)], [.20, .22, .24, .17], 6, 8, spines=14, seed=2), ribbed([(-.25, 0, 1.95), (-.68, .02, 1.95), (-.90, .02, 2.3), (-.88, .02, 3.15)], [.18, .20, .21, .15], 6, 8, spines=12, seed=3)]; s = fuse(b); q = hit_on(b[0], .02, 2.72); hole = ball((0, 0, 0), (.155, .05, .19), '#2b2350', 10, 5); rim = turn([(.165, -.02), (.20, .0), (.165, .025)], 12, '#d8b070', sq=(1, 1.2)); M = facing(q[1]); o = [at(hole, q[0], M), at(at(rim, (0, 0, 0), (90, 0, 0)), q[0], M), at(owl(.92, '#d08a5a', '#ffe9c4', 'amber'), q[0] + V(0, .02, -.17), M)]
    return fuse([s, o, [bloom((x, y, z), (x * .3, y - .2, 1), .15, 'cup', c, seed=i) for i, (x, y, z, c) in enumerate(((0, -.05, 4.10), (.12, -.14, 4.02), (-.13, -.05, 4.04), (1.02, -.10, 3.02), (-.88, 0, 3.25)) and [(0, -.05, 4.10, '#ff6fb0'), (.15, -.12, 4.02, '#ffb0d0'), (-.15, -.06, 4.03, '#ff5fa8'), (1.02, -.10, 3.02, '#ff8a6a'), (-.88, 0, 3.25, '#ff6fb0')])], blades((0, 0, -.05), 8, .3, .05, TUFT, seed=3, spread=.55)])
MAKE['cactus_a'] = cactus_a
def cactus_b():      # prickly pear: a handful of green hands, each with a flower
    L = []; g = rng(5)
    def leafpad(p, yaw, tilt, w, h, turn_=0): M = aim(pol(yaw, 90 - tilt)) @ R(0, 0, turn_); s = ball((0, 0, h * .9), (w, .085, h), CG[1], 9, 7); s.normals(); l = ss(-.6, .9, (s.n @ M.T) @ unit((-.4, -.6, .6))); s.c = mix(mix(np.broadcast_to(C(CG[0]), s.p.shape), np.broadcast_to(C(CG[1]), s.p.shape), l), np.broadcast_to(C(CG[2]), s.p.shape), ss(.55, 1, l) * .7 + ss(h * 1.2, h * 1.8, s.p[:, 2]) * .35); s.w[:] = .03; Q = [(math.cos(a) * w * r, -.085 * math.sqrt(1 - r * r), h * .9 + math.sin(a) * h * r) for a, r in ((.3, .6), (1.6, .55), (2.8, .6), (4.0, .55), (5.3, .6), (.9, .1))]; sp = kites(Q, [(g.normal() * .3, -1, .3)] * 6, [(1, 0, 0)] * 6, .025, .10, '#fff2d0', 'white', .2, 0, 0); L.append(at(fuse([s, sp]), p, M)); return lambda t: np.asarray(p, float) + M @ V(math.sin(t) * w * .92, 0, h * .9 + math.cos(t) * h * .92)
    a = leafpad((0, 0, -.12), 90, 0, .36, .46); b = leafpad((.42, -.10, -.10), 20, 24, .30, .38, 10); c = leafpad((-.42, -.12, -.10), 160, 22, .32, .40, -8); d = leafpad(a(.55), 30, 26, .28, .36); e = leafpad(a(-.65), 150, 22, .27, .36); f = leafpad(c(-.4), 170, 34, .22, .30); h = leafpad(b(.3), 0, 26, .22, .29); i_ = leafpad(e(.5), 80, 8, .20, .27)
    for j, (q, t) in enumerate(((d, 0), (d, .8), (e, -.8), (f, 0), (f, -.8), (h, .2), (h, 1.0), (i_, 0), (a, 0), (b, 1.1), (i_, .8))): p = q(t); L.append(bloom(p, unit(p - V(0, 0, .3)) + [0, -.3, .5], .115, 'cup', ('#ff5fa8', '#ffc23a', '#ff7a5a')[j % 3], 'yellow', j, 5))
    return fuse(L)
MAKE['cactus_b'] = cactus_b
def barrel(r, h, seed, n=11, flowers=4, col='#ff7a5a'):
    s = turn([(r * .72, -.25), (r * .95, h * .15), (r * 1.05, h * .45), (r * .86, h * .80), (r * .40, h * .98), (0, h * .92)], n * 2, CG[1], bump=lambda a, z: .10 * np.cos(a * n)); s.normals(); rad = np.hypot(s.p[:, 0], s.p[:, 1]); a = np.arctan2(s.p[:, 1], s.p[:, 0]); rg = np.cos(a * n) * .5 + .5; l = ss(-.7, .9, s.n @ unit((-.5, -.45, .7))) * .5 + rg * .5; s.c = np.where(l[:, None] < .5, mix(np.broadcast_to(C(CG[0]), s.p.shape), np.broadcast_to(C(CG[1]), s.p.shape), l * 2), mix(np.broadcast_to(C(CG[1]), s.p.shape), np.broadcast_to(C('#c8ec7a'), s.p.shape), np.clip(l * 2 - 1, 0, 1))); g = rng(seed); I = np.where((rg > .9) & (s.p[:, 2] > .02) & (rad > r * .3))[0]; sp = kites(s.p[I], s.n[I] + g.normal(0, .2, (len(I), 3)) + [0, 0, .5], np.cross(s.n[I], (.2, .3, 1)), .035, .17, '#ffc85a', '#fff4c0', .2, 0, 0); o = [s, sp]
    for i in range(flowers): b = i / max(1, flowers) * 360 + seed * 40; o.append(bloom(pol(b, 0, r * .36) + V(0, 0, h * .98), pol(b, 62), .12, 'cup', col, 'yellow', i, 5))
    f = fuse(o); f.w[:] = 0; return f
MAKE['cactus_c'] = lambda: fuse([barrel(.62, .95, 1), at(barrel(.40, .62, 2, 9, 3, '#ff5fa8'), (.86, -.25, 0), (4, 6, 20)), at(barrel(.28, .42, 3, 8, 2, '#ffc23a'), (-.70, -.45, 0), (-5, -8, 0)), blades((-.2, -.75, -.05), 6, .24, .05, TUFT, seed=4, spread=.3)])
def cactus_d():      # waits for its owner to come back for the hat
    s = fuse([ribbed([(0, 0, -.35), (0, 0, .5), (.04, 0, 1.3), (.04, 0, 1.62)], [.27, .30, .29, .20], 7, 7, spines=18, seed=5), ribbed([(.2, 0, .72), (.52, -.03, .70), (.66, -.04, .98), (.66, -.04, 1.30)], [.13, .15, .15, .10], 5, 6, spines=8, seed=6), ribbed([(-.2, 0, .55), (-.52, -.03, .52), (-.66, -.04, .28 + .50), (-.70, -.05, 1.06)], [.12, .14, .14, .10], 5, 6, spines=8, seed=7)]); return fuse([s, at(straw_hat(1.28), (.05, 0, 1.60), (8, 10, 0)), bloom((.66, -.05, 1.38), (.1, -.3, 1), .13, 'cup', '#ff5fa8', seed=2), blades((0, -.1, -.05), 7, .24, .05, TUFT, seed=5, spread=.45)])
MAKE['cactus_d'] = cactus_d
# ---------------------------------------------------------------- low growth
def twigs(n, h, seed, col, r=.028, spread=.6, tips=None, sway=.5):
    g = rng(seed); L = []; E = []
    for i in range(n):
        a = i * 137.5 + g.uniform(-15, 15); u = g.uniform(28, 80); l = h * g.uniform(.75, 1.1) / max(.55, math.sin(math.radians(u))) ** .5; P = bow((g.normal() * .05, g.normal() * .05, -.10), a, u, l, .25, g.uniform(-.2, .2)); s = pipe(P, [r, r * .75, r * .5, r * .3], 3, 4, col, ends=(None, 'tip')); s.w = np.clip(s.p[:, 2] / h, 0, 1) * sway; s.k[:] = g.rand(); L.append(s); E.append((P[-1], P[-1] - P[-2]))
        for t in (.55, .78): p = along(P, t); b = p + pol(a + g.choice([-1, 1]) * g.uniform(35, 70), g.uniform(20, 60), l * .34); s = pipe([p, b], [r * .5, r * .2], 3, 1, col, ends=(None, 'tip')); s.w[:] = sway * min(1, p[2] / h); s.k[:] = L[-1].k[0]; L.append(s); E.append((b, b - p))
    return fuse(L), E
def drybush_a():      # all thorn, and yet it has found three handfuls of gold
    s, E = twigs(11, .80, 861, '#c08258'); g = rng(2); P = np.array([e for e, _ in E]); D = unit(np.array([d for _, d in E]) + g.normal(0, .3, (len(E), 3))); q = [kites(np.concatenate([P, P - D * .07]), np.concatenate([D, D + g.normal(0, .6, D.shape)]), (0, -.4, 1), .085, .17, '#f08a3a', '#ffe07a', .5, .1, .6)]; return fuse([s, q])
MAKE['drybush_a'] = drybush_a
def drybush_b():      # sage: silver and lilac, and full of bees when it rains
    s, E = twigs(6, .55, 871, '#a87a78', spread=.5); return fuse([s, fine([(0, 0, .46, .52, .48, .32), (.42, -.05, .32, .36, .34, .26), (-.42, .05, .34, .38, .34, .26)], ('#4a4a90', '#5f86a0', '#8fc0a8', '#d4e8c8'), 190, .20, 871, low=-.3, droop=-.5, out=.8, sway=.5, sides=7), [spike(p, h, c, i) for i, (p, h, c) in enumerate((pol(i * 51, 0, .16 + .10 * (i % 3)) + V(0, 0, .55), .36, ('#b07aff', '#d49aff')[i % 2]) for i in range(8))]])
def spike(p, h, col, seed, r=.030, m=6):
    g = rng(seed); p = np.asarray(p, float); e = p + pol(g.uniform(0, 360), 0, h * .25) + V(0, 0, h); t = np.linspace(.25, 1, m); a = np.arange(m) * 2.4; O = np.stack([np.cos(a), np.sin(a), a * 0], 1); s = strokes(p + (e - p) * t[:, None], unit(O + [0, 0, .8]), unit(O + [0, 0, .7]), np.full(m, r * 2.4), np.full(m, r * 4), mix(np.broadcast_to(dusky(C(col), .4), O.shape), np.broadcast_to(sunny(C(col), 1), O.shape), t), 'kite', sway=.7, k=g.rand()); s.a[:] = .88; return s
MAKE['drybush_b'] = drybush_b
def aloe_a():
    g = rng(3); L = []
    for i in range(17):
        f = i / 17; a = i * 137.5; u = 82 - 62 * f; l = lerp(.42, .72, f ** .5) * g.uniform(.9, 1.1); P = [pol(a, 0, .05) - V(0, 0, .08), pol(a, u, l * .5) + V(0, 0, .04), pol(a, u, l) + V(0, 0, .10 * f)]; s = horn(P, .085, 4, '#2f9a86', 3, .04, flat=.42, up=pol(a + 180, 90 - u)); s.normals(); t = np.linalg.norm(s.p[:, :2], axis=1) / .7; s.c = mix(mix('#1d5a78', '#46b890', ss(.05, .5, t)), np.broadcast_to(C('#ffb07a'), s.p.shape), ss(.55, 1.0, t) * .85); s.w = ss(.2, 1, t) * .15; L.append(s)
    st = pipe([(0, 0, .1), (.03, 0, .5), (.10, -.02, .92)], [.022, .018, .012], 4, 3, '#c86a5a', ends=(None, 'tip')); st.w = st.p[:, 2] * .4; m = 14; t = np.linspace(.52, 1.0, m); a = np.arange(m) * 2.4; O = np.stack([np.cos(a), np.sin(a), a * 0], 1); q = np.array([along([(0, 0, .1), (.03, 0, .5), (.10, -.02, .92)], u) for u in t]); f = kites(q, O - [0, 0, .55], O + [0, 0, .6], .05, .13, '#ff5a3a', '#ffc04a', .5, .1, .4); return fuse([L, st, f])
MAKE['aloe_a'] = aloe_a
def desertrose_a():      # a fat little elephant of a tree
    w = Wood(881); w.limb([(0, 0, -.25), (0, 0, .08), (.02, 0, .28), (.03, 0, .42)], [.20, .27, .19, .10], n=9); T = []
    for a, u, l in ((20, 55, .36), (140, 58, .34), (255, 50, .36), (80, 74, .38), (320, 62, .30)): P = bow((.02, 0, .30), a, u, l, .3); w.limb(P, [.075, .055, .040, .03], .04, 6); T.append(P[-1])
    b = w.skin(330, '#c98a72', '#f4c49a', '#8a4a72', .026, gnarl=.02, sway=.03); L = [b]; g = rng(4)
    for i, p in enumerate(T):
        D = np.array([pol(j * 72 + i * 30, 28) for j in range(5)]); L.append(kites(np.tile(p, (5, 1)), D, unit(V(0, 0, 1) - D * .4), .075, .17, '#2f8a62', '#a0d868', .62, .1, .2))
        for j in range(2 + (i % 2)): d = pol(i * 72 + j * 130, 55); L.append(bloom(p + d * .055 + V(0, 0, .02), d, .125, 'star', ('#ff4f9a', '#ff8ac0', '#ff5f8a')[(i + j) % 3], '#fff0a0', i + j, 5))
    return fuse(L)
MAKE['desertrose_a'] = desertrose_a
def papyrus_a():
    g = rng(6); L = [blades(scatter(6, .3, 7), 7, .75, .06, ('#1f6a62', '#7ac05a'), .3, 7, .12, 2)]; L[0].p[:, 2] -= .25 * (L[0].p[:, 2] < .01)
    for i, p in enumerate(scatter(9, .38, 8)):
        h = g.uniform(1.35, 2.0); e = p + pol(g.uniform(0, 360), 0, .30) + V(0, 0, h); k = g.rand(); L.append(ribbon([p - V(0, 0, .35), lerp(p, e, .5) + V(0, 0, .04), e], .048, '#2a6f5a', '#7ac04a', pol(g.uniform(0, 360)), (0, .85), k, False)); m = 11; D = np.array([pol(j * 360 / m + g.uniform(-9, 9), 8 + 34 * (j % 3) + g.uniform(-6, 6)) for j in range(m)]); s = kites(np.tile(e, (m, 1)), D, unit(V(0, 0, 1) - D * .3), .085, [.40 * g.uniform(.8, 1.15) for _ in range(m)], '#3f9a4a', '#e8e85a', .7, .1, 1.0, k=k); s.w = np.maximum(s.w, .85); L.append(s)
    return fuse(L)
MAKE['papyrus_a'] = papyrus_a
def lily_a():      # the blue lotus
    g = rng(7); L = [at(pad(r, i, '#2f9a72', '#b8e868'), (*p, 0), (0, 0, i * 70)) for i, (p, r) in enumerate((((-.35, .10), .36), ((.30, .28), .32), ((.12, -.42), .30), ((.62, -.18), .22)))]; L += [at(waterlily(.30, '#4f7dff', 'yellow', 1, .75, .5), (-.05, .0, .05)), at(waterlily(.20, '#8a7cff', 'yellow', 2, .75, .5), (.55, .30, .05), (0, 0, 30))]; b = at(head('tulip', .10, '#5a86ff', 'yellow', 3), (-.42, -.40, .20)); L += [b, ribbon([(-.42, -.40, -.2), (-.42, -.40, .22)], .03, 'leafdark', 'leaf2', (0, -1, 0), (.1, .1), 0, False)]; return fuse(L)
MAKE['lily_a'] = lily_a
# ---------------------------------------------------------------- stones
def grass(s, n, seed, heads=(), nh=0, arc=(180, 380), h=.26): return skirt(s, n, seed, h, TUFT, heads, nh, arc)
DF = lambda: [head('star', .11, '#ff7ab8', 'yellow', 1, n=6), head('star', .10, '#ffd24a', 'orange', 2, n=6)]
def rock_a(): b = fuse(stack([(-.35, .75, .80, .62, (0, 0), LAY[1], 901), (.36, .42, .68, .52, (.06, .02), LAY[3], 902), (.74, .30, .48, .38, (-.06, .0), LAY[2], 903), (-.3, .62, .34, .30, (.95, -.35), LAY[2], 904)], 640, .06, low=-.35)); return fuse([b, grass(b, 5, 1, DF(), 5)])
MAKE['rock_a'] = rock_a
def rock_b(): b = fuse(stack([(-.35, .95, .46, .42, (0, 0), LAY[1], 911, (0, -4, 10), .12), (.55, .34, .36, .33, (-.05, .02), LAY[3], 912), (.80, .30, .44, .40, (.02, .02), LAY[2], 916), (1.02, .50, .82, .66, (.14, 0), LAY[4], 914, (0, 9, 20), .10), (-.3, .62, .38, .32, (-.75, -.30), LAY[2], 915)], 620, .06, low=-.35)); return fuse([b, grass(b, 5, 2)])      # the wind has eaten its foot: a hat of stone, askew
MAKE['rock_b'] = rock_b
def rock_c(): b = fuse(stack([(-.35, .70, 1.0, .72, (0, 0), LAY[1], 921, (0, 3, 8)), (.31, .24, .92, .64, (.03, .02), LAY[3], 922, (0, 4, 10)), (-.3, .5, .34, .3, (-1.05, -.35), LAY[2], 923)], 560, .06, low=-.35)); q = onto(b)((.15, -.10, 9), (0, 0, -1)); return fuse([b, at(lizard(2.0), q[0] - [0, 0, .01], aim(q[1]) @ R(0, 0, -35)), grass(b, 4, 3, DF(), 3)])      # and somebody warms his belly on it
MAKE['rock_c'] = rock_c
def boulder_a():      # turquoise runs through it like water
    b = fuse(stack([(-.8, 1.9, 1.75, 1.45, (0, 0), LAY[1], 931, (0, 5, 12), .10), (1.02, .75, 1.52, 1.30, (.05, .03), LAY[3], 932, (0, 7, 10), .08), (1.72, .85, 1.25, 1.05, (-.05, .05), LAY[2], 933, (0, 4, -10), .35), (-.7, 1.35, .70, .60, (1.75, -.75), LAY[2], 934)], 900, .10, low=-.8)); v = crack(b, [(-1.0, .25), (-.62, .8), (-.75, 1.3), (-.25, 1.75), (-.35, 2.3)], .11, TURQ, .30); v2 = crack(b, [(-.62, .8), (-.05, .62), (.45, .95), (.75, .70)], .09, TURQ, .30); g = rng(8); hit = onto(b); N = []
    for i, (x, z, r) in enumerate(((-.62, .80, .16), (-.25, 1.75, .13), (.45, .95, .15), (-1.0, .28, .12), (-.85, .62, .09), (.15, .62, .09))): q = hit((x, -9, z), (0, 1, 0)); N.append(glow(at(ball((0, 0, 0), r, TURQ, 7, 5, .22, i), q[0]), None, .55)) if q is not None else None
    return fuse([b, v, v2, N, at(ball((-.55, -1.75, .06), .12, TURQ, 7, 5, .22, 9), (0, 0, 0)), grass(b, 6, 4, DF(), 4)])
MAKE['boulder_a'] = boulder_a
def strata(s, seed=0, wob=.35, stops=None, step=1.0):
    q = s.p[:, 2] / step + wob * 2 * (fbm(s.p[:, 0] * .25 + seed, s.p[:, 1] * .25, s.p[:, 2] * .1) - .5); K = np.array([C(LAY[i]) for i in (0, 1, 3, 2, 4, 1, 3, 2, 4, 3, 1, 4)]); i = np.floor(q).astype(int); f = ss(.80, 1.0, q - i); c = lambda j: K[np.clip(j, 0, len(K) - 1)]; g = s.c.mean(1, keepdims=True); k = np.clip(g / g.mean(), .75, 1.25); s.c = np.clip(mix(c(i), c(i + 1), f) * k, 0, 1); return s
def butte(seed, B, slabs, tris, step, vox=.20): b = hewn(B, tris, LAY[2], vox, .06, .22, SLIT, None, .5, 30, None, seed, 9, -1.6, (.80, .97)); strata(b, seed, .10, step=step); b.normals(); dye(b, SLIT, ss(.5, 1, b.n[:, 2]) * .65); dye(b, '#8a3f78', ss(.35, -.9, b.n[:, 2]) * .4 + ss(1.2, -1.6, b.p[:, 2]) * .35); return fuse([b, stack(slabs, 330, .13)])
def mesa_a():      # 14 m: a broad fortress nobody built
    s = butte(941, [((.4, .3, 5.6), (3.3, 2.8, 8.4), (0, 1, 12), 941, .22), ((-2.9, -.5, 3.4), (1.9, 2.0, 5.6), (0, 4, -10), 942, .25), ((3.1, -.3, 2.6), (1.9, 1.9, 4.9), (0, -4, 20), 943, .25), ((-1.0, -2.5, 1.9), (1.7, 1.4, 4.0), (-4, 2, 8), 944, .25), ((1.7, -2.5, 1.0), (1.5, 1.3, 3.0), (-5, -3, -14), 945, .25), ((-4.9, -1.4, .2), (1.4, 1.3, 2.3), (0, 8, 20), 946, .3), ((5.0, .2, .8), (1.3, 1.5, 2.9), (0, -7, 10), 947, .3)], [(8.0, .75, 1.95, 2.0, (-2.75, -.5), LAY[3], 948, (0, 3, -8)), (6.7, .65, 1.85, 1.85, (3.0, -.3), LAY[4], 949, (0, -3, 18)), (12.9, 1.2, 3.0, 2.6, (.55, .3), LAY[4], 950, (0, 2, 14)), (5.2, .5, 1.6, 1.35, (-1.05, -2.45), LAY[3], 951, (-3, 2, 8))], 1750, 1.35); return fuse([s, drift([(-1.4, -4.2, .1, 2.6, 1.0, .75, 6), (2.6, -4.0, 0, 1.8, .9, .55, -8)], 130, .30), grass(s, 6, 5, (), 0, (190, 350), .4)])
MAKE['mesa_a'] = mesa_a
def mesa_b():      # 20 m: a chimney with a hat. A hermit has a window up there, and has let the ladder down
    b = butte(951, [((.3, .1, 7.6), (2.25, 2.05, 9.8), (0, 1.5, 10), 951, .10), ((-1.9, -.3, 4.0), (1.7, 1.7, 6.2), (0, 4, -14), 952, .32), ((2.0, -.7, 2.7), (1.6, 1.5, 4.8), (0, -5, 22), 953, .32), ((-3.3, -1.5, .1), (1.3, 1.2, 2.3), (0, 8, 10), 954, .3), ((3.4, -1.6, -.1), (1.2, 1.1, 1.9), (0, -9, 30), 955, .3), ((.8, .1, 18.2), (2.5, 2.2, 1.9), (0, 4, 30), 956, .30)], [(16.2, 1.3, 3.1, 2.7, (.7, .1), LAY[4], 957, (0, 3, 18)), (9.7, .55, 1.6, 1.6, (-1.7, -.3), LAY[3], 958, (0, 4, -10)), (6.9, .5, 1.5, 1.4, (1.9, -.7), LAY[4], 959, (0, -4, 20))], 1500, 1.5); q = hit_on(b, .35, 12.6); M = facing(unit(q[1] * [1, 1, 0])); w = fuse([glow(ball((0, -.02, 0), (.42, .10, .62), '#ffcf6a', 10, 5), None, .08), pipe([(math.cos(a) * .47, -.04, math.sin(a) * .68) for a in np.linspace(-.55, math.pi + .55, 9)], .10, 5, 10, LAY[4], ends=('flat', 'flat')), box((1.25, .40, .16), .03, LAY[4], at_=(0, -.08, -.52)), box((.05, .05, 1.1), .01, 'darkwood', at_=(0, -.13, 0)), at(ball((0, 0, 0), (.16, .13, .15), '#c8553a', 7, 5), (.42, -.18, -.37)), at(blades((0, 0, 0), 6, .28, .08, ('#2f8a5a', '#a0d868'), seed=2, spread=.06), (.42, -.18, -.27))]); lit_by(b, [q[0] + V(0, -.3, .1)], '#ffd890', 1.5, .6, .72); L = [at(w, q[0], M)]; R_ = []
    hit = onto(b)
    for x in (-.22, .22): P = [hit((.35 + x, -40, z), (0, 1, 0)) for z in np.linspace(12.0, 3.6, 8)]; P = [p[0] + V(0, -.16, 0) for p in P if p is not None]; R_.append(P); L.append(pipe(P, .035, 3, 10, 'rope'))
    for i in range(17): t = (i + .5) / 17; L.append(pipe([along(R_[0], t) - V(.07, 0, 0), along(R_[1], t) + V(.07, 0, 0)], .035, 4, 1, 'palewood', ends=('flat', 'flat')))
    return fuse([b, L, drift([(-.6, -3.7, .0, 2.2, .9, .6, 5)], 80, .28), grass(b, 5, 6, (), 0, (190, 350), .4)])
MAKE['mesa_b'] = mesa_b
def rockarch_a():      # 9 m; the sun looks through it twice a year
    b = hewn([((-3.3, 0, 1.6), (1.35, 1.25, 3.8), (0, 7, 10), 961, .12), ((3.4, .1, 1.3), (1.25, 1.2, 3.6), (0, -9, -8), 962, .12), ((-2.4, 0, 5.9), (1.5, 1.15, 1.5), (0, 38, 6), 963), ((0, 0, 7.6), (2.5, 1.15, 1.15), (0, 3, 0), 964), ((2.5, .05, 6.1), (1.5, 1.1, 1.4), (0, -36, 4), 965), ((-4.7, -.6, -.2), (1.1, 1.0, 1.9), (0, -8, 20), 966, .3), ((4.7, -.5, -.4), (1.0, 1.0, 1.7), (0, 9, 10), 967, .3), ((-.6, .1, 8.7), (1.3, .8, .45), (0, 2, 10), 968)], 1950, LAY[2], .13, .16, .10, SLIT, None, .5, 30, None, 961, 9, -1.6, (.80, .97)); strata(b, 3, .30, step=1.05); b.normals(); dye(b, SLIT, ss(.55, 1, b.n[:, 2]) * .6); return fuse([b, drift([(-3.0, -1.7, .0, 1.7, .8, .5, 10), (3.6, -1.5, 0, 1.4, .8, .42, -10)], 110, .24), grass(b, 7, 7, DF(), 3, (180, 360), .34)])
MAKE['rockarch_a'] = rockarch_a
# ---------------------------------------------------------------- bones
BONE = '#fbe6c2'
def bony(s, dark='#c8808a'): s.normals(); dye(s, dark, ss(.15, -.85, s.n[:, 2]) * .65); dye(s, '#fffbe8', ss(.5, 1, s.n[:, 2]) * .6); s.w[:] = 0; return s
def skull_a():      # what it was nobody knows; the lizard says it is his
    f = Field((-1.9, -2.6, -.9), (1.9, 1.7, 2.4), .075); f.ell((0, .35, .95), (.98, .95, .82), .1); f.limb((0, -.1, .80), (0, -1.75, .42), .66, .40, .25); f.ell((0, -1.85, .42), (.44, .38, .30), .15)
    for x in (1, -1): f.limb((x * .55, .1, 1.35), (x * .95, .45, 1.45), .26, .24, .2); f.limb((x * .72, -.35, .62), (x * .60, .75, .30), .22, .20, .2); f.ell((x * .66, -.42, 1.02), (.30, .34, .27), .06, cut=True); f.ell((x * .16, -2.12, .56), (.10, .20, .12), .04, cut=True)
    f.halve(2, -.7, 1); b = f.mesh(1250); b.c = np.broadcast_to(C(BONE), b.p.shape).copy(); b = bony(b)
    for x in (1, -1): dye(b, '#4a3068', np.exp(-(np.linalg.norm((b.p - V(x * .62, -.40, 1.02)) / (.34, .36, .30), axis=1) ** 4)) * .95); dye(b, '#4a3068', np.exp(-(np.linalg.norm((b.p - V(x * .16, -2.08, .56)) / (.12, .2, .13), axis=1) ** 4)) * .9)
    L = [b]
    for x in (1, -1): L += [horn([(x * .80, .42, 1.42), (x * 1.55, .55, 1.75), (x * 1.95, .20, 2.35), (x * 1.70, -.30, 2.95)], .27, 7, '#d8a070', 9, ridges=9)] + [bony(horn([(x * (.44 - i * .035), -.75 - i * .27, .42 - i * .02), (x * (.46 - i * .035), -.80 - i * .27, .02 - i * .02)], .10, 5, 'white', 2)) for i in range(4)]
    q = onto(b)((-.12, .15, 9), (0, 0, -1)); L.append(at(lizard(1.7, '#38c8b8', '#ffb53a'), q[0] - [0, 0, .01], aim(q[1]) @ R(0, 0, 20))); L.append(at(patch(DF(), 4, (.22, .34), .16, 3, '#6a9a4a', .03, 40), (.68, -.62, .82), (30, 0, 20))); s = at(fuse(L), (0, 0, 0), (5, -9, 0)); return fuse([s, drift([(.9, .4, .0, 1.3, 1.1, .42, 20), (-1.0, -.8, -.05, .9, .8, .30, 0)], 100, .16)])
MAKE['skull_a'] = skull_a
def ribs_a():      # the shade under a dragon's ribs is as good as any
    L = []; S = [V(-2.6, .3, .1), V(-1.5, .1, 2.6), V(.0, 0, 3.25), V(1.6, .05, 2.75), V(2.8, .3, .5)]
    for i in range(9): t = .06 + i / 8 * .88; p = along(S, t); d = unit(along(S, min(1, t + .03)) - along(S, max(0, t - .03))); L.append(at(bony(fuse([ball((0, 0, 0), (.24, .20, .22), BONE, 7, 5, .1, i), horn([(0, 0, .12), (.08, 0, .58)], .12, 4, BONE, 2, .2)])), p, np.stack([d, V(0, 1, 0), np.cross(d, V(0, 1, 0))], 1)))
    for i, t in enumerate((.20, .34, .48, .62, .76)):
        p = along(S, t); k = (.78, 1.0, 1.08, 1.0, .82)[i]
        for y in (1, -1): L.append(bony(horn([p, p + V(-.10, y * 1.15 * k, -.10), p + V(-.12, y * 1.75 * k, -p[2] * .45), p + V(.0, y * 1.35 * k, -p[2] - .45)], .20, 6, BONE, 8, .35, power=.45)))
    a, b_, c, d = V(-.92, -1.62, 2.15), V(.72, -1.75, 2.28), V(-.70, -3.05, 1.02), V(.75, -3.15, 1.12); u = np.linspace(0, 1, 7); v = np.linspace(0, 1, 6); net = np.array([[lerp(lerp(a, b_, x), lerp(c, d, x), y) - V(0, 0, .26 * math.sin(math.pi * x) * math.sin(math.pi * y) + .10 * math.sin(math.pi * y)) for y in v] for x in u]); cl = cloth(net, '#ff6a5a', .02); m = np.tile(np.repeat(np.arange(7), 6), len(cl.p) // 42 + 1)[:len(cl.p)]; dye(cl, '#fff0d0', (m % 2) * .95); cl.w[:] = .22 * ss(-1.6, -3.0, cl.p[:, 1]) + .05; cl.k[:] = .4; L.append(cl)
    for q in (c, d): L += [still_(pipe([q + V(0, 0, .06), (q[0], q[1] - .05, -.35)], .045, 5, 1, 'palewood')), still_(pipe([q, (q[0] * 1.3, q[1] - .75, .0)], .014, 3, 1, 'rope'))]
    L += [at(lantern(1.0), V(-.12, -1.82, 1.92)), at(ball((0, 0, 0), (.42, .30, .15), '#3a5ad0', 9, 5), (-.35, -2.35, .10), (0, 0, 20)), at(ball((0, 0, 0), (.30, .24, .13), '#ffb53a', 8, 5), (.38, -2.25, .10), (0, 0, -20))]; return fuse([L, drift([(-2.5, .3, .0, 1.1, 1.0, .5, 0), (2.7, .3, 0, 1.1, 1.0, .5, 0)], 90, .18)])
MAKE['ribs_a'] = ribs_a
# ---------------------------------------------------------------- what is left of the realm
def drum(r0, r1, h, seed, n=11, col=OLD): 
    s = loft(np.array([np.stack([np.cos(A) * r, np.sin(A) * r, np.full(n * 2, z)], 1) for A in [np.arange(n * 2) / (n * 2) * TAU] for r, z in ((np.where(np.arange(n * 2) % 2, r0 * .97, r0 * .90), 0), (np.where(np.arange(n * 2) % 2, r0, r0 * .92), .05), (np.where(np.arange(n * 2) % 2, r1, r1 * .92), h - .05), (np.where(np.arange(n * 2) % 2, r1 * .97, r1 * .90), h))]), col, (True, True)); s.normals(); k = np.zeros(len(s.p)); m = n * 8; k[:m] = np.arange(m) % 2; g = rng(seed); c = tone(C(col), g.uniform(.93, 1.05), 1, g.uniform(-7, 5)); s.c = mix(np.broadcast_to(tone(c, .80, 1.15, -14), s.p.shape), np.broadcast_to(tone(c, 1.08, .95, 4), s.p.shape), k); s.c[m:] = sunny(c, .5); return crisp(s, 50)
def band(r, h, z, col=LAPIS, gold=True): b = lapis(turn([(r, z), (r * 1.05, z + .03), (r * 1.05, z + h - .03), (r, z + h)], 14, col)); return [b] + ([gilt(turn([(r * 1.02, q - .035), (r * 1.10, q), (r * 1.02, q + .035)], 14, GOLD)) for q in (z, z + h)] if gold else [])
def suns(n, r, z, k=.16): return [gilt(at(sunny_(k), pol(i / n * 360, 0, r) + V(0, 0, z), R(0, 0, i / n * 360 + 90))) for i in range(n)]
def capital(r, z):      # a lotus that opens under the roof it no longer has
    c = turn([(r, z), (r * 1.02, z + .12), (r * 1.25, z + .45), (r * 1.75, z + .80), (r * 1.80, z + .88), (r * 1.2, z + .90)], 14, OLD); c.normals(); L = [c]; n = 9
    for i, (cc, tip, w, h, o) in enumerate(((LAPIS, '#6a98ff', .42, .82, 0), ('#f0604a', '#ffc07a', .32, .60, .5))):
        A = (np.arange(n) + o) / n * 360; P = np.array([pol(a, 0, r * 1.06) + V(0, 0, z + .08) for a in A]); D = np.array([pol(a, 50) for a in A]); N = np.array([pol(a, -38) for a in A]); k = kites(P + N * (.05 + .03 * i), D, N, w * r / .42, h, cc, tip, .62, .12, 0); L.append(k)
    a = at(blk(r * 3.3, r * 3.3, .30, (0, 0, z + 1.05), OLD, 3), (0, 0, 0)); L.append(a); L += [lapis(box((r * 3.36, r * 3.36, .10), .01, LAPIS, at_=(0, 0, z + 1.05)))]; return L
def plinth(w, seed=0, h=.42): return [blk(w * 1.25, w * 1.25, h + .7, (0, 0, h / 2 - .35), OLD, seed), blk(w, w, .26, (0, 0, h + .12), OLD, seed + 1, (0, 0, 2))]
def column_a(): r = .52; L = [plinth(1.55, 1), drum(r * 1.06, r, 2.0, 1), [at(q, (0, 0, .67)) for q in []]]; return fuse([plinth(1.55, 1), at(drum(r * 1.05, r, 1.75, 1), (0, 0, .66)), at(drum(r, r * .96, 1.7, 2), (.02, 0, 2.42), (0, 0, 5)), at(drum(r * .96, r * .92, 1.25, 3), (0, .01, 4.13), (0, 0, -4)), band(r * .90, .36, 5.38), suns(6, r * .97, 5.56), capital(r * .90, 5.76), drift([(.5, -.7, .0, 1.0, .7, .42, 20)], 60, .14)])
MAKE['ruin_column_a'] = column_a
def snap(s, z, dx=.4, dy=.2, seed=0, k=.12): g = rng(seed); t = z + s.p[:, 0] * dx + s.p[:, 1] * dy + g.normal(0, k, len(s.p)) * 0 + k * np.sin(np.arctan2(s.p[:, 1], s.p[:, 0]) * 3 + seed); s.p[:, 2] = np.minimum(s.p[:, 2], t); s.n = None; return crisp(s, 40)
def column_b():      # its other half lies in the sand and has flowers in it
    r = .52; t = snap(at(drum(r, r * .96, 1.8, 2), (.02, 0, 2.42), (0, 0, 5)), 3.75, .75, .3, 2); lie = at(drum(r * .95, r * .92, 1.3, 4), (1.55, -.75, .34), aim((.85, -.45, .10))); cp = at(fuse([capital(r * .90, 0)]), (-.60, -.95, .62), aim((-.95, -.22, .02))); return fuse([plinth(1.55, 2), at(drum(r * 1.05, r, 1.75, 1), (0, 0, .66)), t, lie, cp, drift([(1.5, -.9, -.05, 1.0, .75, .36, -25), (-1.45, -1.2, -.05, .9, .8, .30, 0), (.2, -.85, 0, .8, .5, .3, 0)], 130, .13), at(patch(DF(), 5, (.22, .34), .22, 3, '#6a9a4a', .03, 30), (2.05, -1.25, .1))])
MAKE['ruin_column_b'] = column_b
def column_c():      # two metres are left; a bird has the best seat
    r = .52; t = snap(at(drum(r * 1.05, r, 1.75, 1), (0, 0, .30)), 1.62, -.5, .2, 5); q = V(-.28, -.05, 1.80); return fuse([[at(p, (0, 0, -.38)) for p in plinth(1.55, 3)], t, at(drum(r * .98, r * .95, .95, 6), (1.35, -.35, .42), aim((.35, -1, .06))), at(drum(r * .92, r * .90, .7, 7), (-1.25, -.75, .10), (12, -10, 0)), at(bird(1.7, '#ff7a5a', '#fff0d0', '#4a3a72'), q - V(0, 0, .02), (0, 0, 25)), drift([(1.3, -.8, -.05, .95, .6, .34, 10), (-1.2, -.95, 0, .8, .6, .30, 0)], 100, .13), blades((.4, -.8, -.03), 7, .3, .05, TUFT, seed=6, spread=.35)])
MAKE['ruin_column_c'] = column_c
def wall(rows, w=5.0, d=.80, h=.62, seed=0, skip=(), z0=-.55, cols=(OLD, '#f4c48a', '#e8a468')):
    g = rng(seed); L = []; z = z0
    for j, (x0, x1) in enumerate(rows):
        x = x0
        while x < x1 - .25:
            ww = min(x1 - x, g.uniform(.95, 1.45)); ww = x1 - x if x1 - x - ww < .4 else ww; mid = x + ww / 2
            if (j, int(np.floor(mid))) not in skip: L.append(blk(ww - .03, d * g.uniform(.95, 1.05), h - .03, (mid, g.uniform(-.03, .03), z + h / 2), cols[g.randint(len(cols))], seed + len(L), (0, g.uniform(-.8, .8), g.uniform(-1.5, 1.5)), .06))
            x += ww
        z += h
    return L
def frieze(x0, x1, z, y=-.44, h=.46, n=3): L = [lapis(box((x1 - x0, .12, h), .02, LAPIS, (1, 1, 1), ((x0 + x1) / 2, y, z)), 3)] + [gilt(box((x1 - x0 + .02, .16, .07), .015, GOLD, at_=((x0 + x1) / 2, y, z + s * (h / 2 + .02)))) for s in (1, -1)]; return L + [gilt(at(sunny_(.18), (x, y - .08, z))) for x in np.linspace(x0 + .5, x1 - .5, n)]
def wall_a():      # still wears its blue
    b = wall([(-2.5, 2.5), (-2.5, 2.5), (-2.4, 2.45), (-2.5, 2.3), (-2.3, 1.2), (-2.35, .1), (-1.6, -.5)], seed=971); return fuse([b, frieze(-2.42, 1.6, 1.62, n=4), blk(1.0, .8, .6, (1.7, -1.1, .15), OLD, 9, (14, 20, 30)), blk(.7, .6, .5, (2.55, -.75, .10), '#e8a468', 10, (-10, 8, 60)), drift([(-1.3, -.75, .0, 1.5, .7, .55, 4), (1.9, -.95, -.05, 1.0, .6, .32, -8)], 120, .15), at(patch(DF(), 5, (.24, .38), .26, 5, '#6a9a4a', .03, 26), (.35, -.95, 0))])
MAKE['ruin_wall_a'] = wall_a
def wall_b():      # a window on nothing; somebody has filled the bowl with light again
    b = wall([(-2.5, 2.5), (-2.5, 2.5)], seed=981) + wall([(-2.5, -1.12), (-2.45, -1.15), (-2.5, -1.0)], seed=984, z0=.69) + wall([(1.12, 2.5), (1.15, 2.4), (1.0, 2.5)], seed=989, z0=.69) + wall([(-2.2, 2.3), (-2.3, 1.4)], seed=992, z0=2.55); n = 7; ar = []
    for i in range(n): a0, a1 = (math.pi * (i + k) / n for k in (.03, .97)); r0, r1 = .92, (1.30, 1.36)[i % 2] + (.10 if i == 3 else 0); q = slab([(math.cos(a0) * r1, math.sin(a0) * r1), (math.cos(a1) * r1, math.sin(a1) * r1), (math.cos(a1) * r0, math.sin(a1) * r0), (math.cos(a0) * r0, math.sin(a0) * r0)], (.94, 1.0)[i % 2], .035, tone(C('#ffd8a0'), 1 - .05 * (i % 3), 1, 0)); q.normals(); dye(q, '#b8607a', ss(.1, -.9, q.n[:, 2]) * .5); ar.append(at(q, (0, 0, 1.58)))
    sill = [blk(2.5, 1.0, .20, (0, -.05, .78), '#ffd8a0', 41), [lapis(box((.34, .94, .72), .03, LAPIS, at_=(x, 0, 1.24)), 5) for x in (-1.08, 1.08)]]; bw = gilt(turn([(.10, 0), (.16, .03), (.06, .10), (.10, .17), (.32, .30), (.36, .38), (.30, .38), (0, .28)], 10, GOLD), 40); fl = glow(fuse([horn([(0, 0, .28), (.03, 0, .5), (-.02, 0, .82)], .20, 6, '#ffd24a', 4), horn([(.10, -.05, .28), (.15, -.05, .55)], .11, 5, '#ff9a3a', 3), horn([(-.11, -.04, .28), (-.15, -.04, .60)], .10, 5, '#ff9a3a', 3)]), None, .04); fl.w[:] = np.clip((fl.p[:, 2] - .3) * .8, 0, .5); s = fuse([b, ar, sill]); lit_by(s, [(0, -.1, 1.35)], '#ffe07a', 1.0, .55, .7); return fuse([s, at(fuse([bw, fl]), (0, -.1, .88), (0, 0, 0), 1.05), drift([(1.4, -.8, .0, 1.4, .7, .52, -4), (-1.9, -.75, -.05, .9, .6, .36, 8)], 110, .15), blk(.8, .7, .5, (-1.5, -1.15, .10), OLD, 12, (12, -14, 20)), blades((-.6, -.75, -.03), 8, .36, .05, TUFT, seed=8, spread=.4)])
MAKE['ruin_wall_b'] = wall_b
def statue_a():      # a cat as high as a house. It has lost an ear, and one eye has gone out
    f = Field((-1.6, -2.4, .5), (1.6, 1.9, 6.3), .085)
    f.ell((0, .55, 1.75), (1.05, 1.10, 1.10), .1); f.limb((0, .30, 2.0), (0, -.30, 3.6), .95, .62, .3); f.ell((0, -.45, 3.05), (.72, .55, .75), .25); f.limb((0, -.30, 3.6), (0, -.55, 4.35), .56, .48, .25); f.ell((0, -.70, 4.75), (.78, .72, .64), .2); f.ell((0, -1.32, 4.55), (.36, .28, .25), .18)
    for x in (1, -1): f.limb((x * .48, -.60, 2.9), (x * .46, -.95, .95), .36, .27, .2); f.ell((x * .46, -1.22, .88), (.30, .46, .22), .12); f.ell((x * .98, .15, 1.45), (.50, .92, .82), .2); f.ell((x * .95, -.80, .88), (.34, .58, .22), .15)
    f.limb((-.52, -.52, 5.15), (-.66, -.40, 5.98), .36, .06, .12); f.limb((.50, -.52, 5.10), (.58, -.48, 5.42), .36, .27, .12); f.chain([(.6, 1.45, 1.0), (1.45, .9, .85), (1.55, -.3, .82), (1.15, -1.25, .84)], [.26, .25, .22, .17], .1); f.halve(2, .72, 1); f.smooth(1); b = f.mesh(1500); b.c = np.broadcast_to(C('#f4b87c'), b.p.shape).copy(); b.normals(); dye(b, '#b8607a', ss(.2, -.8, b.n[:, 2]) * .6); dye(b, '#ffe6b4', ss(.4, 1, b.n[:, 2]) * .6); ramp_ = ss(2.4, .8, b.p[:, 2]); dye(b, '#d8784f', ramp_ * .45); spots(b, '#d08a5a', 3, 1.6, .35, .1, .4)
    c = at(fuse([lapis(turn([(.62, -.14), (.70, -.11), (.72, .11), (.63, .14)], 16, LAPIS), 2), [gilt(turn([(.64, z - .05), (.75, z), (.64, z + .05)], 16, GOLD)) for z in (-.15, .15)]]), (0, -.38, 3.98), (18, 0, 0)); bell = at(fuse([gilt(ball((0, 0, 0), .20, GOLD, 9, 7))]), (0, -1.12, 3.68)); hit = onto(b); L = [b, c, bell]
    for x, a in ((.31, .05), (-.31, 1)): q = hit((x, -9, 4.86), (0, 1, 0)); M = facing(unit(q[1] + [0, 0, -.2])); e = ball((0, 0, 0), (.185, .05, .125), TURQ if a < 1 else '#4a58b0', 9, 5); L.append(at(glow(e, None, a) if a < 1 else e, q[0], M)); L.append(at(gilt(at(turn([(.17, -.03), (.215, .0), (.17, .03)], 12, GOLD), (0, 0, 0), (90, 0, 0), (1.05, 1, .70))), q[0], M))
    q = hit((0, -9, 4.63), (0, 1, 0)); L.append(at(ball((0, 0, 0), (.13, .06, .09), LAPIS, 7, 5), q[0])); ear = at(horn([(0, 0, 0), (.04, 0, .35), (.02, .02, .72)], .34, 6, '#f4b87c', 3, .12), (1.65, -2.15, .05), (35, 62, 0)); return fuse([L, ear, blk(3.3, 4.0, 1.5, (0, -.25, .02), OLD, 51), blk(2.9, 3.6, .22, (0, -.25, .84), '#ffd8a0', 52), lapis(box((3.36, 4.06, .20), .02, LAPIS, at_=(0, -.25, .48)), 3), [gilt(box((3.40, 4.10, .05), .01, GOLD, at_=(0, -.25, z))) for z in (.36, .60)], drift([(-1.1, -2.3, .0, 1.3, .7, .50, 0), (1.7, -2.1, -.05, .9, .7, .30, 0)], 100, .16)])
MAKE['ruin_statue_a'] = statue_a
def obelisk_a():      # leans a little; at night one can still read it
    sq = lambda r, z, b=.10: [(r, -r + b, z), (r, r - b, z), (r - b, r, z), (-r + b, r, z), (-r, r - b, z), (-r, -r + b, z), (-r + b, -r, z), (r - b, -r, z)]; b = loft(np.array([sq(.66, .55), sq(.63, 2.2), sq(.59, 4.2), sq(.545, 6.2), sq(.50, 7.7)]), OLD, (False, True)).facet(); b.normals(); ramp(b, [(.5, '#d8784f'), (3, '#f0a868'), (8, '#ffd08a')]); dye(b, '#b8607a', ss(.0, .9, b.n[:, 0]) * .25); tip = gilt(loft(np.array([sq(.54, 7.68), sq(.50, 7.82)]), GOLD, (True, V(0, 0, 9.0))).facet(), 20); bd = [lapis(loft(np.array([sq(r * 1.04, z), sq(r * 1.03, z + .34)]), LAPIS, (True, True)).facet(), 3) for r, z in ((.545, 6.55), (.64, 1.0))]; gd = [gilt(loft(np.array([sq(r, z), sq(r, z + .07)]), GOLD, (True, True)).facet(), 20) for r, z in ((.575, 6.48), (.575, 6.89), (.68, .94), (.68, 1.34))]; r = signs(b, [(0, 2.25), (0, 3.75), (0, 5.25)], (6, 7, 5), (1.05, .95, 1.0), '#5ff0ff', .06, deep=.03); lit_by(b, [(0, -.62, z) for z in (2.0, 2.8, 3.6, 4.4, 5.2)], '#ffe6a0', .5, .3, .8); s = at(fuse([b, tip, bd, gd, r]), (0, 0, 0), (1.5, 3.5, 0)); return fuse([s, blk(1.95, 1.95, 1.3, (0, 0, -.12), OLD, 61, (0, 1, 2)), blk(2.6, 2.6, .8, (0, 0, -.25), '#e8a468', 62), drift([(.7, -1.3, .0, 1.4, .75, .52, 10), (-1.2, -.9, 0, .9, .7, .40, 0)], 90, .16), blades((-.7, -1.5, -.03), 7, .36, .05, TUFT, seed=9, spread=.4)])
MAKE['obelisk_a'] = obelisk_a
def sarcophagus_a():      # the lid has been moved. From within
    O = oval(2.6, 1.10, 16, 3.4); K = lambda k, z, dy=0: np.stack([O[:, 0] * k, O[:, 1] * k + dy, np.full(len(O), z)], 1); b = crisp(loft(np.array([K(1.0, -.35), K(1.0, .12), K(.95, .18), K(.95, .82), K(1.0, .88), K(1.0, .98), K(.80, .98), K(.78, .55)]), OLD, (False, True)), 35); b.normals(); dye(b, SLIT, ss(.4, 1, b.n[:, 2]) * .5); inner = (np.abs(b.p[:, 0] / 1.3) ** 3.4 + np.abs(b.p[:, 1] / .55) ** 3.4) ** (1 / 3.4) < .84; dye(b, '#ffdc7a', inner * (b.p[:, 2] < .97)); b.a = np.where(inner & (b.p[:, 2] < .97), .10, 1.0); g = rng(5); L = [b, lapis(crisp(loft(np.array([K(.965, .36), K(.975, .39), K(.975, .64), K(.965, .67)]), LAPIS, (True, True)), 35), 4), [gilt(loft(np.array([K(.97, z - .03), K(.995, z), K(.97, z + .03)]), GOLD, (True, True))) for z in (.34, .69)]]; L += [gilt(at(sunny_(.12), (x, -.55, .515))) for x in (-.8, -.27, .27, .8)]
    L += [gilt(at(turn([(.055, -.01), (.06, 0), (.055, .012)], 7, GOLD), (g.uniform(.05, .98), g.uniform(-.30, .30), .74 + g.uniform(0, .08)), (g.uniform(-40, 40), g.uniform(-40, 40), 0))) for i in range(12)] + [glow(ball((.62, .02, .55), (.62, .40, .25), '#ffc83a', 11, 6, .12, 3), None, .35)] + [glow(at(ball((0, 0, 0), .075, c, 5, 4), p), None, .35) for c, p in (('#ff4f7a', (.72, -.14, .82)), ('#3f8fff', (.92, .10, .76)), ('#5fe89a', (.52, .15, .82)))]
    lid = crisp(loft(np.array([K(1.02, 0), K(1.05, .04), K(1.05, .13), K(.92, .24), K(.50, .34)]), '#f8c88c', (True, True)), 30); lid.normals(); dye(lid, SLIT, ss(.5, 1, lid.n[:, 2]) * .5); mk = [gilt(loft(np.array([K(.94, .225), K(.96, .25), K(.90, .26)]), GOLD, (True, True)))] + [lapis(at(ball((0, 0, 0), (.62, .17, .05), LAPIS, 12, 5), (-.10, 0, .335)))] + [gilt(at(sunny_(.25, .06), (.62, 0, .345), (-90, 0, 0)))]; L.append(at(fuse([lid, mk]), (-.78, -.16, 1.00), (-4, -4, 9))); s = fuse(L); return fuse([s, drift([(-1.1, -.55, .0, .9, .5, .34, 10), (1.3, .2, -.05, .6, .6, .28, 0)], 70, .12)])
MAKE['sarcophagus_a'] = sarcophagus_a
if __name__ == '__main__': run('goldsands', MAKE)
