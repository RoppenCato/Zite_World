"""skarn, the Crystal Colossus, the vault under Dragonspine: a guardian grown of pink and blue crystal, an organ of tall pipes on his back (he hums in F), a tower shield on the left arm, a hammer of a fist on the right, the gold bands of the one who shaped him. Three bats sleep under his shoulder and take it ill when he moves. 6.5 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stone import *
OUT = args()[0]; PK, MA, VI, BL, CY, DP, LP = '#ff62c8', '#c23aa8', '#8d55e6', '#3f8dff', '#79e2ff', '#5a34b8', '#ffc6f2'
m = Man(S=2.70, leg=.74, torso=1.22, arm=1.30, fore=1.36, shoulder=1.95, hip=1.75, neck=.40, head=1.15, thick=1.0, hand=1.9); J = m.J; K = m.S / 1.52; U = lambda x, y, z: V(x, y, z) * K
HD = J['Head'] + U(0, -.14, -.02); sp2, sp1, B, HP = J['Spine2'], J['Spine1'], J['Spine'], J['Hips']; Z = lambda x, y, z: HD + U(x, y, z); parts = []; add = lambda s, b: parts.append((s, b))
PC = U(.31, -.06, .06); m.bone('jaw', 'Head', Z(0, -.10, .04), Z(0, -.30, -.10), .05); m.pair('pec', 'Spine2', sp2 + PC, None); m.bone('back', 'Spine2', sp2 + U(0, .26, .05), None); m.bone('heart', 'Spine2', sp2 + U(0, -.10, 0), None); m.pair('rib', 'Spine1', sp1 + U(.21, -.02, -.02), None); m.bone('shield', 'LeftForeArm', lerp(J['LeftForeArm'], J['LeftHand'], .55) + U(0, 0, .22), None)
NP = 9; PX = [(i - 4) * .165 for i in range(NP)]; PH = [1.05, 1.32, 1.62, 1.95, 2.32, 1.95, 1.62, 1.32, 1.05]
for i in range(NP): m.bone('pipe%d' % i, 'back', sp2 + U(PX[i] * .8, .36, -.20), None)
BA = J['RightArm'] + U(-.42, -.06, .10); BP = [BA + U(.02 - .20 * i, -.02 * i, -.06 + .02 * i) for i in range(3)]
for i in range(3): m.bone('bat%d' % i, 'RightShoulder', BP[i], BP[i] - U(0, 0, .3), .04); m.bone('batw%dL' % i, 'bat%d' % i, BP[i] - U(-.05, 0, .10), None); m.bone('batw%dR' % i, 'bat%d' % i, BP[i] - U(.05, 0, .10), None)
# ---- the crystal
def tint(s, lo, hi, d=(0, 0, 1), seed=0, a0=.86, a1=.60, lo_=None):
    """each face its own tone; from lo to hi along d; the bright end shines a little"""
    s.normals(); q = s.p @ unit(d); t = (q - q.min()) / np.ptp(q); f = np.round(s.n * 4); v = noise(f[:, 0] * 2.7 + seed * 1.3, f[:, 1] * 3.1 + seed, f[:, 2] * 3.7); s.c[:] = C(lo); dye(s, hi, ss(.1, .95, t)); dye(s, 'white', ss(.62, .85, v) * .50); dye(s, DP, ss(.42, .2, v) * .50); s.a[:] = a0 + (a1 - a0) * t - .12 * ss(.6, .85, v); return s
def lump(size, seed, lo, hi, d=(0, 0, 1), tris=70, cuts=9, **kw): return tint(crisp(rock(np.asarray(size, float) * K, seed, PK, tris, cuts, .012, None, sink=.5, edge=14), 14), lo, hi, d, seed, **kw)
def shard(a, b, r, lo, hi, n=6, seed=0, foot=.72, tip=.24, flat=1.0, **kw):
    """one tall crystal from a to b, n-sided, its point cut askew"""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); r = r * K; s = turn([(.001, 0), (r * foot, .0), (r, L * .16), (r * .92, L * (1 - tip)), (.002, L)], n, lo, (1, flat)); g = rng(seed); top = s.p[:, 2] > L * .999; s.p[top, :2] += g.uniform(-.25, .25, 2) * r; hi_ = (s.p[:, 2] > L * (1 - tip) - 1e-6) & ~top; an = np.arctan2(s.p[:, 1], s.p[:, 0]); s.p[hi_, 2] += np.cos(an[hi_] - g.uniform(0, TAU)) * r * .45; s = crisp(s.facet(), 5); s = at(s, a, aim(b - a) @ rz(g.uniform(0, 60))); return tint(s, lo, hi, b - a, seed, **kw)
def band(o, d, r, w=.045, n=8, sq=(1, 1), rz_=0.0): g = turn([(r, -w), (r + .030, -w * .7), (r + .030, w * .7), (r, w)], n, 'gold', sq); g.p *= K; g.n = None; g = at(g, (0, 0, 0), (0, 0, rz_)); return at(metal(crisp(g, 25), 'gold'), o, aim(d))
# ---- the trunk: two great breasts of crystal over the light, plates of ribs, a keel
for x, s in ((1, 'L'), (-1, 'R')):
    c = sp2 + PC * [x, 1, 1]; add(at(lump((.60, .56, .60), 3 + x, MA, PK, (x * .3, -.4, 1), 90), c, (4, 0, 8 * x)), 'pec' + s)
    for i, (a, b, r, lo, hi) in enumerate((((.06, -.16, .12), (.30, -.36, .62), .115, MA, LP), ((.18, -.02, .16), (.52, -.16, .74), .100, VI, CY), ((-.10, -.18, .06), (.02, -.42, .44), .080, PK, LP))): add(shard(c + U(a[0] * x, a[1], a[2]), c + U(b[0] * x, b[1], b[2]), r, lo, hi, 5 + i % 2, 10 + i + x), 'pec' + s)
    add(at(lump((.32, .40, .26), 8 + x, DP, VI, (0, -1, .4), 60), sp1 + U(.21 * x, -.02, -.02), (0, 0, 12 * x)), 'rib' + s); add(shard(sp1 + U(.22 * x, -.10, -.04), sp1 + U(.36 * x, -.34, .16), .075, VI, PK, 5, 30 + x), 'rib' + s)
h1 = at(gem(.86 * K, .20 * K, 6, '#ff9ae6', .40, .55, seed=4, a=.16), sp2 + U(0, -.10, -.42)); h2 = at(gem(.34 * K, .17 * K, 6, '#ffd0f4', .7, .95, seed=5, a=.12), sp2 + U(0, -.10, -.38), (180, 0, 0)); add(fuse([h1, h2]), 'heart')
co = pipe([HP + U(0, .02, 0), B + U(0, .02, 0), sp1 + U(0, .03, 0), sp2 + U(0, .06, 0)], [.17 * K, .125 * K, .14 * K, .22 * K], 6, 6, MA, ends=(None, None)); co = tint(crisp(co.facet(), 5), DP, PK, (0, 0, 1), 2, .8, .5); add(co, 'Spine')
add(at(lump((.74, .34, .66), 14, DP, VI, (0, 0, 1), 80), sp2 + U(0, .24, .06)), 'back'); add(at(lump((.72, .50, .34), 21, VI, MA, (0, -1, .2), 80), HP), 'Hips')
for x in (1, -1): add(shard(HP + U(.22 * x, -.10, .04), HP + U(.44 * x, -.30, -.36), .125, VI, PK, 5, 24 + x), 'Hips'); add(shard(HP + U(.26 * x, .12, .02), HP + U(.46 * x, .26, -.34), .120, DP, VI, 5, 26 + x), 'Hips')
add(shard(HP + U(0, -.18, .10), HP + U(0, -.36, -.42), .140, MA, LP, 6, 28), 'Hips'); add(band(HP + U(0, 0, .11), (0, 0, 1), .335, .040, 10, (1.10, .80)), 'Hips'); add(at(star(.15 * K, 4, .30, 'white', .05), HP + U(0, -.345, -.10), (-14, 0, 0)), 'Hips')
# ---- the organ on his back
for i in range(NP):
    x = PX[i]; k_ = abs(i - 4); a = sp2 + U(x * .80, .40 + .015 * k_, -.34 + .03 * k_); b = a + unit(V(x * .62, .10, 1)) * PH[i] * K; lo, hi = ((VI, PK), (DP, CY))[k_ % 2]; r = .098 - .006 * k_; add(shard(a, b, r, lo, hi, 6, 40 + i, tip=.13, foot=.85, a0=.82, a1=.42), 'pipe%d' % i); d = unit(b - a); mo = lerp(a, b, .46 if k_ % 2 else .52); q = turn([(r * K * .70, 0), (r * K * .35, .16 * K), (.0, .17 * K)], 5, DP); add(at(crisp(q.facet(), 5), mo + V(0, -r * K * .80, 0), aim(d) , (1, .35, 1)), 'pipe%d' % i); add(band(lerp(a, b, .40 if k_ % 2 else .46), d, r * .93, .030, 6), 'pipe%d' % i)      # the mouth of the pipe, and its ring
for i, (z, w, y) in enumerate(((.16, .78, .52), (-.12, .66, .55))): add(metal(box(U(w * 2, .06, .085), .02 * K, 'gold', at_=sp2 + U(0, y, z)), 'gold'), 'back')
# ---- the head: a helm with two slanting eyes, a crest that sweeps back, a beard of points
add(at(lump((.42, .46, .46), 55, VI, BL, (0, -.5, 1), 90), Z(0, .02, .17)), 'Head'); br = slab([(-.27, .02), (0, -.10), (.27, .02), (.24, .13), (0, .05), (-.24, .13)], .16, .03, BL); br.p *= K; br.n = None; br = tint(crisp(br, 14), BL, CY, (0, 0, 1), 3, .8, .55); add(at(br, Z(0, -.20, .235), (12, 0, 0)), 'Head'); add(shard(Z(0, -.16, .30), Z(0, -.30, .015), .060, CY, BL, 4, 56, flat=.8), 'Head')
for x in (1, -1):
    e = fan_([(.035, .040), (.185, .095), (.160, .015), (.060, -.020)], '#fff4ff', .02, 1); e.p *= [x * K, K, K]; e.f = e.f if x > 0 else e.f[:, ::-1]; e.n = None; e.f = e.f[:, ::-1] if e.normals()[0, 1] > 0 else e.f; e.n = None; add(at(e, Z(0, -.252, .135)), 'Head'); add(shard(Z(.16 * x, -.12, .05), Z(.23 * x, -.23, -.14), .070, BL, CY, 5, 57 + x), 'Head')
for i, (x, l, y) in enumerate(((0, .52, .16), (.13, .44, .14), (-.13, .44, .14), (.24, .32, .12), (-.24, .32, .12))): add(shard(Z(x * .8, .04, .30), Z(x * 1.7, .04 + l * .62, .30 + l * .86), .075 - .012 * abs(x) * 4, VI, LP, 5, 60 + i, tip=.4, a1=.35), 'Head')
for i, (x, l) in enumerate(((0, .40), (.10, .30), (-.10, .30))): add(shard(Z(x, -.16, .06), Z(x * 1.2, -.24, .06 - l), .072 - .01 * (i > 0), PK, LP, 5, 66 + i, tip=.5), 'jaw')
add(band(Z(0, .02, .345), (0, .12, 1), .205, .030, 8), 'Head'); fk = fuse([pipe([(0, 0, 0), (0, 0, .13)], .020, 6, 2, 'gold'), pipe([(-.060, 0, .40), (-.060, 0, .20), (-.035, 0, .145), (0, 0, .13), (.035, 0, .145), (.060, 0, .20), (.060, 0, .40)], .018, 6, 14, 'gold', ends=('flat', 'flat'))]); fk.p *= K; fk.n = None; add(at(metal(fk, 'gold'), Z(0, -.225, .26), (10, 0, 0)), 'Head')      # the tuning fork of his maker
# ---- the arms
for s, x in (('Left', 1), ('Right', -1)):
    A, E, H = J[s + 'Arm'], J[s + 'ForeArm'], J[s + 'Hand']; lo, hi = (VI, BL) if x > 0 else (MA, PK); add(at(lump((.60, .60, .54), 41 + x, lo, hi, (x * .4, -.2, 1), 90), A + U(.02 * x, .01, .09)), s + 'Shoulder')
    for i, (a, b, r, c0, c1) in enumerate((((.02, 0, .16), (.34, .02, .78), .125, VI, CY), ((.14, .06, .10), (.68, .10, .52), .110, DP, PK), ((-.08, -.10, .16), (.10, -.24, .62), .095, MA, LP), ((.02, .14, .14), (.22, .34, .60), .095, DP, VI))): add(shard(A + U(a[0] * x, a[1], a[2]), A + U(b[0] * x, b[1], b[2]), r, c0, c1, 5 + i % 2, 70 + i * 2 + x), s + 'Shoulder')
    add(at(lump((.42, .32, .32), 44 + x, DP, lo, (0, -1, .3), 60), lerp(A, E, .52)), s + 'Arm'); add(shard(lerp(A, E, .10), lerp(A, E, 1.04), .105, LP, PK, 6, 46 + x, a0=.35, a1=.30), s + 'Arm'); add(shard(E + U(-.10 * x, .05, .02), E + U(-.02 * x, .44, .16), .090, lo, CY if x > 0 else LP, 5, 48 + x), s + 'ForeArm')
    L = np.linalg.norm(H - E); add(at(lump((L / K * .98, .46, .42), 47 + x, lo, hi, (x, 0, 0), 90), lerp(E, H, .52)), s + 'ForeArm'); add(band(lerp(E, H, .86), (x, 0, 0), .215, .045, 8), s + 'ForeArm'); add(at(lump((.34, .44, .38), 50 + x, hi, CY if x > 0 else LP, (x, 0, 0), 70), H + U(.17 * x, 0, -.02)), s + 'Hand')
    for i in range(3): add(shard(H + U(.26 * x, .15 - .15 * i, .02), H + U(.50 * x, .16 - .16 * i, -.26), .078, hi, CY if x > 0 else LP, 5, 52 + i + x, tip=.4), s + 'Hand')
    add(shard(H + U(.12 * x, -.16, -.04), H + U(.34 * x, -.36, -.18), .070, lo, hi, 5, 58 + x, tip=.4), s + 'Hand')
    if x < 0:      # the hammer: what he has struck with has grown
        add(at(lump((.60, .74, .66), 80, MA, PK, (-1, 0, .3), 100), H + U(-.24, 0, .02)), s + 'Hand')
        for i, (a, b, r) in enumerate((((-.30, -.16, .16), (-.66, -.34, .46), .105), ((-.34, .14, .14), (-.72, .30, .40), .100), ((-.36, -.02, -.02), (-.82, -.04, .06), .120), ((-.10, -.22, .18), (-.16, -.50, .52), .085), ((-.10, .20, .18), (-.18, .46, .50), .085))): add(shard(H + U(*a), H + U(*b), r, MA, LP, 5, 82 + i, tip=.42, a1=.40), s + 'Hand')
    U_, Kn, F_ = J[s + 'UpLeg'], J[s + 'Leg'], J[s + 'Foot']; add(at(lump((.38, .40, .42), 61 + x, DP, VI, (0, -1, 0), 70), lerp(U_, Kn, .55)), s + 'UpLeg'); add(shard(U_ + U(0, 0, .05), lerp(U_, Kn, 1.12), .10, LP, PK, 6, 63 + x, a0=.35, a1=.3), s + 'UpLeg')
    add(at(lump((.42, .44, .50), 64 + x, BL if x > 0 else MA, VI, (0, 0, 1), 80), lerp(Kn, F_, .56)), s + 'Leg')
    for i, (a, b, r) in enumerate((((.0, -.12, -.10), (.02, -.34, .30), .105), ((.12, -.06, -.12), (.28, -.18, .20), .085), ((-.10, -.08, -.12), (-.22, -.24, .14), .080))): add(shard(Kn + U(a[0] * x, a[1], a[2]), Kn + U(b[0] * x, b[1], b[2]), r, VI, CY if x > 0 else LP, 5, 90 + i + x, tip=.4), s + 'Leg')
    add(band(lerp(Kn, F_, .90), (0, 0, 1), .235, .040, 8), s + 'Leg'); add(at(lump((.46, .60, .24), 67 + x, DP, BL if x > 0 else PK, (0, -1, 0), 80), V(F_[0] + .015 * x * K, F_[1] - .08 * K, .115 * K), (0, 0, 7 * x)), s + 'Foot')
    for i in range(3): add(shard(V(F_[0], F_[1], 0) + U((.10 - .13 * i + .04) * x, -.26, .10), V(F_[0], F_[1], 0) + U((.16 - .19 * i + .05) * x, -.52, .05), .080, VI, CY if x > 0 else LP, 5, 95 + i, tip=.45), s + 'Foot')
# ---- the shield: one clean pane, framed in gold, the star of the vault in it
o = lerp(J['LeftForeArm'], J['LeftHand'], .55) + U(.10, 0, .33); O_ = [(0, -1.02), (.36, -.52), (.42, .30), (.24, .66), (0, .80), (-.24, .66), (-.42, .30), (-.36, -.52)]; Ms = np.stack([V(0, 1, 0), V(0, 0, -1), V(-1, 0, 0)], 1); pn = slab(O_, .12, .035, BL, bulge=.05, detail=1); pn.p *= K; pn.n = None; pn = tint(crisp(pn, 18), BL, CY, (.2, 0, 1), 5, .80, .50); add(at(pn, o, Ms), 'shield')
fr = pipe([V(x * 1.0, 0, z) * K for x, z in O_ + O_[:1]], .040 * K, 4, 8, 'gold', (1, 1.3), (0, 1, 0), 45, ends=(None, None)); add(at(metal(crisp(fr, 20), 'gold'), o, Ms), 'shield'); add(at(star(.27 * K, 4, .30, 'white', .04), o + V(0, 0, .135 * K), Ms), 'shield'); [add(at(star(.09 * K, 4, .30, LP, .06), o + V(0, 0, .115 * K) + V(-z, x, 0) * K, Ms), 'shield') for x, z in ((.21, .34), (-.21, .34), (0, -.62))]
for x_, y_, r_ in ((-.72, .16, .085), (-.62, -.20, .075), (.98, .06, .07)): add(shard(o + U(x_ * .8, y_, -.02), o + U(x_ * 1.12, y_ * 1.6, .30), r_, BL, LP, 5, int(100 + x_ * 10), tip=.4), 'shield')
# ---- a dwarf once tried it with a pick: it is still there
pk = fuse([pipe([(0, 0, -.62), (0, 0, .06)], [.026, .030], 6, 3, 'wood'), metal(pipe([(-.34, 0, -.07), (-.18, 0, .02), (0, 0, .045), (.18, 0, .02), (.34, 0, -.07)], [.010, .034, .042, .034, .010], 5, 8, 'steel', ends=('tip', 'tip')), 'steel'), at(turn([(.045, -.05), (.052, -.04), (.052, .04), (.045, .05)], 7, 'red'), (0, 0, 0))]); pk.p *= .95; pk.n = None; Lk = lerp(J['RightLeg'], J['RightFoot'], .42); add(at(pk, Lk + U(-.27, -.20, .12), R(0, 0, 30) @ R(0, -58, 0)), 'RightLeg')
# ---- three bats asleep under the shoulder, on a spur of it
add(shard(BA + U(.34, .02, .05), BA + U(-.66, -.06, .02), .062, MA, LP, 6, 77, tip=.2), 'RightShoulder')
for i in range(3):
    o = BP[i]; k_ = K * (.98, .84, .92)[i]; Q = lambda x, y, z: o + V(x, y, z) * k_; f = Field(Q(-.12, -.12, -.36), Q(.12, .12, .02), .0085 * k_); f.chain([Q(0, 0, -.05), Q(0, 0, -.13), Q(0, -.006, -.18)], [.034 * k_, .052 * k_, .040 * k_], .03 * k_); f.ell(Q(0, -.012, -.235), V(.052, .048, .046) * k_, .02 * k_); bo = blob(f, 130, '#ff9a3c'); dye(bo, '#ffe0a0', ss(-.2, -.8, bo.normals()[:, 1]) * .8); add(bo, 'bat%d' % i)
    for x in (1, -1):
        add(at(leaf(.105 * k_, .075 * k_, '#c9552e', .1, .35, 3, '#ff9ab0'), Q(.030 * x, -.004, -.262), R(0, 0, 0) @ aim(V(.42 * x, 0, -1)) @ R(90, 0, 0)), 'bat%d' % i); add(pipe([Q(.018 * x, 0, .0), Q(.020 * x, 0, -.06)], .008 * k_, 4, 1, '#8a3f5a', ends=(None, None)), 'bat%d' % i); e = ball(Q(.021 * x, -.056, -.240), V(.013, .008, .015) * k_, '#3a1f4a', 6, 4); add(e, 'bat%d' % i); g = ball(Q(.021 * x + .004, -.063, -.246), .0045 * k_, 'white', 4, 3); g.a[:] = .1; add(g, 'bat%d' % i)
        wn = [Q(.045 * x, .008, -.085), Q(.085 * x, -.02, -.075), Q(.105 * x, -.055, -.14), Q(.055 * x, -.070, -.215), Q(.030 * x, -.062, -.15)]; P_ = np.array([*wn, np.mean(wn, 0) + V(.02 * x, -.012, 0) * k_]); s = Skin(P_, np.array([(5, a, (a + 1) % 5) for a in range(5)])); s = paint_(s, '#a83f6a'); s2 = copy(s); s2.f = s2.f[:, ::-1]; w_ = fuse([s, s2]); dye(w_, '#7a2f7a', ss(-.08 * k_, -.2 * k_, w_.p[:, 2] - o[2]) * .6); add(w_, 'batw%d%s' % (i, 'L' if x > 0 else 'R'))
cost(parts, 10); m.one(parts, reach=.26, rays=14); m.marks['heart'] = ('heart', tuple(sp2 + U(0, -.12, 0))); m.marks['mouth'] = ('jaw', tuple(Z(0, -.26, .02)))
# ================================================================ movements
def grown(a=1.0, n=1, open_=0.0, hum=0.0, fan=0.0, bats=1.0, more=None):
    """all of him breathes light: open_: how far the breast stands apart, fan: how far the pipes spread, hum: how much they tremble; bats: how much they swing"""
    def f(u, p, s):
        if more: more(u, p, s)
        g_ = lambda v: v(u) if callable(v) else v; o, F_, h = g_(open_), g_(fan), g_(hum); q = lambda i: S_(u * n, i * .37) * a
        for b, d in (('pecL', (1, -.35, .10)), ('pecR', (-1, -.35, .10))): p.move(b, *(U(*d) * .20 * o + U(0, 0, .008 * q(1)))); p.rot(b, 0, 16 * o * d[0], 6 * o * d[0])
        p.move('heart', *U(0, -.16 * max(o, 0), .010 * S_(u * n * 2))); p.rot('heart', 0, 10 * S_(u * n)); [p.move(b, *(U(*d) * .10 * o)) for b, d in (('ribL', (1, 0, -.3)), ('ribR', (-1, 0, -.3)))]; p.rot('jaw', 3 + 2 * q(2) + 10 * max(o, 0))
        for i in range(NP): w = (i - 4) / 4; p.rot('pipe%d' % i, 1.2 * q(i * .6) - 7 * F_, 0, 0); p.turn('pipe%d' % i, (0, 1, 0), 15 * F_ * w) if hasattr(p, 'turn') else None; p.move('pipe%d' % i, *U(0, 0, .012 * a * S_(u * n * 2, i * .11) + .030 * h * S_(u * max(6, round(s * 0 + 12)), i * .23)))
        G, P = where(m, p, None); g = G['RightShoulder']; dn = g.T @ V(0, 0, 1); B_ = bats if not callable(bats) else bats(u)
        for i in range(3): r = least(V(0, 0, 1), unit(lerp(V(0, 0, 1), dn, .9))); p.R['bat%d' % i] = r @ rx((4 + 7 * B_) * S_(u * n * (2 if B_ > 1 else 1), i * .3)) @ ry((3 + 5 * B_) * S_(u * n, .2 + i * .4)); w = max(0, B_ - 1) * 60 * abs(S_(u * 5, i * .13)); p.rot('batw%dL' % i, 0, 0, -w); p.rot('batw%dR' % i, 0, 0, w)
    return f
def idle_(u, p, s):
    """he listens to his own humming; one bat cannot sleep, it stretches a wing; slowly he turns his head to it, and away again so as not to wake the rest"""
    h = bump(u, .50, .62, .84); g = bump(u, .10, .20, .36); p.rot('Head', 5 * h - 3 * g, -40 * h + 22 * g, -10 * h); p.rot('Neck', 0, -10 * h + 5 * g); p.rot('Spine2', 1.4 * S_(u * 2)); p.lift('LeftArm', 4 + 2 * S_(u * 2, .1))
def wake(u, p, s): w = bump(u, .40, .50, .62) + .6 * bump(u, .66, .72, .80); p.rot('batw1R', 0, 20 * w, 95 * w); p.rot('batw1L', 0, -10 * w, -40 * w)
m.nature = dict(crouch=.07, wide=.12, out=22, lean={'Spine1': 3, 'Spine2': 5, 'Neck': -3, 'Head': -4}); gi = grown(1, 2, 0, .15, lambda u: .12 * S_(u), .35, idle_)
m.lend('idle', 'idle', slow=.94, less=.8, also=lambda u, p, s: (gi(u, p, s), wake(u, p, s)))
m.lend('walk', 'walk', slow=2.10, less=.85, also=grown(1.6, 1, .06, .1, lambda u: .1 * S_(u * 2), 1.0, lambda u, p, s: (p.rot('Hips', 0, 0, 5 * S_(u)), p.rot('Head', 0, 0, -3 * S_(u))))); m.lend('run', 'jog', slow=1.75, also=grown(2.4, 1, .1, .2, lambda u: .15 * S_(u * 2), 1.6, lambda u, p, s: p.rot('Hips', 0, 0, 5 * S_(u))))
cl = lambda a, b, c, k=1.0: (lambda u: k * key(u, (0, 0), (a, 1), (b, 1), (c, -.12), (c + .14, .05), (1, 0)))
chained(m, 'attack', [('swing_1h_a', .0, .20, .74), ('swing_1h_a', .20, .33, .22), ('swing_1h_a', .33, .80, 1.10)], .08, also=grown(1, 1, cl(.28, .38, .47, .5), .1, lambda u: .5 * bump(u, .1, .34, .6), lambda u: 1 + 1.0 * bump(u, .36, .52, .9)))
ST = [('stomp', .0, .37, .66), ('stomp', .37, .53, .44), ('stomp', .53, .63, .15), ('stomp', .63, .93, .62), ('stomp', .93, 1.30, .72)]
for nm, k in (('attack2', .92), ('colossal_stomp', 1.12)): chained(m, nm, [(a, b, c, d * (k if i < 2 else 1)) for i, (a, b, c, d) in enumerate(ST)], .08, also=grown(1, 1, cl(.22, .40, .48, .8), .4, lambda u: 1.0 * bump(u, .1, .40, .56), lambda u: 1 + 1.2 * bump(u, .44, .58, .95)))
def sing(k=lambda u: 1.0, up=1.0):
    """arms wide, head thrown back, the breast laid open: the whole organ sounds"""
    def f(u, p, s):
        w = float(k(u)); G, P = where(m, p); g = G['Spine2']
        for q, x in (('Left', 1), ('Right', -1)): bring(m, p, [q + 'Arm', q + 'ForeArm'], P['Spine2'] + g @ U((1.28 + .04 * S_(u * 2)) * x, -.42, (.30 if x > 0 else .46) * up), g @ V(.2 * x, .5, -1), w)
        p.rot('LeftForeArm', 0, 0, 0); p.rot('Head', -20 * w); p.rot('Spine2', -8 * w); p.rot('Spine1', -4 * w); p.rot('jaw', 14 * w)
    return f
SG = grown(1.5, 2, .95, 1.0, lambda u: 1 + .10 * S_(u * 2), .8, sing()); m.clip('cast', 2.0, lambda u, p: m.stand(p, 'idle', 0, u, u * 2, also=SG))
kb = lambda u: float(ss(0, .30, u) * ss(1, .84, u)); m.clip('beams', 3.2, lambda u, p: m.stand(p, 'idle', 0, u, u * 3.2, also=grown(1.5, 2, lambda u: 1.35 * key(u, (0, 0), (.30, .55), (.42, .45), (.46, 1.1), (.86, 1), (1, 0)), lambda u: kb(u) * (1 + (u > .45)), lambda u: 1.15 * kb(u), .8, sing(kb))), False)
def guard(u, p, s):
    """down on one knee, the shield planted before him, the hammer on the ground"""
    k = key(u, (0, 0), (.42, 1.06), (.47, 1), (.86, 1), (1, 0)); G, P = where(m, p); g = G['Hips']; w = float(np.clip(k, 0, 1)); c = P['Spine2']; bring(m, p, ['LeftArm', 'LeftForeArm'], V(c[0] + .10 * K, c[1] - .92 * K, max(1.02 * K, c[2] - .10 * K)), (1, .2, -.2), w); bring(m, p, ['RightArm', 'RightForeArm'], V(c[0] - .86 * K, c[1] - .30 * K, .52 * K), (-1, .5, .2), w); G, P = where(m, p); a = G['LeftForeArm']; T_ = np.stack([V(0, 0, -1), V(1, 0, 0), V(0, -1, 0)], 1); T_ = T_ if np.linalg.det(T_) > 0 else np.stack([V(0, 0, -1), V(-1, 0, 0), V(0, -1, 0)], 1); turned(p, 'shield', a.T @ T_, w); q_ = lerp(P['LeftForeArm'], P['LeftHand'], .5) + U(-.10, -.34, -.05); p.t['shield'] = (a.T @ (q_ - P['LeftForeArm']) - (m.head['shield'] - m.head['LeftForeArm'])) * w; p.rot('Head', 14 * w)
def low(u, p): k = key(u, (0, 0), (.42, 1.05), (.47, 1), (.86, 1), (1, 0)); m.stand(p, 'idle', 0, u, u * 2.9, crouch=.07 + .30 * k, wide=.12 + .06 * k, lean={'Spine1': 3 + 9 * k, 'Spine2': 5 + 9 * k, 'Neck': -3, 'Head': -4}, also=grown(1.2, 2, lambda u: -.05 * k, lambda u: .5 * k, lambda u: .8 * k, lambda u: 1 + .8 * bump(u, .40, .50, .7), guard))
m.clip('shield_crystals', 2.9, low, False)
m.lend('hit', 'flinch', slow=1.4, less=.45, also=grown(1, 1, lambda u: .5 * bump(u, 0, .22, .9), .8, lambda u: .6 * bump(u, 0, .2, .8), 1.8))
gd = grown(1.5, 1, .7, 1.0, .5, 1.6)
def start(p, s): u = min(1, s / 3.4); m.stand(p, 'idle', 0, u, s, also=gd, out=26); w = float(ss(0, .4, s)); p.rot('Head', -16 * w); p.rot('Spine1', -5 * w)
own = {'orbit': (9, None)} if 0 else {}; pipe_o = [0, 8, 1, 7, 2, 6, 3, 5, 4]
lie = {**{'pipe%d' % j: (.42 + .13 * i, (PX[j] * K * 1.9, (.9 + .25 * (i % 3)) * K)) for i, j in enumerate(pipe_o)}, 'shield': (.50, (1.35 * K, -.60 * K)), 'Hips': (.95, None), 'Spine': (.90, None), 'ribL': (.86, None), 'ribR': (.90, None), 'pecL': (1.02, (.62 * K, -.30 * K)), 'pecR': (1.08, (-.60 * K, -.24 * K)), 'back': (1.20, (.05 * K, .62 * K)), 'heart': (1.30, (.05 * K, -1.05 * K)), 'jaw': (1.24, (-.30 * K, -1.15 * K)), 'Head': (1.36, (-.02 * K, -.10 * K)), **{s + b: (t + .06 * (s == 'Right'), None) for s in ('Left', 'Right') for b, t in (('Shoulder', .84), ('Arm', .74), ('ForeArm', .66), ('Hand', .56), ('UpLeg', 1.0), ('Leg', 1.06))}}
apart(m, 'death', 3.4, start, lie, seed=7, spread=.8, flat={'shield': 2, **{'pipe%d' % i: 1 for i in range(NP)}})
GE, PE = world_of(m, 'death', -1); PV = np.concatenate([k.p for _, k, _ in m.parts]); WV = np.concatenate([w for _, _, w in m.parts], 1).argmax(0); ends_ = []
for i, b in enumerate(('Head', 'pecL', 'back')): q = (PV[WV == m.ix(b)] - m.head[b]) @ GE[b].T + PE[b]; ends_.append(q[q[:, 2].argmax()])
S0 = {}
for i in range(3):      # the bats: startled off, twice around, and down on what is left of him
    def way(u, G, P, i=i):
        t = u * 3.4; b = 'bat%d' % i; t0 = .35 + .12 * i
        if t < t0: S0[b] = (G[b].copy(), P[b].copy()); return None
        k = float(ss(t0, 3.0 + .1 * i, t)); a = S0[b]; e = ends_[i] + V(0, 0, .30 * K * (.98, .84, .92)[i] * .86); an = TAU * (1.15 * k + i / 3); r_ = 1.5 * K * math.sin(math.pi * k); pos = lerp(a[1], e, k) + V(math.cos(an) * r_, math.sin(an) * r_ - .3 * r_, 1.1 * K * math.sin(math.pi * k) + .12 * S_(t * 5) * (k < 1)); up_ = float(ss(0, .12, k)); flip = rx(180 * up_); return rz(math.degrees(an) * math.sin(math.pi * k)) @ flip @ rz(180 * up_) @ a[0] if k < .999 else rz(20 * i - 20) @ rx(180) @ rz(180), pos
    own_way(m, 'death', 'bat%d' % i, way); Q, T_ = m.clips['death']
    for f in range(len(Q)):
        t = f / 30; w = 85 * abs(S_(t * 5.5, i * .2)) * float(ss(.3 + .12 * i, .5 + .12 * i, t) * ss(3.25, 3.0, t)); Q[f, m.ix('batw%dL' % i)] = rz(-w); Q[f, m.ix('batw%dR' % i)] = rz(w)
beats(m, attack=.95, attack2=1.14, colossal_stomp=1.36); m.save(OUT)
