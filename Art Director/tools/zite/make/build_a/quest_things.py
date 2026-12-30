"""The second lot of small things that quests let one pick up in the land (quest/..), each at most 400 triangles, seen at 3 to 12 m, each with a rim, a glint or a light the ground does not have.
python tools/zite/bl.py tools/zite/make/build_a/quest_things.py [names] [out=folder]      The first lot is in props.py; the words they answer to stand in the game's data/quests.json."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from props import shine
_done, _turn = done, turn
def turn(P, n=16, col='stone', bump=None, back=False):
    """as ever, but open at its start (which nobody sees) unless `back`"""
    q = _turn(P, n, col, bump=bump); f = q.p[q.f][..., 2]; k = (np.abs(f - P[0][1]) < 1e-9).all(1)
    if not back and not k.all(): q.f = q.f[~k]
    if P[-1][0] == 0: t = np.abs(q.p[:, 2] - P[-1][1]) < 1e-9; t &= np.hypot(q.p[:, 0], q.p[:, 1]) < 3e-4; q.p[t, :2] = 0      # the tip truly shut
    return q
BIG = {'truffle': (1.45, .74), 'blushcap': (1.25, .80), 'sleeping_acorn': (1.45, .58), 'runaway_barrel': (1.65, .80), 'storm_glass': (1.2, 1), 'stone_rose': (1.2, .85), 'dry_stone': (1.2, .85), 'boat_lamp': (1.35, .80), 'snowberry': (1.45, .85), 'lost_parcel': (1.3, .76), 'flat_stone': (1.25, .85), 'wreck_nails': (1.35, .80), 'abbey_candle': (1.75, .60), 'dragon_ember': (1.65, .80)}      # how large it stands in the grass, and the light of its own that everything on it has at the least (1 none)
def done(L, **k):
    """without the triangles of no size (the tips of what is turned) and those wholly in the ground"""
    L = flat(L)
    for s in L: P = s.p[s.f]; e = np.linalg.norm(P - np.roll(P, 1, 1), axis=2).min(1); s.f = s.f[(e > 2.6e-4) & (P[..., 2].max(1) > -.004)]
    n = sys._getframe(1).f_code.co_name; g, a = BIG[n]
    for s in L: s.p = s.p * g; s.a = np.minimum(s.a, a)
    k['reach'] = k.get('reach', .1) * g; return _done(L, **k)
def shut_eye(x, z, y, w=.05, r=.007): return pipe([(x - w / 2, y, z), (x, y - .006, z - w * .30), (x + w / 2, y, z)], r, 3, 2, 'ink', ends=(None, None))
def spark(r, r2, col, a=.05, n=4, both=False, bump=.006):
    """a flat star facing -y, its middle a little raised"""
    t = np.arange(2 * n) / (2 * n) * TAU + math.pi / 2; q = np.where(np.arange(2 * n) % 2 == 0, r, r2); p = np.concatenate([np.stack([np.cos(t) * q, 0 * t, np.sin(t) * q], 1), [[0, -bump, 0]], [[0, bump, 0]]]); k = 2 * n; f = [(i, (i + 1) % k, k) for i in range(k)] + ([((i + 1) % k, i, k + 1) for i in range(k)] if both else []); s = Skin.of(p, f).paint(C(col)); s.normals(); return glow(s, None, a)
def cheek(x, z, y, r=.018, col='#ff5a8a'): return glow(at(turn([(r, 0), (0, .003)], 5, col), (x, y, z), (90, 0, math.degrees(math.atan2(x, -y)))), None, .5)
@make('quest/truffle')
def truffle():
    s = crisp(rock((.40, .36, .34), 11, '#5a3440', 120, 14, .05, sink=.25, vox=.028), 30); dye(s, '#a06a5a', ss(.10, .24, s.p[:, 2]) * .6); c = turn([(.140, -.02), (.150, .0), (.135, .022), (.095, .024), (.05, .024), (0, .024)], 11, '#ffe6b4', back=True, bump=lambda A, z: .05 * np.sin(A * 3)); r = np.hypot(c.p[:, 0], c.p[:, 1]); dye(c, '#4a2a34', (r > .128) * 1.0); dye(c, '#b87048', (np.abs(r - .05) < .02) * .8); c.a = np.where(r < .128, .62, 1.0); w = [glow(lock([(x, .02, z), (x + .07 * k, .02, z + .10), (x - .02 * k, .02, z + .20), (x + .06 * k, .02, z + .30)], [.010, .020, .016, .003], [.004, .006, .005, .002], (0, -1, 0), '#ffcf7a', None, 5, 0, 3), None, .25) for x, z, k in ((-.07, .30, 1), (.08, .27, -1))]
    return done([s, at(c, (.03, -.20, .10), (68, 0, 8)), turn([(.27, -.05), (.20, .035), (0, .06)], 9, '#7a4a34')] + [at(leaf(.17, .10, c_, .3, .3, 3, None, .5, .2), (x, y, .04), aim_flat(a, 10)) for x, y, a, c_ in ((.16, -.10, 40, '#ff8a2a'), (-.17, -.10, 150, '#ffb83a'))] + w, reach=.1)
@make('quest/blushcap')
def blushcap():
    def cap(h, r, n, lean=0): s = turn([(r * .30, h * .58), (r * .92, h * .60), (r, h * .66), (r * .80, h * .86), (r * .42, h * .97), (0, h)], n, '#ff6aa8'); z = s.p[:, 2] / h; rr = np.hypot(s.p[:, 0], s.p[:, 1]) / r; dye(s, '#ffd0e0', ss(.80, 1.0, z)); dye(s, '#ffe8f0', (rr < .4) * (z < .7) * 1.0); s.a[:] = .50; st = turn([(r * .40, -.03), (r * .42, h * .16), (r * .30, h * .60)], max(5, n - 4), '#fff0e0'); return [st, s]
    d = [glow(at(turn([(k, 0), (0, .013)], 6, '#ffffff'), p, aim(unit(V(p[0], p[1], .16)))), None, .5) for k, p in ((.036, (-.10, -.13, .400)), (.028, (.09, -.15, .385)), (.032, (.13, .09, .400)), (.026, (-.13, .09, .395)), (.022, (.02, -.06, .468)))]
    y = -.092; F = [shut_eye(x, .165, y, .042, .006) for x in (-.036, .036)] + [cheek(x, .140, y + .010, .017) for x in (-.060, .060)]; return done(cap(.48, .23, 11) + put(cap(.24, .115, 8), (.24, -.07, 0), (0, 9, 0)) + put(cap(.15, .08, 6), (-.20, -.10, 0), (0, -9, 0)) + d + F + [tufts((0, 0, 0), 4, .13, .025, seed=2, spread=.2, seg=1)], reach=.1)
def zed(p, k, col='#b8ffdc'): return glow(at(fuse([bx((.10, .016, .020), (0, 0, .045), col), bx((.10, .016, .020), (0, 0, -.045), col), bx((.115, .016, .020), (0, 0, 0), col, (0, -42, 0))]), p, (0, 8, 0), k), None, .12)
@make('quest/sleeping_acorn')
def sleeping_acorn():
    n = turn([(0, -.05), (.10, .0), (.165, .10), (.168, .20), (.15, .25)], 10, '#e0964a'); dye(n, '#8a4a2a', ss(.10, -.02, n.p[:, 2]) * .8); c = turn([(.15, .22), (.205, .225), (.210, .27), (.15, .35), (.07, .385), (0, .39)], 10, '#8a6a3a', bump=lambda A, z: .05 * np.cos(np.round(A / TAU * 10) * math.pi)); dye(c, '#c8d05a', ss(.30, .23, c.p[:, 2]) * .45); y = -.158; F = [shut_eye(x, .155, y - .006, .062, .008) for x in (-.055, .055)] + [cheek(x, .120, y + .016, .020, '#ff7a6a') for x in (-.088, .088)]
    g = [stem([(0, 0, .37), (.01, 0, .45), (.05, 0, .50)], .020, '#7a5a34', .2)] + [glow(at(leaf(L_, L_ * .5, '#6af0a0', .3, .3, 3, '#d8ffc0', .5, .4), (.03, 0, .47), aim_flat(a, 24)), None, .35) for a, L_ in ((200, .17), (20, .13))]; return done(put([n, c] + F + g, (0, 0, .02), (-10, 7, 0)) + [zed((.21, -.04, .46), .8), zed((.31, -.04, .60), 1.15)] + [at(leaf(.20, .12, c_, .25, .3, 3, None, .5, .2), (0, 0, .02), aim_flat(a, 6)) for a, c_ in ((30, '#3fae6a'), (150, '#5ac87a'), (265, '#3fae6a'))], reach=.1)
@make('quest/runaway_barrel')
def runaway_barrel():
    P = [(.150, -.27), (.186, -.15), (.200, 0), (.186, .15), (.150, .27), (.126, .245)]; m = 10; b = crisp(turn(P, m, '#d88a44'), 40); a = np.round(np.arctan2(b.p[:, 1], b.p[:, 0]) / TAU * m).astype(int); dye(b, '#a8622e', (a % 2 == 0) * .45); L = [b, turn([(.130, .245), (0, .245)], 9, '#ffd8a0'), at(turn([(.150, 0), (0, .0)], 9, '#c8803e'), (0, 0, -.27), (180, 0, 0))] + [turn([(r0, z - .028), (r1, z + .028)], m, '#ffb43a') for z, r0, r1 in ((-.205, .178, .189), (-.085, .199, .204), (.085, .204, .199), (.205, .189, .178))]
    L += [ball((x, .035, .250), (.022, .030, .010), 'ink', 5, 3) for x in (-.050, .050)] + [lock([(-.070, -.020, .252), (0, -.066, .254), (.070, -.020, .252)], [.010, .030, .010], [.004, .006, .004], (0, 0, 1), '#7a1f2a', None, 3, 0, 4)]; M = [at(q, (0, 0, .185), R(0, 0, 0) @ R(90, 0, 0)) for q in L]
    return done(put(M, (0, .06, 0), (6, 0, 0)) + [at(glow(turn([(.24, .002), (.19, .016), (0, .018)], 11, '#ffb030', bump=lambda A, z: .16 * np.sin(A * 3 + 1)), None, .40), (.10, -.26, 0))] + [glow(ball(p, r, '#ffe08a', 4, 3), None, .3) for p, r in (((.05, -.30, .07), .024), ((.17, -.24, .11), .017))], reach=.06)
@make('quest/storm_glass')
def storm_glass():
    T = lambda P, r, m: glow(ramp(crisp(pipe(P, r, 5, m, '#a8e0ff', ends=(None, 'tip')), 30), [(0, '#4a8cff'), (.30, '#9ae0ff'), (.7, '#f4fdff')]), None, .28); L = [T([(.02, 0, -.03), (-.05, 0, .16), (.06, 0, .28), (-.03, 0, .44), (.05, 0, .70)], [.050, .052, .046, .034, .010], 8), T([(.05, 0, .27), (.15, -.02, .36), (.16, -.02, .50)], [.034, .028, .010], 4), T([(-.02, 0, .42), (-.12, .01, .48), (-.17, .01, .62)], [.030, .024, .008], 4), T([(-.04, 0, .14), (-.15, -.02, .20), (-.18, -.02, .32)], [.030, .024, .008], 4)]
    m = turn([(.26, -.04), (.17, .035), (.07, .07), (0, .075)], 11, '#ffd890', bump=lambda A, z: .10 * np.sin(A * 3)); dye(m, '#7ab0e8', ss(.10, .05, np.hypot(m.p[:, 0], m.p[:, 1])) * .8); sp = [glow(pipe([(x, -.03, z), (x + a, -.03, z + b), (x + a * .6, -.03, z + b * 2), (x + a * 1.9, -.03, z + b * 2.9)], .006, 3, 3, '#d8f4ff', ends=(None, None)), None, .05) for x, z, a, b in ((.20, .50, .05, .04), (-.20, .34, -.05, .035))]; return done(L + [m] + sp + [at(rock((.09, .07, .05), 4, '#e8b868', 24, 6, sink=.2, vox=.012), (.20, -.12, 0))], reach=.1)
def petal(L_, W, c0, c1, cup=.4, curl=.22):
    """a petal of stone standing on z 0, hollow toward +y: 16 triangles, a thin lens with its rim shut"""
    N = np.array([(u * w * W / 2, -cup * W * (1 - u * u) * k - curl * L_ * t * t, t * L_ - .10 * L_ * u * u * (t > .5)) for t, w, k in ((0, .40, .5), (.55, 1.0, 1), (1, .55, .7)) for u in (-1, 0, 1)]); P = np.concatenate([N + V(0, .008, 0) * (np.arange(9) == 4)[:, None], N - V(0, .008, 0) * (np.arange(9) == 4)[:, None]]); f = [q for r in (0, 3) for c in (0, 1) for o in (r + c,) for q in ((o, o + 3, o + 4), (o, o + 4, o + 1))]; f = f + [(a + 9, c + 9, b + 9) for a, b, c in f]; s = Skin.of(P, f).paint(C(c0)); s.normals(); t = np.clip(s.p[:, 2] / L_, 0, 1); dye(s, c1, ss(.5, 1, t)); s.a = 1 - .45 * ss(.6, 1, t); return s
@make('quest/stone_rose')
def stone_rose():
    L = []
    for n, r, l, w, lean, a0 in ((3, .015, .17, .12, 6, 0), (5, .045, .19, .17, 30, 20), (5, .085, .20, .21, 58, 50)): L += [at(at(petal(l, w, ('#d8605a', '#e0705a', '#c8584a')[i % 3], '#ffe0b8'), (0, 0, 0), (lean, 0, 0)), (math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, .10 - r * .5), (0, 0, a)) for i in range(n) for a in (a0 + i * 360 / n,)]
    return done(put(L, (0, 0, .03), (12, 0, 0), 1.25) + [glow(ball((0, -.03, .22), (.030, .030, .07), '#ffd06a', 5, 4), None, .15), rock((.40, .34, .16), 6, '#d88a5a', 50, 7, sink=.35, vox=.03)], reach=.08)
@make('quest/dry_stone')
def dry_stone():
    s = rock((.62, .50, .34), 14, '#f4c47a', 190, 9, .35, sink=.18, vox=.035); dye(s, '#c87848', ss(.10, -.02, s.p[:, 2]) * .7); dye(s, '#ffe8b0', ss(.17, .27, s.p[:, 2]) * .7); T = tree_of(s); hit = lambda x, y: (lambda h: None if h is None else np.array(h) + V(0, 0, .006))(T.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))[0]); c = V(-.03, -.02); L = [[hit(c[0] + math.cos(a) * .070, c[1] + math.sin(a) * .070) for a in np.linspace(0, TAU, 11)]] + [[hit(c[0] + math.cos(a) * r, c[1] + math.sin(a) * r) for r in (.105, .165)] for a in np.arange(8) / 8 * TAU]
    return done([s] + [glow(pipe(P, .011, 3, 10 if len(P) > 2 else 1, '#ff8a2a', ends=(None, None)), None, .18) for P in L if all(p is not None for p in P)] + [at(rock((.15, .13, .10), 5, '#ffd89a', 40, 7, sink=.2, vox=.018), (.30, -.18, 0))], reach=.12)
@make('quest/boat_lamp')
def boat_lamp():
    G = lambda s: metal(crisp(s, 40), 'verdigris') if 'verdigris' in METAL else crisp(s.paint(C('#3fae8a')), 40); B = lambda s: metal(s, 'gold'); f = G(turn([(.165, -.02), (.170, .03), (.125, .065), (.115, .10), (0, .10)], 9, '#3fae8a')); t = G(turn([(.120, .29), (.140, .30), (.095, .36), (.060, .37), (.066, .41), (0, .42)], 9, '#3fae8a')); g = turn([(.105, .10), (.122, .195), (.105, .29)], 9, '#ffe0a0'); g.a[:] = .40; dye(g, '#ffb84a', ss(.24, .10, g.p[:, 2]) * .7)
    return done(put([f, t, g] + [B(pipe([(math.cos(a) * .112, math.sin(a) * .112, .10), (math.cos(a) * .132, math.sin(a) * .132, .195), (math.cos(a) * .112, math.sin(a) * .112, .29)], .009, 3, 2, 'gold', ends=(None, None))) for a in np.arange(5) / 5 * TAU + .3] + [B(pipe([(-.07, 0, .39), (-.10, 0, .47), (0, 0, .54), (.10, 0, .47), (.07, 0, .39)], .010, 3, 6, 'gold', ends=(None, None)))] + [lock([(.10, -.07, .33), (.15, -.10, .24), (.13, -.12, .14), (.17, -.13, .03)], [.020, .026, .022, .004], [.006, .006, .006, .002], (.5, -1, 0), '#2a9a5a', '#a8e86a', 4, 0, 4)], (0, 0, .02), (-7, 9, 0)) + [at(rock((.13, .10, .08), 3, '#8a9ab8', 30, 6, sink=.3, vox=.016), (-.16, -.10, 0)), tufts([(.14, .08, 0), (-.10, .12, 0)], 5, .20, .022, ('#2a7a6a', '#9ae08a'), .4, 3, .05, 1)], reach=.1)
@make('quest/snowberry')
def snowberry():
    tw = [pipe(P, r, 3, m, '#8a5048', ends=(None, None)) for P, r, m in (([(-.02, 0, -.03), (.0, 0, .20), (.03, 0, .42)], [.020, .010], 3), ([(.0, 0, .16), (.11, -.02, .28)], [.012, .007], 2), ([(0, 0, .10), (-.12, -.02, .23)], [.012, .007], 2))]; g = rng(3); B = []
    for c, n, k in (((.03, -.01, .41), 5, .046), ((.13, -.03, .27), 4, .042), ((-.14, -.03, .22), 4, .042)): B += [ball(V(*c) + d * .052, k, '#f02a3e', 5, 3) for d in on_ball(n, 5, .15)]
    for b in B: z = b.p[:, 2]; dye(b, '#ff9a8a', ss(z.max() - .02, z.max(), z)); b.a[:] = .55
    lv = [at(leaf(l, l * .5, c, .25, .3, 2, '#a8f0e0', .5, .4), p, aim_flat(a, 22)) for p, a, l, c in (((.02, 0, .33), 30, .17, '#2a9a94'), ((.02, 0, .33), 165, .17, '#3ab0a4'), ((0, 0, .13), -40, .16, '#2a9a94'))]; sn = [turn([(.17, -.03), (.10, .045), (0, .06)], 8, '#f6faff'), turn([(.060, .452), (.040, .482), (0, .492)], 6, '#ffffff')]; sn[1].p[:, 0] += .03; return done(tw + B + lv + sn, reach=.08)
@make('quest/lost_parcel')
def lost_parcel():
    x, y, z = .23, .17, .17; b = crisp(box((x * 2, y * 2, z * 2), .018, '#f0b070'), 34); s = lambda size, p: bx(size, p, '#fff6e0'); e = .008; h = -.075; L = [b, s((.020, y * 2 + .02, .014), (0, 0, z + e)), s((.020, .014, z * 2 + .02), (0, -y - e, 0)), s((.020, .014, z * 2 + .02), (0, y + e, 0)), s((x * 2 + .03, .014, .020), (0, -y - e, h)), s((x * 2 + .03, .014, .020), (0, y + e, h)), s((.014, y * 2 + .02, .020), (x + e, 0, h)), s((.014, y * 2 + .02, .020), (-x - e, 0, h))]
    L += [pipe([(0, 0, z + .01), (k * .07, -.02, z + .07), (k * .13, .0, z + .035), (0, 0, z + .01)], .009, 3, 5, '#fff6e0', ends=(None, None)) for k in (1, -1)] + [glow(at(slab([(-.022, .07), (.022, .07), (.022, .0), (.058, .0), (0, -.065), (-.058, .0), (-.022, .0)], .008, .002, '#ff3a3a'), (-.125, -y - .004, .055), (0, 0, 0), 1.1), None, .35), glow(at(turn([(.034, 0), (.024, .012), (0, .014)], 7, '#ff3a4a'), (0, -y - .016, h), (90, 0, 0)), None, .5), glow(bx((.075, .008, .090), (.125, -y - .004, .055), '#6ae0ff'), None, .3), glow(bx((.075, .008, .090), (-.125, y + .004, .055), '#6ae0ff'), None, .3)]; L.append(at(L[-4], (0, 0, 0), (0, 0, 180)))
    return done(put(L, (0, 0, .165), (10, 13, 0)) + [turn([(.36, -.05), (.25, .025), (0, .05)], 9, '#f4f8ff', bump=lambda A, z: .10 * np.sin(A * 2 + 1))], reach=.12)
@make('quest/flat_stone')
def flat_stone():
    s = ball((0, 0, 0), (.25, .21, .045), '#5a7ad0', 16, 7, .05, 3); q = s.p; dye(s, '#a8c4ff', ss(.0, .04, q[:, 2]) * .6); r = np.hypot(q[:, 0], q[:, 1] * 1.19); k = np.abs(np.arange(len(q)) * 0 + r - .175) < .035; dye(s, '#e8f2ff', k * (q[:, 2] > 0) * .9); s.a = np.where(k & (q[:, 2] > 0), .60, .85); P = [at(rock((w, w * .8, h_), i, c, 34, 7, sink=.2, vox=w / 9), (x, y, 0)) for i, (w, h_, x, y, c) in enumerate(((.20, .17, .04, .13, '#8a94c8'), (.15, .10, -.17, .02, '#c0b8d8'), (.13, .08, .20, -.05, '#6a7ab8')))]
    return done([at(s, (.0, .0, .155), (30, -6, 0))] + P + [glow(ball((x, y, z), r_, '#c8f0ff', 5, 3), None, .2) for x, y, z, r_ in ((-.13, -.20, .10, .013), (.12, -.21, .13, .010), (.02, -.24, .07, .012))], reach=.1)
@make('quest/wreck_nails')
def wreck_nails():
    W = '#9a7a88'; B = [bx((.44, .022, .15), (0, -.14, .085), W), bx((.44, .022, .15), (0, .14, .085), W), bx((.022, .28, .17), (-.21, 0, .09), '#7a5a70'), bx((.022, .28, .17), (.21, 0, .09), '#7a5a70'), bx((.42, .28, .02), (0, 0, .10), '#3a2a48')]; N = []
    def nail(p, r, L_=.24, k=1.0): h = turn([(.031, -.006), (.024, .014), (0, .017)], 5, '#f0f6ff'); s = turn([(0, -L_), (.015, 0)], 4, '#c0d0ff'); q = fuse([h, s]); q.a[:] = .62; return at(q, p, r, k)
    N = [nail((-.10, -.03, .33), (-8, -14, 0), .26, 1.45), nail((.07, .02, .37), (4, 9, 20), .30, 1.45), nail((.0, .07, .26), (14, -5, 0)), nail((-.14, .06, .23), (20, -30, 0)), nail((.15, -.05, .25), (-14, 28, 0)), nail((.02, -.07, .21), (-34, 6, 0)), nail((.13, .08, .22), (30, 24, 0)), nail((.30, -.20, .025), (84, 40, 0), .24, 1.1)]; st = spark(.080, .013, '#ffffff', 0, both=True)
    return done(put(B + N, (0, 0, 0), (0, -4, 0)) + [at(st, (.055, -.04, .40)), lock([(.13, -.145, .17), (.15, -.175, .11), (.12, -.18, .05), (.15, -.20, .0)], [.022, .026, .022, .004], [.006, .006, .006, .002], (0, -1, 0), '#2a9a6a', '#b0f07a', 4, 0, 4)] + [at(turn([(.030, 0), (.014, .026), (0, .010)], 5, '#fff2e8'), p, (90, 0, 0), k) for p, k in (((-.13, -.150, .10), 1.0), ((-.08, -.150, .055), .7))], reach=.1)
@make('quest/abbey_candle')
def abbey_candle():
    d = metal(crisp(turn([(.12, -.02), (.18, .0), (.205, .05), (.15, .022), (.085, .035)], 11, 'silver'), 40), 'silver'); c = turn([(.078, .03), (.074, .20), (.070, .355), (.050, .375), (0, .362)], 8, '#fff4e0'); dye(c, '#d0b0e0', ss(.16, .03, c.p[:, 2]) * .6); c.a[:] = .80; dr = [pipe([(math.cos(a) * .066, math.sin(a) * .066, .366), (math.cos(a) * .078, math.sin(a) * .078, .33), (math.cos(a) * .080, math.sin(a) * .080, .33 - l)], [.013, .015, .020], 3, 2, '#fffaf0', ends=(None, 'round')) for a, l in ((-1.1, .07), (-2.3, .04), (.9, .09))]
    st = lambda a: at(spark(.058, .020, '#8a6aff', .06), (math.sin(a) * .080, -math.cos(a) * .080, .195), (0, 0, math.degrees(a))); w = pipe([(0, 0, .36), (.006, 0, .40), (.018, 0, .425)], .007, 3, 2, 'ink'); hn = metal(pipe([(.185, 0, .03), (.25, 0, .015), (.275, 0, .05), (.24, 0, .085), (.19, 0, .05)], .011, 3, 6, 'silver', ends=(None, None)), 'silver'); return done([d, c, w, hn] + dr + [st(a) for a in (0, 2.1, 4.2)], reach=.09)
@make('quest/dragon_ember')
def dragon_ember():
    k = V(.205, .175, .150); L = [glow(ball((0, 0, .13), k * .93, '#ff7a1a', 8, 5), None, .06)]; g = rng(5)
    for i, d in enumerate(on_ball(15, 6, .06)):
        if d[2] < -.80: continue
        r = .078 * g.uniform(.88, 1.12); q = crisp(turn([(r, -.012), (r * .80, .024), (0, .034)], 5, ('#4a2440', '#5c2c48', '#3a1c38')[i % 3], ), 25); q = at(q, (0, 0, 0), (0, 0, g.uniform(0, 72))); q.p[:, 2] -= (q.p[:, 0] ** 2 + q.p[:, 1] ** 2) * 1.6; L.append(at(q, d * k + V(0, 0, .13), aim(unit(d / k))))
    return done(L + [horn([(x, y, z), (x * 1.2, y * 1.1, z + .085)], .028, 4, '#7a3a50', 1) for x, y, z in ((-.07, .0, .265), (.06, .02, .275))] + [turn([(.27, .0), (.18, .018), (0, .02)], 8, '#5a3a4a')] + [glow(ball(p, r, '#ffb03a', 4, 3), None, .05) for p, r in (((.22, -.12, .06), .020), ((-.19, -.16, .05), .015), ((.05, -.06, .42), .012))], reach=.06, low=.2)
if __name__ == '__main__': run('props')
