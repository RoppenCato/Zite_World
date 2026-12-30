"""A piece of land 30 x 30 m set with a zone's finished things, to judge them together:
    python tools/zite/bl.py tools/zite/make/nature/scene.py sunblossom [trial: takes them from work/nature]      -> work/nature/scene_<zone>.glb
    python tools/zite/look.py one work/nature/scene_sunblossom.glb work/nature/scene_sunblossom.png view=-30:12 air=1 fov=50 high=14 mid=1.7 w=1600 h=900
A scene: land(x, y) its height, ways: paths; groves: single things (name, x, y, turn, scale); drifts: (names, how many, middle x, y, reach x, y, turn)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow import *
from glb import Glb
def load(f):
    g = Glb(f); o = []
    for m in g.j['meshes']:
        for p in m['primitives']:
            A = p['attributes']; q = g.acc(A['POSITION']); n = g.acc(A['NORMAL']); c = g.acc(A['COLOR_0']); s = Skin(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1), g.acc(p['indices'])[:, 0].astype(int).reshape(-1, 3)); s.n = unit(np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1)); lc = c[:, :3]; s.c = np.where(lc <= .0031308, lc * 12.92, 1.055 * np.maximum(lc, 1e-9) ** (1 / 2.4) - .055); s.a = c[:, 3].copy(); o.append(s)
    return fuse(o)
def build(zone, trial, S, extra=()):
    memo = {}; g = rng(7); d = AD + ('/work/nature/' if trial else '/out/game/models/nature/'); land = S['land']; L = []
    def get(n):
        z, m = n.split('/') if '/' in n else (zone, n)
        if n not in memo: memo[n] = load('%s%s/%s.glb' % (d, z, m))
        return memo[n]
    n = 76; R_ = S.get('r', 17); X, Y = np.meshgrid(np.linspace(-R_, R_, n), np.linspace(-R_, R_, n), indexing='ij'); X = X + .12 * np.sin(Y * 3); Z = land(X, Y); P = np.stack([X, Y, Z], -1).reshape(-1, 3); i, k = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); a = (i * n + k).ravel(); f = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)]); s = Skin(P, f); c1, c2, c3, way = S['ground']; x, y = P[:, 0], P[:, 1]; s.c = mix(c1, c2, ss(.38, .62, fbm(x * .13 + 3, y * .13, 0, 3))); s.c = mix(s.c, np.broadcast_to(C(c3), s.p.shape), ss(.55, .75, noise(x * .5, y * .5, 4)) * .6)
    if way is not None: s.c = mix(s.c, np.broadcast_to(C(way), s.p.shape), ss(S.get('wide', 1.1) + .5, S.get('wide', 1.1) - .3, np.abs(S['way'](x, y)) + .5 * (noise(x * 1.2, y * 1.2, 9) - .5)))
    s.normals(); L.append(s)
    if S.get('water') is not None: q = S['water']; A = np.arange(40) / 40 * TAU; w = Skin(np.concatenate([[[q[0], q[1], q[3]]], np.stack([q[0] + np.cos(A) * q[2], q[1] + np.sin(A) * q[2], A * 0 + q[3]], 1)]), [(0, i + 1, (i + 1) % 40 + 1) for i in range(40)]); paint_(w, q[4]); w.a[:] = q[5]; w.normals(); L.append(w)
    for q in S['things']: nm, x, y, t = q[:4]; k = q[4] if len(q) > 4 else 1; L.append(at(get(nm), (x, y, float(land(np.array(x), np.array(y))) if len(q) < 6 else q[5]), (0, 0, t), k))
    for names, m, x, y, rx, ry, t in S['drifts']:
        for i in range(m):
            q = R(0, 0, t) @ V(g.normal() * rx * .5, g.normal() * ry * .5, 0) + V(x, y, 0)
            if way is not None and abs(S['way'](q[0], q[1])) < S.get('wide', 1.1): continue
            if max(abs(q[0]), abs(q[1])) > R_: continue
            L.append(at(get(names[g.randint(len(names))]), (q[0], q[1], float(land(q[0], q[1]))), (0, 0, g.uniform(0, 360)), g.uniform(.8, 1.25)))
    s = fuse(L); still(AD + '/work/nature/scene_%s.glb' % zone, s)
roll = lambda k, sx=.16, h=0: (lambda x, y: k * (np.sin(np.asarray(x) * sx + 1) * np.cos(np.asarray(y) * sx * .8) + .4 * np.sin(np.asarray(x) * sx * 2.3 + np.asarray(y) * .3)))
SCENES = {}
SCENES['sunblossom'] = dict(land=lambda x, y: roll(.35)(x, y) + 1.6 * ss(6, 15, np.asarray(y, float)), ground=('#5cab49', '#7cc253', '#97cf5a', '#dcbc86'), way=lambda x, y: x - 2.2 * np.sin(y * .22 + .6) + .8, wide=1.0,
    things=[('stone_gate_a', -.6, 5.8, 8), ('oak_a', 7.6, 3.4, 30), ('oak_c', -9.0, 8.5, 200), ('blossom_a', -6.2, 1.4, 20), ('blossom_b', 3.6, 10.5, 100), ('blossom_c', 12.5, 10, 0), ('birch_a', -12.5, 2.5, 60), ('birch_b', 9.5, 13.0, 0), ('poplar_a', -3.0, 15.0, 0), ('poplar_b', -5.6, 15.6, 40), ('appletree_a', 11.5, -3.5, 0), ('cliff_a', -14.5, 13.5, -30), ('cliff_b', -10.2, 15.4, -12), ('cliff_a', -4.5, 16.4, 0),
        ('rock_a', 3.2, -.6, 20), ('rock_c', -3.4, -2.6, 0), ('rock_b', 4.6, 6.2, 70), ('rock_d', -4.4, 5.6, 10), ('boulder_a', -11.0, -2.6, 10), ('boulder_b', 14.0, 3.6, 0), ('log_a', 4.8, -3.6, 25), ('stump_a', -7.2, -5.6, 0), ('standing_stone_a', -3.3, 7.6, 10), ('standing_stone_b', 2.7, 7.4, -20), ('standing_stone_c', -8.8, 4.6, 30), ('sunflower_a', 9.0, -6.0, 0), ('sunflower_a', 9.9, -5.3, 60),
        ('bush_a', 5.6, 1.0, 0), ('bush_b', -5.4, 9.5, 0), ('bush_c', 7.8, 7.4, 30), ('flowerbush_a', -4.6, -.4, 0), ('flowerbush_b', 2.8, 2.9, 0), ('berrybush_a', 7.0, -1.2, 0), ('flowerbush_a', 6.4, 9.5, 90), ('bush_a', -13.2, 6.0, 90), ('bush_a', -2.8, 11.6, 0)],
    drifts=[(['daisy_a'], 34, -2.6, -6.4, 5, 2.4, 20), (['poppy_a'], 26, 3.4, -8.0, 4, 2.2, -15), (['bluebell_a'], 24, 8.6, 2.0, 4, 3.4, 0), (['tulip_a'], 16, 2.4, 1.0, 2.2, 1.8, 0), (['buttercup_a'], 26, -8.0, -2.4, 5, 2.6, 30), (['clover_a'], 22, -1.0, -10, 5, 2, 0), (['tallgrass_a'], 40, 0, 2, 16, 12, 0), (['tallgrass_a'], 36, 0, -8, 14, 6, 0), (['fern_a', 'fern_b'], 16, -9.5, 7.5, 4, 3, 0), (['fern_a'], 9, 8, 5, 3, 2, 0), (['mushrooms_a', 'mushrooms_b'], 8, -7.6, .2, 4, 3, 0), (['daisy_a', 'buttercup_a'], 30, 4, 6, 9, 4, 0), (['poppy_a'], 14, -5, 4, 3, 2, 0)])
if __name__ == '__main__':
    a = args(); build(a[0], 'trial' in a, SCENES[a[0]])
