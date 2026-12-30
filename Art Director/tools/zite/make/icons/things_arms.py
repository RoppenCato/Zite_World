"""Things for the icons: arms and armour. About one metre, z up, front to -y. See studio.py."""
from studio import *
S45 = dict(view=(-18, 6), roll=-45)
def ogive(L, n=9): return smooth_(L, n)
def smooth_(L, n=6):
    L = np.asarray(L, float); T = np.linspace(0, 1, (len(L) - 1) * n + 1); return np.array([spline(L, u) for u in T])
def torus(R0, r, col='gold', n=28, m=10, sq=1.0, a0=0, a1=360):
    A = np.radians(np.linspace(a0, a1, n + 1)); full = abs(a1 - a0) >= 360; P = np.stack([np.cos(A) * R0, A * 0, np.sin(A) * R0 * sq], 1)
    if full: P = P[:-1]
    T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if full else unit(np.gradient(P, axis=0)); U = np.array([0, 1.0, 0]); B = np.arange(m) / m * TAU; W = np.cross(T, U); ring = P[:, None] + W[:, None] * (np.cos(B) * r)[None, :, None] + U * (np.sin(B) * r)[None, :, None]
    if full: ring = np.concatenate([ring, ring[:1]])
    return loft(ring[::1], col, (not full, not full))
def grip(z0, z1, r=.023, col='darkleather', f=44): return pipe([(0, 0, z0), (0, 0, z1)], r, 10, 16, col, bump=lambda t, a: .10 * np.sin(t * f + a))
def edge_(s, col='#ffffff'): return s
@thing(**S45)
def sword():
    b = met(blade([(.09, -.085, .085, .018), (.20, -.074, .074, .018), (.62, -.068, .068, .016), (.84, -.054, .054, .011), (1.0, 0, 0, .002)], sharp=.30, fuller=.5), 'steel', .24)
    g = met(pipe([(-.24, 0, .125), (-.13, 0, .078), (0, 0, .068), (.13, 0, .078), (.24, 0, .125)], [.040, .027, .038, .027, .040], 10, 18), 'gold', .28); j = gloss(paint_(ball((0, -.034, .070), (.034, .020, .034), n=14, m=10), 'red'))
    return [b, g, j, grip(-.14, .06, .027), met(ball((0, 0, -.17), (.050, .040, .050), n=14, m=10), 'gold', .28)]
@thing(**S45)
def greatsword():
    b = met(blade([(.12, -.10, .10, .024), (.18, -.135, .135, .024), (.24, -.115, .115, .024), (.70, -.125, .125, .022), (.90, -.105, .105, .016), (1.12, 0, 0, .003)], sharp=.24, fuller=.35), 'steel', .24)
    R_ = [at(rune(i, .10, .17, 'amber', .02, .03), (0, -.020, .30 + k * .14), (0, 0, 0)) for k, i in enumerate((1, 4, 6, 2))]
    g = met(crisp(slab(smooth_([(-.26, .02), (-.30, .10), (-.16, .115), (0, .15), (.16, .115), (.30, .10), (.26, .02), (.12, .055), (0, .03), (-.12, .055), (-.26, .02)], 3)[:-1], .075, .016), 40), 'gold', .3)
    return [b, R_, g, grip(-.26, .05, .032, 'redwood'), met(ball((0, 0, -.29), (.058, .046, .058), n=12, m=8), 'gold'), met(torus(.036, .010), 'gold')]
@thing(view=(-14, 4), roll=-20)
def headsman_axe():
    side = smooth_([(.06, .16), (.18, .12), (.30, -.02), (.42, -.16), (.50, .10), (.52, .30), (.48, .52), (.38, .72), (.27, .55), (.17, .46), (.06, .42)], 4); a = crisp(slab(side, .06, .012), 30); q = np.clip((a.p[:, 0] - .10) / .40, 0, 1); a.p[:, 1] *= (1 - .92 * q); a.n = None; a = crisp(a, 26); bl = met(a, 'steel', .28); bl2 = met(mirror(a), 'steel', .28)
    soc = met(crisp(box((.17, .13, .36), .03, at_=(0, 0, .29)), 40), 'dark', .4); sp = met(horn([(0, 0, .44), (0, 0, .78)], .055, 8, tip=.02), 'steel'); j = gloss(glow(paint_(ball((0, -.07, .29), (.05, .03, .05), n=14, m=8), '#ff3020'), None, .4))
    return [bl, bl2, soc, sp, j, pipe([(0, 0, -.62), (0, 0, .15)], [.034, .030, .036], 10, 20, 'redwood', bump=lambda t, a: .06 * np.sin(t * 60 + a)), met(ball((0, 0, -.65), .052, n=12, m=8), 'gold')]
@thing(view=(-16, 5), roll=-38)
def battleaxe():
    side = smooth_([(.05, .22), (.16, .20), (.28, .06), (.44, -.12), (.52, .10), (.54, .30), (.49, .52), (.34, .62), (.20, .44), (.05, .42)], 4); a = crisp(slab(side, .07, .012), 30); q = np.clip((a.p[:, 0] - .08) / .44, 0, 1); a.p[:, 1] *= (1 - .92 * q); a.n = None; a = crisp(a, 26)
    back = met(horn([(-.05, 0, .32), (-.20, 0, .31), (-.32, 0, .20)], .075, 8, tip=.03), 'steel'); soc = met(crisp(box((.15, .13, .30), .03, at_=(0, 0, .32)), 40), 'bronze', .35)
    return [met(a, 'steel', .26), back, soc, pipe([(0, 0, -.62), (.02, 0, -.2), (0, 0, .52)], [.036, .030, .036], 10, 20, 'wood', bump=lambda t, a: .05 * np.sin(t * 50 + a)), met(torus(.034, .012), 'gold'), met(ball((0, 0, -.64), .05, n=12, m=8), 'bronze')]
@thing(view=(-32, 10), roll=-38)
def warhammer():
    f = crisp(at(box((.56, .30, .32), .04, cuts=(3, 2, 2)), (0, 0, .78)), 40); caps = [crisp(at(box((.12, .37, .39), .035), (x * .30, 0, .78)), 40) for x in (1, -1)]; band = crisp(at(box((.13, .335, .355), .02), (0, 0, .78)), 40); r = at(rune(3, .20, .17, 'amber', .02, .03), (0, -.175, .78)); sp = met(horn([(0, 0, .92), (0, 0, 1.08)], .06, 8, tip=.02), 'gold')
    h = pipe([(0, 0, -.16), (0, 0, .62)], [.046, .040, .046], 10, 20, 'darkwood', bump=lambda t, a: .06 * np.sin(t * 60 + a)); return [met(f, 'iron', .36), *[met(c, 'steel', .30) for c in caps], met(band, 'gold', .32), r, sp, h, met(ball((0, 0, -.19), .068, n=12, m=8), 'gold'), met(turn([(.055, .56), (.066, .58), (.066, .62), (.055, .64)], 14), 'gold')]
@thing(view=(-20, 8), roll=-40)
def mace():
    fl = []
    for i in range(7): s = crisp(slab([(.05, .52), (.17, .56), (.22, .66), (.17, .80), (.05, .86)], .035, .008), 30); fl.append(met(at(s, (0, 0, 0), (0, 0, i * 360 / 7)), 'steel', .28))
    return [*fl, met(turn([(.03, .48), (.07, .54), (.075, .68), (.07, .82), (.03, .90), (.005, .97)], 14), 'gold'), pipe([(0, 0, -.2), (0, 0, .52)], .034, 10, 16, 'darkwood', bump=lambda t, a: .08 * np.sin(t * 50 + a)), met(ball((0, 0, -.22), .055), 'gold')]
@thing(**S45)
def dagger(): return [met(blade([(.07, -.075, .075, .018), (.20, -.085, .085, .018), (.45, -.055, .060, .012), (.68, .02, .02, .002)], sharp=.3, fuller=.5), 'steel', .22), met(pipe([(-.17, 0, .03), (-.08, 0, .06), (0, 0, .055), (.08, 0, .06), (.17, 0, .03)], [.030, .026, .036, .026, .030], 10, 16), 'gold'), grip(-.16, .05, .030, 'plum'), gloss(paint_(ball((0, 0, -.19), .045, n=12, m=8), 'violet'))]
@thing(view=(-28, -34), roll=150, fov=44)
def pommel():
    """a sword's knob, seen as it comes down on you"""
    k = met(turn([(.03, -.50), (.13, -.49), (.20, -.42), (.215, -.33), (.17, -.24), (.09, -.19)], 22), 'gold', .30); d = met(torus(.11, .022, n=26), 'gold'); d = met(at(d.s, (0, 0, -.47), (90, 0, 0)), 'gold'); j = gloss(glow(paint_(ball((0, 0, -.475), (.085, .085, .05), n=18, m=10), '#ff4a2a'), None, .35))
    g = met(pipe([(-.52, 0, .52), (-.26, 0, .42), (0, 0, .40), (.26, 0, .42), (.52, 0, .52)], [.085, .060, .08, .060, .085], 10, 18), 'gold'); b = met(blade([(.44, -.13, .13, .035), (1.2, -.12, .12, .03), (1.3, 0, 0, .002)], sharp=.3, fuller=.5), 'steel'); return [k, d, j, g, b, pipe([(0, 0, -.24), (0, 0, .42)], .085, 12, 18, 'darkleather', bump=lambda t, a: .12 * np.sin(t * 40 + a))]
HEATER = smooth_([(0, .50), (.20, .53), (.42, .50), (.43, .20), (.36, -.14), (.20, -.42), (0, -.62)], 5)[:-1]
def outline2(half): h = np.asarray(half); return np.concatenate([h, h[1:][::-1] * [-1, 1] if abs(h[-1][0]) > 1e-6 else h[1:-1][::-1] * [-1, 1]])
def sh_out(k=1.0): h = np.concatenate([HEATER, [[0, -.62]]]); return np.concatenate([h, h[1:-1][::-1] * [-1, 1]]) * k
def star_(n, r, r2, a=90): return [((r if i % 2 == 0 else r2) * math.cos(math.radians(a + 180 * i / n)), (r if i % 2 == 0 else r2) * math.sin(math.radians(a + 180 * i / n))) for i in range(2 * n)]
def curved(s, k=.45): s.p[:, 1] += k * s.p[:, 0] ** 2 + k * .3 * s.p[:, 2] ** 2; s.n = None; return s
@thing(view=(-26, 6), roll=8)
def shield_kite():
    face = crisp(curved(slab(sh_out(.92), .05, .01, 'blue', detail=2)), 40); ramp(face, [(-.6, 'navy'), (0, 'blue'), (.5, 'sky')]); o = sh_out(); rim = pipe(np.array([(x, .45 * x * x + .135 * z * z - .03, z) for x, z in np.concatenate([o, o[:1]])]), .042, 8, len(o) * 1, 'gold', ends=(None, None)); st = crisp(curved(slab(star_(8, .27, .11), .07, .012, detail=1)), 30); st.p += V(0, -.03, .02)
    return [gloss(face, .4), met(rim, 'gold'), met(st, 'gold', .28), gloss(glow(paint_(ball((0, -.07, .02), (.075, .05, .075), n=16, m=10), 'cyan'), None, .3))]
@thing(view=(-30, 8), roll=6)
def shield_round():
    d = turn([(.001, 0), (.10, -.012), (.30, -.05), (.47, -.13), (.47, -.16), (.30, -.08), (.001, -.03)], 36, 'red'); d = at(d, (0, 0, 0), (90, 0, 0)); a = np.degrees(np.arctan2(d.p[:, 2], d.p[:, 0])) % 90; dye(d, 'cream', ((a > 45)).astype(float)); rim = met(at(torus(.475, .038, n=40), (0, .145, 0)), 'steel'); boss = met(at(turn([(.15, -.02), (.14, .03), (.09, .10), (.001, .13)], 20), (0, -.0, 0), (90, 0, 0)), 'steel')
    st = [met(ball((math.cos(t) * .37, .05, math.sin(t) * .37), .026, n=8, m=6), 'gold') for t in np.arange(8) / 8 * TAU]; return [gloss(crisp(d, 40), .4), rim, boss, st]
@thing(view=(-24, 6), roll=0)
def shield_tower():
    o = [(-.32, -.55), (.32, -.55), (.36, -.4), (.36, .42), (.24, .58), (0, .66), (-.24, .58), (-.36, .42), (-.36, -.4)]; f = crisp(curved(slab(o, .06, .015, detail=2), .8), 40); rim = met(pipe(np.array([(x, .8 * x * x + .24 * z * z - .03, z) for x, z in o + o[:1]]), .042, 8, 60, ends=(None, None)), 'dark'); sp = met(at(horn([(0, 0, 0), (0, 0, .26)], .11, 12, tip=.02), (0, -.02, .02), (90, 0, 0)), 'steel'); bars = [met(crisp(curved(box((.70, .05, .06), .012, at_=(0, -.02, z), cuts=(8, 1, 1)), .8), 40), 'dark') for z in (-.32, .34)]
    return [met(f, 'steel', .34), rim, sp, bars, *[met(ball((x, .8 * x * x + .24 * z * z - .05, z), .03, n=8, m=6), 'gold') for x in (-.27, .27) for z in (-.32, .34)]]
@thing(view=(-20, 6))
def breastplate():
    f = Field((-.6, -.4, -.6), (.6, .4, .6), .014); f.ell((0, 0, .15), (.40, .24, .30)); f.ell((.17, -.10, .18), (.21, .15, .19), .06); f.ell((-.17, -.10, .18), (.21, .15, .19), .06); f.ell((0, 0, -.18), (.29, .20, .30), .10); f.limb((-.30, .02, .38), (.30, .02, .38), .09, .09, .08); f.ell((0, -.03, .52), (.16, .24, .16), .03, cut=True); f.halve(2, -.42, 1)
    for x in (1, -1): f.ell((.47 * x, .0, .22), (.14, .22, .17), .02, cut=True)
    s = met(crisp(blob(f, 3600, 'steel', 1), 60), 'steel', .32); tr = [met(pipe([(-.16, .0, .47), (-.13, -.15, .39), (0, -.235, .345), (.13, -.15, .39), (.16, .0, .47)], .026, 8, 20), 'gold'), met(pipe([(-.28, -.02, -.40), (-.18, -.17, -.42), (0, -.215, -.44), (.18, -.17, -.42), (.28, -.02, -.40)], .032, 8, 20), 'gold'), met(pipe([(0, -.245, .33), (0, -.265, .15), (0, -.215, -.15), (0, -.205, -.42)], .020, 8, 16), 'gold')]
    j = gloss(glow(paint_(ball((0, -.255, .17), (.062, .045, .075), n=16, m=10), 'cyan'), None, .3)); return [s, tr, j]
@thing(view=(-24, 4))
def helm_great():
    s = turn([(.25, -.36), (.285, -.30), (.285, .05), (.275, .16), (.20, .30), (.08, .37), (.001, .385)], 28, 'steel', (1, 1.10)); s = met(crisp(s, 40), 'steel', .30)
    vis = [glow(at(box((.20, .05, .040), .01, '#ffb040'), (x * .115, -.283, .045), (0, x * 8, x * 22)), '#ffb648', .02) for x in (1, -1)]; cr = [met(crisp(box((.060, .05, .66), .014, at_=(0, -.315, -.03)), 40), 'gold'), met(crisp(at(torus(.292, .024, n=30, sq=1.10), (0, 0, .105), (90, 0, 0)), 60), 'gold')]
    h = [paint_(ball((x, -.305 + abs(x) * .3, z), .014, n=6, m=5), 'ink') for x in (.08, .14, -.08, -.14) for z in (-.10, -.17, -.24)]; pl = [horn([(0, .05 + i * .05, .36), (0, .14 + i * .09, .56 - i * .03), (0, .40 + i * .07, .60 - i * .12), (0, .56 + i * .03, .34 - i * .14)], .085, 7, ('red', 'coral', 'rose')[i], flat=.5) for i in range(3)]; return [s, vis, cr, h, pl]
@thing(view=(-20, 2))
def helm_horned():
    f = Field((-.5, -.5, -.55), (.5, .5, .5), .013); f.ell((0, 0, .05), (.29, .32, .32)); f.limb((0, -.05, -.05), (0, -.05, -.30), .27, .25, .06); f.ell((0, -.02, -.55), (.4, .5, .22), .02, cut=True); f.box((0, -.40, -.26), (.055, .2, .3), None, .02, .01, True)
    for x in (1, -1): f.ell((.115 * x, -.32, -.005), (.092, .16, .050), .012, R(0, 18 * x, 0), True)
    s = met(crisp(blob(f, 3400, 'steel', 1), 60), 'dark', .34); inn = paint_(ball((0, .02, -.06), (.25, .25, .27)), '#140a20'); ey = [glow(ball((.105 * x, -.235, -.005), (.040, .03, .024), n=10, m=8), '#ff4a20', 0) for x in (1, -1)]
    hn = [at(horn([(.22 * x, 0, .14), (.42 * x, -.02, .18), (.58 * x, -.06, .36), (.55 * x, -.10, .62)], .10, 10, 'bone', 18, ridges=9)) for x in (1, -1)]; [dye(h, '#7a4a5a', ss(.35, .15, h.p[:, 2])) for h in hn]; nose = met(crisp(slab([(-.045, -.22), (.045, -.22), (.035, .20), (0, .30), (-.035, .20)], .05, .012), 30), 'gold'); nose.s.p += V(0, -.325, 0); band = met(pipe([(-.285, .03, .06), (-.24, -.18, .10), (0, -.325, .115), (.24, -.18, .10), (.285, .03, .06)], .032, 8, 24), 'gold'); return [s, inn, ey, hn, nose, band]
def fist_field(vox=.0115):
    f = Field((-.62, -.62, -1.0), (.62, .5, .55), vox); f.box((0, .02, .02), (.29, .17, .25), None, .10); f.limb((0, .06, -.15), (0, .10, -.95), .20, .22, .10)
    for i, x in enumerate((-.225, -.078, .075, .220)): l = (.93, 1, .98, .86)[i]; f.chain([(x, .0, .20), (x * 1.04, -.20, .235 * l), (x * 1.04, -.335, .12), (x * 1.0, -.325, -.09), (x * .96, -.17, -.13)], [.088, .096 * l, .090 * l, .083 * l, .07], .018)
    f.chain([(.30, .02, -.10), (.36, -.20, -.13), (.22, -.37, -.17), (.0, -.42, -.175)], [.10, .098, .090, .078], .02); return f
@thing(view=(-20, 6), fov=34)
def fist():
    s = blob(fist_field(), 4200, 'skin', 1); return [gloss(s, .5)]
@thing(view=(-20, 6), fov=34)
def fist_iron():
    f = fist_field(); s = met(crisp(blob(f, 4200, 'iron', 1), 60), 'steel', .34); L = [s]
    for i, x in enumerate((-.232, -.080, .078, .228)): L.append(met(at(turn([(.10, -.02), (.085, .03), (.03, .075), (.001, .13)], 10), (x, -.235, .275 - .02 * (i == 3)), (38, 0, 0)), 'gold'))
    cuff = [met(crisp(turn([(.24, -.36), (.27, -.38), (.33, -.70), (.37, -.72), (.37, -.80), (.33, -.82), (.30, -1.0), (.2, -1.0)], 22, 'gold', (1, .95)), 40), 'gold' if 0 else 'steel', .3), met(at(torus(.30, .035, n=30), (0, .08, -.42), (90, 0, 0)), 'gold'), met(at(torus(.355, .035, n=30), (0, .08, -.74), (90, 0, 0)), 'gold')]; cuff[0].s.p += V(0, .08, 0); return [L, cuff]
def hand_field(curl=.0, spread=1.0, vox=.0115):
    f = Field((-.8, -.75, -1.0), (.8, .4, 1.0), vox); f.box((0, 0, 0), (.27, .085, .27), None, .08); f.ell((.17, -.06, -.12), (.15, .11, .19), .05); f.ell((-.18, -.05, -.08), (.11, .09, .20), .05); f.limb((0, .02, -.2), (0, .05, -.95), .165, .19, .09)
    for i, x in enumerate((.225, .078, -.075, -.215)):
        l = (.90, 1.02, .97, .78)[i]; a = math.radians((-9, -2, 6, 17)[i] * spread); c = curl; P_ = [V(x, 0, .20)]; t = 0.0
        for q in (.23, .19, .15): t += c; d = V(-math.sin(a) * math.cos(t), -math.sin(t), math.cos(a) * math.cos(t)); P_.append(P_[-1] + d * q * l)
        f.chain(P_, [.082, .078, .070, .056], .025)
    a = curl * .6; f.chain([(.20, .0, -.12), (.40, -.07 - a * .1, .02), (.52, -.14 - a * .25, .17), (.57, -.22 - a * .5, .30)], [.105, .092, .080, .060], .04); return f
@thing(view=(0, 4), fov=32)
def hand_open(): return [gloss(blob(hand_field(.30, 1.5), 4600, 'skin', 1), .5)]
@thing(view=(-14, -8), fov=34)
def hand_claw(): return [gloss(blob(hand_field(.58, 1.9), 4600, 'skin', 1), .5)]
@thing(view=(-68, 8), fov=30)
def boot():
    f = Field((-.4, -.8, -.12), (.4, .5, 1.1), .0125); f.chain([(0, .08, 1.05), (0, .06, .62), (0, .05, .25)], [.225, .20, .165], .05); f.limb((0, .06, .13), (0, -.42, .10), .155, .125, .08, .95); f.ell((0, -.52, .10), (.155, .17, .115), .06); f.box((0, -.1, .0), (.2, .7, .035), None, .02, 0, True); s = met(crisp(blob(f, 3600, 'steel', 1), 55), 'steel', .33)
    sole = crisp(at(box((.33, .92, .10), .03, 'darkleather'), (0, -.23, .0)), 40); L = [met(at(torus(r, .034, n=26), (0, y, z), (90 + t, 0, 0)), 'gold') for r, y, z, t in ((.235, .08, .98, 0), (.205, .055, .56, 0), (.178, .05, .25, 8))]; kn = met(at(turn([(.17, -.02), (.16, .03), (.08, .10), (.001, .16)], 14), (0, -.14, .86), (80, 0, 0)), 'gold')
    pl = [met(crisp(at(turn([(r, 0), (r + .012, .02), (r * .93, .10)], 20, 'steel', (1, 1)), (0, y, z), (a, 0, 0)), 40), 'steel', .28) for r, y, z, a in ((.150, -.40, .10, 90), (.158, -.27, .115, 84), (.166, -.14, .13, 78))]; return [s, sole, L, kn, pl]
def link(k=1.0, open_=0): return torus(.15 * k, .046 * k, n=22, m=9, sq=1.45, a0=open_ and 70, a1=360)
@thing(view=(-20, 10), roll=0, fov=30)
def chain_broken():
    L = []
    for i, (x, z, a, tw, o) in enumerate([(-.80, .66, -48, 8, 0), (-.50, .38, -46, 82, 0), (-.20, .13, -52, 12, 1), (.28, -.14, -44, 18, 1), (.56, -.40, -46, 84, 0), (.86, -.66, -48, 6, 0)]): L.append(met(at(at(link(1.35, o), (0, 0, 0), (0, 0, tw)), (x, 0, z), (0, a if not (o and x < 0) else a + 180, 0)), 'steel', .32))
    return L
@thing(view=(-24, 10))
def chain():
    return [met(at(at(link(1.35), (0, 0, 0), (0, 0, 84 if i % 2 else 8)), (-.62 + i * .31, 0, .62 - i * .31), (0, -45, 0)), 'steel', .30) for i in range(5)]
@thing(view=(-30, 12))
def anvil():
    f = Field((-.75, -.35, -.5), (.75, .35, .45), .013); f.box((.05, 0, .22), (.42, .17, .13), None, .03); f.limb((-.32, 0, .24), (-.70, 0, .30), .13, .02, .03); f.box((.0, 0, -.02), (.20, .13, .16), None, .04, .07); f.box((0, 0, -.30), (.34, .22, .10), None, .04, .07); s = met(crisp(blob(f, 2600, 'iron', 1), 50), 'iron', .36); return [s, met(crisp(box((.10, .36, .30), .02, at_=(.30, 0, .22)), 40), 'gold')]
@thing(**S45)
def staff():
    st = pipe([(0, 0, -1.0), (.015, 0, -.4), (-.01, 0, .1), (.01, 0, .45)], [.040, .036, .036, .045], 9, 26, 'wood', bump=lambda t, a: .10 * np.sin(t * 30 + a)); cr = [met(pipe([(0, 0, .42), (.17 * x, 0, .52), (.21 * x, 0, .74), (.07 * x, 0, .93)], [.05, .040, .034, .010], 8, 18), 'gold') for x in (1, -1)]; return [st, cr, glass(glow(paint_(ball((0, 0, .70), .115, n=20, m=14), 'violet'), None, .35)), met(torus(.045, .016), 'gold'), met(at(torus(.045, .018), (0, 0, .40), (90, 0, 0)), 'gold')]
@thing(**S45)
def wand():
    b = pipe([(0, 0, -.52), (.02, 0, -.15), (-.015, 0, .2), (0, 0, .46)], [.058, .046, .034, .022], 9, 22, 'darkwood', bump=lambda t, a: .10 * np.sin(t * 34 + a)); L = [met(at(torus(r, .013), (x, 0, z), (90, 0, 0)), 'gold') for r, x, z in ((.058, .008, -.40), (.050, .018, -.10), (.034, 0, .34))]; return [b, L, met(ball((0, 0, -.55), .062, n=12, m=8), 'gold'), glass(glow(at(gem(.34, .075, 6, 'pink', seed=3), (0, 0, .42)), None, .3))]
@thing(view=(-10, 14))
def orb():
    L = [met(pipe([(math.cos(t) * .16, math.sin(t) * .16, -.62), (math.cos(t) * .40, math.sin(t) * .40, -.50), (math.cos(t) * .53, math.sin(t) * .53, -.12), (math.cos(t) * .50, math.sin(t) * .50, .10)], [.05, .045, .038, .012], 8, 18), 'gold') for t in np.arange(5) / 5 * TAU + .3]; return [glass(glow(paint_(ball((0, 0, 0), .46, n=36, m=24), 'violet'), None, .45)), L, met(turn([(.26, -.66), (.28, -.62), (.18, -.56), (.10, -.50)], 20), 'gold')]
@thing(view=(-16, 4), roll=0)
def crossed_swords(): s = [sword(), None][0]; o = flat(s); return [[Part(at(q.s, (0, -.05, 0), (0, 42, 0)), q.mat, q.r) for q in o], [Part(at(q.s, (0, .05, 0), (0, -42, 0)), q.mat, q.r) for q in o]]
@thing(view=(-16, 4), roll=0)
def crossed_axes(): o = flat(battleaxe()); return [[Part(at(q.s, (0, -.06, 0), (0, 40, 0)), q.mat, q.r) for q in o], [Part(at(mirror(q.s), (0, .06, 0), (0, -40, 0)), q.mat, q.r) for q in o]]
@thing(view=(-20, 6), roll=-30)
def horn_war():
    P_ = [(.62, 0, .40), (.40, 0, .16), (.05, 0, -.10), (-.38, 0, -.16), (-.72, 0, .12)]; h = pipe(P_[::-1], [.045, .10, .16, .22, .29], 20, 30, 'bone', ends=('flat', None)); dye(h, '#8a5a4a', ss(.1, -.7, h.p[:, 0]) * .8); streaks(h, '#c99a6a', 2, 0, 7, .5, .15, .5); D = unit(np.array(P_[0]) - P_[1]); m_ = met(at(turn([(.285, -.10), (.315, -.09), (.34, .02), (.33, .05), (.28, .03), (.27, -.08)], 28), P_[0], aim(D)), 'gold'); i = at(turn([(.001, -.12), (.27, -.02)], 24, '#4a2038'), P_[0], aim(D)); bs = []
    for u, r in ((.30, .135), (.62, .205)): q = np.array(P_[::-1]); c = spline(q, u); d = unit(spline(q, u + .02) - spline(q, u - .02)); bs.append(met(at(turn([(r, -.05), (r + .03, -.04), (r + .03, .04), (r, .05)], 22), c, aim(d)), 'gold'))
    return [gloss(h, .35), m_, i, bs, met(ball(P_[-1], .062, n=10, m=8), 'gold')]
@thing(view=(-12, 14))
def crown():
    b = met(crisp(turn([(.40, -.20), (.44, -.19), (.44, -.02), (.40, -.01), (.385, -.19)], 40), 40), 'gold'); L = []
    for i in range(8): t = i / 8 * TAU + .39; k = 1.0 if i % 2 else .72; s = crisp(slab([(-.12, 0), (.12, 0), (.055, .16 * k), (.0, .36 * k), (-.055, .16 * k)], .035, .008), 30); L += [met(at(s, (math.cos(t) * .42, math.sin(t) * .42, -.03), (0, 0, math.degrees(t) + 90)), 'gold'), met(ball((math.cos(t) * .42, math.sin(t) * .42, -.03 + .37 * k), .04, n=10, m=8), 'gold'), gloss(glow(paint_(ball((math.cos(t) * .445, math.sin(t) * .445, -.105), (.05, .05, .055), n=12, m=8), ('red', 'cyan')[i % 2]), None, .5))]
    return [b, L]
@thing(view=(-22, 10))
def banner_(): return [banner(.62, 1.05, 'red', 'gold', 3), met(pipe([(-.42, 0, .02), (.42, 0, .02)], .035, 8, 4), 'gold'), met(ball((-.45, 0, .02), .06), 'gold'), met(ball((.45, 0, .02), .06), 'gold')]
@thing(view=(-24, 14))
def spikes():
    g = rng(3); return [met(at(horn([(0, 0, 0), (0, 0, .55 * k)], .075, 9, tip=.02), (x, y, 0), (a, b, 0)), 'steel') for x, y, k, a, b in ((0, 0, 1.7, 0, 0), (.24, .02, 1.25, 4, 16), (-.25, .0, 1.3, -4, -16), (.12, -.14, 1.0, 14, 8), (-.13, -.15, .95, 14, -8), (.42, .03, .8, 0, 30), (-.43, .03, .8, 0, -30))]
