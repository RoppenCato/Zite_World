"""town/evernight: the castle itself: keep, gate, tower, wall.   python tools/zite/bl.py tools/zite/make/build_e/castle.py [names] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from night import *
T = 'town/evernight/'; MAKE = {}
def coil(c, r, z0, z1, a0, turns, m=14, slack=0.0):
    """points of something wound round a tower at c"""
    A = np.radians(a0) + np.linspace(0, turns * TAU, m); q = r + slack * np.sin(A * 2.3); return np.stack([c[0] + np.cos(A) * q, c[1] + np.sin(A) * q, np.linspace(z0, z1, m)], 1)
def phases(y, z, r=.62, gap=1.75):
    """the moon's five faces over a door, gold and light"""
    L = []
    for i, (t, w) in enumerate(((0, .42), (0, .85), (1, 0), (180, .85), (180, .42))):
        q = at(shine(ball((0, 0, 0), (r * 1.12, .10, r * 1.12), '#fff2c0', 12, 4), .10), (0, 0, 0)) if t == 1 else moon(r, .22, '#ffe08a', .12, 250 if w > .5 else 290, t, w); L.append(at(q, ((i - 2) * gap, y, z)))
    return fuse(L)
def portal(w, h, f=.62, d=.6, leaves=True, seed=0, step=0):
    """a tall pointed door on the wall y = 0: plum leaves with gold bands, light through the panes over them"""
    o = archline(w, h, 6, 'point'); L = [frame(o, f, d, 'trim'), frame(np.array([(x * (1 + 2.3 * f / w), z + f * 1.05 * (z > .1)) for x, z in o]), f * .55, d * .6, PLUM), pane(o, 'amber', -.05, .34)]; hs = h - w * .72
    for sg in (-1, 1):
        L.append(crisp(block((w / 2 - .06, .16, hs), (sg * w / 4, -.16, 0), '#6b3aa4'), 30))
        for k in range(3): L.append(block((w / 6 - .10, .10, hs - .5), (sg * (w / 12 + .02 + k * w / 6), -.25, .25), ('#8a52c8', '#7c46ba', '#8a52c8')[k]))
        for z in (hs * .16, hs * .80): L.append(gold(block((w / 2 - .14, .10, hs * .045), (sg * w / 4, -.34, z))))
        L.append(at(gold(hoop(w * .052, .10, .10, 10, GOLD, 1)), (sg * w * .10, -.40, hs * .46), (90, 0, 0)))
    e = moon(w * .14, .16, '#ffe9a8', .08, 300, 90, .45); L += [at(e, (0, -.36, hs * .60)), strip([(-w / 2, hs), (w / 2, hs)], .30, -.30, PALE, .8)]; L += [strip([(x, hs), (x * .4, h - .3)], .12, -.12, tone(C(PLUM), .7)) for x in (-w * .22, w * .22)]
    return fuse(L)
def ledge(w, d, z, h=.5, o=.3, c=(0, 0), col='trim'): return shine(block((w + 2 * o, d + 2 * o, h), (*c, z - h / 2), col), .78)
def house(w, d, z0, z1, c=(0, 0), taper=.96, seed=0, cuts=(4, 4, 5), wall=None):
    s = box((w, d, z1 - z0), .22, C(BLUE), cuts, top=taper); s.p += [*c, (z0 + z1) / 2]; s = crisp(s, 40); return moonlit(s, max(z0, 0), z1, mid=wall, seed=seed)
# ---------------------------------------------------------------- the keep
def keep():
    """the highest tower is broken through and its head goes on floating, held by a ring of light; steps of loose stone lead up to it. Round the tower a dragon has wound itself and sleeps. Over the door a rose window and the moon's five faces"""
    L = []; cl = []; F = -15.8; H0 = 18.0
    # the terrace
    o = np.array([(-20.5, -14.5), (-17.5, -17.4), (17.5, -17.4), (20.5, -14.5), (20.5, 14.5), (17.5, 17.4), (-17.5, 17.4), (-20.5, 14.5)]); rg = lambda k, z: np.concatenate([o + np.sign(o) * k, np.full((8, 1), z)], 1); s = crisp(loft([rg(.25, -3), rg(.25, .3), rg(0, .5), rg(0, 1.0)], C('#5b4ab4'), (False, True)), 30); dye(s, '#7f8af0', ss(.7, .95, s.n[:, 2]) * .8); s.a[:] = .84; L.append(s); L.append(shine(sweep(np.concatenate([o + np.sign(o) * .12, np.full((8, 1), .86)], 1), .5, .30, (0, 0, 1), 'trim', closed=True), .76))
    g = rng(2)
    for i in range(8):
        a, b = o[i] + np.sign(o[i]) * .25, o[(i + 1) % 8] + np.sign(o[(i + 1) % 8]) * .25; l = np.linalg.norm(b - a); m = max(1, round(l / 3.4)); d = unit(b - a); r = math.degrees(math.atan2(d[1], d[0]))
        for j in range(m): p = a + d * l * (j + .5) / m; L.append(at(block((l / m - .12, .5, 1.15 + .2 * ((i + j) % 2)), (0, 0, -.55), pick(g, ST['plinth']), (.97, .7), wob=.03, seed=i * 40 + j, a=.86), (p[0], p[1], 0), (0, 0, r)))
    L.append(at(steps(8.4, 5, .2, .5, 'stone', 1), (0, -17.3, 0)))
    # the hall and its front
    L += [house(31, 24, .8, H0, seed=1), ledge(30, 23.2, H0 - .1, .7, .55), house(12.4, 7, .8, 25, (0, -12.3), .97, 3), ledge(12.0, 6.8, 11.9, .45, .28, (0, -12.3)), ledge(12.0, 6.8, 25, .6, .5, (0, -12.3))]
    r, zf = barn(23.4, 30.4, 12.5, .9, .7, .9, 1.45, 1.75, seed=2, n_stars=26, starr=.46, fin='moon'); L.append(at(r, (0, 0, H0), (0, 0, 90)))
    for sg in (-1, 1): L += [at(shine(gablewall(23.4, zf, .5, '#6f78dc', n=5), .78), (sg * 14.95, 0, H0), (0, 0, 90 * sg)), at(rosewin(2.7, 9, ((CYAN, '#b0fff4'), ('#7a5cff', '#d0c0ff')), seed=sg, d=.4), (sg * 15.1, 0, H0 + 4.6), (0, 0, 90 * sg))]
    r, zf = barn(12.2, 6.6, 9.8, .7, .8, .8, 1.4, 1.5, cols=ROOF2, seed=4, n_stars=12, starr=.40, fin='star', back=False); L += [at(r, (0, -12.3, 25.2)), at(shine(gablewall(12.2, zf, .5, '#7a84e8', n=5), .78), (0, F + .12, 25.2)), at(moon(1.35, .18, '#fff0b8', .08, 300, 105, .5), (0, F - .1, 28.4))]
    # the rose, the moons, the door
    L += [at(rosewin(3.75, 12), (0, F + .05, 19.6)), phases(F - .10, 13.7), at(portal(5.2, 9.8), (0, F, 1.0))]
    for sx in (-1, 1): L += [at(lamp_(1.9), (sx * 4.5, F - 1.0, 7.4)), gold(sweep([(sx * 4.5, F + .1, 8.2), (sx * 4.5, F - .6, 8.6), (sx * 4.5, F - 1.0, 7.9), (sx * 4.5, F - 1.0, 7.3)], .14, .14, (1, 0, 0)))]
    # tall windows, the light behind them warm
    for sx in (-1, 1):
        L += [at(lancet(1.9, 9.4, 'amber', f=.30, d=.3, bars=(1, 4), n=5), (sx * 12.05, -12.0, 4.2)), at(lancet(1.0, 2.2, 'moon', far=True), (sx * 12.05, -11.75, 14.6))]
        for i, y in enumerate((-6.6, -2.2, 2.2, 6.6)): L.append(at(lancet(1.8, 8.6, 'amber', f=.26, d=.3, bars=(1, 3), n=4, far=False), (sx * 15.42, y, 4.4), (0, 0, 90 * sx)))
    for x in (-8.8, -4.4, 4.4, 8.8): L.append(at(lancet(1.8, 8.6, 'amber', f=.26, d=.3, bars=(1, 3), n=4), (x, 11.92, 4.4), (0, 0, 180)))
    L.append(at(rosewin(2.3, 9, ((CYAN, '#b0fff4'), (ROSE, '#ffc0e0'))), (0, 11.95, 12.4), (0, 0, 180)))
    # the towers: each its own height, its own way of leaning
    K = dict(far=True, stones=6, tile=1.55, starr=.40, n=10)
    L += [spire(2.15, 31, 10.5, (-7.9, -13.7), (-.5, -.2), (-1.2, .1), wins=((4, -20), (12.5, 0), (20.5, -10)), top=5, seed=1, fin='star', z0=.6, **K), spire(2.15, 29, 9.5, (7.9, -13.7), (.5, -.2), (1.4, .3), wins=((4, 20), (12.5, 0), (20.0, 10)), top=5, seed=2, fin='star', z0=.6, **K)]
    L += [spire(2.8, 24, 11, (-17, -11), (-1.0, -.6), (-1.7, -.3), wins=((3.5, -20), (9.5, 0), (14, -60)), top=6, seed=3, cols=ROOF2, fin='moon', wh=3.2, **K), spire(2.7, 20.5, 9.5, (17, -11), (.9, -.7), (1.8, -.6), wins=((3.5, 20), (9.5, 0), (13, 60)), top=6, seed=4, cols=ROOF2, fin='ball', wh=3.2, **K)]
    L += [spire(2.9, 30, 12.5, (-17, 12), (-.8, .8), (-1.4, .8), wins=((6, 200), (14, 270), (21, 230)), top=6, seed=5, fin='star', wh=3.2, **K), spire(2.9, 34, 13, (17, 12), (.9, .8), (2.0, .5), wins=((6, 160), (14, 90), (24, 30)), top=6, seed=6, fin='moon', wh=3.2, **K)]
    # the great tower, broken; what is above floats
    c = (0, 5.0); P = [(4.7, 20), (4.4, 30), (4.35, 34.2), (5.0, 35.0), (5.05, 38.6)]; s = crisp(moonlit(turn(P, 12, C(BLUE)), 14, 40, seed=8), 40); up = s.p[:, 2] > 38; a = np.arctan2(s.p[:, 1], s.p[:, 0]); s.p[:, 2] += up * (.9 * np.sin(a * 2 + .5) + .7 * np.sin(a * 5) - .2); L.append(at(s, (*c, 0))); L += [collar(5.0, 35.2, .7, .35, 12, c=c), collar(4.42, 28.2, .5, .25, 12, c=c)]; mouth = shine(collar(3.4, 38.6, .9, .8, 12, '#8ff4ff', c), .25); L.append(mouth)
    for i in range(5): L.append(round_at(lancet(1.1, 3.0, 'cyan', far=True), 4.95, 35.5, i * 72 - 10)); L[-1].p += [*c, 0]
    q = G.gem(9.6, 1.55, 6, '#3adcf0', .42, .55, seed=4, a=.22, foot=2.0); q.c = mix(q.c, np.broadcast_to(C('#f4ffff'), q.c.shape), ss(2, 9, q.p[:, 2]) * .7); L.append(at(q, (*c, 37.2), (3, -4, 0))); L += [at(G.gem(4.6, .8, 6, ROSE, .4, .5, seed=5, a=.3, foot=1.2), (c[0] - 1.7, c[1] - 1.2, 38.0), (24, -26, 0)), at(G.gem(4.0, .7, 6, '#8a6cff', .4, .5, seed=6, a=.3, foot=1.2), (c[0] + 1.8, c[1] - 1.0, 38.0), (22, 28, 0))]
    U = [crisp(moonlit(turn([(1.0, -3.6), (2.6, -2.0), (4.3, -.2), (4.35, 3.4), (4.9, 4.0), (4.95, 5.6)], 12, C(BLUE)), -4, 6, seed=9), 38), collar(4.35, .2, .6, .3, 12), collar(4.9, 4.2, .5, .35, 12), at(hat(6.0, 11.2, 'hat', (.9, .4), 1.7, None, 14, 7, 'star', starr=.46, seg=14), (0, 0, 5.6))] + [round_at(lancet(1.2, 2.7, 'amber', far=True), 4.28, .9, i * 60) for i in range(6)]
    U = at(fuse(U), (c[0] + .3, c[1] - .2, 47.0), (-5, 6, 15)); L.append(U); L.append(at(fuse([shine(hoop(6.5, .42, .16, 40, '#fff0b8', .1), .12), stars([(math.cos(b) * 6.5, math.sin(b) * 6.5, .1) for b in (.4, 2.2, 3.6, 5.2)], [(0, 0, 1)] * 4, .7, '#ffffff', .05, 3)]), (*c, 43.6), (16, -12, 0))); g = rng(9)
    for i in range(9): a = i * 40 + g.uniform(-14, 14); L.append(at(block(g.uniform(.6, 1.5, 3), col=pick(g, ('#7f8af0', '#a07ae0', '#c4caff')), sit=False, wob=.15, seed=i, a=.82), pol(a, 0, g.uniform(3.6, 5.6)) + V(*c, g.uniform(40.2, 45)), g.uniform(-50, 50, 3)))
    L.append(adrift([V(-15.6, 10.8, 31.6) + V(-.2, 0, 0), *[V(lerp(-13.4, -5.6, t) - 1.5 * math.sin(t * 3), lerp(9.0, 1.0, t) - 2.4 * math.sin(t * math.pi), lerp(32.6, 46.2, t)) for t in np.linspace(0, 1, 9)]], (1.9, 1.4, .8), 11, 3))
    # the one who sleeps there
    Q = np.concatenate([[(5.5, -8.4, 24.6), (7.0, -5.4, 25.6), (7.1, -1.0, 27.4)], coil(c, 5.55, 28.6, 33.6, -8, .98, 9)[0:], [(4.2, -1.2, 34.6), (1.9, -2.2, 35.1), (-.3, -2.1, 35.5)]]); L.append(sleeper(Q, [.05, .30, .60, .85, 1.0, 1.08, 1.1, 1.05, .95, .80, .66, .56, .50], 3, seg=40, sides=8, head_yaw=-58, k=1.75, plates=24))
    # crystals through the roof and the terrace
    L += [cluster((-9.6, -5.4, 23.6), (-.35, -.7, 1), 1.55, 21, 5, 0), cluster((15.3, 5.0, 14.5), (1, .1, .8), 1.1, 22, 5, 1), cluster((-14.0, -16.4, .9), (-.2, -.4, 1), .95, 23, 5, 2), cluster((13.6, -16.2, .9), (.3, -.4, 1), .85, 24, 4, 1)]
    for sx in (-1, 1): r_, q = drape(1.7, 7.6, 4 + sx, emblem=2 if sx < 0 else 6); L.append(at(r_, (sx * 7.9, F - .55, 11.2))); cl.append(at(q, (sx * 7.9, F - .55, 11.2)))
    return T + 'castle_keep', L, cl
MAKE['castle_keep'] = keep
# ---------------------------------------------------------------- the gate
def gate():
    """a way through 7.4 wide and 11.6 high between two towers that lean apart; a dragon lies along the top of it with her chin over the edge, asleep, a paw hanging down"""
    L = []; cl = []; W, D, top = 9.6, 6.2, 16.6; v = wallarch(W, top, D, 7.4, 11.6, 'point', BLUE, n=8); v.p[:, 1] -= D / 2; v = crisp(moonlit(v, 0, top, seed=3), 35); L.append(v); L += [block((1.1, D, 3.2), (sg * 4.25, 0, -3.1), 'plinth') for sg in (1, -1)]
    for q in (0, 180):
        S = [at(frame(archline(7.4, 11.6, 9, 'point'), .72, .5, 'trim'), (0, -D / 2, 0)), at(frame(np.array([(x * 1.20, z + .80 * (z > .1)) for x, z in archline(7.4, 11.6, 9, 'point')]), .34, .30, PLUM), (0, -D / 2, 0)), at(rosewin(1.55, 8, d=.36), (0, -D / 2 - .02, 14.35))]
        for sx in (-1, 1): S += [at(star(.40), (sx * 2.7, -D / 2 - .12, 13.9)), at(lamp_(1.9), (sx * 2.55, -D / 2 - .95, 8.4)), gold(sweep([(sx * 3.2, -D / 2 - .3, 9.0), (sx * 3.0, -D / 2 - .9, 9.4), (sx * 2.55, -D / 2 - .95, 8.9), (sx * 2.55, -D / 2 - .95, 8.35)], .13, .13, (1, 0, 0)))]
        L.append(at(fuse(S), (0, 0, 0), (0, 0, q)))
    L += [ledge(W, D, top + .1, .7, .4)] + [at(tooth(1.5, 1.35, .6), (x, y, top + .1)) for y in (2.9,) for x in (-3.2, -1.6, 0, 1.6, 3.2)] + [at(tooth(1.3, 1.2, .6), (3.4, -2.9, top + .1))]
    K = dict(stones=14, tile=1.15, starr=.34, n=14, w=.95, wh=2.9, lip=True, head=1.22, over=1.18); L += [spire(2.75, 18.4, 8.6, (-7.4, 0), (-.8, -.2), (-1.5, .2), wins=((3.4, 0), (9.2, 20), (9.2, -40), (3.4, 180), (9.2, 200)), top=7, seed=11, fin='moon', **K), spire(2.75, 16.6, 8.0, (7.4, 0), (.8, -.2), (1.7, -.2), wins=((3.4, 0), (8.6, -20), (8.6, 40), (3.4, 180), (8.6, 160)), top=7, seed=12, fin='star', cols=ROOF2, **K)]
    P = [(4.3, -4.1, 9.6), (4.5, -3.9, 12.4), (4.2, -3.5, 15.4), (3.6, -2.0, 17.5), (2.2, .2, 17.8), (-.2, 1.0, 17.95), (-2.6, .5, 17.9), (-3.3, -1.0, 17.75), (-2.2, -2.3, 17.6), (-.9, -2.8, 17.45)]; L.append(sleeper(P, [.05, .20, .38, .66, .92, 1.02, .92, .70, .50, .44], 5, seg=38, sides=10, head_yaw=28, k=1.25, plates=20, wing=(.56, 5.2, 12, 1.1), wingside=-1))
    for x, y in ((-1.9, -3.0),): L += [pipe([(x, y + .9, 17.6), (x - .1, y - .2, 17.5), (x - .1, y - .62, 16.7), (x, y - .60, 16.2)], [.34, .28, .20, .22], 6, 5, '#25a8c0')] + [horn([(x + dx, y - .70, 16.2), (x + dx * 1.3, y - .86, 15.95), (x + dx * 1.4, y - .74, 15.7)], .10, 5, GOLD, 2) for dx in (-.16, 0, .16)]
    L += [cluster((-9.6, -2.0, 6.2), (-.8, -.5, .5), .85, 31, 5, 0), cluster((8.9, -2.9, .1), (.4, -.6, 1), .75, 32, 5, 1)]
    for sx in (-1, 1): r_, q = drape(1.6, 5.4, 7 + sx, emblem=0 if sx < 0 else 9); p = (sx * 7.75, -3.35, 14.6 if sx < 0 else 13.8); L += [at(r_, p), gold(bar((sx * 7.75, -2.3, p[2]), (sx * 7.75, -3.35, p[2]), .12))]; cl.append(at(q, p))
    return T + 'castle_gate', L, cl
MAKE['castle_gate'] = gate
# ---------------------------------------------------------------- the tower
def tower_():
    """leans a little; a smaller one grows out of its side like a bud; round its hat lies a ring of gold with stars on it, as round a planet"""
    L = [spire(4.55, 25.5, 11.4, (0, 0), (.9, -.5), (2.2, .4), 16, wins=((4.6, 0), (4.6, 180), (10.0, 40), (10.0, 220), (14.6, -30), (14.6, 130)), top=9, seed=22, tile=1.25, n_stars=16, starr=.38, lip=True, fin='star', head=1.20, over=1.18, stones=26, w=1.2, wh=3.8, rings=(.13, .50))]
    b = spire(1.35, 8.2, 5.4, n=10, foot=-.2, base=1.0, top=5, seed=5, tile=.95, n_stars=6, starr=.24, cols=ROOF2, fin='moon', stones=0, rings=(), head=1.22, w=.8, tip=(-1.0, -.3), lip=True); f = crisp(moonlit(turn([(.12, -3.0), (.45, -2.3), (1.0, -1.0), (1.36, 0)], 10, C(PLUM)), -3, 6), 40); L.append(at(fuse([b, f, collar(1.35, .1, .35, .18, 10), round_at(lancet(.75, 2.4, 'amber', n=3, bars=(0, 2)), 1.33, 1.6, -45)]), (-3.9, -2.0, 11.6)))
    L.append(at(fuse([gold(hoop(6.0, .55, .16, 44, GOLD, 1)), stars([(math.cos(a) * 6.0, math.sin(a) * 6.0, .10) for a in np.arange(9) * TAU / 9], [(0, 0, 1)] * 9, .30, '#ffffff', .05, 1), stars([(math.cos(a) * 6.0, math.sin(a) * 6.0, -.10) for a in np.arange(9) * TAU / 9], [(0, 0, -1)] * 9, .30, '#ffffff', .05, 1), at(shine(ball((0, 0, 0), .62, '#d8f8ff', 10, 7), .15), (math.cos(4.3) * 6.0, math.sin(4.3) * 6.0, .1))]), (1.3, -.45, 29.2), (13, -15, 0)))
    L += [cluster((3.6, -2.2, 7.6), (.75, -.6, .55), 1.15, 41, 6, 0, rubble=6), cluster((-2.6, 4.3, 1.0), (-.5, .7, .8), .9, 42, 5, 1)]
    for a in (0, 180): L.append(round_at(fuse([moon(.85, .16, '#ffe08a', .10, 300, 100, .5)]), 4.35, 20.0, a)); L[-1].p += [.62, -.34, 0]
    return T + 'castle_tower', L
MAKE['castle_tower'] = tower_
# ---------------------------------------------------------------- the wall
def wall():
    """fourteen metres; its ends are flush and alike, a half pier at each, so that pieces join; the teeth go on in step, one each two metres. A rose window shines through it from either side"""
    X = np.linspace(-7, 7, 9); pr = [(-1.75, -2.5), (-1.75, .7), (-1.42, 1.1), (-1.25, 10.4), (-1.70, 10.9), (-1.70, 11.6), (1.70, 11.6), (1.70, 10.9), (1.25, 10.4), (1.42, 1.1), (1.75, .7), (1.75, -2.5)]; zs = np.linspace(1.1, 10.4, 5)[1:-1]; pr = pr[:3] + [(-lerp(1.42, 1.25, (z - 1.1) / 9.3), z) for z in zs] + pr[3:9] + [(lerp(1.42, 1.25, (z - 1.1) / 9.3), z) for z in zs[::-1]] + pr[9:]
    s = outside(loft([[(x, y, z) for y, z in pr] for x in X], C(BLUE), (True, True))); f = np.abs(s.p[s.f][:, :, 0]).min(1) < 6.999; s.f = s.f[f]; s = crisp(s, 35); q = copy_abs(s); moonlit(q, 0, 11.6, seed=5); s.c, s.a = q.c, q.a; dye(s, PALE, ss(10.7, 11.0, s.p[:, 2]) * .85); L = [s]; g = rng(6)
    for q in (0, 180):
        S = [at(rosewin(2.3, 10, seed=q, d=.42), (0, -1.33, 7.3))]
        for sx in (-1, 1):
            S += [at(lancet(1.35, 5.6, 'amber', f=.24, d=.26, bars=(1, 3), n=4), (sx * 4.15, -1.38, 2.3)), block((.62, .62, 9.6), (sx * 6.69, -1.50, 0), '#7a84ea', (1, .62)), block((.62, .85, 1.2), (sx * 6.69, -1.62, -.3), 'plinth', (1, .82)), at(star(.36), (sx * 4.15, -1.40, 8.9))]
            S.append(gold(block((.62, .16, .30), (sx * 6.69, -1.80, 7.2), (1, 1)))) if 0 else None
        for i in range(5): S.append(block((2.35, .40, 1.05 + .2 * (i % 2)), (-4.9 + i * 2.45, -1.80, -.35), pick(g, ST['plinth']), (.97, .7), wob=.03, seed=i + q, a=.86))
        S.append(at(lancet(1.0, 2.2, 'moon', n=3, bars=(0, 0)), (0, -1.40, 1.7))); S.append(stone(7, on_flat(-6, 6, 1.6, 9.6, -1.30), 60 + q, (1.1, .5))); L.append(at(fuse([x for x in S if x is not None]), (0, 0, 0), (0, 0, q)))
        S = [at(tooth(1.75 if i % 2 else 1.35, 1.45, .55, i % 2 == 1), (-6 + 2 * i, -1.36, 11.6)) for i in range(7)] if q == 0 else [shine(block((14, .5, .55), (0, -1.36, 11.6), 'trim'), .76)]; L += S if q == 0 else [at(S[0], (0, 0, 0), (0, 0, q))]
    L.append(cluster((3.2, -1.7, .6), (.25, -.6, 1), .72, 51, 5, 1, rubble=4)); L.append(cluster((-2.6, 1.6, .4), (-.2, .6, 1), .6, 52, 4, 0, rubble=4))
    L.append(vine([(-2.4, -1.95, 0), (-2.0, -1.70, 1.7), (-3.1, -1.62, 3.4), (-2.3, -1.56, 5.0), (-3.4, -1.55, 7.2), (-2.6, -1.5, 9.4)], 70, .40, .26, 7, share=.34, bloom=(ROSE, '#ff9ac8', '#ffe6f2')))
    return T + 'castle_wall', L
def copy_abs(s): q = Skin(s.p.copy(), s.f); q.c, q.a, q.w, q.k, q.n = s.c.copy(), s.a.copy(), s.w.copy(), s.k.copy(), s.n; q.p[:, 0] = np.abs(q.p[:, 0]); return q
MAKE['castle_wall'] = wall
if __name__ == '__main__': go(MAKE)
