"""The castle as the game lays it out (Game Developer, game/world/places/wild_evernight.json, only read), by night under the great moon, to judge town/evernight and ruins/evernight by:
    python tools/zite/bl.py tools/zite/make/build_e/scene_e.py castle [trial]        -> work/build_e/scene_castle.glb
    python tools/zite/look.py one work/build_e/scene_castle.glb work/build_e/scene_castle.png night=1 air=1 w=1600 h=900 <the view it prints>
trial: takes what lies in work/build_e/trial first."""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from night import *
from scene import load
PLACES = AD + '/../Game Developer/game/world/places/'
def eye_at(yaw, pitch, high, mid, fov=50): f = high / (2 * math.tan(math.radians(fov / 2))); a, b = math.radians(yaw), math.radians(pitch); return V(math.sin(a) * math.cos(b) * f, -math.cos(a) * math.cos(b) * f, mid + math.sin(b) * f)
def build(name, S, trial):
    memo = {}; g = rng(5); L = []; cx, cz = S['mid']; view = S['view']; E = eye_at(*view); W = unit(V(0, 0, view[3]) - E)
    def get(m):
        fs = ([AD + '/work/build_e/trial/' + m + '.glb'] if trial else []) + [AD + '/out/game/models/' + m + '.glb']; f = next((q for q in fs if os.path.exists(q)), None)
        if m not in memo: memo[m] = load(f) if f else None; f or print('   not there yet:', m)
        return memo[m]
    def seen(p, r): d = p - E; return (d @ W) > -r and np.linalg.norm(d) < S.get('far', 230)
    T = [t for f in S['files'] for t in json.load(open(PLACES + f + '.json', encoding='utf8'))['things']]; n = 0
    for t in T:
        p = V(t['x'] - cx, -(t['z'] - cz), t['Y'] - S.get('base', 0) if 'Y' in t else t.get('y', 0)); k = t.get('s', 1.0)
        if not seen(p, 14) or t['m'] in S.get('no', ()): continue
        s = get(t['m']); n += 1
        if s is None: continue
        L.append(at(s, p, (0, 0, math.degrees(t.get('yaw', 0))), (k * (t.get('sx', 1) * (1.0487 if t['m'].endswith('castle_wall') else 1)), k, k)))      # the wall is 14.00 long, its stand-in was 14.68
    for m, x, y, a, k, *z in S.get('things', ()): s = get(m); L += [at(s, (x, y, z[0] if z else 0), (0, 0, a), k)] if s is not None else []
    for names, m, x, y, rx, ry in S.get('drifts', ()):
        for i in range(m):
            q = V(x + g.normal() * rx * .5, y + g.normal() * ry * .5, 0)
            if S.get('way') and abs(S['way'](q[0], q[1])) < S['wide']: continue
            s = get(names[g.randint(len(names))]); L += [at(s, q, (0, 0, g.uniform(0, 360)), g.uniform(.8, 1.3))] if s is not None else []
    print('   things:', n)
    R_ = S.get('r', 170); m = 90; u = np.linspace(-1, 1, m); u = np.sign(u) * np.abs(u) ** 1.5 * R_; X, Y = np.meshgrid(u, u, indexing='ij'); d = np.hypot(X, Y); Z = 5 * ss(90, 170, d) * noise(X * .03, Y * .03, 4) * 2; P = np.stack([X, Y, Z], -1).reshape(-1, 3); i, k = np.meshgrid(np.arange(m - 1), np.arange(m - 1), indexing='ij'); a = (i * m + k).ravel(); s = Skin(P, np.concatenate([np.stack([a, a + m, a + m + 1], 1), np.stack([a, a + m + 1, a + 1], 1)])); x, y = P[:, 0], P[:, 1]; s.c = mix('#3a2f8c', '#4f44b4', ss(.38, .62, noise(x * .08 + 3, y * .08, 2))); s.c = mix(s.c, np.broadcast_to(C('#6a4cc8'), s.p.shape), ss(.55, .75, noise(x * .3, y * .3, 4)) * .6)
    if S.get('way'): s.c = mix(s.c, np.broadcast_to(C('#8c84dc'), s.p.shape), ss(S['wide'] + .8, S['wide'] - .5, np.abs(S['way'](x, y)) + 1.2 * (noise(x * .7, y * .7, 9) - .5)))
    s.normals(); L.append(s); s = fuse(L); c, near, far, most = S.get('haze', ('#4a3cb8', 60, 160, .5)); d = np.linalg.norm(s.p - E, axis=1); t = most * (1 - np.exp(-np.clip(d - near, 0, None) / far)); s.c = mix(s.c, np.broadcast_to(C(c), s.p.shape), t); O = [s]
    # the sky: far off, only where the eye looks: violet at its foot, a moon, a veil of northern light, stars
    D = S.get('sky', 330); b = math.atan2(W[1], W[0]); k = D / 62; A = np.radians(np.linspace(-62, 62, 60)); H = np.array([-14, -4, 1, 6, 12, 20, 32, 50, 75.0]) * k; P = np.array([[E[0] + math.cos(b - t) * D, E[1] + math.sin(b - t) * D, h] for h in H for t in A]); m = len(A); w = Skin(P, [t for i in range(len(H) - 1) for j in range(m - 1) for t in ((i * m + j, i * m + j + 1, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j))]); K = np.array([lab(C(c)) for c in ('#7a48d8', '#30288c', '#121040')]); z = P[:, 2] / k + 5 * (noise(P[:, 0] * .05 / k, P[:, 1] * .05 / k, P[:, 2] * .12 / k) - .5) * 2; w.c = unlab(np.stack([np.interp(z, [2, 16, 44], K[:, e]) for e in range(3)], 1)); w.a[:] = .55; w.n = np.broadcast_to(V(0, 0, 1.0), P.shape).copy(); O.append(w)
    sky = lambda ang, h, q=.98: V(E[0] + math.cos(b - math.radians(ang)) * D * q, E[1] + math.sin(b - math.radians(ang)) * D * q, h * k)
    ang, h, r = S.get('moon', (9, 21, 8)); o = ball(sky(ang, h, .97), r * k, '#e4ecff', 36, 20); o.a[:] = .40; O.append(o); q = rng(3)
    for i in range(130): r = q.choice([.10, .15, .24]) * k; o = ball(sky(q.uniform(-50, 50), q.uniform(9, 58)), r, ('#ffffff', '#ffe9b0', '#b8dcff')[i % 3], 4, 2); o.a[:] = .03; O.append(o)
    for j, (c0, c1, h0, al) in enumerate((('#1fd8b0', '#5a48d8', 27, .62), ('#c04ad8', '#4438b8', 36, .68))):
        u = np.linspace(-52, 40, 46); hh = h0 + 4 * np.sin(u * .11 + j * 2) + 2 * np.sin(u * .27 + j); lo = np.array([sky(v, z, .985 - .002 * j) for v, z in zip(u, hh)]); hi = np.array([sky(v, z + 8 + 3 * math.sin(v * .5), .985 - .002 * j) for v, z in zip(u, hh)]); m = len(u); v_ = Skin(np.concatenate([lo, hi]), [t for i in range(m - 1) for t in ((i, i + 1, m + i + 1), (i, m + i + 1, m + i))]); v_.c = np.concatenate([np.broadcast_to(C(c0), (m, 3)) * (.55 + .45 * np.sin(u * 1.3 + j)[:, None] ** 2), np.broadcast_to(C('#241c78'), (m, 3))]); v_.a[:] = al; v_.n = np.broadcast_to(V(0, 0, 1.0), v_.p.shape).copy(); O.append(v_)
    still(AD + '/work/build_e/scene_%s.glb' % name, fuse(O)); print('VIEW view=%g:%g high=%g mid=%g fov=%g' % view)
N = 'nature/evernight/'
SCENES = {}
SCENES['castle'] = dict(files=['wild_evernight'], mid=(0, -1228), view=(-9, -9, 60, 16.5, 52), way=lambda x, y: x - 4.5 + 3.0 * np.sin((y + 16) * .07) * (y < -16), wide=2.6, moon=(-19, 22, 9), no=('town/evernight/floating_ruin_b',),
    drifts=[([N + 'nightrose_a'], 16, -8, -46, 14, 10), ([N + 'nightrose_a', N + 'glowbush_a'], 12, 12, -40, 14, 14), ([N + 'violetgrass_a'], 90, -6, -44, 26, 22), ([N + 'violetgrass_a', N + 'starflower_a'], 90, 10, -36, 26, 24), ([N + 'glowbush_a'], 10, -14, -26, 24, 12)],
    things=[(N + 'moonwood_a', -24, -30, 0, 1), (N + 'moonwood_b', 27, -30, 0, 1), (N + 'shard_b', -15, -38, 20, 1)])
SCENES['court'] = dict(files=['wild_evernight'], mid=(-14, -1266), view=(66, -16, 58, 22, 54), way=lambda x, y: (y + .36 * x - 1) , wide=3.0, moon=(20, 27, 8), no=('town/evernight/floating_ruin_b',),
    drifts=[([N + 'nightrose_a'], 10, 30, -20, 16, 10), ([N + 'nightrose_a', N + 'glowbush_a'], 10, 26, 6, 14, 14), ([N + 'violetgrass_a', N + 'starflower_a'], 90, 26, -8, 24, 34)], things=[])
SCENES['throne'] = dict(files=['throne_of_night'], base=134.0, mid=(-8, -1421), view=(82, -7, 44, 10.5, 58), moon=(0, 24, 11), way=lambda x, y: y + .8 + .06 * x, wide=2.6, far=190,
    drifts=[([N + 'violetgrass_a', N + 'starflower_a'], 70, 20, 0, 26, 34)], things=[])
SCENES['hall'] = dict(files=['hollow_observatory'], mid=(380, -1262), view=(-14, -12, 40, 9.5, 56), moon=(20, 26, 8), way=lambda x, y: x + 2.5 - .3 * y, wide=2.2, far=190,
    drifts=[([N + 'violetgrass_a', N + 'starflower_a'], 80, -4, -16, 30, 20), ([N + 'nightrose_a', N + 'glowbush_a'], 9, 8, -14, 20, 8)], things=[])
SCENES['abbey'] = dict(files=['wild_evernight'], mid=(218, -826), view=(-52, -10, 40, 9, 54), moon=(24, 26, 8), far=190,
    drifts=[([N + 'violetgrass_a', N + 'starflower_a'], 90, -14, -22, 30, 22), ([N + 'nightrose_a', N + 'glowbush_a'], 12, -6, -18, 22, 9)], things=[])
if __name__ == '__main__':
    for n in [q for q in args() if q != 'trial']: build(n, SCENES[n], 'trial' in args())
