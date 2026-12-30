"""Tier 1, level 5: bronze and green leather, sunflowers and leaves."""
from arms import *
BZ = dict(face='#d98a48', rim='#ffe6a6'); GL = ('#3f9a55', '#ffd45a')
def green(z0, z1, r, turns=5): return grip(z0, z1, r, GL[0], GL[1], turns)
def bz(s, face='#cf7d42', rim='#ffe6a6', much=.45): return sheen(steel_(s, 'bronze', face, rim, much, .8), 3, .30, 6, .4, '#ffe9b0')
def bud(z, r, up=1):
    """a flower still shut: green cups round a yellow point"""
    b = ball((0, 0, 0), (r * .72, r * .72, r * 1.15), 'yellow', 8, 7); ramp(b, [(-r, 'orange'), (r, '#fff09a')]); s = fuse([b, bloom(5, r * 1.7, r * 1.25, 24, r * .35, -r * .95, '#2f8f4f', 'leaf2', thick=r * .22, curl=-.35)]); return at(s, (0, 0, z), (0, 0 if up > 0 else 180, 0))
def veins(o, P, k=.9, w=.010, col='#8a4632'):
    """a leaf's ribs drawn on a blade: P [(x0, z0, x1, z1)]"""
    return two(*[line([(a, b), (c, d)], w, o.top, col, h=.0015, taper=(0, 1), seg=2) for a, b, c, d in P])
def ribs(z0, z1, n, half, dz=.07): return [(0, z, sg * half(z + dz) * .72, z + dz) for z in np.linspace(z0, z1, n) for sg in (1, -1)]
def sword():
    o = path(sym([(.030, .085, 1), (.036, .16), (.062, .36), (.080, .58), (.060, .78), (0, .97, 1)]), 4); b = bz(plate(o, .036, .030)); h = lambda z: np.interp(z, [.1, .36, .58, .78, .97], [.034, .062, .080, .060, 0])
    rib = two(line([(0, .09), (0, .45), (0, .90)], .020, b.top, metal_='bronze', h=.006)); v = veins(b, ribs(.20, .72, 6, h))
    fl = at(flower_(.082, 10, layers=1, cup=14, thick=.009), (0, 0, .085)); q = [at(leafp(.150, .070, .024, 'leafdark', tip='leaf2', bend_=.22), (.015, 0, .075), (0, 82, 0)), at(leafp(.150, .070, .024, 'leafdark', tip='leaf2', bend_=-.22), (-.015, 0, .075), (0, -82, 0))]
    return [b, rib, v, fl, *q, green(-.085, .05, .026), collar(-.085, .026, .02, 'bronze'), bud(-.125, .036, -1)], (0, 0, .97)
def axe():
    h = haft(-.30, .66, [.027, .025, .024, .025, .023], '#9c5638', 8, (-.015, 0), seed=4)
    o = path([(-.015, .47, 1), (.045, .475), (.10, .43), (.155, .335, 1), (.215, .43), (.240, .56), (.215, .70), (.150, .80, 1), (.115, .685), (.05, .615), (-.015, .61, 1)], 4); b = bz(plate(o, .046, .040)); v = veins(b, [(.02, .535, .10, .44), (.05, .54, .165, .40), (.09, .545, .195, .49), (.10, .55, .195, .62), (.06, .555, .165, .71), (.02, .56, .10, .65)], w=.012); r = two(line([(.0, .54), (.20, .55)], .018, b.top, metal_='bronze', h=.005))
    back = [at(leafp(.150, .085, .026, 'leafdark', tip='leaf2', bend_=-.35), (-.01, 0, .54), (0, -78, 0)), at(leafp(.10, .06, .022, 'leaf', tip='leaf2', bend_=.25), (-.01, 0, .52), (0, -128, 0))]; fl = at(flower_(.080, 10, layers=1, cup=14, thick=.009), (0, 0, .54))
    return [h, b, v, r, *back, fl, on(h, green(-.10, .11, .0275, 6), collar(.115, .026, .022, 'bronze'), collar(-.105, .026, .022, 'bronze'), collar(.665, .022, .03, 'bronze')), at(bud(0, .030, -1), (0, 0, -.315))], (.24, 0, .56)
def mace():
    h = haft(-.27, .52, [.027, .025, .026, .030], '#9c5638', 8, (0, 0), seed=8); z = .625; c = ball((0, 0, z), (.074, .074, .086), '#8a4a2c', 12, 9); q = (c.p - V(0, 0, z)); S = [steel_(ball(V(0, 0, z) + unit(d) * [.074, .074, .086], .014, 'amber', 6, 4), 'gold') for d in on_ball(26, 1, .15)]
    p = [bloom(8, .165, .088, 34, .030, .535, '#ff9f2e', '#ffe27a', None, .018, .15), bloom(8, .150, .080, 60, .034, .53, 'yellow', 'orange', None, .014, .30, turn_=.5), bloom(5, .115, .072, 112, .020, .525, 'leafdark', 'leaf2', None, .012, .15)]
    return [h, c, *S, *p, on(h, green(-.12, .12, .028, 6)), collar(.13, .026, .022, 'bronze'), collar(-.125, .027, .02, 'bronze'), vine(.16, .50, .026, 1.6, .007, leaves_=3), collar(.525, .034, .03, 'bronze'), collar(-.27, .026, .03, 'bronze')], (0, 0, .72)
def greatsword():
    o = path(sym([(.050, .20, 1), (.052, .32), (.066, .60), (.092, .98), (.078, 1.22), (0, 1.48, 1)]), 4); b = bz(plate(o, .046, .040, grid=.06)); h = lambda z: np.interp(z, [.2, .6, .98, 1.22, 1.48], [.05, .066, .092, .078, 0])
    rib = two(line([(0, .20), (0, .80), (0, 1.42)], .026, b.top, metal_='bronze', h=.008)); v = veins(b, ribs(.42, 1.16, 7, h, .10), w=.013)
    side = [bz(at(leafp(.36, .105, .036, kind='bronze', bend_=.24, wide=.55), (.030, 0, .20), (0, 14, 0))), bz(at(leafp(.30, .095, .036, kind='bronze', bend_=-.24, wide=.55), (-.030, 0, .20), (0, -16, 0)))]
    fl = at(flower_(.118, 12, layers=1, cup=14, thick=.012), (0, 0, .175)); q = [at(leafp(.21, .095, .030, 'leafdark', tip='leaf2', bend_=.20), (.02, 0, .15), (0, 88, 0)), at(leafp(.21, .095, .030, 'leafdark', tip='leaf2', bend_=-.20), (-.02, 0, .15), (0, -88, 0))]
    return [b, rib, v, *side, fl, *q, green(-.30, .11, .029, 11), collar(.09, .028, .03, 'bronze'), collar(-.10, .031, .024, 'bronze'), collar(-.30, .029, .024, 'bronze'), bud(-.35, .046, -1)], (0, 0, 1.48)
def greataxe():
    h = haft(-.44, 1.04, [.029, .027, .027, .028, .026], '#9c5638', 8, (.015, 0), seed=6)
    def side(k): o = path([(-.02, .745, 1), (.06, .75), (.12, .66), (.20, .60, 1), (.265, .68), (.275, .78), (.205, .835, 1), (.300, .90), (.315, 1.03), (.250, 1.15, 1), (.16, 1.02), (.08, .925), (-.02, .92, 1)], 4); o = shift(o, (0, .83 * (1 - k)), 0, k); b = bz(plate(o, .052, .042, grid=.07)); return fuse([b, veins(b, [tuple(q * k + (.83 * (1 - k) if i % 2 else 0) for i, q in enumerate(z)) for z in ((.05, .80, .235, .69), (.04, .78, .17, .66), (.06, .82, .22, .775), (.06, .86, .27, 1.06), (.05, .875, .19, 1.02), (.08, .85, .28, .94))], w=.014)])
    fl = at(flower_(.118, 12, layers=1, cup=14, thick=.012), (0, 0, .83)); lf = [at(leafp(.16, .08, .024, 'leafdark', tip='leaf2', bend_=.3 * x), (0, 0, .68), (0, 150 * x, 0)) for x in (1, -1)]
    return [h, side(1.0), mirror(side(.84)), fl, *lf, on(h, green(-.11, .12, .030, 6), green(-.40, -.20, .030, 5), collar(.13, .028, .024, 'bronze'), collar(-.115, .028, .024, 'bronze'), collar(-.19, .028, .024, 'bronze'), collar(-.41, .029, .03, 'bronze')), vine(.17, .62, .029, 1.7, .008, leaves_=4, L=.085, W=.055), bud(1.09, .042)], (.30, 0, .95)
def greatmace():
    h = haft(-.44, .84, [.030, .028, .028, .030, .033], '#9c5638', 8, (-.015, 0), seed=12); z = .90; M = R(0, 90, 0)
    b = bz(crisp(turn([(.080, -.155), (.098, -.13), (.094, -.10), (.108, -.045), (.108, .045), (.094, .10), (.098, .13), (.080, .155)], 14, 'bronze'), 40), '#c06f3c'); bands = [collar(q, .098, .03, 'gold', 14, fat=.16) for q in (-.045, .045)]; f = flower_(.185, 11, layers=2, cup=16, thick=.014, hk=.46, both=False, ns=5); f1 = at(f, (0, 0, .150), (-90, 0, 0)); f1 = at(f, (0, 0, 0), (0, 0, 90)); f1 = at(f1, (.150, 0, z)); f2 = at(at(f, (0, 0, 0), (0, 0, -90)), (-.150, 0, z))
    lv = [at(leafp(.17, .10, .022, 'leafdark', tip='leaf2', curl=.25), (0, 0, z + .09), R(0, 0, a) @ R(62, 0, 0)) for a in (0, 180, 90)] + [bloom(4, .15, .085, 128, .028, z - .10, 'leafdark', 'leaf2', None, .016, .1)]
    return [h, at(fuse([b, *bands]), (0, 0, z), M), f1, f2, *lv, bud(z + .13, .040), on(h, green(-.11, .12, .031, 6), green(-.40, -.20, .031, 5), collar(.13, .029, .024, 'bronze'), collar(-.115, .029, .024, 'bronze'), collar(-.19, .029, .024, 'bronze'), collar(-.42, .030, .04, 'bronze')), vine(.17, .72, .031, 1.8, .008, leaves_=4, L=.085, W=.055)], (0, 0, 1.0)
def shield():
    n = 15; P = []
    for j, (L, W, y, cup) in enumerate(((.225, .115, 0, 8), (.200, .105, -.020, 15))):
        for i in range(n): q = leafp(L * (1 + .05 * math.sin(i * 2.6)), W, .024, 'yellow', None, tip='#ff9c32', wide=.52, soft=.65); P.append(at(at(q, (0, y, .205), (cup, 0, 0)), (0, 0, 0), (0, (i + j * .5) / n * 360, 0)))
    M = (90, 0, 0); disc = at(turn([(0, -.030), (.235, -.030), (.262, -.018), (.270, .010), (.255, .030), (.232, .034), (.215, .022)], 22, 'bronze'), (0, 0, 0), M); disc = bz(crisp(disc, 36)); dome = at(turn([(.222, .015), (.205, .050), (.15, .078), (.08, .094), (0, .100)], 20, '#7a3f2c'), (0, 0, 0), M); seeds = []
    for i in range(46): t = i * 2.39996; d = .030 * math.sqrt(i + .4); y = np.interp(d, [0, .08, .15, .205, .222], [.100, .094, .078, .050, .015]); s = cut(.0165, 'amber', 5, 1.0, (1, .6, 1), lo='#c4672e', hi='#ffe88a') if i > 14 else cut(.0165, '#c4e84a', 5, .75, (1, .6, 1), lo='#5cae3a', hi='#fbffc0'); seeds.append(at(s, (math.cos(t) * d, -y, math.sin(t) * d), (0, math.degrees(-t), 0)))
    lv = [at(leafp(.27, .15, .026, 'leafdark', tip='leaf2', bend_=-.15 * x), (.12 * x, .022, -.24), (0, 145 * x, 0)) for x in (1, -1)]; b = [plank((-.20, .045, q), (.20, .045, q), .06, .02, 'wood', (0, 1, 0), 3) for q in (.08, -.08)]
    return on_arm(fuse([*P, disc, dome, *seeds, *lv, *b]), .085)
def staff():
    h = haft(-.95, .86, [.024, .026, .026, .027, .026], '#9c5638', 8, (.02, 0), seed=5, seg=16); c = V(.0, 0, 1.02); f = fuse([flower_(.190, 14, .6, layers=2, cup=14, thick=.012, hk=.44)]); q = f.p; f.a = np.where(np.hypot(q[:, 0], q[:, 2]) < .045, .55, 1.0); f = at(f, c); rim = bz(at(turn([(.055, -.022), (.085, -.022), (.085, .022), (.055, .022)], 14, 'bronze'), c, (90, 0, 0)))
    st = rod([(0, 0, .83), (0, 0, .92)], .026, col='leafdark'); lf = [at(leafp(.21, .115, .020, 'leafdark', tip='leaf2', bend_=.32 * x), (0, 0, .82), (0, a * x, 0)) for x, a in ((1, 62), (-1, 70))] + [at(leafp(.13, .075, .016, 'leaf', tip='leaf2', bend_=.3 * x), (0, 0, .80), (0, 118 * x, 0)) for x in (1, -1)]
    return [h, st, rim, f, *lf, on(h, green(-.15, .17, .0275, 8), collar(.18, .027, .026, 'bronze'), collar(-.16, .027, .026, 'bronze'), collar(-.92, .025, .07, 'bronze'), collar(.80, .027, .04, 'bronze'), vine(.24, .76, .027, 2.0, .008, leaves_=5, L=.085, W=.055))], (0, 0, 1.0)
def wand():
    h = pipe([(0, 0, -.11), (0, 0, .05), (.012, 0, .18), (-.008, 0, .30)], [.017, .016, .013, .012], 8, 14, 'leaf'); streaks(h, 'leaf2', 3, 2, 22, .4); streaks(h, 'leafdark', 8, 2, 22, .4); z = V(-.008, 0, .30)
    p = [bloom(6, .115, .062, 20, .012, 0, 'yellow', '#ff8f2e', None, .010, .28), bloom(6, .100, .055, 44, .014, -.006, '#ffc233', '#ff8f2e', None, .010, .35, turn_=.5), bloom(5, .06, .036, 105, .010, -.004, 'leafdark', 'leaf2', None, .008, .1), ball((0, 0, .050), (.020, .020, .030), '#fff09a', 8, 6)]; p[-1].a[:] = .30; pol = [glow(ball((x, y, w), .0075, '#fff09a', 6, 4), '#fff09a', .15) for x, y, w in ((.012, 0, .088), (-.012, .006, .096), (0, -.012, .103))]
    return [h, at(fuse(p + pol), z), vine(.07, .27, .013, 1.4, .0055, leaves_=3, L=.075, W=.044), green(-.075, .055, .022, 5), collar(.06, .020, .018, 'bronze'), collar(-.08, .020, .018, 'bronze'), bud(-.115, .023, -1)], tuple(z + V(0, 0, .09))
def orb():
    c = V(0, 0, .160); b = at(orbstone(.095, '#ffb32e', .62, '#fff6b8', '#e0661f', 16, 11, .9, 5), c); bee = [at(ball((0, 0, 0), (.020, .013, .013), 'amber', 8, 6), c + V(.035, -.093, .045), (0, 20, 30))]; q = bee[0]; dye(q, 'ink', ((np.sin(q.p[:, 0] * 420) > .1)).astype(float) * .9); bee += [at(leafp(.026, .016, .004, 'white', tip='white'), c + V(.035, -.103, .052), R(0, 0, a) @ R(40, 0, 0)) for a in (30, -60)]
    p = [bloom(9, .170, .085, 56, .040, .030, 'yellow', '#ff8f2e', None, .012, -.38), bloom(9, .150, .078, 78, .042, .026, '#ffc233', '#ff7f2e', None, .012, -.25, turn_=.5), bloom(6, .12, .075, 100, .030, .020, 'leafdark', 'leaf2', None, .012, -.10)]
    return [b, *bee, *p, bz(turned([(.030, -.004), (.048, 0), (.046, .012), (.030, .018), (.036, .034), (.060, .045), (.02, .055)], 'bronze', 12))], tuple(c)
