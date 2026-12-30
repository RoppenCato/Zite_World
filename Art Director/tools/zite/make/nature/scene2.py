"""Three pieces of land to judge mistveil, stormcoast and evernight by, as scene.py does, with the zone's air (a far wall of sky, haze that grows with the distance):
    python tools/zite/bl.py tools/zite/make/nature/scene2.py mistveil [trial: takes what lies in work/nature2 first]     -> work/nature2/scene_<zone>.glb
    python tools/zite/look.py one work/nature2/scene_mistveil.glb work/nature2/scene_mistveil.png view=-30:12 air=1 fov=50 high=14 mid=1.7 w=1600 h=900      evernight: night=1
The haze is painted for this one eye: look from there. things: (name, x, y, turn, scale, height); drifts: (names, how many, middle x, y, reach x, y, turn)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow2 import *
from scene import load, roll
def eye_at(yaw=-30, pitch=12, high=14, mid=1.7, fov=50): f = high / (2 * math.tan(math.radians(fov / 2))); a, b = math.radians(yaw), math.radians(pitch); return V(math.sin(a) * math.cos(b) * f, -math.cos(a) * math.cos(b) * f, mid + math.sin(b) * f), unit(V(-math.sin(a), math.cos(a), 0))
def build(zone, trial, S):
    memo = {}; g = rng(7); land = S['land']; L = []; E, W = eye_at()
    def get(n):
        z, m = n.split('/') if '/' in n else (zone, n); fs = ([AD + '/work/nature2/%s/%s.glb' % (z, m)] if trial else []) + [AD + '/out/game/models/nature/%s/%s.glb' % (z, m)]; f = next((q for q in fs if os.path.exists(q)), None)
        if n not in memo: memo[n] = load(f) if f else (print('MISSING', n), Skin(np.zeros((3, 3)), [(0, 1, 2)]))[1]
        return memo[n]
    n = 96; R_ = S.get('r', 24); X, Y = np.meshgrid(np.linspace(-R_, R_, n), np.linspace(-R_, R_, n), indexing='ij'); X = X + .12 * np.sin(Y * 3); Z = land(X, Y); P = np.stack([X, Y, Z], -1).reshape(-1, 3); i, k = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); a = (i * n + k).ravel(); f = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)]); s = Skin(P, f); c1, c2, c3, way = S['ground']; x, y = P[:, 0], P[:, 1]; s.c = mix(c1, c2, ss(.38, .62, fbm(x * .13 + 3, y * .13, 0, 3))); s.c = mix(s.c, np.broadcast_to(C(c3), s.p.shape), ss(.55, .75, noise(x * .5, y * .5, 4)) * .6)
    if way is not None: s.c = mix(s.c, np.broadcast_to(C(way), s.p.shape), ss(S.get('wide', 1.1) + .5, S.get('wide', 1.1) - .3, np.abs(S['way'](x, y)) + .5 * (noise(x * 1.2, y * 1.2, 9) - .5)))
    s.normals()
    if S.get('shore'): z0, z1, c = S['shore']; s.c = mix(s.c, np.broadcast_to(C(c), s.p.shape), ss(z1, z0, s.p[:, 2]))
    if S.get('steep'): s.c = mix(s.c, np.broadcast_to(C(S['steep']), s.p.shape), ss(.80, .60, s.n[:, 2]))
    L.append(s)
    if S.get('water'):
        z, c0, c1, c2, al = S['water']; m = 70; X, Y = np.meshgrid(np.linspace(-R_ * 2, R_ * 2, m), np.linspace(-R_ * 2, R_ * 2, m), indexing='ij'); P = np.stack([X, Y, X * 0 + z], -1).reshape(-1, 3); i, k = np.meshgrid(np.arange(m - 1), np.arange(m - 1), indexing='ij'); a = (i * m + k).ravel(); w = Skin(P, np.concatenate([np.stack([a, a + m, a + m + 1], 1), np.stack([a, a + m + 1, a + 1], 1)])); q = noise(P[:, 0] * .25 + P[:, 1] * .1, P[:, 1] * .7, 5); w.c = mix(np.broadcast_to(C(c0), P.shape), np.broadcast_to(C(c1), P.shape), ss(.4, .7, q)); depth = z - land(P[:, 0], P[:, 1]); w.c = mix(w.c, np.broadcast_to(C(c2), P.shape), ss(.45, .05, depth) * .7); w.a[:] = al; w.n = np.broadcast_to(V(0, 0, 1), P.shape).copy(); L.append(w)
    for q in S['things']: nm, x, y, t = q[:4]; k = q[4] if len(q) > 4 else 1; L.append(at(get(nm), (x, y, float(land(np.array(x), np.array(y))) if len(q) < 6 else q[5]), (0, 0, t), k))
    for q in S['drifts']:
        names, m, x, y, rx, ry, t = q[:7]; dry = q[7] if len(q) > 7 else (-.25, 99)
        for i in range(m):
            q = R(0, 0, t) @ V(g.normal() * rx * .5, g.normal() * ry * .5, 0) + V(x, y, 0); h = float(land(q[0], q[1]))
            if way is not None and abs(S['way'](q[0], q[1])) < S.get('wide', 1.1): continue
            if max(abs(q[0]), abs(q[1])) > R_ or not dry[0] <= h <= dry[1]: continue
            L.append(at(get(names[g.randint(len(names))]), (q[0], q[1], h if dry[1] > 0 or len(q) else h), (0, 0, g.uniform(0, 360) if S.get('turn') is None else g.uniform(-25, 25)), g.uniform(.8, 1.25)))
    s = fuse(L)
    if S.get('haze'): c, near, far, most = S['haze']; d = np.linalg.norm(s.p - E, axis=1); t = most * (1 - np.exp(-np.clip(d - near, 0, None) / far)); s.c = mix(s.c, np.broadcast_to(C(c), s.p.shape), t); s.a = s.a * (1 - t * .5)
    L = [s]
    if S.get('sky'):      # a wall far off, only where the eye looks
        lo, mid_, hi = S['sky'][:3]; A = np.radians(np.linspace(-62, 62, 40)); H = np.array([-14, -4, 1, 6, 12, 20, 32, 50.0]); D = 62; b = math.atan2(W[1], W[0]); P = np.array([[E[0] + math.cos(b - t) * D, E[1] + math.sin(b - t) * D, h] for h in H for t in A]); m = len(A); f = [t for i in range(len(H) - 1) for k in range(m - 1) for t in ((i * m + k, i * m + k + 1, (i + 1) * m + k + 1), (i * m + k, (i + 1) * m + k + 1, (i + 1) * m + k))]; w = Skin(P, f); K = np.array([lab(C(c)) for c in (lo, mid_, hi)]); u = P[:, 2] + 5 * (fbm(P[:, 0] * .05, P[:, 1] * .05, P[:, 2] * .12) - .5) * 2; w.c = unlab(np.stack([np.interp(u, [2, 14, 40], K[:, e]) for e in range(3)], 1)); w.a[:] = S.get('skya', .25); w.n = np.broadcast_to(V(0, 0, 1.0), P.shape).copy(); L.append(w)
        for q in S.get('lights', ()): (ang, h, r, c, al) = q; p = V(E[0] + math.cos(b - math.radians(ang)) * (D - 2), E[1] + math.sin(b - math.radians(ang)) * (D - 2), h); o = ball(p, r, c, 20 if r > 1 else 4, 12 if r > 1 else 2); o.a[:] = al; L.append(o)
    still(AD + '/work/nature2/scene_%s.glb' % zone, fuse(L))
SCENES = {}
isle = lambda x, y, cx, cy, r, h: h * ss(r, r * .45, np.hypot(np.asarray(x, float) - cx, np.asarray(y, float) - cy))
def marsh(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return -1.0 + isle(x, y, -5.5, 2.5, 7.0, 1.5) + isle(x, y, 7.5, 7.5, 7.5, 1.6) + isle(x, y, -10, 13, 8, 1.7) + isle(x, y, 6.0, -5.5, 5.4, 1.35) + isle(x, y, -5.0, -9, 5.4, 1.35) + isle(x, y, 2.5, 18, 7, 1.7) + .16 * (noise(x * .6, y * .6, 2) - .5) + 1.2 * ss(17, 24, y)
SCENES['mistveil'] = dict(land=marsh, ground=('#4f7a44', '#7a9a48', '#a8b850', None), shore=(-.55, -.12, '#4a4a6a'), water=(-.42, '#1c2450', '#2c4a62', '#5a8a5a', .75), haze=('#c4d078', 11, 38, .85), sky=('#e8e48a', '#c8d47c', '#7fae8c'), skya=.35,
    things=[('willow_a', -7.4, 5.4, 20), ('willow_b', 4.6, 9.6, 178), ('willow_c', -11.5, 15.5, 40), ('mangrove_a', 1.2, 3.2, 0, 1, -.9), ('mangrove_b', 12.2, 2.4, 20, 1, -.8), ('deadtree_a', 9.6, 12.5, 10), ('deadtree_b', -2.6, 13.0, 160), ('deadtree_c', 9.0, -3.2, -30), ('ruin_arch_a', 2.4, 15.6, 8), ('ruin_column_a', 7.4, 14.2, 30), ('ruin_column_a', -3.6, 17.5, 200), ('tomb_a', 5.4, 6.2, -16), ('mound_a', -9.4, -1.0, -36), ('grave_a', 2.8, -4.4, -24), ('grave_b', 4.6, -3.2, -12), ('grave_c', 6.2, -5.4, -40), ('grave_d', 7.4, 3.6, -30),
        ('boulder_a', -3.6, .8, -26), ('rock_a', -5.4, -7.4, 0), ('rock_b', 8.6, -7.0, 0), ('rock_c', -2.2, -9.4, 10), ('log_a', .8, -1.2, 24, 1, -.55), ('stump_a', -6.6, -3.2, 0), ('pitcher_a', -3.6, -5.8, 10), ('pitcher_a', -4.8, -5.2, 60, .8), ('pitcher_a', 4.0, -6.8, -20), ('pitcher_a', -6.0, 1.2, 0), ('lily_a', .4, -4.4, 0, 1, -.40), ('lily_b', -.8, -6.4, -20, 1, -.40), ('lily_a', 2.0, .4, 90, 1.1, -.40), ('lily_b', 3.0, 1.8, 0, 1, -.40), ('lily_a', -1.4, -2.6, 200, .8, -.40), ('lily_a', 10.4, .4, 200, 1, -.40), ('lily_a', .8, -7.6, 100, .9, -.40), ('cattail_a', -2.2, -4.3, 0, 1, -.6), ('cattail_a', -2.7, -3.6, 80, .9, -.6), ('cattail_a', 2.6, -2.4, 0, .9, -.6)],
    drifts=[(['reeds_a'], 12, -1.2, 3.4, 3, 3, 0, (-.95, -.2)), (['reeds_b'], 10, -1.8, -4.6, 3, 4, 0, (-.95, -.2)), (['reeds_a', 'reeds_b'], 12, 3.0, 4.0, 4, 3, 0, (-.95, -.2)), (['cattail_a'], 9, 3.4, -4, 4, 4, 0, (-.95, -.2)), (['reeds_a'], 12, 9, -1, 6, 4, 0, (-.95, -.2)), (['glowmoss_a'], 16, -5, -7.5, 4, 3, 0), (['glowmoss_a'], 14, 5.8, -5, 4, 3, 0), (['glowmoss_a'], 14, -6, 1, 4, 4, 0), (['mushrooms_a'], 10, -5, -9, 4, 3, 0), (['mushrooms_b'], 8, -4.4, 1.4, 4, 3, 0), (['mushrooms_a', 'mushrooms_b'], 12, 6, -6.4, 4, 3, 0), (['fern_a'], 14, -7, 2, 5, 5, 0), (['fern_a'], 14, 7, 7, 6, 5, 0), (['fern_a'], 7, -6, -8.6, 4, 3, 0), (['fern_a'], 7, 7, -4.4, 3, 3, 0)])
if __name__ == '__main__':
    a = args(); t = 'trial' in a; [build(q, t, SCENES[q]) for q in a if q != 'trial']
