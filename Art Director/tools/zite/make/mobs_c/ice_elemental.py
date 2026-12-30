"""ice_elemental: no man's shape. A warm heart hangs in the air and holds a broken winter together: a crown of splinters turns round it on a ring of light, a second ring turns the other way, one long spike hangs below. It looks at you, a little offended. In one of the pieces a goldfish has been frozen, and is surprised to this day.   ice_elemental.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cold import *
OUT = args()[0]; g = rng(8); HC, CC, BC = V(0, 0, 1.22), V(0, 0, 1.54), V(0, 0, 1.00); NC, NB = 9, 6
B = {'root': (None, (0, 0, 0)), 'core': ('root', HC, HC + V(0, 0, .3), .2), 'heart': ('core', HC, HC + V(0, 0, .3), .2), 'eyes': ('heart', HC, HC + V(0, -.3, 0), .1), 'spike': ('core', HC - V(0, 0, .30), HC - V(0, 0, .62), .1), 'sp2': ('spike', HC - V(0, 0, .64), HC - V(0, 0, .95), .1), 'sp3': ('sp2', HC - V(0, 0, .97), V(0, 0, .1), .1), 'crown': ('core', CC, CC + V(0, 0, .4), .2), 'belt': ('core', BC, BC + V(0, 0, .2), .2), 'dust0': ('core', CC, CC + V(0, 0, .2), .1), 'dust1': ('core', CC, CC + V(0, 0, .2), .1)}
CL = [1.24, .52, .86, .46, 1.02, .66, .40, .96, .58]; cr, bl = [], []
for i in range(NC): a = (i + g.uniform(-.12, .12)) / NC * TAU; r = .56 + .05 * (i % 2); o = CC + V(math.sin(a) * r, -math.cos(a) * r, .13 + .05 * (i % 3)); cr.append((a, o)); B['c%d' % i] = ('crown', o, o + V(0, 0, .3), .1)
for i in range(NB): a = i / NB * TAU + .3; o = BC + V(math.sin(a) * .50, -math.cos(a) * .50, .0); bl.append((a, o)); B['b%d' % i] = ('belt', o, o + V(0, 0, .2), .1)
SH_ = [(V(.0, .29, .10), (-26, 0, 0), .98, .21), (V(.33, .08, -.02), (-6, 24, 40), .70, .165), (V(-.32, .06, .03), (-6, -26, -40), .78, .17), (V(.20, -.17, -.27), (34, 18, -16), .42, .115), (V(-.20, -.20, -.26), (26, -14, 14), .58, .185)]
for i, (o, *_) in enumerate(SH_): B['s%d' % i] = ('heart', HC + o, HC + o + V(0, 0, .3), .1)
r = Rig(B); parts = []
# the heart: a cut stone with a fire in it, two slanted eyes
h = splinter(.84, .235, ('#ff3f8f', '#ff8a4a', '#ffd84a', '#ff9ede'), 7, (.10, .08), .46, 5); parts.append((at(h, HC), 'heart')); core = ball(HC + V(0, 0, -.01), (.18, .18, .21), '#fff0a0', 8, 6); core.a[:] = .02; parts.append((core, 'heart'))
for x in (1, -1): e = slab([(-.052, -.026), (-.005, -.040), (.044, -.018), (.062, .040), (.015, .034), (-.036, .010)], .09, .008, '#4a1f9a', 0, True, 0); e = at(e if x > 0 else mirror(e), HC + V(.105 * x, -.180, .070), (0, 0, 26 * x), 1.12); parts.append((e, 'eyes')); q = ball(HC + V(.108 * x, -.236, .078), (.016, .010, .022), 'white', 6, 4); q.a[:] = .05; parts.append((q, 'eyes'))
for i, (o, t, L, w) in enumerate(SH_): s = splinter(L, w, AUR if i != 0 else ('#4a2fd0', '#6a4ff0', '#48b6ff', '#43f5b4'), 5, (.80, .40), .42, 20 + i, flat=.62); parts.append((at(s, HC + o, t), 's%d' % i))
# the goldfish, in the piece at its right
M = R(26, -14, 14); fo = HC + SH_[4][0] + M @ V(0, 0, .05); f1 = [ball((0, 0, 0), (.075, .100, .050), '#ff7a2a', 9, 6), at(leaf(.085, .085, '#ff9a3c', .1, .1, 4, 'yellow', .75, 0, .02), (.055, 0, 0), (0, 90, 90)), *[ball((-.040, y, .012), (.020, .014, .020), 'white', 6, 4) for y in (-.092, .092)], *[ball((-.044, y, .012), (.010, .008, .010), 'ink', 5, 3) for y in (-.104, .104)]]; parts.append((at(fuse(f1), fo, M @ R(0, -28, 0), 1.55), 's4'))
# crown, ring of light, belt, spike
for i, (a, o) in enumerate(cr): s = splinter(CL[i], .105 + .035 * CL[i], AUR if i % 3 else ('#5a38e0', '#ff5ab8', '#ff9ede', '#ffe9a8'), 5, (.72, .30), .30, 40 + i, flat=.72); parts.append((at(s, o, R(0, 0, math.degrees(a)) @ R(17 + 7 * (i % 2), 0, 0)), 'c%d' % i))
def halo(c, rad, t, col): s = pipe([c + V(math.sin(a) * rad, -math.cos(a) * rad, .012 * math.sin(3 * a)) for a in np.linspace(0, TAU, 25)], t, 5, 30, col); s.a[:] = .04; return s
parts += [(halo(CC, .47, .022, MINT), 'crown'), (halo(BC, .40, .015, '#ff9ede'), 'belt')]
for i, (a, o) in enumerate(bl): s = splinter(.30 + .10 * (i % 3), .070, ('#48b6ff', '#8dffd2', 'white'), 4, (.6, .3), .5, 60 + i); parts.append((at(s, o, R(0, 0, math.degrees(a)) @ R(100 - 14 * (i % 2), 0, 0)), 'b%d' % i))
UP_ = AUR[::-1]; parts += [(at(splinter(L, w, UP_ if i % 2 else ('#43f5b4', '#2f9cff', '#5a38e0'), 5, (.4, .75), .70, 77 + i, flat=.8), HC + V(x, y, z), (rx_, ry_, 40 * i)), b) for i, (L, w, x, y, z, rx_, ry_, b) in enumerate(((.62, .150, 0, .02, -.36, 0, 0, 'spike'), (.42, .080, .15, .06, -.34, 0, 16, 'spike'), (.36, .080, -.14, .02, -.38, 0, -14, 'spike'), (.46, .095, .03, .0, -.72, 4, -5, 'sp2'), (.24, .050, -.12, .05, -.66, 0, -10, 'sp2'), (.30, .062, -.02, .0, -1.00, 0, 5, 'sp3'), (.13, .030, .09, .0, -.92, 0, 12, 'sp3')))]; parts += [(at(splinter(.10 + .05 * (i % 3), .026, ('white', MINT, '#ff9ede'), 4, (.3, .1), .5, 90 + i), CC + V(math.sin(a) * rr, -math.cos(a) * rr, z), (40 * i, 25 * i, 0)), 'dust%d' % (i % 2)) for i, (a, rr, z) in enumerate(zip(np.arange(14) * 2.4, .62 + .22 * g.uniform(0, 1, 14), g.uniform(-.38, .55, 14)))]
r.marks['hand_r'] = ('crown', CC + V(0, 0, .55)); r.marks['mouth'] = ('heart', HC + V(0, -.3, 0)); r.marks['tip'] = ('crown', CC + V(0, 0, .55)); r.one(parts, reach=.10, ground=None, ao=.6, low=.35)
# ================================================================ movements
def turned(p, b, deg): p.R[b] = p.R.get(b, np.eye(3)) @ rz(deg)
def base(p, u, crown=1, belt=-1, z=0.0, pitch=0, roll=0, y=0.0, x=0.0, spread=0.0, rise=0.0, look=(0, 0), trail=0, tilt=None, gather=0.0):
    p.move('core', x, y, z); p.rot('core', pitch, 0, roll); p.move('crown', 0, 0, rise)
    if tilt is not None: p.R['crown'] = tilt
    turned(p, 'crown', 360 * crown * u); p.R['belt'] = ry(13) @ rx(8); turned(p, 'belt', 360 * belt * u); p.rot('heart', look[0], look[1]); p.rot('spike', trail); [p.rot(b, trail * .55 + 5 * S_(u * 2, -.1 * i - .1), 0, 5 * S_(u, -.1 * i)) for i, b in enumerate(('sp2', 'sp3'))]
    turned(p, 'dust0', 360 * crown * u); turned(p, 'dust1', 360 * belt * u); [p.move(b, 0, 0, .06 * S_(u * 2, q)) for b, q in (('dust0', .2), ('dust1', .6))]
    for i, (a, o) in enumerate(cr): q = spread + .030 * S_(u * 2, i * .31) - .22 * gather; p.move('c%d' % i, math.sin(a) * q, -math.cos(a) * q, .035 * S_(u * 2, i * .23) - .10 * gather); p.R['c%d' % i] = about(V(math.cos(a), math.sin(a), 0), -26 * gather + 60 * max(0, spread))
    for i, (a, o) in enumerate(bl): q = .6 * spread + .02 * S_(u * 2, i * .4); p.move('b%d' % i, math.sin(a) * q, -math.cos(a) * q, 0)
    for i in range(5): d = unit(SH_[i][0] * [1, 1, .3]); p.move('s%d' % i, *(d * (.012 * S_(u * 2, i * .2) + .35 * max(0, spread) - .02 * gather)))
def blink(u, *t): return sum(bump(u, q - .02, q, q + .025) for q in t)
def eyes(p, k): p.move('eyes', 0, .14 * k, 0)
def idle(u, p): base(p, u, 1, -1, .055 * S_(u * 2), 2 * S_(u * 2, .1), 2 * S_(u), look=(3 * S_(u * 2, .2), 24 * key(u, (0, 0), (.18, 0), (.26, 1), (.46, 1), (.54, -1), (.78, -1), (.86, 0), (1, 0))), trail=3 * S_(u * 2, .3)); eyes(p, blink(u, .22, .50, .56, .82))
r.clip('idle', 6.0, idle)
def walk(u, p): base(p, u, 1, -1, .05 * S_(u * 2), 11 + 2 * S_(u * 2), 4 * S_(u), look=(-6, 0), trail=13 + 5 * S_(u * 2, .2))
r.clip('walk', 2.4, walk); print('    walk: floats, no feet; made for 1.4 m/s')
def run(u, p): base(p, u, 1, -1, .04 * S_(u * 2) - .05, 30 + 3 * S_(u * 2), 5 * S_(u), look=(-18, 0), trail=26 + 6 * S_(u * 2, .2), spread=-.05, tilt=rx(16))
r.clip('run', 1.2, run); print('    run: floats, no feet; made for 4.4 m/s')
def bolt(u, p):
    """the crown tips over like the mouth of a horn, draws together, and throws"""
    g = key(u, (0, 0), (.28, 1), (.38, 1), (.46, 0), (1, 0)); s = key(u, (0, 0), (.37, 0), (LAND, 1), (.56, .7), (1, 0)); t = key(u, (0, 0), (.26, 1), (.62, 1), (1, 0)); base(p, u, 1, -1, .10 * g, -10 * g + 12 * s, 0, .14 * g - .26 * s, 0, .16 * s, 0, (4 * g, 0), -14 * g + 20 * s, rx(76 * t), .8 * g); p.move('crown', 0, -.62 * t - .20 * s, -.10 * t); eyes(p, .5 * g)
r.clip('attack', 1.33, bolt, False)
def stab(u, p):
    """swings back, and stabs with the long spike from below"""
    g = key(u, (0, 0), (.30, 1), (.37, 1), (.47, 0), (1, 0)); s = key(u, (0, 0), (.36, 0), (LAND, 1), (.60, .95), (1, 0)); base(p, u, 1, -1, .22 * g + .16 * s, 26 * g - 30 * s, 0, .20 * g - .34 * s, 0, 0, .10 * s, (-10 * g + 18 * s, 0), 34 * g - 46 * s); eyes(p, .4 * g)
r.clip('attack2', 1.33, stab, False)
def ring(u, p):
    """shuts like a bud and sinks; then all the splinters fly out flat over the ground, and come home"""
    g = key(u, (0, 0), (.32, 1), (.39, 1.06), (.45, 0), (1, 0)); s = key(u, (0, 0), (.395, 0), (LAND, 1), (.58, 1.08), (1, 0)); base(p, u, 2, -2, -.24 * g + .20 * s, 0, 4 * S_(u * 14) * g, gather=g, look=(12 * g - 10 * s, 0)); eyes(p, g)
    if s > .001:
        for i in range(NC): a = cr[i][0] + TAU * 2 * u; k = s; o = V(math.sin(a) * 2.1, -math.cos(a) * 2.1, .30); P = place(p, 'c%d' % i); G = glob(p, 'c%d' % i); M = rz(math.degrees(a)) @ rx(78) @ rz(-math.degrees(cr[i][0])); setw(p, 'c%d' % i, lerp(P, o, k), orth(G * (1 - k) + M * k))
r.clip('ice_ring', 2.0, ring, False)
def cast(u, p): base(p, u, 1, -1, .10 + .03 * S_(u * 2), -4, 3 * S_(u), rise=.26 + .04 * S_(u * 2), spread=.05 + .03 * S_(u * 4), look=(-8, 0)); eyes(p, .25)
r.clip('cast', 1.33, cast)
def go(u, p): s = key(u, (0, 0), (.30, 1), (1, 0)); base(p, u, 1, -1, .10 * (1 - u), 14 * s, 0, -.22 * s, rise=.26 * (1 - u), spread=.20 * s, tilt=rx(58 * s))
r.clip('cast_go', .5, go, False)
def hit(u, p): q = key(u, (0, 0), (.20, 1), (.5, .45), (1, 0)); base(p, u, 1, -1, .06 * q, -20 * q, 12 * q, .16 * q, spread=.26 * q, look=(-10 * q, 16 * q), trail=18 * q); eyes(p, 1.0 * q)
r.clip('hit', .5, hit, False)
LIE = {n: (g.uniform(-14, 14), 87 + g.uniform(-2, 4)) for n in r.order}
T0 = {**{'c%d' % i: .10 + .035 * ((i * 4) % NC) for i in range(NC)}, **{'b%d' % i: .20 + .03 * i for i in range(NB)}, 'spike': .40, 'sp2': .36, 'sp3': .32, **{'s%d' % i: .42 + .02 * i for i in range(5)}}; _was = {}
def dying(u, p): base(p, u * .35, 1, -1, .10 * bump(u, 0, .12, .34), -8 * bump(u, 0, .1, .4), 6 * S_(u * 6) * bump(u, .0, .15, .4))
def death(u, p):
    """the light goes out: first the crown falls, piece by piece, then the rest; the heart falls last, bounces and lies"""
    dying(u, p); eyes(p, min(1, float(ss(.42, .52, u)) + blink(u, .12, .20, .26, .31))); k = float(np.clip((u - .50) / .16, 0, 1)); b_ = .16 * math.sin(math.pi * np.clip((u - .66) / .14, 0, 1)) + .04 * math.sin(math.pi * np.clip((u - .80) / .08, 0, 1)); p.t['core'] = p.t['core'] - V(0, 0, (place(p, 'core')[2] - .19) * k * k - b_)
    if k > 0: p.R['heart'] = p.R['heart'] @ ry(74 * float(ss(.50, .84, u)))
    for b, q in (('dust0', .15), ('dust1', .30)): p.move(b, 0, 0, -2.6 * float(ss(q, q + .5, u)))
    for b, z in (('crown', .03), ('belt', .05)): f_ = float(ss(.40, .60, u)); setw(p, b, lerp(place(p, b), V(.1, -.05, z), f_), orth(glob(p, b) * (1 - f_) + rz(200) @ rx(3) * f_)) if f_ > 0 else None
    for b, t0 in T0.items():
        if u <= t0: continue
        if b not in _was: q = Pose(r); dying(t0, q); _was[b] = (place(q, b), glob(q, b))
        P, G = _was[b]; out = .22 + .10 * (r.ix(b) % 3); a = math.atan2(P[0], -P[1]) if math.hypot(P[0], P[1]) > .05 else 2.4; rad = {'c': .085, 'b': .05, 's': .10}[b[0]]; k = float(np.clip((u - t0) / .18, 0, 1)); h = .09 * math.sin(math.pi * np.clip((u - t0 - .18) / .10, 0, 1)); m = float(ss(0, 1, k)); M = rz(math.degrees(a) + LIE[b][0]) @ rx(LIE[b][1]) @ (rz(-math.degrees(math.atan2(r.head[b][0], -r.head[b][1]))) if b[0] in 'cb' else np.eye(3)); setw(p, b, V(P[0] + math.sin(a) * out * k, P[1] - math.cos(a) * out * k, lerp(P[2], rad, k * k) + h), orth(G * (1 - m) + M * m))
r.clip('death', 2.0, death, False)
lands(r, 'attack', 'attack2', 'ice_ring'); q = r.posed('idle', 0); print('    in idle: from %.2f to %.2f m high' % (q[:, 2].min(), q[:, 2].max())); q = r.posed('death', len(r.clips['death'][0]) - 1); print('    dead: from %.2f to %.2f' % (q[:, 2].min(), q[:, 2].max())); r.save(OUT)
