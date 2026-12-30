"""queen_honeymaw: a queen who hangs upright in the air, her tail a gown of comb that drips, a crown of cells, a honey dipper for a sceptre, and one grub that peeps out of its cell. 4 m high; her ground is z 0.   queen_honeymaw.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foe import *; from foe import _slerp
OUT = args()[0]; g = rng(21)
GO, GO2, DK, CR, HO, WX, VI = '#ffb52e', '#ffdc5c', '#4b2a66', '#fff0c8', '#ffa51e', '#ffd98a', '#8f4fd0'
r = Rig({'root': (None, (0, 0, 0)), 'body': ('root', (0, .05, 2.34), (0, .03, 2.74), .30), 'abd': ('body', (0, .10, 2.10), (0, .22, 1.62), .45), 'abd2': ('abd', (0, .20, 1.34), (0, .10, .98), .40), 'abd3': ('abd2', (0, .02, .82), (0, -.16, .54), .24), 'sting': ('abd3', (0, -.22, .47)), 'head': ('body', (0, -.02, 2.94), (0, -.12, 3.24), .28), 'jaw': ('head', (0, -.40, 3.02)), 'crown': ('head', (0, -.06, 3.46))})
r.pair('arm', 'body', (.36, -.04, 2.72), (.76, -.10, 2.42), .07); r.pair('fore', 'arm', (.76, -.10, 2.42), (.84, -.58, 2.56), .06); r.pair('hand', 'fore', (.84, -.58, 2.56), (.86, -.72, 2.60), .06)
r.pair('leg', 'body', (.20, .16, 2.22), (.70, .30, 1.78), .06); r.pair('shin', 'leg', (.70, .30, 1.78), (.90, .02, 1.12), .05); r.pair('mid', 'body', (.24, -.10, 2.30), (.52, -.40, 2.06), .05); r.pair('midb', 'mid', (.52, -.40, 2.06), (.30, -.66, 2.02), .04)
r.pair('wf', 'body', (.17, .36, 2.80), (1.6, .8, 3.5), .03); r.pair('wb', 'body', (.17, .38, 2.62), (1.3, .8, 2.6), .03); r.pair('ant', 'head', (.13, -.26, 3.50), (.34, -.40, 3.86), .03); r.pair('antb', 'ant', (.34, -.40, 3.86), (.62, -.36, 3.98), .03); r.pair('lid', 'head', (.16, -.4, 3.2)); r.bone('dip', 'handR', (-.86, -.66, 2.58))
r.noskin |= {'jaw', 'crown', 'sting', 'lidL', 'lidR', 'dip'}
f = Field((-1.0, -.85, .10), (1.0, 1.05, 3.05), .034); f.ell((0, .05, 2.55), (.43, .39, .42)); f.ell((0, .08, 2.10), (.20, .20, .20), .10); f.ell((0, .20, 1.66), (.66, .62, .46), .10); f.ell((0, .17, 1.28), (.68, .66, .52), .14); f.ell((0, -.02, .84), (.44, .45, .38), .16); f.ell((0, -.20, .54), (.21, .22, .20), .14)
body = blob(f, 5200, GO, 1); q = body.p; s_z = q[:, 2] - .34 * q[:, 1] * ss(1.5, 1.0, q[:, 2]); bd = lambda a, b_: ss(a - .02, a + .02, s_z) * ss(b_ + .02, b_ - .02, s_z); low_ = ss(2.30, 2.20, q[:, 2]); dye(body, GO2, ss(.1, .9, body.normals()[:, 2]) * .5); dye(body, HO, bd(1.24, 1.98) * .8); dye(body, DK, np.maximum(np.maximum(bd(1.98, 2.30), bd(.98, 1.20)), np.maximum(bd(.66, .82), ss(.54, .50, s_z)))); dye(body, CR, ss(2.45, 2.62, q[:, 2]) * ss(.20, -.05, q[:, 1]) * .9)
tb = tree(body)
def round_(a, z_, y=.19): d = V(math.sin(a * D_), -math.cos(a * D_), 0); return V(0, y, z_) + d * 5, -d
GRUB = hit(tb, *round_(1.5 / 17 * 360, 1.595)); r.bone('grub', 'abd', GRUB[0]); r.noskin |= {'grub'}; W = r.smooth(body, r.weigh(body, ['body', 'abd', 'abd2', 'abd3']), 3); parts = [(body, W)]
# ---- the comb of the gown
HX = np.arange(6) / 6 * TAU + TAU / 12
def hexes(rings, honey, capped=False):
    """a cell lying flat, facing -y: rings of (r, y, colour); its honey (r, y)"""
    P, F, Cc = [], [], []
    for r_, y, c in rings: P += [(math.cos(a) * r_, y, math.sin(a) * r_) for a in HX]; Cc += [C(c)] * 6
    for k in range(len(rings) - 1): F += [(k * 6 + i, k * 6 + (i + 1) % 6, (k + 1) * 6 + (i + 1) % 6, (k + 1) * 6 + i) for i in range(6)]
    b = len(P); P += [(math.cos(a) * honey[0], honey[1], math.sin(a) * honey[0]) for a in HX] + [(0, honey[1] - .10 * honey[0] * (3 if capped else 1), 0)]; Cc += [C(WX if capped else HO)] * 6 + [C('#ffe9ae' if capped else '#ffd84e')]; F += [(b + i, b + (i + 1) % 6, b + 6) for i in range(6)]; s = Skin.of(np.array(P), F); s.c = np.array(Cc); s.a[b:] = .75 if capped else .22; n = s.normals()
    if n[b + 6][1] > 0: s.f = s.f[:, ::-1]; s.n = None
    return s
for j, z_ in enumerate((1.80, 1.595, 1.39)):
    for i in range(17):
        a = (i + .5 * (j % 2)) / 17 * 360; o, d = round_(a, z_); P, N = hit(tb, o, d)
        cap = g.random() < .20 and not (j == 1 and i == 1); k = hexes([(.130, .012, '#d98a2e'), (.120, -.030, WX), (.095, -.030, '#ffe6a6'), (.088, .0, '#c8661e')], (.090, -.004 if not cap else -.022), cap); k.p[:, [0, 2]] *= .96; flip = k.normals().copy(); k2, at_ = lay_on(tb, k, o, d, .008); n2 = k2.normals()
        if n2[-1] @ N < 0: k2.f = k2.f[:, ::-1]; k2.n = None
        parts.append((k2, follow(W, body, k2)))
# ---- the grub
P, N = GRUB; gb = ball((0, 0, 0), (.088, .11, .088), CR, 10, 8); dye(gb, '#ffd7a0', ss(.0, .08, gb.p[:, 1])); ge = [ball((x * .035, -.098, .022), .017, 'ink', 7, 5) for x in (1, -1)] + [glow(ball((x * .035 - .005, -.112, .029), .006, 'white', 5, 3), 'white', .1) for x in (1, -1)] + [ball((x * .054, -.088, -.008), (.014, .006, .009), '#ff9a8a', 6, 4) for x in (1, -1)] + [horn([(x * .02, -.03, .08), (x * .04, -.05, .125)], .009, 4, DK, 3) for x in (1, -1)]; parts.append((at(fuse([gb, *ge]), P + N * .055, aim(N) if False else rz(math.degrees(math.atan2(N[0], -N[1])))), 'grub'))
# ---- the honey that runs from the comb: a hem with drops
A = np.linspace(0, 360, 49); rim = []
for a in A[:-1]: h_ = hit(tb, *round_(a, 1.245 + .035 * math.sin(a * D_ * 5) + .018 * math.sin(a * D_ * 11 + 1))); rim.append(h_[0] + h_[1] * .022)
hem = pipe(rim + [rim[0]], .056, 6, 48, HO, ends=(None, None)); glow(hem, '#ffc83a', .45); parts.append((hem, follow(W, body, hem)))
for i in range(19):
    a = i / 19 * 360 + g.uniform(-5, 5); L = g.choice([.16, .26, .38, .50]) * g.uniform(.85, 1.1); Q = []
    for u in np.linspace(0, 1, 5): h_ = hit(tb, *round_(a, 1.25 - L * u)); Q.append(h_[0] + h_[1] * (.016 + .012 * u))
    k = pipe(Q, [.060, .040, .032, .036, .046], 6, 7, HO, ends=(None, 'round')); glow(k, '#ffc83a', .45); parts.append((k, follow(W, body, k))); gl_ = ball(Q[-1] + unit(V(Q[-1][0], Q[-1][1] - .19, .4)) * .040, .012, 'white', 5, 4); gl_.a[:] = .1; parts.append((gl_, follow(W, body, gl_)))
st = horn([(0, -.17, .50), (0, -.40, .37), (0, -.62, .42)], .105, 9, DK, 10, .03, 0, None, (1, 0, 0), .8); glow(st, '#c77bff', .25, ss(-.36, -.55, st.p[:, 1])); parts.append((st, 'sting'))
# ---- the ruff
fur = fur_on(body, 190, .22, .15, lambda P_, N_: np.stack([N_[:, 0] * .3, N_[:, 1] * .3, np.full(len(P_), -.9)], 1), None, None, lambda P_, N_: ss(2.30, 2.42, P_[:, 2]) * ss(2.90, 2.80, P_[:, 2]), 3, .50, 2); parts.append((fur, W[:, fur.root]))
for row, (n, z_, L, w) in enumerate(((15, 2.75, .52, .24), (12, 2.82, .36, .20))):
    for i in range(n): a = (i + .5 * row) / n * TAU; d = V(math.sin(a), -math.cos(a), 0); L_ = L * g.uniform(.9, 1.12) * (1 + .25 * (math.cos(a) < 0)); c = V(0, .02, z_); k = lock([c + d * .20, c + d * (.20 + L_ * .45) + V(0, 0, .06), c + d * (.20 + L_ * .95) + V(0, 0, -.05), c + d * (.20 + L_ * 1.15) + V(0, 0, -.17)], [w * .7, w, w * .7, .01], [.045, .05, .035, .01], (0, 0, 1), CR if row == 0 else 'white', '#ffcf7a' if row == 0 else CR, 5, .3, 6); parts.append((k, 'body'))
# ---- the head: a heart, cream below
Hh = V(0, -.12, 3.22); f = Field(Hh - .62, Hh + .60, .021); f.ell(Hh + V(0, .02, .06), (.390, .340, .320)); f.ell(Hh + V(0, -.12, -.17), (.235, .200, .185), .13); [f.ell(Hh + V(.20 * x, -.14, -.06), (.165, .15, .14), .09) for x in (1, -1)]; f.limb((0, 0, 2.80), (0, -.06, 3.02), .19, .18, .06)
head = blob(f, 2100, GO, 0); q = head.p - Hh; fr = ss(-.10, -.20, q[:, 1]); hz = q[:, 2] - .16 * np.exp(-(q[:, 0] / .07) ** 2) * -1; dye(head, CR, ss(.10, .04, q[:, 2] - .28 * np.abs(q[:, 0])) * fr); dye(head, DK, ss(.20, .28, q[:, 2]) * ss(-.24, -.05, q[:, 1]) * .8); dye(head, '#ff8a6a', np.exp(-(((np.abs(q[:, 0]) - .255) / .065) ** 2 + ((q[:, 2] + .115) / .050) ** 2)) * fr * .75); parts.append((head, 'head')); th = tree(head)
for x in (1, -1):
    s_ = 'L' if x > 0 else 'R'; look = unit((x * .42, -1, .0)); P, _ = hit(th, Hh + V(.168 * x, -.30, .035) + look * 2, -look); R0 = .150; c = P - look * .075; rt = R(0, 8 * x, 0); e = eye((0, 0, 0), R0, look, VI, '#fff8e8', .48, 1, .6, None, 0, True, .90); e.p *= [1, 1, 1.18]; e.n = None; parts.append((at(e, c), 'head')); l_ = lids((0, 0, 0), R0, look, '#c96ad0', .20, .13, roll=12 * x, n=13, m=8); l_.p *= [1, 1, 1.18]; l_.n = None; parts.append((at(l_, c), 'lid' + s_)); r.head['lid' + s_] = c; r.bones['lid' + s_] = ('head', c)
    for i, (t_, L_) in enumerate(((22, .17), (44, .20), (66, .17))): t2 = t_ * D_; e0 = unit(look * math.cos(t2) * .95 + V(x, .25, 0) * math.sin(t2) + V(0, 0, .42)); p0 = c + e0 * R0 * 1.10; parts.append((horn([p0, p0 + (e0 + V(x * .4, -.3, .2)) * L_ * .5, p0 + (e0 * .8 + V(x * .55, -.3, .75)) * L_], .024, 5, DK, 4), 'lid' + s_))
    br = [hit(th, Hh + V(a_ * x, -3, b_), (0, 1, 0)) for a_, b_ in ((.05, .215), (.15, .260), (.255, .235))]; parts.append((lock([h_[0] + h_[1] * .02 for h_ in br], [.030, .044, .012], [.03, .034, .01], (0, -1, .2), DK, None, 5, .2, 6), 'head'))
    a_ = pipe([(.12 * x, -.24, 3.48), (.18 * x, -.34, 3.70), (.34 * x, -.40, 3.86), (.52 * x, -.40, 3.95), (.68 * x, -.32, 3.92), (.70 * x, -.24, 3.80), (.60 * x, -.24, 3.77)], [.040, .032, .028, .026, .024, .020, .018], 6, 16, DK); parts.append((a_, r.weigh(a_.p, ['ant' + s_, 'antb' + s_], .03))); k = ball((.575 * x, -.24, 3.775), .062, HO, 10, 8); glow(k, '#ffc84a', .30); parts.append((k, 'antb' + s_))
# ---- the maw: small when it is shut, a gate when she calls; honey at its corner
MZ, MH = Hh[2] - .170, .20; SL = float(hit(th, (0, -5, MZ), (0, 1, 0))[0][1] - hit(th, (0, -5, MZ - MH), (0, 1, 0))[0][1]) / MH; m, wj = mouth(th, (0, MZ), .27, MH, .10, lip='#d8325a', dark='#4a1a52', tongue='#ff7f9c', off=.012, n=17, m=10); parts.append((m, r.solid(m, 'head') * (1 - wj) + r.solid(m, 'jaw') * wj))
for x in (1, -1): P, N = hit(th, (.055 * x, -5, MZ), (0, 1, 0)); parts.append((horn([P + N * .005 + V(0, 0, .01), P + N * .02 - V(0, 0, .035), P + N * .012 - V(0, 0, .07)], .017, 6, 'cream', 3), 'head'))
Q = [hit(th, (x_, -5, z_), (0, 1, 0)) for x_, z_ in ((.112, MZ + .005), (.122, MZ - .05), (.120, MZ - .11))]; k = pipe([h_[0] + h_[1] * .014 for h_ in Q], [.016, .014, .024], 6, 5, HO, ends=('round', 'round')); glow(k, '#ffc83a', .4); parts.append((k, 'head'))
# ---- the crown of comb
rc = .325; cc = V(0, -.05, 3.44); top = []
def cell(a, z_, r_, out=0, cap=False): k = hexes([(r_, .10, '#d98a2e'), (r_, -.02, '#f0b04a'), (r_ * .94, -.035, WX), (r_ * .74, -.035, '#ffe6a6'), (r_ * .68, .010, '#c8661e')], (r_ * .70, .004), cap); a_ = a - 90; d = V(math.cos(a_ * D_), math.sin(a_ * D_), 0); b_ = hexes([(r_, -.10, '#d98a2e')] * 1 + [(r_ * .99, -.101, '#d98a2e')], (r_, -.10), True); b_ = at(b_, (0, 0, 0), rz(180)); b_.a[:] = 1; paint_(b_, '#d98a2e'); top.append(at(fuse([k, b_]), d * (rc + out) + V(0, 0, z_), R(0, 0, a) @ R(-10, 0, 0)))
for i in range(11): cell(i / 11 * 360, .06, .108)
for i in range(11): cell((i + .5) / 11 * 360, .222, .108, .028, i in (3, 7))
for i, a in enumerate((0, 65.45, 130.9, 229.1, 294.55)):
    cell(a, .384, .108, .056); k_ = 1.25 if i == 0 else 1.0; cell(a, .384 + .150 * k_, .088 * k_, .085)
    if i: d = V(math.sin(a * D_), -math.cos(a * D_), 0); top.append(glow(ball(d * (rc + .145) + V(0, 0, .665), .048, HO, 8, 6), '#ffc83a', .3))
for a, L in ((14, .20), (-26, .14), (72, .17), (-80, .22), (150, .16), (-140, .2)): d = V(math.sin(a * D_), -math.cos(a * D_), 0); k = pipe([d * (rc + .03) + V(0, 0, .04), d * (rc + .055) + V(0, 0, -.02), d * (rc + .055) + V(0, 0, -L * .8)], [.040, .030, .038], 6, 5, HO, ends=('round', 'round')); glow(k, '#ffc83a', .40); top.append(k)
top.append(paint_(ball((0, 0, .10), (rc * .96, rc * .96, .22), HO, 14, 7), '#c8661e')); jw_ = ball((0, 0, 0), (.055, .04, .068), '#ff3f8a', 8, 6).facet(); jw_.a[:] = .35; top.append(at(jw_, V(0, -rc - .15, .572))); parts.append((at(fuse(top), cc, R(-7, 0, 0)), 'crown'))
# ---- arms in long gloves, the other legs, the dipper
def fingers(E_, d, x, close): o = [ball(E_ + d * .05, (.070, .078, .066), DK, 9, 7)]; o += [horn([E_ + d * .08 + V(b_, 0, c_), E_ + d * .17 + V(b_ * 1.6, 0, c_ * 1.2 - .02 * close), E_ + d * (.24 - .09 * close) + V(b_ * 1.4 - .02 * x * close, 0, c_ - .06 * close)], .026, 5, DK, 5) for b_, c_ in ((0, .045), (.045, -.01), (-.045, -.01))]; return fuse(o)
for x, s_ in ((1, 'L'), (-1, 'R')):
    A_, B_, E_ = r.head['arm' + s_], r.head['fore' + s_], r.head['hand' + s_]; k = pipe([A_ + V(-.12 * x, .02, .02), A_, lerp(A_, B_, .6), B_, lerp(B_, E_, .5), E_], [.085, .078, .066, .070, .056, .048], 8, 14, GO); t_ = np.linalg.norm(k.p - A_, axis=1); gl_ = ss(.24, .27, t_); dye(k, DK, gl_); dye(k, VI, gl_ * ss(.1, .9, k.normals()[:, 2]) * .5); parts.append((k, r.weigh(k.p, ['arm' + s_, 'fore' + s_], .04))); cf = lerp(A_, B_, .52); parts.append((at(turn([(.070, -.04), (.100, -.03), (.108, .02), (.092, .045), (.066, .04)], 11, CR), cf, aim(B_ - A_)), 'arm' + s_)); parts.append((fingers(E_, unit(V(.02 * x, -1, .12)), x, 1 if x < 0 else 0), 'hand' + s_))
    A_, B_, E_ = r.head['leg' + s_], r.head['shin' + s_], r.tip['shin' + s_]; k = pipe([A_ + V(-.06 * x, -.02, .05), A_, lerp(A_, B_, .6), B_, lerp(B_, E_, .5), E_, E_ + V(-.02 * x, -.10, -.06)], [.075, .070, .058, .062, .050, .036, .014], 7, 15, DK); parts.append((k, r.weigh(k.p, ['leg' + s_, 'shin' + s_], .04)))
    for i, (u, rr) in enumerate(((.10, .105), (.28, .085), (.02, .075))): pb = ball(lerp(B_, E_, u) + V(.05 * x, .05 - .05 * i, .03 * (i == 2)), rr, '#ff9a2a', 9, 7, .12, i + 3); spots(pb, '#ffe45a', i, 26, .5); pb.a[:] = .52; parts.append((pb, 'shin' + s_))
    A_, B_, E_ = r.head['mid' + s_], r.head['midb' + s_], r.tip['midb' + s_]; k = pipe([A_ + V(-.05 * x, .05, .02), A_, B_, lerp(B_, E_, .6), E_ + V(0, 0, .02)], [.060, .056, .050, .038, .014], 7, 10, DK); parts.append((k, r.weigh(k.p, ['mid' + s_, 'midb' + s_], .03)))
DP = r.head['dip']; hn = pipe([(0, 0, -.72), (0, 0, -.2), (0, 0, .62)], [.034, .030, .036], 7, 4, 'palewood'); streaks(hn, 'bark', 3, 2, 6, .4, .1, .6); pf = [(0, .56)]
for i in range(6): w = .20 * math.sin((i + .8) / 6.6 * math.pi) ** .7; z_ = .60 + i * .082; pf += [(w * .62, z_ - .012), (w, z_ + .010), (w, z_ + .040), (w * .62, z_ + .060)]
bl = turn(pf + [(.0, 1.10)], 14, 'palewood'); dye(bl, 'bark', ss(.13, .09, np.hypot(bl.p[:, 0], bl.p[:, 1])) * .5); hc = ball((0, 0, .98), (.185, .185, .15), HO, 14, 8); hc.p[:, 2] = np.maximum(hc.p[:, 2], .90 + .06 * np.cos(np.arctan2(hc.p[:, 1], hc.p[:, 0]) * 4)); hc.n = None; glow(hc, '#ffc83a', .38); dr_ = [glow(pipe([(math.cos(a) * .15, math.sin(a) * .15, .97), (math.cos(a) * .215, math.sin(a) * .215, .88), (math.cos(a) * .215, math.sin(a) * .215, .88 - L)], [.045, .036, .042], 6, 6, HO, ends=('round', 'round')), '#ffc83a', .38) for a, L in ((-1.8, .22), (.3, .12), (1.7, .30), (3.4, .15))]; bw_ = lock([(0, -.045, .50), (.12, -.07, .42), (.10, -.07, .24)], [.05, .08, .07], [.012] * 3, (0, -1, 0), '#e0559a', '#b03a80', 5, .1, 5); bw2 = mirror(copy(bw_)); kn = ball((0, -.045, .50), .042, '#e0559a', 7, 5); pm = metal(ball((0, 0, -.74), .055, n=8, m=6), 'gold')
parts.append((at(fuse([hn, bl, hc, *dr_, bw_, bw2, kn, pm]), DP, R(4, 0, 0)), 'dip'))
# ---- four great wings
wf = insect_wing(2.05, .92, '#a8d8f6', '#ff9ade', 'amber', nu=15, nv=7, r=.022, a=.84); wb = insect_wing(1.45, .78, '#f6dca0', '#ffb45a', 'amber', nu=13, nv=7, r=.020, a=.84, cut=0)
for x, s_ in ((1, 'L'), (-1, 'R')):
    for w_, n, M in ((wf, 'wf', R(0, 0, 24) @ R(0, -34, 0) @ R(-58, 0, 0)), (wb, 'wb', R(0, 0, 30) @ R(0, 10, 0) @ R(-52, 0, 0))): k = at(w_, (0, 0, 0), M); k = k if x > 0 else mirror(k); parts.append((at(k, r.head[n + s_]), n + s_))
r.one(parts, reach=.30, ground=None, ao=.55, low=.35)
# ================================================================ movements
RH, LH = ('armR', 'foreR', 'handR'), ('armL', 'foreL', 'handL'); HR, HL = r.head['handR'], r.head['handL']; FR, SR_ = r.head['armR'], r.head['armL']
def flap(p, t, amp=26, mean=2, rate=5.0):
    a = amp * math.sin(TAU * rate * t) + mean; b_ = amp * .8 * math.sin(TAU * rate * t - .9) + mean; k = 9 * math.cos(TAU * rate * t)
    for s_, sg in (('L', 1), ('R', -1)): p.rot('wf' + s_, k * .5, sg * a, 0); p.lift('wf' + s_, a * .45); p.rot('wb' + s_, k * .5, sg * b_, 0); p.lift('wb' + s_, b_ * .45)
def face(p, u, lid=0, jaw=.12, blink=()):
    k = 14 + lid + sum(52 * bump(u, b - .02, b, b + .03) for b in blink); p.rot('lidL', k); p.rot('lidR', k); a = MH * .94 * (1 - jaw); p.move('jaw', 0, a * SL, a)
def feel(p, u, a=6, turns=2, back=0): [(p.rot('ant' + s_, a * S(u * turns + o) - back, 0, a * .6 * S(u * turns + o + .2)), p.rot('antb' + s_, a * 1.5 * S(u * turns + o - .12) - back * .5)) for s_, o in (('L', 0), ('R', .22))]
def legs(p, u, a=5, turns=1, back=0, curl=0): [(p.rot('leg' + s_, back + a * S(u * turns + o)), p.rot('shin' + s_, back * .7 + curl + a * 1.4 * S(u * turns + o - .15)), p.rot('mid' + s_, back * .3 + a * .8 * S(u * turns + o + .3)), p.rot('midb' + s_, a * S(u * turns + o + .15) - curl * .5)) for s_, o in (('L', 0), ('R', .4))]
def gown(p, u, sw=4, turns=2, swing=0, side=0): p.rot('abd', swing * .5 + sw * S(u * turns - .10), 0, side * .5 + sw * .6 * S(u * turns * .5, .1)); p.rot('abd2', swing * .6 + sw * 1.2 * S(u * turns - .22), 0, side * .6 + sw * .7 * S(u * turns * .5, 0)); p.rot('abd3', swing * .7 + sw * 1.5 * S(u * turns - .34), 0, side * .6 + sw * .8 * S(u * turns * .5, -.1))
GN = GRUB[1]
def grub(p, k): d = GN * (-.17 * (1 - k)); p.move('grub', *d)
def idle(u, p):      # she hangs and looks down on you; stirs the air with her dipper; the grub peeps
    flap(p, u * 4.0); face(p, u, 4 * S(u, .2), .10 + .04 * S(u * 2), (.34, .80)); feel(p, u); legs(p, u, 4, 2); gown(p, u, 4); p.move('body', .05 * S(u), .03 * S(u, .3), .09 * S(u * 2)); p.rot('body', 2 + 2 * S(u * 2, .2), 5 * S(u, .1), 3 * S(u, .25)); p.rot('head', 3 * S(u * 2, .05) + 3, 10 * S(u, .35), 5 * S(u, .4)); G, P = fk(p); reach(p, RH, P['handR'] + V(.05 * S(u * 2), .05 * S(u * 2, .25), .05 * S(u * 2, .1)), None, (-1, .3, -.6), 1); reach(p, LH, P['handL'] + V(.04 * S(u), .04 * S(u, .3), .06 * S(u * 2, .3)), None, (1, .3, -.6), 1); p.rot('handL', 14 * S(u * 2, .1), 0, 0); p.rot('dip', 7 * S(u * 2, .15), 0, 7 * S(u * 2, .4)); w = key(u, (0, 0), (.10, 0), (.18, 1), (.46, 1), (.52, 0), (1, 0)); grub(p, .15 + .95 * w); p.rot('grub', 0, 26 * S(u * 4) * w, 0)
def fly(secs, lean, bob):
    def f(u, p): flap(p, u * secs, 30); face(p, u, 6, .1); legs(p, u, 5, 1, lean * .8); feel(p, u, 5, 1, lean * .7); grub(p, .0); p.move('body', .03 * S(u), 0, bob * S(u, .1)); p.rot('body', lean + 2 * S(u, .3), 2 * S(u), 3 * S(u, .25)); p.rot('head', -lean * .75); gown(p, u, 4, 1, lean * .30); reach(p, RH, lerp(HR, FR, .1) + V(-.10, .20 + .03 * S(u), -.25), None, (-1, .5, -.2), .8); p.rot('dip', -lean * 1.2, 0, -10)
    return f
def swat(u, p):      # the dipper goes up behind her and comes down before her: lands at .47
    flap(p, u * 1.4, 28 + 10 * bump(u, .1, .35, .5)); g_ = key(u, (0, 0), (.28, 1), (.37, 1), (.47, 0), (1, 0)); t = key(u, (0, 0), (.37, 0), (.47, 1), (.60, 1), (1, 0)); face(p, u, 14 * g_ + 10 * t, .1 + .7 * t); feel(p, u, 4, 2, 14 * t); legs(p, u, 4, 1, 10 * g_ - 8 * t); grub(p, 0); p.move('body', 0, .24 * g_ - .75 * t, .16 * g_ - .42 * t); p.rot('body', -10 * g_ + 34 * t, -26 * g_ + 24 * t); p.rot('head', 8 * g_ - 22 * t, 20 * g_ - 18 * t); gown(p, u, 3, 1, -14 * g_ + 22 * t); G, P = fk(p); sh = P['armR']; q = lerp(sh + V(-.25, .22, .80), sh + V(.20, -.90, -.10), t); q = q + V(-.10, -.35, .45) * bump(u, .37, .42, .47); reach(p, RH, q, None, (-1, .4, 0), max(g_, t)); reach(p, LH, P['armL'] + V(.55, -.40 * g_ + .30 * t, .10), None, (1, .4, -.4), max(g_, t) * .9)
    M = R(-52, 0, -10) if t == 0 else R(lerp(-52, 104, t), 0, -10 * (1 - t)); w = max(g_, t); G, P = fk(p); M0 = G['handR']; world(p, 'dip', _slerp(M0, M, w))
def sting(u, p, held=None):      # leans back, the gown swings up under her and the sting goes forward: lands at .48
    flap(p, u * (1.6 if held is None else .4), 28); u = u if held is None else held; g_ = key(u, (0, 0), (.30, 1), (.38, 1), (.48, 0), (1, 0)); t = key(u, (0, 0), (.38, 0), (.48, 1), (.60, .95), (1, 0)); face(p, u, 16 * g_, .1 + .8 * t); feel(p, u, 4, 2, -10 * t); legs(p, u, 4, 1, 14 * g_ - 34 * t); grub(p, 0); p.move('body', 0, .34 * g_ - .70 * t, .26 * g_ + .10 * t); p.rot('body', 18 * g_ - 34 * t); p.rot('head', -12 * g_ + 34 * t); gown(p, u, 2, 1, 22 * g_ - 62 * t); p.rot('sting', -12 * t); G, P = fk(p)
    for c, x in ((RH, -1), (LH, 1)): reach(p, c, P[c[0]] + V(.62 * x, .10 + .2 * t, .16 + .1 * t), None, (x, .4, -.4), max(g_, t) * .9)
def cast(u, p):      # arms cross, then thrown wide: the air is full of pollen from .50
    flap(p, u * 1.8, 26 + 14 * bump(u, .2, .6, 1)); g_ = key(u, (0, 0), (.26, 1), (.40, 1), (.50, 0), (1, 0)); t = key(u, (0, 0), (.40, 0), (.52, 1), (.80, 1), (1, 0)); face(p, u, 40 * g_ - 8 * t, .1 + .75 * t); feel(p, u, 6 + 8 * t, 6); legs(p, u, 4 + 5 * t, 3); grub(p, t); gown(p, u, 3 + 4 * t, 4, 14 * g_ - 12 * t); p.move('body', 0, 0, -.14 * g_ + .24 * t); p.rot('body', 12 * g_ - 12 * t); p.rot('head', 14 * g_ - 12 * t); G, P = fk(p)
    for c, x in ((RH, -1), (LH, 1)): b_ = P[c[0]]; reach(p, c, lerp(b_ + V(-.42 * x, -.50, -.10), b_ + V(.70 * x, -.22, .42), t), None, (x, .3, -.6), max(g_, t))
    p.rot('dip', 0, 0, 16 * g_ - 26 * t)
def call(u, p):      # the dipper held high, head back, the maw wide: she calls from .35 to .80; the drones come at .55
    flap(p, u * 2.2, 24 + 16 * bump(u, .15, .5, .95)); g_ = key(u, (0, 0), (.18, 1), (.26, 1), (.36, 0), (1, 0)); t = key(u, (0, 0), (.26, 0), (.38, 1), (.82, 1), (1, 0)); q = S(u * 24) * t; face(p, u, 20 * g_ + 26 * t, .1 + 1.15 * t + .10 * q); feel(p, u, 10 * t + 4, 8, -12 * t); legs(p, u, 4, 3); grub(p, t); p.rot('grub', 0, 30 * S(u * 9) * t, 0); gown(p, u, 3, 4, 12 * g_ - 10 * t); p.move('body', .012 * q, 0, -.16 * g_ + .34 * t); p.rot('body', 14 * g_ - 12 * t); p.rot('head', 16 * g_ - 24 * t, 0, 1.5 * q); G, P = fk(p); reach(p, RH, lerp(P['armR'] + V(-.35, -.45, -.25), P['armR'] + V(-.26, -.24, .92), t), None, (-1, .2, 0), max(g_, t)); reach(p, LH, lerp(P['handL'], P['armL'] + V(.70, -.12, -.05), t), None, (1, .3, -.6), t); w = max(g_, t); G, P = fk(p); world(p, 'dip', _slerp(G['handR'], R(-6 + 14 * S(u * 6) * t, 0, 10 * S(u * 6, .25) * t), w))
def honey(u, p):      # cheeks full, leans far back, spits a great gout forward and down: leaves at .52
    flap(p, u * 1.8, 26); g_ = key(u, (0, 0), (.30, 1), (.43, 1), (.52, 0), (1, 0)); t = key(u, (0, 0), (.43, 0), (.53, 1), (.74, 1), (1, 0)); face(p, u, 34 * g_ + 6 * t, .1 - .1 * g_ + 1.05 * t); feel(p, u, 4, 2, 22 * t - 10 * g_); legs(p, u, 4, 1, 12 * t); grub(p, 0); gown(p, u, 3, 2, -22 * g_ + 26 * t); p.move('body', 0, .28 * g_ - .40 * t, .22 * g_ - .20 * t); p.rot('body', -22 * g_ + 34 * t); p.rot('head', -22 * g_ + 6 * t + 2 * S(u * 16) * t); G, P = fk(p)
    for c, x in ((RH, -1), (LH, 1)): b_ = P[c[0]]; reach(p, c, lerp(b_ + V(.30 * x, -.42, .10), b_ + V(.62 * x, .36, .05), t), None, (x, .3, -.5), max(g_, t))
def hurt(u, p):
    flap(p, u * .6, 18, 12 * bump(u, 0, .2, 1)); g_ = key(u, (0, 0), (.2, 1), (.55, .4), (1, 0)); face(p, u, 46 * g_, .1 + .7 * g_); feel(p, u, 12, 2); legs(p, u, 4, 1, 16 * g_); grub(p, 0); gown(p, u, 2, 1, -20 * g_); p.move('body', .05 * g_, .26 * g_, -.05 * g_); p.rot('body', -16 * g_, 14 * g_, 5 * g_); p.rot('head', -14 * g_, -16 * g_, 10 * g_); p.move('crown', 0, 0, .08 * bump(u, .05, .3, .6)); p.rot('crown', 0, 0, 10 * bump(u, .05, .3, .8)); G, P = fk(p); reach(p, LH, P['head'] + V(.22, -.40, .15), None, (1, .2, -.4), .8 * g_)
def death(u, p):      # the wings stop, she sinks in a swoon, hand to her brow, onto her side; the crown rolls away
    a = key(u, (0, 0), (.16, .12), (.56, 1), (1, 1)); w = key(u, (0, 1), (.15, .8), (.40, 0), (1, 0)); flap(p, u * 2.6, 26 * w, 0); fd = 1 - w
    for s_, sg in (('L', 1), ('R', -1)): p.rot('wf' + s_, 0, sg * -10 * fd, 0); p.lift('wf' + s_, -104 * fd); p.rot('wb' + s_, 0, sg * -10 * fd, 0); p.lift('wb' + s_, -58 * fd)
    face(p, u, key(u, (0, 0), (.08, 40), (.25, 20), (.60, 62), (1, 62)), key(u, (0, .1), (.08, .9), (.40, .6), (.62, .25), (1, .25))); feel(p, u, 8 * w + 1, 3, -14 * a); legs(p, u, 5 * w, 3, -10 * a, 26 * a); grub(p, key(u, (0, 0), (.72, 0), (.80, 1), (1, 1))); p.rot('grub', 0, 34 * bump(u, .80, .86, .92) - 34 * bump(u, .90, .95, 1.0), 0); p.move('body', .3 * a, .25 * a, 0); p.rot('body', -14 * bump(u, 0, .14, .4), 0, 0); p._put('body', rz(-24 * a) @ ry(74 * a)); p.rot('head', 6 * a, 0, 14 * a); p.rot('abd', -14 * a, 0, 8 * a); p.rot('abd2', -20 * a, 0, 5 * a); p.rot('abd3', -24 * a); G, P = fk(p); reach(p, LH, P['head'] + G['head'] @ V(.10, -.42, .22), None, (1, 0, .4), key(u, (0, 0), (.20, 1), (.45, 1), (.62, .3), (1, .3))); reach(p, RH, P['armR'] + G['body'] @ V(-.62, -.35, -.10), None, (0, .3, .5), a)
def ground_(name, soft=.008):
    Q, T = r.clips[name]; n = len(Q)
    for f_ in range(n): u = f_ / (n - 1); z = np.quantile(r.posed(name, f_)[:, 2], soft); k = np.interp(u, [0, .12, .24, .36, .46, .56, .62, .68, .74, 1], [0, .02, .16, .46, .78, 1.0, .965, 1.0, 1.0, 1.0]); T[f_, r.ix('root'), 2] += (.0 - z) * k
r.clip('idle', 4.0, idle); r.clip('walk', 1.2, fly(1.2, 12, .06)); r.clip('run', .8, fly(.8, 26, .07)); r.clip('attack', 1.40, swat, False); r.clip('attack2', 1.60, sting, False); r.clip('cast', 1.80, cast, False); r.clip('call', 2.20, call, False); r.clip('honey', 1.80, honey, False); r.clip('hit', .60, hurt, False); r.clip('death', 2.60, death, False); ground_('death')
part(r, 'windup', 'attack2', 0, .60); r.clip('great_sting', .4, lambda u, p: sting(u, p, .54))      # the rush with the sting before her, goes round
when(r, 'attack', 'dip', DP + V(0, 0, .95)); when(r, 'attack2', 'sting', V(0, -.60, .42))
r.save(OUT)
