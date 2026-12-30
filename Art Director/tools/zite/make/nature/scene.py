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
        f = '%s%s/%s.glb' % (d, z, m); f = f if os.path.exists(f) else AD + '/out/game/models/nature/%s/%s.glb' % (z, m)
        if n not in memo: memo[n] = load(f) if os.path.exists(f) else (print('MISSING', n), Skin(np.zeros((3, 3)), [(0, 1, 2)]))[1]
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
SCENES['moonwhisper'] = dict(land=lambda x, y: roll(.4)(x, y) + 1.2 * ss(7, 16, np.asarray(y, float)) - 1.5 * ss(4.6, 2.2, np.hypot(np.asarray(x) - 7.2, np.asarray(y) + 1.6)), ground=('#2f4f7a', '#2f7a78', '#4a5aa0', '#7a6a9a'), way=lambda x, y: x - 2.0 * np.sin(y * .24 + .4) + 1.2, wide=.9, water=(7.2, -1.6, 4.6, -.45, '#1f7fa8', .55),
    things=[('elder_b', -.2, 11.5, 10), ('elder_a', -11.0, 5.0, 30), ('elder_c', 11.5, 9.5, -40), ('moontree_a', 5.2, 5.4, 0), ('moontree_b', -6.6, 14.2, 20), ('moontree_c', 14.2, -.5, 160), ('twisted_a', -4.8, 7.2, 90), ('twisted_b', 13.0, -6.4, 0), ('glowcap_a', 2.6, 2.4, 0), ('glowcap_b', -5.0, 1.6, 0), ('glowcap_c', 6.8, 1.9, 40), ('glowcap_b', 9.6, 5.0, 200), ('glowcap_c', -9.4, -1.4, 0), ('root_a', .5, 6.6, 6), ('root_b', -11.6, -.6, 70),
        ('rock_a', 3.0, -.4, 10), ('rock_b', -2.8, 3.0, 0), ('rock_c', 1.8, -4.4, 0), ('boulder_a', -8.0, 2.2, 0), ('log_a', -4.8, -3.4, 20), ('stump_a', 4.6, -6.6, 0), ('crystal_a', -3.6, -.9, 0), ('crystal_b', 10.8, .9, 0), ('fairy_stone_a', 2.8, 4.6, 0), ('fairy_stone_b', -2.9, -5.4, -10), ('fairy_stone_c', -2.4, 5.2, 0), ('fairy_arch_a', 7.6, 7.6, -20), ('web_a', -7.6, 7.8, 25), ('web_b', 4.4, 12.0, -10), ('cocoon_a', -5.9, 5.4, 0),
        ('bush_a', 4.8, 3.6, 0), ('bush_b', -6.6, -.4, 0), ('bush_a', -1.8, 8.6, 60), ('bush_b', 9.8, -4.6, 0), ('lily_a', 6.4, -2.6, 0, 1, -.44), ('lily_a', 8.6, -1.0, 120, 1, -.44), ('lily_a', 7.6, -3.4, 200, .8, -.44), ('vines_a', -2.6, 10.6, 10, 1, 7.4), ('vines_a', 3.4, 10.4, -10, 1, 8.0)],
    drifts=[(['glowfern_a'], 22, -5.5, 1.5, 6, 4, 0), (['glowfern_a', 'glowfern_b'], 22, 5, 3, 6, 4, 0), (['glowfern_b'], 10, -8, -4, 4, 3, 0), (['moonflower_a'], 16, -1.8, -7.6, 4, 2, 0), (['moonflower_b'], 16, 3.0, -8.2, 3.4, 2, 0), (['moonflower_c'], 16, -5.4, -6.6, 3, 2, 0), (['moonflower_a', 'moonflower_c'], 14, 2, 1.5, 5, 3, 0), (['gleamcaps_a'], 16, -3, 1, 6, 4, 0), (['gleamcaps_b'], 16, 4.5, -4.6, 5, 2.4, 0), (['gleamcaps_a', 'gleamcaps_b'], 16, 0, 7, 8, 3, 0), (['moonflower_b'], 10, -7, 4.6, 4, 2, 0)])
SCENES['crownlands'] = dict(land=lambda x, y: roll(.18)(x, y) + 1.0 * ss(7, 16, np.asarray(y, float)) - 1.3 * ss(6.4, 3.6, np.hypot(np.asarray(x) - 8.6, np.asarray(y) - 1.0)), ground=('#6cb452', '#8ccb5c', '#a8d868', '#efdcb8'), way=lambda x, y: x - 1.4 * np.sin(y * .2 + .4) + 1.6, wide=1.2, water=(8.6, 1.0, 6.4, -.40, '#3fc4d8', .75),
    things=[('blossom_a', -6.4, 5.4, 0), ('blossom_b', 3.4, 8.4, 0), ('blossom_c', -9.8, 11.6, 40), ('plane_a', 11.5, 12.4, 0), ('plane_b', -13.0, 3.2, 90), ('cypress_a', -3.8, 12.4, 0), ('cypress_b', .8, 13.0, 0), ('cypress_a', 5.2, 14.0, 90), ('cypress_b', -6.2, 14.4, 180), ('hedge_a', -4.8, 2.4, 82), ('hedge_a', -4.4, -.5, 82), ('hedge_a', -4.3, -3.4, 90), ('hedge_a', 1.6, 6.2, 80), ('topiary_a', -7.2, -2.2, -30), ('topiary_a', 2.4, -4.6, 20), ('rosebush_a', -6.6, 1.2, 0), ('rosebush_a', 1.6, 3.6, 70), ('rosebush_b', -3.5, -5.6, 0), ('rosebush_b', .6, -1.6, 0), ('rosebush_b', .4, 1.2, 0),
        ('flowerbed_a', -7.4, -5.6, 0), ('flowerbed_b', 2.6, -1.4, 80), ('flowerbed_a', 4.2, -7.4, 0), ('flowerbed_b', -6.4, 8.6, 0), ('rock_a', 3.2, 2.2, 0), ('rock_b', 5.4, -4.4, 0), ('boulder_a', 13.6, 5.8, 0), ('lily_a', 6.6, .6, 0, 1, -.39), ('lily_a', 8.4, -1.6, 100, 1, -.39), ('lily_a', 9.8, 2.4, 200, 1, -.39), ('blossom_a', 14.4, -4.0, 0)],
    drifts=[(['reeds_a'], 12, 4.4, 4.4, 1.6, 2.6, 0), (['reeds_a'], 8, 9.6, 6.6, 4, 1, 0), (['reeds_a'], 7, 6.6, -4.2, 2, 1, -20), (['sunblossom/daisy_a'], 20, -9.2, -.4, 3, 4, 0), (['sunblossom/daisy_a', 'sunblossom/buttercup_a'], 26, 5, -8, 6, 2, 0), (['sunblossom/clover_a'], 16, -9, 6, 4, 4, 0), (['sunblossom/tulip_a'], 10, -2, 9, 3, 2, 0)])
SCENES['cliffs'] = dict(land=lambda x, y: roll(.3)(x, y) + 5.2 * ss(5.4, 7.6, np.asarray(y, float) + 1.2 * np.sin(np.asarray(x) * .2)), ground=('#5cab49', '#7cc253', '#97cf5a', '#dcbc86'), way=lambda x, y: y + 6 + np.sin(x * .3), wide=1.0,
    things=[('sunblossom/cliff_' + 'abababab'[i], -15.4 + i * 4.5, 6.4 - 1.2 * math.sin((-15.4 + i * 4.5) * .2), (4, -8, 176, 12, -6, 172, 184, -10)[i], (1, 1.08, .95, 1.05, .96, 1.1, 1, 1.04)[i], -.15) for i in range(8)] + [('sunblossom/bush_a', -4, 2.6, 0), ('sunblossom/rock_b', 5, 2.4, 0), ('sunblossom/oak_b', -9, 11, 0), ('sunblossom/birch_a', 6, 11, 0)], drifts=[(['sunblossom/tallgrass_a'], 40, 0, 1, 16, 6, 0), (['sunblossom/daisy_a'], 20, 3, -1, 6, 3, 0)])
def more():
    import sys; sys.modules.setdefault('scene', sys.modules[__name__]); import scenes_high; SCENES.update(scenes_high.MORE)
more()
if __name__ == '__main__':
    a = args(); build(a[0], 'trial' in a, SCENES[a[0]])
