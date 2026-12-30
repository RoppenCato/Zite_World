"""Goblins of the valley: the head they share, each with another nose, brow, chin.  head(m, ...) gives [(skin, weights)], the head's tree for what is laid on it"""
from foe import *; from man import *
def head(m, sk='goblin', dk='#4f9a4a', wide=1.0, long=1.0, nose=((0, -.130, .165), (0, -.205, .135), (0, -.255, .085)), nr=(.028, .032, .038), brow=1.0, chin=1.0, eyes=True, er=.037, iris='amber', grin=0.0, warts=3, seed=1, tris=1700, teeth=((-.058, 1.0), (.052, .9), (.022, .6)), blushing='#ff8a5a'):
    J = m.J; H = J['Head']; Z = lambda x, y, z: H + V(x * wide, y, z * long); f = Field(H - .32, H + .44, .0088); f.ell(Z(0, .02, .17), (.150 * wide, .150, .140 * long)); f.ell(Z(0, -.045, .10), (.150 * wide, .110, .085 * long), .05); f.ell(Z(0, -.09 - .02 * (chin - 1), .045 - .02 * (chin - 1)), (.090 * wide, .070 * chin, .045 * chin), .04)
    for x in (1, -1): f.limb(Z(.012 * x, -.155, .172 - .012 * brow), Z(.125 * x, -.090, .222 + .012 * brow), .030 * brow, .022, .016); f.ell(Z(.098 * x, -.085, .10), (.045, .045, .038), .03); f.ell(Z(.062 * x, -.135, .145), (.045, .040, .040), .012, cut=True)
    N = [Z(*q) for q in nose]; f.chain(N, nr, .018); [f.ell(N[-1] + V(.026 * x * nr[-1] / .038, .036, .008), V(.021, .023, .017) * nr[-1] / .038, .012) for x in (1, -1)]; [f.ell(N[-1] + V(.018 * x, .012, -.034) * nr[-1] / .038, V(.009, .012, .010) * nr[-1] / .038, .004, cut=True) for x in (1, -1)]
    mz = lambda x: .046 + np.abs(x) * (.16 + grin) - .01 * np.sign(x) * (grin > 0); X = np.linspace(-.100, .100, 7); f.chain([Z(x, -.170 + abs(x) ** 1.6 * 2.2, mz(x)) for x in X], [.006] + [.011] * 5 + [.006], .008, cut=True); [f.limb(Z(.105 * x, -.115, mz(.1) + .004), Z(.112 * x, -.100, mz(.1) + .040), .006, .004, .008, cut=True) for x in (1, -1)]
    g = rng(seed)
    for i in range(warts): a = g.uniform(-1, 1); f.ell(Z(a * .12, -.115 + abs(a) * .05, .055 + g.uniform(0, .05) + .13 * (i % 2)), V(1, 1, 1) * g.uniform(.009, .014), .008)
    s = blob(f, tris, sk); q = (s.p - H) / V(wide, 1, long); dye(s, '#e4dc62', ss(.10, .02, q[:, 2]) * ss(0, -.1, q[:, 1]) * .5); tip = N[-1]; dye(s, blushing, np.exp(-((s.p - tip) ** 2).sum(1) / .0024) * .8); dye(s, '#ff9a6a', np.exp(-(((np.abs(q[:, 0]) - .105) / .03) ** 2 + ((q[:, 2] - .095) / .025) ** 2)) * ss(-.04, -.09, q[:, 1]) * .45); dye(s, '#4c2148', ss(.015, .007, np.abs(q[:, 2] - mz(q[:, 0]))) * ss(-.085, -.10, q[:, 1]) * ss(.112, .098, np.abs(q[:, 0])) * (np.abs(q[:, 0]) < .112)); spots(s, dk, seed + 2, 22, .32, .06, ss(-.05, .1, q[:, 1]) * .7 + .12); dye(s, dk, ss(.150, .125, q[:, 2]) * 0 + np.exp(-(((np.abs(q[:, 0]) - .062) / .05) ** 2 + ((q[:, 2] - .145) / .045) ** 2)) * ss(-.06, -.10, q[:, 1]) * .55)
    ja = ss(.052, .034, q[:, 2] - np.abs(q[:, 0]) * .10) * ss(-.02, -.09, q[:, 1]); o = [(s, m.share(s, {'Head': 1 - ja, 'jaw': ja}))]
    if eyes:
        for x, k in ((1, 1.0), (-1, .88)): c = Z(.062 * x, -.116, .146); l_ = 'lid' + ('L' if x > 0 else 'R'); m.head[l_] = c; m.bones[l_] = ('Head', c); look = (x * .16, -1, .02); o += [(eye(c, er * k, look, iris, '#fff2c0', .36, 1, .35, None, 0, True, .74), 'Head'), (lids(c, er * k, look, dk, .20 if x > 0 else .28, .16, roll=20 * x), l_)]
    for x, k in teeth: a = Z(x, -.150 + abs(x) ** 1.6 * 2.2, 0); o.append((horn([a + V(0, 0, .036), a + V(0, -.010, .066 * k + .01), a + V(x * .06, -.004, .036 + .058 * k)], .0115, 6, 'cream', 4), 'jaw'))
    return o, tree(s), Z
def ears(m, sk='goblin', L=.33, W=.17, turn_=(18, 35), root=(.118, .0, .155), notch=True, ring_=1, inner='#ff9a7a'):
    H = m.J['Head']; o = []
    for x in (1, -1):
        e = leaf(L, W, sk, .10, .35, 7, inner, .34, 0, .013); 
        if notch and x < 0: k = np.exp(-((e.p[:, 1] / -L - .52) / .06) ** 2) * (e.p[:, 0] > .01); e.p[:, 0] -= k * W * .26
        e = at(e, V(*root), R(turn_[0], 0, 100) @ R(0, turn_[1], 0)); e = e if x > 0 else mirror(e)
        rg = [at(metal(turn([(.020, 0), (.028, .005), (.020, .010), (.013, .005), (.020, 0)], 9, 'gold'), 'gold'), V(*root) + unit(V(1, .12, .0)) * L * k_ + V(0, .0, .015 - .10 * k_), (80, 0, 20)) for k_ in (.40, .55)[:ring_]] if x > 0 else []
        k = fuse([at(e, H), *[at(q, H) for q in rg]]); o.append((k, 'ear' + ('L' if x > 0 else 'R')))
    return o
