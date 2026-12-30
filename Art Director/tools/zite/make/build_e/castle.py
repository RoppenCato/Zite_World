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
        q = disc(r * 1.12) if t == 1 else moon(r, .22, '#ffe08a', .12, 250 if w > .5 else 290, t, w, flat=True); L.append(at(q, ((i - 2) * gap, y, z)))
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
    L = []; cl = []; F = -15.8; H0 = 15.5
    # the terrace
    o = np.array([(-20.5, -14.5), (-17.5, -17.4), (17.5, -17.4), (20.5, -14.5), (20.5, 14.5), (17.5, 17.4), (-17.5, 17.4), (-20.5, 14.5)]); rg = lambda k, z: np.concatenate([o + np.sign(o) * k, np.full((8, 1), z)], 1); s = crisp(loft([rg(.25, -3), rg(.25, .3), rg(0, .5), rg(0, 1.0)], C('#5b4ab4'), (False, True)), 30); dye(s, '#7f8af0', ss(.7, .95, s.n[:, 2]) * .8); s.a[:] = .84; L.append(s); L.append(shine(sweep(np.concatenate([o + np.sign(o) * .12, np.full((8, 1), .86)], 1), .5, .30, (0, 0, 1), 'trim', closed=True), .76))
    g = rng(2)
    for i in range(8):
        a, b = o[i] + np.sign(o[i]) * .25, o[(i + 1) % 8] + np.sign(o[(i + 1) % 8]) * .25; l = np.linalg.norm(b - a); m = max(1, round(l / 4.4)); d = unit(b - a); r = math.degrees(math.atan2(d[1], d[0]))
        for j in range(m): p = a + d * l * (j + .5) / m; L.append(at(block((l / m - .14, .5, 1.15 + .2 * ((i + j) % 2)), (0, 0, -.55), pick(g, FOOT), (.97, .7), wob=.03, seed=i * 40 + j, a=.80), (p[0], p[1], 0), (0, 0, r)))
        L.append(at(quad_([0, .05], [l, .05], 1.0, -.03, SEAM, .30), (*a, 0), (0, 0, r)))
    q = at(steps(8.4, 5, .2, .5, 'stone', 1), (0, -17.3, 0)); dye(q, PALE, .45); q.a[:] = .78; L.append(q)
    # the hall and its front
    L += [house(31, 24, .8, H0, seed=1), ledge(30, 23.2, H0 - .1, .7, .55), house(12.4, 7, .8, 22.6, (0, -12.3), .97, 3), ledge(12.0, 6.8, 11.0, .45, .28, (0, -12.3)), ledge(12.0, 6.8, 22.6, .6, .5, (0, -12.3))]
    r, zf = barn(23.4, 30.4, 10.8, .9, .7, .9, 1.45, 2.0, seed=2, n_stars=20, starr=.48, fin='moon'); L.append(at(r, (0, 0, H0), (0, 0, 90)))
    for sg in (-1, 1): L += [at(shine(gablewall(23.4, zf, .5, '#6f78dc', n=5), .78), (sg * 14.95, 0, H0), (0, 0, 90 * sg)), at(rosewin(2.4, 8, ((CYAN, '#b0fff4'), ('#7a5cff', '#d0c0ff')), seed=sg, d=.4, plain=True), (sg * 15.1, 0, H0 + 4.0), (0, 0, 90 * sg))]
    r, zf = barn(12.2, 6.6, 8.8, .7, .8, .8, 1.4, 2.1, cols=ROOF2, seed=4, n_stars=8, starr=.44, fin='star', back=False); L += [at(r, (0, -12.3, 22.8)), at(shine(gablewall(12.2, zf, .5, '#7a84e8', n=5), .78), (0, F + .12, 22.8)), at(sleepy(1.45, 105), (0, F - .1, 25.8))]
    # the rose, the moons, the door
    L += [at(rosewin(3.75, 12), (0, F + .05, 17.6)), phases(F - .10, 12.4), at(portal(5.2, 9.0), (0, F, 1.0))]
    for sx in (-1, 1): L += [at(lamp_(1.9), (sx * 4.5, F - 1.0, 7.4)), gold(sweep([(sx * 4.5, F + .1, 8.2), (sx * 4.5, F - .6, 8.6), (sx * 4.5, F - 1.0, 7.9), (sx * 4.5, F - 1.0, 7.3)], .14, .14, (1, 0, 0)))]
    # tall windows, the light behind them warm
    for sx in (-1, 1):
        L += [at(lancet(1.9, 8.6, 'amber', f=.30, d=.3, bars=(1, 3), n=4), (sx * 12.05, -12.0, 3.6))]
        for i, y in enumerate((-6.6, -2.2, 2.2, 6.6)): L.append(at(lancet(1.8, 8.0, 'amber', f=.26, d=.3, bars=(1, 2), n=3), (sx * 15.42, y, 3.8), (0, 0, 90 * sx)))
    for x in (-8.8, -4.4, 4.4, 8.8): L.append(at(lancet(1.8, 8.0, 'amber', f=.26, d=.3, bars=(1, 2), n=3), (x, 11.92, 3.8), (0, 0, 180)))
    L.append(at(rosewin(2.3, 8, ((CYAN, '#b0fff4'), (ROSE, '#ffc0e0')), plain=True), (0, 11.95, 11.2), (0, 0, 180)))
    # the towers: each its own height, its own way of leaning
    K = dict(far=True, stones=4, tile=1.8, starr=.40, n=10, rings=(.30,))
    L += [spire(2.15, 26.5, 9.6, (-7.9, -13.7), (-.5, -.2), (-1.2, .1), wins=((4, -20), (11, 0), (17.0, -10)), top=5, seed=1, fin='star', z0=.6, **K), spire(2.15, 24.5, 8.8, (7.9, -13.7), (.5, -.2), (1.4, .3), wins=((4, 20), (11, 0), (16.2, 10)), top=5, seed=2, fin='star', z0=.6, **K)]
    L += [spire(2.7, 20.5, 9.6, (-16.6, -11), (-.7, -.5), (-1.5, -.3), wins=((3.5, -20), (9.0, 0), (11, -70)), top=6, seed=3, cols=ROOF2, fin='moon', wh=3.2, **K), spire(2.7, 17.5, 8.4, (16.6, -11), (.6, -.6), (1.6, -.6), wins=((3.5, 20), (8.5, 0), (9.4, 70)), top=6, seed=4, cols=ROOF2, fin='ball', wh=3.2, **K)]
    L += [spire(2.8, 26, 11, (-16.6, 12), (-.6, .7), (-1.3, .8), wins=((6, 200), (12, 270), (17, 230)), top=6, seed=5, fin='star', wh=3.2, **K), spire(2.8, 29.5, 11.6, (16.6, 12), (.6, .7), (1.8, .5), wins=((6, 160), (12, 90), (20, 30)), top=6, seed=6, fin='moon', wh=3.2, **K)]
    # the great tower, broken; what is above floats
    c = (0, 5.0); P = [(4.6, 17), (4.4, 24.4), (4.35, 28.6), (5.0, 29.4), (5.05, 33.0)]; s = crisp(moonlit(turn(P, 12, C(BLUE)), 9, 35, seed=8), 40); up = s.p[:, 2] > 32.5; a = np.arctan2(s.p[:, 1], s.p[:, 0]); s.p[:, 2] += up * (.9 * np.sin(a * 2 + .5) + .7 * np.sin(a * 5) - .2); L.append(at(s, (*c, 0))); L += [collar(5.0, 29.6, .7, .35, 12, c=c)]; mouth = shine(collar(3.4, 33.0, .9, .8, 12, '#8ff4ff', c), .25); L.append(mouth)
    for i in range(5): L.append(round_at(lancet(1.1, 3.0, 'cyan', far=True), 4.95, 29.9, i * 72 - 10)); L[-1].p += [*c, 0]
    L.append(at(shard(9.4, 1.6, 7, '#18c8e8', '#e8ffff', .24, 4, 2.0, .42, .55), (*c, 31.6), (3, -4, 0))); L += [at(shard(4.6, .8, 5, ROSE, '#ffe0f0', .3, 5, 1.2), (c[0] - 1.7, c[1] - 1.2, 32.4), (24, -26, 0)), at(shard(4.0, .7, 5, '#7a5cff', '#e8dcff', .3, 6, 1.2), (c[0] + 1.8, c[1] - 1.0, 32.4), (22, 28, 0))]
    U = [crisp(moonlit(turn([(1.0, -3.6), (2.6, -2.0), (4.3, -.2), (4.35, 3.4), (4.9, 4.0), (4.95, 5.6)], 12, C(BLUE)), -4, 6, seed=9), 38), collar(4.35, .2, .6, .3, 12), collar(4.9, 4.2, .5, .35, 12), at(hat(6.0, 10.4, 'hat', (1.3, .5), 1.8, None, 14, 7, 'star', starr=.46, seg=14, deck=4), (0, 0, 5.6))] + [round_at(lancet(1.2, 2.7, 'amber', far=True), 4.28, .9, i * 60) for i in range(6)]
    U = at(fuse(U), (c[0] + .3, c[1] - .2, 41.4), (-5, 6, 15)); L.append(U); L.append(at(fuse([shine(hoop(6.4, .42, .16, 32, '#ffe08a', .1), .14), stars([(math.cos(b) * 6.5, math.sin(b) * 6.5, .1) for b in (.4, 2.2, 3.6, 5.2)], [(0, 0, 1)] * 4, .7, '#ffffff', .05, 3)]), (*c, 38.0), (16, -12, 0))); g = rng(9)
    for i in range(9): a = i * 40 + g.uniform(-14, 14); L.append(at(block(g.uniform(.6, 1.5, 3), col=pick(g, ('#7f8af0', '#a07ae0', '#c4caff')), sit=False, wob=.15, seed=i, a=.82), pol(a, 0, g.uniform(3.6, 5.6)) + V(*c, g.uniform(34.8, 39.4)), g.uniform(-50, 50, 3)))
    L.append(adrift([*[V(lerp(-13.4, -5.6, t) - 1.5 * math.sin(t * 3), lerp(9.0, 1.0, t) - 2.4 * math.sin(t * math.pi), lerp(28.6, 40.6, t)) for t in np.linspace(0, 1, 8)]], (1.9, 1.4, .8), 11, 4))
    # the one who sleeps there
    Q = np.concatenate([[(5.6, -7.6, 21.0), (7.0, -5.0, 22.4), (7.0, -1.0, 24.0)], coil(c, 5.55, 24.8, 28.6, -8, .92, 9), [(4.6, -.9, 29.5), (2.4, -2.0, 30.0), (.2, -2.0, 30.4)]]); L.append(sleeper(Q, [.05, .30, .60, .85, 1.0, 1.08, 1.1, 1.05, .95, .80, .66, .56, .50], 3, seg=34, sides=7, head_yaw=-52, k=1.8, plates=18))
    # crystals through the roof and the terrace
    L += [cluster((-10.2, -5.6, 19.6), (-.35, -.7, 1), 1.5, 21, 5, 0), cluster((15.3, 5.0, 13.0), (1, .1, .8), 1.1, 22, 5, 1), cluster((-14.0, -16.4, .9), (-.2, -.4, 1), .95, 23, 4, 2, rubble=3), cluster((13.6, -16.2, .9), (.3, -.4, 1), .85, 24, 4, 1, rubble=3)]
    for sx in (-1, 1): r_, q = flagcloth(1.8, 7.2, 4 + sx, 2 if sx < 0 else 3); L.append(at(r_, (sx * 7.9, F - .55, 11.2))); cl.append(at(q, (sx * 7.9, F - .55, 11.2)))
    return T + 'castle_keep', L, cl
MAKE['castle_keep'] = keep
# ---------------------------------------------------------------- the gate
def gate():
    """a way through 7.4 wide and 10.2 high between two towers that lean apart; a dragon lies along the top of it with her chin over the edge, asleep, a paw hanging down"""
    L = []; cl = []; W, D, top = 9.6, 6.2, 14.7; v = wallarch(W, top, D, 7.4, 10.2, 'point', BLUE, n=8); v.p[:, 1] -= D / 2; v = crisp(moonlit(v, 0, top, seed=3), 35); L.append(v); L += [block((1.1, D, 3.2), (sg * 4.25, 0, -3.1), 'plinth') for sg in (1, -1)] + [foot_line((3.70, D / 2 - .1), (3.70, -D / 2 + .1), .95, 3, 1.5, thick=.30), foot_line((-3.70, -D / 2 + .1), (-3.70, D / 2 - .1), .95, 4, 1.5, thick=.30)]
    for q in (0, 180):
        S = [at(frame(archline(7.4, 10.2, 9, 'point'), .72, .5, 'trim'), (0, -D / 2, 0)), at(frame(np.array([(x * 1.20, z + .80 * (z > .1)) for x, z in archline(7.4, 10.2, 9, 'point')]), .34, .30, PLUM), (0, -D / 2, 0)), at(rosewin(1.36, 8, d=.36), (0, -D / 2 - .02, 12.5))]
        for sx in (-1, 1): S += [at(star(.40), (sx * 2.7, -D / 2 - .12, 12.4)), at(lamp_(1.9), (sx * 2.55, -D / 2 - .95, 7.2)), gold(sweep([(sx * 3.2, -D / 2 - .3, 7.8), (sx * 3.0, -D / 2 - .9, 8.2), (sx * 2.55, -D / 2 - .95, 7.7), (sx * 2.55, -D / 2 - .95, 7.15)], .13, .13, (1, 0, 0)))]
        L.append(at(fuse(S), (0, 0, 0), (0, 0, q)))
    L += [ledge(W, D, top + .1, .7, .4)] + [at(tooth(1.5, 1.35, .6), (x, y, top + .1)) for y in (2.9,) for x in (-3.2, -1.6, 0, 1.6, 3.2)] + [at(tooth(1.3, 1.2, .6), (3.4, -2.9, top + .1))]
    K = dict(stones=18, tile=1.15, starr=.34, n=14, w=.95, wh=2.6, lip=True, head=1.22, over=1.18, plinth=1.05); L += [spire(2.75, 16.2, 7.6, (-7.4, 0), (-.6, -.2), (-1.5, .2), wins=((3.3, 0), (9.7, 20), (9.7, -40), (3.3, 180), (9.7, 200)), top=7, seed=11, fin='moon', **K), spire(2.75, 14.8, 7.0, (7.4, 0), (.6, -.2), (1.7, -.2), wins=((3.3, 0), (8.8, -20), (8.8, 40), (3.3, 180), (8.8, 160)), top=7, seed=12, fin='star', cols=ROOF2, **K)]
    P = [(4.3, -4.1, 7.6), (4.5, -3.9, 10.4), (4.2, -3.6, 13.4), (3.7, -2.2, 15.5), (2.6, .2, 15.85), (.2, 1.3, 16.05), (-2.4, 1.0, 16.0), (-3.4, -.4, 15.85), (-2.9, -1.7, 15.8), (-2.2, -2.5, 15.75)]; L.append(sleeper(P, [.06, .22, .42, .72, 1.02, 1.14, 1.02, .78, .58, .50], 5, seg=38, sides=10, head_yaw=10, k=1.75, plates=20, wing=(.56, 5.4, 6, 1.3), wingside=-1))
    x, y, z = 2.1, -3.15, 15.3; L += [pipe([(x, y + 1.6, z + .3), (x, y - .1, z + .1), (x + .05, y - .55, z - .7), (x, y - .50, z - 1.4)], [.40, .32, .22, .26], 6, 5, '#2fbccc')] + [horn([(x + dx, y - .60, z - 1.4), (x + dx * 1.3, y - .80, z - 1.68), (x + dx * 1.4, y - .66, z - 1.95)], .11, 5, '#ffe6b0', 2) for dx in (-.18, 0, .18)]
    L += [cluster((-9.7, -2.0, 5.6), (-.8, -.5, .5), .85, 31, 5, 0), cluster((8.9, -2.9, .1), (.4, -.6, 1), .75, 32, 5, 1)]
    for sx in (-1, 1): r_, q = flagcloth(1.6, 5.0, 7 + sx, 0 if sx < 0 else 9); p = (sx * 7.75, -3.35, 12.6 if sx < 0 else 12.0); L += [at(r_, p), gold(bar((sx * 7.75, -2.3, p[2]), (sx * 7.75, -3.35, p[2]), .12))]; cl.append(at(q, p))
    return T + 'castle_gate', L, cl
MAKE['castle_gate'] = gate
# ---------------------------------------------------------------- the tower
def tower_():
    """leans a little; a smaller one grows out of its side like a bud; round its hat lies a ring of gold with stars on it, as round a planet"""
    L = [spire(4.55, 22.0, 10.0, (0, 0), (.8, -.5), (2.2, .4), 16, wins=((4.4, 0), (4.4, 180), (12.2, 40), (12.2, 220), (12.2, -45), (12.2, 130), (4.4, 90)), top=9, seed=22, tile=1.25, n_stars=16, starr=.38, lip=True, fin='star', head=1.20, over=1.18, stones=34, w=1.2, wh=3.7, rings=(.14, .50), plinth=1.15)]
    b = spire(1.35, 8.2, 5.4, n=10, foot=-.2, base=1.0, top=5, seed=5, tile=.95, n_stars=6, starr=.24, cols=ROOF2, fin='moon', stones=0, rings=(), head=1.22, w=.8, tip=(-1.0, -.3), lip=True); f = crisp(moonlit(turn([(.12, -3.0), (.45, -2.3), (1.0, -1.0), (1.36, 0)], 10, C(PLUM)), -3, 6), 40); L.append(at(fuse([b, f, collar(1.35, .1, .35, .18, 10), round_at(lancet(.75, 2.4, 'amber', n=3, bars=(0, 2)), 1.33, 1.6, -45)]), (-3.9, -2.0, 9.4)))
    L.append(at(fuse([gold(hoop(6.0, .55, .16, 44, GOLD, 1)), stars([(math.cos(a) * 6.0, math.sin(a) * 6.0, .10) for a in np.arange(9) * TAU / 9], [(0, 0, 1)] * 9, .30, '#ffffff', .05, 1), stars([(math.cos(a) * 6.0, math.sin(a) * 6.0, -.10) for a in np.arange(9) * TAU / 9], [(0, 0, -1)] * 9, .30, '#ffffff', .05, 1), at(shine(ball((0, 0, 0), .62, '#d8f8ff', 10, 7), .15), (math.cos(4.3) * 6.0, math.sin(4.3) * 6.0, .1))]), (1.2, -.45, 25.2), (13, -15, 0)))
    L += [cluster((3.6, -2.2, 6.9), (.75, -.6, .55), 1.15, 41, 6, 0, rubble=6), cluster((-2.6, 4.3, 1.0), (-.5, .7, .8), .9, 42, 5, 1)]
    for a in (0, 180): L.append(round_at(fuse([sleepy(.95, 80, .10, '#ffe08a')]), 4.30, 16.6, a)); L[-1].p += [.45, -.25, 0]
    return T + 'castle_tower', L
MAKE['castle_tower'] = tower_
# ---------------------------------------------------------------- the wall
def wall():
    """fourteen metres; its ends are flush and alike, a half pier at each, so that pieces join; the teeth go on in step, one each two metres. A rose window shines through it from either side"""
    X = np.linspace(-7, 7, 9); pr = [(-1.75, -2.5), (-1.75, .7), (-1.42, 1.1), (-1.25, 10.4), (-1.70, 10.9), (-1.70, 11.6), (1.70, 11.6), (1.70, 10.9), (1.25, 10.4), (1.42, 1.1), (1.75, .7), (1.75, -2.5)]; zs = np.linspace(1.1, 10.4, 5)[1:-1]; pr = pr[:3] + [(-lerp(1.42, 1.25, (z - 1.1) / 9.3), z) for z in zs] + pr[3:9] + [(lerp(1.42, 1.25, (z - 1.1) / 9.3), z) for z in zs[::-1]] + pr[9:]
    s = outside(loft([[(x, y, z) for y, z in pr] for x in X], C(BLUE), (True, True))); s = crisp(s, 35); q = copy_abs(s); moonlit(q, 0, 11.6, seed=5); s.c, s.a = q.c, q.a; dye(s, PALE, ss(10.7, 11.0, s.p[:, 2]) * .85); L = [s]; g = rng(6)
    for q in (0, 180):
        S = [at(rosewin(2.3, 10, seed=q, d=.42), (0, -1.33, 7.3))]
        for sx in (-1, 1):
            S += [at(lancet(1.35, 5.6, 'amber', f=.24, d=.26, bars=(1, 3), n=4), (sx * 4.15, -1.38, 2.3)), block((.62, .62, 9.6), (sx * 6.69, -1.50, 0), '#8089ee', (1, .62), a=.74), block((.62, .85, 1.5), (sx * 6.69, -1.62, -.3), FOOT[0], (1, .82), a=.80), at(star(.36), (sx * 4.15, -1.40, 8.9))]
            S.append(gold(block((.62, .16, .30), (sx * 6.69, -1.80, 7.2), (1, 1)))) if 0 else None
        S.append(foot_line((-6.36, -1.80), (6.36, -1.80), 1.0, 7 + q, 2.1))
        S.append(at(lancet(1.0, 2.2, 'moon', n=3, bars=(0, 0)), (0, -1.40, 1.7))); S.append(stone(16, on_flat(-6.3, 6.3, 1.7, 9.8, -1.30, no=[(-4.15, 2.3, 1.0, 5.9), (4.15, 2.3, 1.0, 5.9), (0, 1.7, .8, 2.5), (0, 4.6, 2.6, 5.4)]), 61 + q, (1.1, .5))); L.append(at(fuse([x for x in S if x is not None]), (0, 0, 0), (0, 0, q)))
        S = [at(tooth(1.75 if i % 2 else 1.35, 1.45, .55, i % 2 == 1), (-6 + 2 * i, -1.36, 11.6)) for i in range(7)] if q == 0 else [shine(block((14, .5, .55), (0, -1.36, 11.6), 'trim'), .76)]; L += S if q == 0 else [at(S[0], (0, 0, 0), (0, 0, q))]
    L.append(cluster((3.2, -1.7, .6), (.25, -.6, 1), .72, 51, 5, 1, rubble=4)); L.append(cluster((-2.6, 1.6, .4), (-.2, .6, 1), .6, 52, 4, 0, rubble=4))
    L.append(vine([(-2.4, -1.95, 0), (-2.0, -1.70, 1.7), (-3.1, -1.62, 3.4), (-2.3, -1.56, 5.0), (-3.4, -1.55, 7.2), (-2.6, -1.5, 9.4)], 70, .40, .26, 7, share=.34, bloom=(ROSE, '#ff9ac8', '#ffe6f2')))
    return T + 'castle_wall', L
def copy_abs(s): q = Skin(s.p.copy(), s.f); q.c, q.a, q.w, q.k, q.n = s.c.copy(), s.a.copy(), s.w.copy(), s.k.copy(), s.n; q.p[:, 0] = np.abs(q.p[:, 0]); return q
MAKE['castle_wall'] = wall
if __name__ == '__main__': go(MAKE)
