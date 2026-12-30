"""giant_spider, Moonwhisper Woods: a jewel on eight legs. 1.1 m high, 2.4 wide."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *; from rig import *; from many import *; from aid import *
OUT = args()[0]
b = Many(h=.58, body=(.66, .60, .36), abdomen=(1.06, .88, .78), reach=(1.05, .94, .90, 1.10), knee=1.02, fan=(44, 14, -20, -62), lift=30, feelers=True, head=.30, jaw=.17); J = b.J; H = J['body']; D = J['head']
BL, DP, VI, LT, GL, PK = '#2f62f2', '#2b2fa0', '#7a46e6', '#6fb0ff', '#59f5ea', '#ff8ad0'
# front body: a cut stone's soft shield, the brow raised over the eyes
f = Field(H - .55, H + .55, .0125); f.ell(H + V(0, .04, 0), (.25, .28, .145)); f.ell(H + V(0, -.20, .065), (.205, .17, .135), .06); f.ell(H + V(0, .10, .09), (.13, .14, .09), .05); f.ell(H + V(0, -.02, .135), (.02, .12, .03), .03, cut=True)
for x in (1, -1): f.ell(H + V(.10 * x, -.335, .11), (.075, .05, .075), .03); f.ell(H + V(.20 * x, .06, .035), (.09, .20, .07), .05)
fr = blob(f, 1100, BL, 1); q = fr.p - H; dye(fr, DP, ss(.02, -.10, q[:, 2])); dye(fr, VI, ss(.12, .30, q[:, 1]) * .7); dye(fr, LT, np.exp(-((np.abs(q[:, 0]) - .13) ** 2 + (q[:, 1] + .02) ** 2) / .009) * ss(.05, .1, q[:, 2]) * .8)
K = 1.22; big = lambda k: at(k, H, (-7, 0, 0), K); fr.p = fr.p - H; fr = big(fr); parts = [(fr, 'body')]
E1 = [gem_eye(H + V(.098 * x, -.352, .105), .078, (.28 * x, -1, .10), '#7ff8ff', a=.12) for x in (1, -1)]; pup = [at(ball((0, 0, 0), (.030, .012, .044), 'ink', 8, 5), H + V(.098 * x, -.352, .105) + unit((.10 * x, -1, .06)) * .088, (0, 0, 6 * x)) for x in (1, -1)]; gl = [shine(H + V(.098 * x + .018, -.352, .105) + unit((.10 * x, -1, .42)) * .092, .014, 'white', .02, 6, 4) for x in (1, -1)]
E2 = [gem_eye(H + V(.196 * x, -.275, .125), .052, (.8 * x, -1, .3), PK, a=.12) for x in (1, -1)] + [gem_eye(H + V(.062 * x, -.302, .200), .038, (.3 * x, -1, .7), PK, a=.12) for x in (1, -1)] + [gem_eye(H + V(.155 * x, -.215, .190), .026, (.6 * x, -.5, 1), '#7ff8ff', a=.12) for x in (1, -1)]

for e in E1 + E2 + pup + gl: e.p = e.p - H; parts.append((big(e), 'body'))
for s, x in (('L', 1), ('R', -1)):      # fangs in fluffy cheeks, two little mittens
    a, t = J['jaw' + s], b.tip['jaw' + s]; ch = ball(a + V(0, .01, .01), (.062, .07, .075), LT, 9, 7); parts += [(ch, 'jaw' + s), (dye(horn([a + V(0, -.02, -.03), lerp(a, t, .6) + V(.012 * x, -.03, 0), t + V(-.022 * x, .02, 0)], .036, 7, 'cream', 5), PK, 0), 'jaw' + s)]
    a, t = J['feel' + s], b.tip['feel' + s]; m = lerp(a, t, .45) + V(.03 * x, -.05, .07); parts += [(pipe([a, m, t], [.026, .030, .036], 7, 5, BL), 'feel' + s), (ball(t, (.052, .055, .05), '#d9ccff', 8, 6), 'feel' + s)]
# hind body: a great drop of glass on its side, two shoulders, a dark keel; modelled lying, then lifted
A = J['abdomen']; tl = R(30, 0, 0); AK = 1.12; f = Field(V(-.55, -.18, -.52), V(.55, 1.15, .56), .0165); f.chain([V(0, .02, .02), V(0, .36, .05), V(0, .62, .03), V(0, .90, -.05)], [.15, .335, .27, .07], .10); [f.ell(V(.15 * x, .24, .12), (.21, .25, .22), .08) for x in (1, -1)]; f.ell(V(0, .30, .44), (.035, .34, .10), .07, cut=True); f.push(lambda X, Y, Z: .012 * np.sin(Y * 26) * ss(-.02, -.18, Z))
hb = blob(f, 1500, BL, 1); q = hb.p; r_ = np.linalg.norm(q[:, [0]], axis=1); dye(hb, LT, ss(.18, .40, q[:, 2]) * ss(.65, .1, q[:, 1]) * .75); dye(hb, VI, ss(.45, .85, q[:, 1])); dye(hb, DP, ss(-.02, -.26, q[:, 2]) * .9); dye(hb, PK, ss(.80, .95, q[:, 1]) * .8)
mk = []      # the signs: a moon, a row of drops, curls on both flanks
put = lambda sh, at_, out, **k: mk.append(lay(hb, sh, at_, out, **{**dict(up=(0, 1, 0), lift=.010), **k}))
put(moon(.150, .52, GL, .06, 16, -90), (0, .30, .40), (0, -.05, 1)); put(dot(.040, PK, .06, 9), (0, .335, .40), (0, 0, 1)); put(star(.055, 4, .4, '#fff2b0', .04), (0, .56, .34), (0, .35, 1)); put(dot(.024, GL, .06), (0, .665, .30), (0, .5, 1)); put(dot(.018, GL, .06), (0, .735, .24), (0, .7, 1)); put(moon(.085, .5, PK, .08, 14, 90), (0, .80, .10), (0, 1, .35), up=(0, 0, 1))
for x in (1, -1):
    put(curl(.098, 1.25, .036, GL, .08), (.27 * x, .26, .22), (.9 * x, -.05, .75), up=(0, 1, 0)) if x > 0 else put(at(curl(.098, 1.25, .036, GL, .08), (0, 0, 0), (0, 0, 0), (-1, 1, 1)), (.27 * x, .26, .22), (.9 * x, -.05, .75))
    put(stroke([(-.02 * x, -.17), (.03 * x, -.05), (.02 * x, .10), (-.05 * x, .20)], [.008, .034, .026, .006], GL, .10), (.29 * x, .50, .02), (1 * x, .10, .25)); put(dot(.026, PK, .08), (.335 * x, .30, -.03), (1 * x, 0, .0)); put(dot(.018, PK, .08), (.32 * x, .40, -.06), (1 * x, .1, -.1)); put(dot(.020, GL, .08), (.17 * x, .60, .23), (.7 * x, .4, 1)); put(dot(.014, GL, .08), (.13 * x, .69, .19), (.6 * x, .5, 1))
hind = fuse([hb, *mk]); hind = at(hind, A, tl, AK); parts.append((hind, 'abdomen')); sp_ = [at(horn([(0, 0, 0), (.0, .07, .0), (0, .13, .02)], .034, 6, PK, 4), A + tl @ V(x, .90, z) * AK, tl @ R(0, 0, a)) for x, z, a in ((0, -.03, 0), (.045, -.07, -16), (-.045, -.07, 16))]; parts += [(s, 'rear') for s in sp_]
# the ruff between the two, white and lilac
col = ball(A + V(0, -.09, .03), (.235, .13, .205), '#cdb8ff', 14, 9); col.normals(); rf = fur_on(col, 90, .21, .095, lambda P_, N_: unit(N_ * [1, 0, 1] + V(0, -.10, .1)) + V(0, .55, 0), '#b79cff', '#fff4ff', lambda P_, N_: ss(-.35, .05, N_[:, 2]) * ss(-.75, -.3, N_[:, 1]), 4, .75, 2); parts += [(col, 'body'), (rf, 'body')]
crown_ = fur_on(fr, 12, .15, .07, (0, .7, .4), LT, '#ffffff', lambda P_, N_: ss(.14, .22, P_[:, 2] - H[2]) * ss(.02, -.10, P_[:, 1]) * ss(.14, .05, np.abs(P_[:, 0])), 2, .8, 2); parts.append((crown_, 'body'))
# legs: thick thighs, glowing joints, pale bands, violet feet; one of them wears a sock
for i, s in b.FEET:
    L = b.leg(i, s, .074, BL, GL, .10, 7, [(.62, 1.05, .60), (.64, .84, .40), (.40, .46, .08)], None, .86, 5); a = b.line(i, s)
    for j, (k, bn) in enumerate(L):
        if getattr(k, 'a', None) is not None and k.a.min() < 1: continue
        n_ = 'l%da%s' % (i, s); seg = {'a': 0, 'b': 1, 'c': 2}[bn[2]]; e = a[seg + 1] - a[seg]; t = (k.p - a[seg]) @ e / (e @ e); up_ = k.normals()[:, 2]; dye(k, DP, ss(.1, -.7, up_) * .7); dye(k, LT, ss(.2, .9, up_) * ss(.12, .30, t) * ss(.85, .6, t) * .55)
        if seg == 2: dye(k, VI, ss(.1, .5, t)); dye(k, PK, ss(.62, .95, t))
    parts += L
    P0, P1 = a[1], a[2]; e = P1 - P0; b2 = at(turn([(.060, -.030), (.074, 0), (.060, .030)], 8, '#d9ccff'), lerp(P0, P1, .40), aim(e)); parts.append((b2, 'l%db%s' % (i, s)))
    if (i, s) == (3, 'R'):      # the sock: knitted silk, pink and white, too large
        u, v = a[2], a[3]; w = v - u; so = turn([(.050, .30), (.058, .42), (.060, .60), (.054, .80), (.050, .92), (.030, 1.0)], 9, 'white'); so.p[:, 2] = so.p[:, 2] * np.linalg.norm(w); z = so.p[:, 2] / np.linalg.norm(w); so = subdivide(so, 1); z = so.p[:, 2] / np.linalg.norm(w); dye(so, 'rose', (np.sin(z * 38) > 0).astype(float)); top = turn([(.050, -.03), (.074, -.02), (.078, .02), (.052, .035)], 9, 'white'); top.p[:, 2] += .33 * np.linalg.norm(w); parts.append((at(fuse([so, top]), u, aim(w)), 'l3cR'))
b.one(parts, reach=.13, rays=14)
def glint(u, p, s): p.rot('head', 0, 0, 5 * bump(u, .30, .36, .52) - 5 * bump(u, .72, .78, .92))
b.idle(also=glint); b.walk(secs=.93); b.run(secs=.43); b.bite(); b.rear(); b.call(); b.spin(); b.pounce(); b.flinch(); b.fall()
beats(b, attack=.40, attack2=.62, web=.87); b.save(OUT)
