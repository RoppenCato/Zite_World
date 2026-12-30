"""sand_spirit, Goldsands: a whirl of glowing sand that has put on a king's golden mask; two great hands go with it, and all it has swept up: a parasol, and a lizard riding round and round on somebody's sandal.   sand_spirit.py out.glb
its tail ends at z 0; the game lifts it a little more"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dune import *
OUT = args()[0]
SA0, SA1, SA2, SA3, HOT, PL, GO, TU, CO = '#8a2560', '#e8483c', '#ff9a34', '#ffd05c', '#fff0a8', '#4a1868', '#ffc83a', '#58f0ff', '#ff5a4a'
CZ = [.02, .34, .70, 1.06, 1.38]; r = Rig({'root': (None, (0, 0, 0)), **{'c%d' % i: ('c%d' % (i - 1) if i else 'root', (0, 0, z), (0, 0, z + .3), .15) for i, z in enumerate(CZ)}})
MZ = 1.80; r.bone('neck', 'c4', (0, 0, 1.52), (0, 0, 1.70), .1); r.bone('mask', 'neck', (0, -.12, MZ), (0, -.12, MZ + .2), .15); r.bone('jaw', 'mask', (0, -.16, MZ - .085), (0, -.30, MZ - .15), .05); r.bone('crest', 'neck', (0, .08, 1.92), (0, .16, 2.12), .1); r.bone('crest2', 'crest', (0, .16, 2.12), (0, .30, 2.24), .06)
LAY = [(.10, .060, .085, 0), (.27, .105, .120, 0), (.47, .165, .150, 1), (.70, .240, .175, 1), (.95, .330, .195, 2), (1.19, .405, .200, 3), (1.40, .380, .170, 4), (1.56, .235, .120, 4)]      # height, how wide, how broad its bands, which part of the spine carries it
for i, (z, *_, c) in enumerate(LAY): r.bone('s%d' % i, 'c%d' % c, (0, 0, z), (0, 0, z + .1), .1)
for n, z, c in (('o1', 1.02, 2), ('o2', .62, 1)): r.bone(n, 'c%d' % c, (0, 0, z), (0, 0, z + .1), .1)
OR = V(0, -.60, 1.02); r.bone('shoe', 'o1', OR, OR + V(.1, 0, 0), .05); r.bone('liz', 'shoe', OR + V(0, 0, .04), OR + V(0, 0, .12), .03); r.bone('lizt', 'liz', OR + V(-.05, 0, .055), OR + V(-.15, 0, .07), .02); OP = V(0, .50, .62); r.bone('para', 'o2', OP, OP + V(0, .1, .1), .05)
HO = V(.64, -.26, 1.20); HK = 1.36; HQ = lambda *q: HO + V(*q) * HK; r.pair('hand', 'c4', HO, HQ(.02, -.14, .0), .08); r.pair('fing', 'hand', HQ(.0, -.115, .0), HQ(0, -.25, -.02), .05); r.pair('thumb', 'hand', HQ(-.062, -.045, -.005), HQ(-.13, -.12, -.01), .03); r.pair('arm', 'hand', HQ(0, .055, 0), HQ(-.10, .25, .02), .05)
[spot(r, 'hand_' + q, 'hand' + s, HQ(0, -.09, -.05) * [x, 1, 1]) for q, s, x in (('r', 'R', -1), ('l', 'L', 1))]; spot(r, 'chest', 'c3', (0, -.30, 1.25)); parts = []; SW = ['s%d' % i for i in range(8)]
# ---- the whirl: a dark heart, and bands of sand round it, each on a height that turns of itself
prof = [(0, 0), (.022, .03), (.044, .12), (.080, .28), (.130, .47), (.195, .70), (.275, .95), (.335, 1.18), (.305, 1.38), (.190, 1.55), (.120, 1.66), (0, 1.72)]
co = turn(prof, 14, SA0, bump=lambda a, z: .10 * np.sin(a * 3 + z * 12.8)); co = subdivide(co, 1) if len(co.f) < 200 else co; q = co.p; an = np.arctan2(q[:, 1], q[:, 0]); sp = .5 + .5 * np.sin(an * 3 + q[:, 2] / 1.72 * 22); dye(co, SA1, ss(.45, .95, sp)); glow(co, '#ff9a4a', .30, ss(.72, .98, sp)); dye(co, PL, ss(1.45, 1.6, q[:, 2])); parts.append((co, r.weigh(co, ['c%d' % i for i in range(5)], .06)))
g = rng(4)
def swoosh(z, rr, w, a0, span, rise, k, thick=.030, seg=11, hot=1.0):
    col, tip = ((SA2, SA3), (SA1, SA2), ('#ffb63c', '#ffe07a'), ('#c8386a', SA1))[(k * 7 + k // 5) % 4]
    # a band: thick where it begins, thrown out and thin where it ends
    T = np.linspace(0, 1, 9); R_ = [rr * (1 + .10 * t + .42 * t ** 4) for t in T]; P = [V(math.cos(a0 + span * t) * q, math.sin(a0 + span * t) * q, z + rise * (t - .45)) for t, q in zip(T, R_)]; W = [w * (math.sin(math.pi * min(1, (.10 + t * .90)) ** .62) ** .85) + .003 for t in T]; s = lock(P, W, [thick * (.25 + math.sin(math.pi * min(1, .08 + .92 * t) ** .7)) for t in T], lambda p: p * [1, 1, 0], col, tip, seg, .22, 6); q = s.p; c_ = np.array([spline(np.array(P), t) for t in np.linspace(0, 1, 41)]); j = ((q[:, None] - c_[None]) ** 2).sum(2).argmin(1); h = (q[:, 2] - c_[j, 2]) / (np.interp(j / 40, T, W) + 1e-3)
    m_ = float(np.abs(h).max()); h = h / m_; dye(s, SA1 if k % 4 else SA0, ss(.10, -.55, h) * .9); dye(s, SA0, ss(-.40, -.95, h) * .8); glow(s, HOT, .06, ss(.62, .92, h) * hot); return s
for i, (z, rr, w, c) in enumerate(LAY):
    n = 2 if i < 3 else 3
    for j in range(n + (i > 1)): N_ = n + (i > 1); parts.append((swoosh(z + (.030 * (-1) ** j if i > 1 else 0), rr * (1.03 + .07 * (j % 2)), w * (.72, .56, .64, .50)[j % 4], j / N_ * TAU + i * 1.1, TAU / N_ * 1.45, w * .85, i * 5 + j, .012 + .045 * rr, 7 if i < 2 else 9), 's%d' % i))
    for j in range(2 if i < 3 else 4): a = g.uniform(0, TAU); R_ = rr * g.uniform(1.25, 1.6) + .03; b_ = ball((math.cos(a) * R_, math.sin(a) * R_, z + g.uniform(-.1, .1)), g.uniform(.010, .022), HOT if j % 2 else SA3, 5, 4); b_.a[:] = .12 if j % 2 else .5; parts.append((b_, 's%d' % i))
# ---- the hood of sand behind the mask, blown up into a crest
f = Field(V(-.32, -.26, 1.50), V(.32, .50, 2.44), .0145); f.ell(V(0, .03, MZ + .02), (.180, .165, .220)); f.chain([V(0, .04, 1.92), V(0, .10, 2.10), V(0, .20, 2.22), V(0, .33, 2.24), V(0, .40, 2.17)], [.140, .110, .075, .042, .012], .05); [f.chain([V(.10 * x, .05, 1.86), V(.20 * x, .12, 2.00), V(.25 * x, .22, 2.06), V(.24 * x, .32, 2.02)], [.090, .060, .034, .010], .05) for x in (1, -1)]
cr = blob(f, 700, SA2, 1); q = cr.p; dye(cr, SA1, ss(1.95, 1.62, q[:, 2])); dye(cr, PL, ss(.0, -.06, q[:, 1]) * ss(2.02, 1.96, q[:, 2])); glow(cr, HOT, .12, ss(.60, .95, np.sin(q[:, 2] * 26 + q[:, 1] * 20 + np.abs(q[:, 0]) * 14)) * ss(.02, .10, q[:, 1]) * .8); W = r.share(cr, {'neck': ss(2.05, 1.92, q[:, 2]) + 1e-6, 'crest': ss(1.92, 2.05, q[:, 2]) * ss(.30, .20, q[:, 1]), 'crest2': ss(2.0, 2.1, q[:, 2]) * ss(.18, .30, q[:, 1])}); parts.append((cr, W))
lt = ball(V(0, -.125, MZ - .06), (.100, .060, .125), TU, 9, 7); lt.a[:] = .06; dye(lt, HOT, ss(-.06, -.125, lt.p[:, 1] + .06) * .5); parts.append((lt, 'mask'))
# ---- the mask of gold
MC = V(0, -.115, MZ); FW, FH_ = .185, .245
def face(u, v, d=0.0):
    w = FW * (1 - .40 * max(0, -v) ** 2.0 - .10 * max(0, v) ** 2); a = u * 1.05; g_ = lambda x, c, s_: math.exp(-((x - c) / s_) ** 2); dep = .125 * (1 - .10 * abs(v) ** 2)
    h = .050 * g_(u, 0, .13) * ss(.34, -.02, v) * ss(-.24, -.10, v) + .012 * g_(u, 0, .10) * ss(.5, .3, v) * ss(-.0, .2, v)      # the nose
    h += .018 * g_(abs(u), .42, .22) * g_(v, .40 - .10 * (abs(u) - .4), .09) - .022 * g_(abs(u), .40, .20) * g_(v, .19, .11) + .014 * g_(abs(u), .52, .22) * g_(v, -.12, .20)      # brow, eye, cheek
    h += .020 * g_(u, 0, .20) * g_(v, -.375, .045) + .022 * g_(u, 0, .16) * g_(v, -.50, .05) + .020 * g_(u, 0, .22) * g_(v, -.82, .16)      # lips, chin
    return MC + V(math.sin(a) * w * 1.12, -math.cos(a) * dep - h - d + .03 * max(0, -v) ** 2 * 0, v * FH_)
U_ = np.linspace(-1, 1, 19); up_ = cloth(np.array([[face(u, v) for u in U_] for v in np.linspace(.95, -.425, 17)]), 'gold', .016); lo_ = cloth(np.array([[face(u, v) for u in U_[2:-2]] for v in np.linspace(-.440, -1.0, 8)]), 'gold', .016)
for k, b in ((up_, 'mask'), (lo_, 'jaw')):
    metal(k, 'gold'); q = k.p - MC; u_, v_ = q[:, 0] / FW, q[:, 2] / FH_; au = np.abs(u_); dye(k, '#ffe28a', ss(.5, 1, k.normals()[:, 2]) * .3); dye(k, CO, ss(.20, .13, au + .5 * np.maximum(0, -(v_ + .36))) * np.where(b == 'mask', ss(-.31, -.345, v_), ss(-.56, -.53, v_)) * ss(.0, -.02, q[:, 1])); dye(k, '#ff9a5a', np.exp(-(((au - .55) / .18) ** 2 + ((v_ + .12) / .13) ** 2)) * .55); parts.append((k, b))
def on(k, b, s_, u, v, d=.004, **kw): p0 = face(u, v); x = sign_on(k, s_, p0 + V(0, -.02, 0), unit(V(math.sin(u) * .55, -1, 0)), lift=d, **kw); parts.append((x, b)) if x is not None else print('   a sign fell off', u, v)
for x in (1, -1):
    al = lambda k_: [(-.052 * k_, -.006 * x * k_), (-.026 * k_, .019 * k_), (.0, .024 * k_), (.028 * k_, .017 * k_), (.056 * k_, .004 * x * k_), (.026 * k_, -.018 * k_), (0, -.022 * k_), (-.026 * k_, -.017 * k_)]
    on(up_, 'mask', fan_(al(1.32), LAP0, 1.0, 1), .41 * x, .17, .004); on(up_, 'mask', fan_(al(.98), TU, .03, 1), .41 * x, .17, .008); on(up_, 'mask', stroke([(-.085 * x, .022 - .040), (-.03 * x, .004), (.03 * x, .010), (.090 * x, .006)], [.012, .024, .022, .004], LAPIS, 1.0, 9), .43 * x, .43, .005)
    on(up_, 'mask', stroke([(0, .02), (.026 * x, .004), (.064 * x, -.004), (.080 * x, .014), (.066 * x, .022)], [.014, .012, .010, .008, .004], LAP0, 1.0, 9), .70 * x, .13, .005)
on(up_, 'mask', stroke([(0, .05), (.012, .028), (-.006, .008), (.012, -.018), (.002, -.050), (.020, -.080)], [.002, .010, .012, .012, .008, .002], HOT, .02, 12), .72, -.18, .005); on(up_, 'mask', stroke([(0, 0), (-.026, -.012), (-.040, -.034)], [.008, .007, .002], HOT, .02, 5), .70, -.17, .0055); on(up_, 'mask', stroke([(0, .035), (-.014, .012), (.0, -.014), (-.010, -.036)], [.002, .009, .009, .002], HOT, .02, 8), -.42, .70, .005)
on(lo_, 'jaw', stroke([(0, .036), (0, -.022)], [.040, .026], LAPIS, 1.0, 4), 0, -.80, .004); on(lo_, 'jaw', stroke([(-.02, .012), (.02, .012)], [.006, .006], GO, .6, 2), 0, -.80, .007); on(lo_, 'jaw', stroke([(-.016, -.004), (.016, -.004)], [.006, .006], GO, .6, 2), 0, -.80, .007)
bd = [face(u, .93, .012) for u in np.linspace(-1.12, 1.12, 11)]; bn_ = lock(bd, [.058] * 11, [.022] * 11, lambda p: (p - V(0, .02, 0)) * [1, 1, 0], LAPIS, None, 18, .1, 6); q = bn_.p; dye(bn_, GO, ss(.018, .024, np.abs(q[:, 2] - MC[2] - .93 * FH_))); dye(bn_, CO, ss(.3, .6, np.cos(q[:, 0] * 95)) * ss(.016, .010, np.abs(q[:, 2] - MC[2] - .93 * FH_))); parts.append((bn_, 'mask'))
for i, a in enumerate((-64, -39, -14, 14, 39, 64)):
    L_ = (.20, .25, .29, .29, .25, .12)[i]; bz = metal(slab([(-.026, 0), (.026, 0), (.036, L_ * .62), (0, L_)] if i != 5 else [(-.026, 0), (.026, 0), (.031, .085), (.006, .070), (-.010, .115), (-.032, .080)], .018, .005, GO), 'gold'); base = face(.0, .93) + V(math.sin(math.radians(a)) * .165, .050 - .055 * math.cos(math.radians(a)), .012 + .045 * math.cos(math.radians(a))); parts.append((at(bz, base, R(-8, a, 0)), 'mask'))
    if i != 5: gm = ball((0, -.012, L_ * .50), (.013, .008, .026), LAPIS if i % 2 else TURQ, 6, 5); gm.a[:] = .55; parts.append((at(gm, base, R(-8, a, 0)), 'mask'))
for x in (1, -1):
    e_ = face(1.0 * x, .05) + V(.012 * x, .03, 0); parts.append((metal(at(turn([(0, -.016), (.040, -.014), (.050, 0), (.040, .014), (0, .016)], 11, GO), e_, aim((x, -.35, 0))), 'gold'), 'mask')); jw = ball(e_ + V(.018 * x, -.006, 0), (.012, .022, .022), LAPIS, 7, 5); jw.a[:] = .6; parts.append((jw, 'mask'))
    for i in range(3): parts.append((ball(e_ + V(.004 * x, -.004, -.068 - .040 * i), (.015, .015, .020), (TURQ, CO, GO)[i], 6, 5), 'mask'))
    if x > 0: parts.append((horn([e_ + V(.004, -.004, -.165), e_ + V(.004, -.004, -.21), e_ + V(.004, -.004, -.25)], .018, 6, LAPIS, 2), 'mask'))
# ---- the hands
for x, s_ in ((1, 'L'), (-1, 'R')):
    n0 = len(parts); O_ = HO * [x, 1, 1]; Q = lambda a, b, c: O_ + V(a * x, b, c); f = Field(O_ - V(.22, .36, .12), O_ + V(.22, .16, .12), .0095); f.ell(Q(0, -.060, 0), (.074, .080, .042)); f.limb(Q(0, .02, 0), Q(0, .05, 0), .044, .040, .03); Fg = []
    for i, (a, l) in enumerate(((-.052, .125), (-.018, .150), (.018, .145), (.052, .115))): f.chain([Q(a, -.110, .002), Q(a * 1.25, -.110 - l * .55, .006), Q(a * 1.35, -.110 - l, -.018)], [.024, .023, .012], .012)
    f.chain([Q(-.050, -.040, -.004), Q(-.105, -.085, -.004), Q(-.120, -.145, -.014)], [.028, .025, .012], .02); hn = blob(f, 620, SA2, 1); q = (hn.p - O_) * [x, 1, 1]; dye(hn, SA3, ss(-.10, -.24, q[:, 1])); glow(hn, HOT, .15, ss(-.20, -.27, q[:, 1])); dye(hn, SA1, ss(.0, -.03, q[:, 2]) * .7); dye(hn, SA1, ss(.5, .9, np.sin(q[:, 1] * 130 + q[:, 0] * 50)) * .35); th = ss(-.050, -.075, q[:, 0]) * ss(-.175, -.150, q[:, 1]); fi = ss(-.100, -.135, q[:, 1]) * (1 - th); parts.append((hn, r.share(hn, {'hand' + s_: (1 - th) * (1 - fi), 'thumb' + s_: th, 'fing' + s_: fi})))
    br = metal(at(turn([(.044, -.040), (.062, -.034), (.068, -.012), (.060, 0), (.068, .012), (.062, .034), (.044, .040)], 14, GO), Q(0, .058, 0), aim((0, 1, 0))), 'gold'); parts.append((br, 'hand' + s_)); [parts.append((ball(Q(math.sin(a) * .066, .058, math.cos(a) * .066), .015, LAPIS if i % 2 else TURQ, 6, 5), 'hand' + s_)) for i, a in enumerate(np.linspace(-1.6, 1.6, 5))]
    for j, (dx, dz, l, w) in enumerate(((0, 0, .34, .078), (.030, .022, .24, .050), (-.026, -.020, .26, .050))): wp = lock([Q(dx * .4, .085, dz * .4), Q(dx * 1.4 - .01, .085 + l * .35, dz + .015), Q(dx * 1.8 - .07, .085 + l * .75, dz + .020), Q(dx * 1.5 - .16, .085 + l, dz + .055)], [w, w * .95, w * .55, .006], [w * .8, w * .7, w * .4, .004], (0, 0, 1), SA2, SA1, 8, .15, 6); glow(wp, HOT, .14, ss(.35, .75, wp.normals()[:, 2]) * .5); parts.append((wp, 'arm' + s_))
    for k, _ in parts[n0:]: k.p = O_ + (k.p - O_) * HK
# ---- what it has swept up
sh = [at(slab([(-.115, -.032), (-.05, -.036), (.05, -.046), (.105, -.030), (.120, .004), (.100, .034), (.04, .044), (-.05, .034), (-.115, .028), (-.130, 0)], .022, .004, '#b8683a'), (0, 0, 0), (90, 0, 0)), pipe([(.0, .044, .008), (.030, .022, .036), (.052, 0, .044), (.030, -.026, .036), (0, -.046, .008)], .009, 5, 8, CO), pipe([(.052, 0, .044), (.078, 0, .030), (.090, 0, .008)], .008, 5, 5, CO), ball((.052, 0, .050), .014, GO, 7, 5)]; parts.append((at(fuse(sh), OR), 'shoe'))
LB = OR + V(-.035, 0, .034); f = Field(LB + V(-.09, -.07, -.03), LB + V(.13, .07, .09), .0058); f.chain([LB + V(-.050, 0, .010), LB + V(-.010, 0, .018), LB + V(.035, 0, .036)], [.020, .025, .020], .015); f.ell(LB + V(.066, 0, .052), (.034, .028, .022), .012); f.ell(LB + V(.092, 0, .046), (.018, .021, .013), .010); lz = blob(f, 300, '#38d8a8'); q = lz.p - LB; dye(lz, '#fff0a0', ss(.012, .0, q[:, 2] - .4 * np.maximum(0, q[:, 0]))); spots(lz, '#ffd23a', 3, 60, .6); parts.append((lz, 'liz')); tl = pipe([LB + V(-.055, 0, .010), LB + V(-.095, .010, .012), LB + V(-.130, .004, .030), LB + V(-.135, -.012, .052), LB + V(-.115, -.014, .058)], [.015, .012, .009, .006, .003], 6, 10, '#38d8a8'); parts.append((tl, 'lizt'))
for x in (1, -1): parts.append((gem_eye(LB + V(.070, .022 * x, .070), .0155, V(.5, .75 * x, .25), '#fff8e0', '#2a8a7a', .3), 'liz')); parts.append((ball(LB + V(.079, .034 * x, .074), .0060, '#2a1040', 5, 4), 'liz')); [parts.append((pipe([LB + V(a, .016 * x, .014), LB + V(a + .016, .040 * x, .012), LB + V(a + .010, .046 * x, -.016)], [.008, .007, .006], 5, 5, '#2ab890'), 'liz')) for a in (-.036, .026)]
pa = []; NR = 8
for i in range(NR):
    a0, a1 = i / NR * TAU, (i + 1) / NR * TAU; am = (a0 + a1) / 2; net = [[V(math.cos(lerp(a0, a1, s)) * rr * (1 - .10 * 4 * s * (1 - s) * (rr > .17)), math.sin(lerp(a0, a1, s)) * rr * (1 - .10 * 4 * s * (1 - s) * (rr > .17)), .10 - 2.1 * rr * rr) for s in (0, .5, 1)] for rr in (.004, .09, .19)]; pa.append(cloth(np.array(net), ('#fff0d6', CO)[i % 2], .006, '#c93a56'))
pa += [pipe([(0, 0, .13), (0, 0, -.20)], .007, 5, 2, 'darkwood'), pipe([(0, 0, -.19), (.0, .0, -.225), (.022, 0, -.235), (.034, 0, -.215)], .008, 5, 7, GO), ball((0, 0, .125), .014, GO, 6, 5)]; parts.append((at(fuse(pa), OP, (-62, 0, 24)), 'para'))
for k, b in parts:
    if isinstance(b, str) and b in ('mask', 'jaw'): k.p = MC + (k.p - MC) * 1.16 + V(0, -.012, .015)
tot = sum(len(k.f) for k, _ in parts); print('   parts by size', sorted([(len(k.f), i) for i, (k, _) in enumerate(parts)], reverse=True)[:12], tot, len(parts)); r._parts = parts; _one = __import__('rig')._one; _one(r, parts, reach=.10)
# ================================================================ movements
TURNS = [4, 4, 3, 3, 2, 2, 2, 3]
def whirl(u, p, n=1.0, k=1.0, bend=(0, 0), sway=1.0):
    """every height turns of itself, whole turns a round (n: how many times the usual); bend: how the spine leans (forward, aside)"""
    for i, t in enumerate(TURNS): p.rot('s%d' % i, 3 * S_(u, i * .13) * k, -360 * u * max(1, round(t * n)), 0); p.move('s%d' % i, 0, 0, .012 * k * S_(u * 2, i * .17))
    for i in range(1, 5): p.rot('c%d' % i, bend[0] / 4 + 2.2 * sway * S_(u, .25 - i * .12), 0, bend[1] / 4 + 3.0 * sway * S_(u, -i * .13))
    p.rot('o1', 0, -360 * u * max(1, round(n)), 5 * S_(u)); p.rot('o2', 0, -360 * u * max(1, round(n * 1.4)), 0); p.rot('shoe', 14 * S_(u * 2), 0, 12 * S_(u * 2, .3)); p.move('shoe', 0, 0, .05 * S_(u * 2)); p.rot('para', 12 * S_(u * 2, .2), 0, 16 * S_(u)); p.rot('lizt', 0, 30 * S_(u * 4)); p.rot('liz', -6 + 6 * S_(u * 2, .4)); p.rot('crest', 5 * S_(u * 2)); p.rot('crest2', 10 * S_(u * 2, -.15), 8 * S_(u, .3))
def hands(p, u, L=None, Rr=None, fl=(0, 0), th=0.0, drift=1.0):
    """each hand: (x outward, y, z from where it was made, pitch, yaw to the inside, roll outward); fl: how far the fingers are shut"""
    for s, h, f_ in (('L', L or (0,) * 6, fl[0]), ('R', Rr or (0,) * 6, fl[1])): x = 1 if s == 'L' else -1; p.move('hand' + s, x * h[0], h[1], h[2] + .025 * drift * S_(u, .25 if s == 'L' else .60)); p.rot('hand' + s, h[3] + 4 * drift * S_(u, .1), -x * h[4], x * h[5]); p.rot('fing' + s, f_ + 5 * drift * S_(u, .4)); p.rot('thumb' + s, th * .4, -x * th); p.rot('arm' + s, 6 * S_(u * 2, .2), x * 8 * S_(u * 2))
REST = (.02, .02, -.02, 6, 12, -18)
def head(p, u, pitch=0, yaw=0, roll=0, jaw=0.0, z=0.0, y=0.0): p.rot('mask', pitch + 3 * S_(u, .2), yaw, roll + 3 * S_(u)); p.move('mask', 0, y, z + .012 * S_(u * 2, .1)); p.rot('jaw', jaw); p.move('jaw', 0, 0, -.0016 * jaw)
def idle(u, p):
    whirl(u, p, 1.0); hands(p, u, REST, REST, (8, 8), 6); a = key(u, (0, 0), (.45, 0), (.56, 1), (.76, 1), (.88, 0), (1, 0)); head(p, u, 6 * a, 5 * S_(u), 22 * a, 3 * a)
def go(n, lean, back, w):
    def f(u, p):
        p.move('c0', 0, back, .0); whirl(u, p, n, 1.4, (lean, 0), 1.2); B = (.03, back * .9 + .16, -.16, -24, -10, -26); hands(p, u, B, B, (22, 22), 10); head(p, u, -lean * .75, 4 * S_(u), 0, w); p.rot('crest', 14 + lean * .5); p.rot('crest2', 10)
    return f
def lunge(u, a, b, c): return key(u, (0, 0), (a, -1), (a + .06, -1), (b, 1), (c, 1), (1, 0))
def slap(u, p):      # the right hand is drawn up behind the mask and comes down flat
    w = key(u, (0, 0), (.30, 1), (.38, 1), (.46, 0), (1, 0)); t = key(u, (0, 0), (.38, 0), (.46, 1), (.62, 1), (1, 0)); whirl(u, p, .6, 1.5, (-10 * w + 24 * t, 8 * w - 10 * t), .6); p.rot('c4', 0, -26 * w + 30 * t); m_ = lambda A, B, C: tuple(np.array(A) * (1 - w - t) + np.array(B) * w + np.array(C) * t)
    hands(p, u, m_(REST, (.05, .10, -.05, 0, 0, -10), (.10, .25, -.05, 20, -10, -20)), m_(REST, (-.02, .34, .62, -70, 0, 10), (-.34, -.62, -.34, 36, 16, 0)), (10 + 10 * t, -16 * w + 14 * t), 6); head(p, u, 6 * w - 8 * t, 16 * w - 16 * t, 0, 14 * t)
def clap(u, p):      # both hands go far out and meet before the mask, with somebody in between
    w = key(u, (0, 0), (.32, 1), (.40, 1), (.47, 0), (1, 0)); t = key(u, (0, 0), (.40, 0), (.47, 1), (.64, 1), (1, 0)); whirl(u, p, .6, 1.5, (-12 * w + 22 * t, 0), .6); m_ = lambda A, B, C: tuple(np.array(A) * (1 - w - t) + np.array(B) * w + np.array(C) * t); H = m_(REST, (.42, .05, .12, -10, -20, 88), (-.535, -.62, -.12, 4, 0, 88)); hands(p, u, H, H, (-12 * w, -12 * w), 4); head(p, u, -6 * w + 4 * t, 0, 0, 12 * w)
def cast(u, p):      # the mask opens, light comes out, everything turns faster; the hands knead the air
    whirl(u, p, 1.0, 1.8, (-8, 0), 1.0); c, s = math.cos(TAU * u), math.sin(TAU * u); hands(p, u, (-.06 + .07 * c, -.16, .26 + .08 * s, -58, 14, -10), (-.06 + .07 * c, -.16, .26 - .08 * s, -58, 14, -10), (-6 + 10 * s, -6 - 10 * s), 0, .4); head(p, u, -12, 0, 0, 24 + 4 * S_(u * 2), .05)
def throw(u, p):
    t = key(u, (0, 0), (.30, 1), (.62, 1), (1, .0)); whirl(u, p, .5, 1.5, (-8 + 30 * t, 0), .5); m_ = lambda A, B, C: tuple(np.array(A) * (1 - t) * (1 - u) + np.array(B) * t + np.array(C) * (1 - t) * u); H = m_((-.06, -.16, .26, -58, 14, -10), (-.20, -.62, .10, -62, 10, 0), REST); hands(p, u, H, H, (-10, -10), 0, 0); head(p, u, -12 + 6 * t, 0, 0, 26 * (1 - u), .05 * (1 - u))
def storm(u, p):      # the whole of it turns, hands out like the arms of a mill
    whirl(u, p, 1.4, 2.4, (0, 0), 2.0); p.rot('c1', 6 * math.cos(TAU * u), -360 * u * 2, 6 * S_(u)); H = (.26, .10, .0, 0, -60, -8); hands(p, u, H, H, (-8, -8), 0, .5); p.rot('neck', 0, 360 * u * 2); head(p, u, -8, 0, 8 * S_(u), 26, .06)
def hurt(u, p):
    k = bump(u, 0, .22, 1); whirl(u, p, .6, 1 + 3 * k, (-26 * k, 12 * k), 1); hands(p, u, (.10 * k, .15 * k, .16 * k, -30 * k, 0, -30 * k), (.12 * k, .10 * k, .10 * k, -30 * k, 0, -30 * k), (-10, -10), 0); head(p, u, -22 * k, 30 * k, 26 * ring(u, 0, 2, 3), 14 * k, .06 * k, .04 * k)
def dead(u, p):      # it winds down, sinks into a heap; the mask drops on it and rocks; the lizard looks round
    d = ss(.10, .62, u); e = u - u * u * .5
    for i, t in enumerate(TURNS): z = LAY[i][0]; p.rot('s%d' % i, 0, -360 * e * t * 1.2, 0)
    zs = [.02, .06, .10, .14, .17]
    for i in range(1, 5): p.move('c%d' % i, 0, 0, d * ((zs[i] - zs[i - 1]) - (CZ[i] - CZ[i - 1])))
    p.rot('c1', 8 * bump(u, .05, .3, .7), 0, 10 * bump(u, .05, .25, .6))
    for i, (z, *_, c) in enumerate(LAY): p.move('s%d' % i, 0, 0, d * ((.05 + .028 * i) - (zs[c] + z - CZ[c])))
    fall = ss(.22, .56, u) ** 1.6; rk = ring(u, .56, 2.6, 5); G = lambda b: 0; p.move('neck', 0, 0, fall * -.10); p.move('mask', 0, -.24 * fall, .08 * bump(u, .1, .2, .3) - fall * (MZ - 1.52 - .10)); p.rot('mask', -62 * ss(.26, .56, u) + 8 * rk, 0, 14 * rk + 8 * bump(u, .05, .15, .3)); p.rot('jaw', 10 * bump(u, .05, .3, .6)); p.move('crest', 0, .10 * fall, -.42 * fall); p.rot('crest', 74 * fall); p.rot('crest2', 24 * fall)
    for s, t0 in (('L', .20), ('R', .28)): x = 1 if s == 'L' else -1; h = ss(t0, t0 + .30, u) ** 1.5; p.move('hand' + s, x * .05 * h, -.10 * h, h * (.055 - (HO[2] - CZ[4] + zs[4]) ) + .10 * bump(u, .05, .16, t0 + .05)); p.rot('hand' + s, -30 * bump(u, 0, .15, .4) + 4 * h, 0, x * 10 * h); p.rot('fing' + s, 20 * h); p.rot('arm' + s, 8 * h)
    a = 200 * (1 - (1 - min(1, u / .55)) ** 2); p.rot('o1', 0, -a); p.rot('o2', 0, -a * 1.3); h = ss(.30, .55, u) ** 1.5; w1, w2 = zs[2] + 1.02 - CZ[2], zs[1] + .62 - CZ[1]; p.move('shoe', 0, 0, h * (.015 - (d * w1 + (1 - d) * 1.02)) + .05 * bump(u, .55, .60, .66)); p.move('para', 0, 0, h * (.16 - (d * w2 + (1 - d) * .62))); lk = key(u, (0, 0), (.66, 0), (.72, 1), (.82, 1), (.88, -1), (1, -1)); p.rot('liz', -8 * abs(lk), 34 * lk); p.rot('lizt', 0, 20 * S_(u * 5))
r.clip('idle', 2.4, idle); r.clip('walk', 1.6, go(1, 16, -.04, 0)); r.clip('run', 1.0, go(1, 38, -.10, 10)); r.clip('attack', .95, slap, False); r.clip('attack2', 1.05, clap, False); r.clip('cast', 1.2, cast); r.clip('cast_go', .5, throw, False); r.clip('whirl', 1.2, storm); r.clip('hit', .5, hurt, False); r.clip('death', 1.9, dead, False)
foe.when(r, 'attack', 'fingR', HO * [-1, 1, 1] + V(0, -.2, 0)); foe.when(r, 'attack2', 'fingL', HO + V(0, -.2, 0)); foe.when(r, 'cast_go', 'fingL', HO + V(0, -.2, 0))
r.save(OUT)
