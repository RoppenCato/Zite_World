"""Pieces of a place, 40 x 40 m, set with its finished houses, to judge them together from where a player stands:
    python tools/zite/bl.py tools/zite/make/build_a/scene.py millbrook|hearthglade|lanternroot [from=work/build_a/t]      -> work/build_a/scene_<place>.glb
A scene: way(x, y) metres from the path, hill(x, y) the ground's height, things: (name with its folder, x, y, turn, scale, height above the ground)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from zw import _srgb
from glb import Glb
AD = os.path.normpath(os.path.join(MODELS, '..', '..', '..')); KEY = {v: k for k, v in FOLDER.items()}
def load(f):
    g = Glb(f); o = []
    for nd in g.nodes:
        if 'mesh' not in nd: continue
        t = np.array(nd.get('translation', [0, 0, 0]), float)
        for p in g.j['meshes'][nd['mesh']]['primitives']:
            A = p['attributes']; q = g.acc(A['POSITION']) + t; n = g.acc(A['NORMAL']); c = g.acc(A['COLOR_0']); s = Skin(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1), g.acc(p['indices'])[:, 0].astype(int).reshape(-1, 3)); s.n = unit(np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1)); s.c = _srgb(c[:, :3]); s.a = c[:, 3].copy(); o.append(s)
    return fuse(o)
def ground(S, r=21, n=90):
    X, Y = np.meshgrid(np.linspace(-r, r, n), np.linspace(-r, r, n), indexing='ij'); X = X + .12 * np.sin(Y * 3); Z = S['hill'](X, Y); P = np.stack([X, Y, Z], -1).reshape(-1, 3); i, k = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); a = (i * n + k).ravel(); s = Skin(P, np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])); x, y = s.p[:, 0], s.p[:, 1]; g = S['ground']
    s.paint(C(g[0])); dye(s, g[1], ss(.4, .62, noise(x * .25, y * .25, 1))); dye(s, g[2], ss(.56, .74, noise(x * .7, y * .7, 5)) * .8); w = S.get('wide', 1.4); dye(s, g[3], ss(w + .5, w - .3, np.abs(S['way'](x, y)) + .6 * (noise(x * 1.2, y * 1.2, 9) - .5))); s.normals(); return s
def build_(name, src):
    S = SCENES[name]; memo = {}; L = [ground(S)]
    def get(n):
        if n not in memo:
            d, _, m = n.rpartition('/'); f = '%s/%s/%s/%s.glb' % (AD, src, KEY[d], m) if src and d in KEY else ''; f = f if f and os.path.exists(f) else '%s/%s.glb' % (MODELS, n); memo[n] = load(f) if os.path.exists(f) else print('  MISSING', n)
        return memo[n]
    for q in S['things']:
        n, x, y, t = q[:4]; k = q[4] if len(q) > 4 else 1.0; up = q[5] if len(q) > 5 else 0.0; s = get(n)
        if s is not None: L.append(at(copy(s), (x, y, float(S['hill'](np.array(float(x)), np.array(float(y)))) + up), (0, 0, t), k))
    g = rng(5)
    for names, m, x, y, rx, ry in S.get('drifts', ()):
        for _ in range(m):
            a, b = x + g.normal() * rx * .5, y + g.normal() * ry * .5
            if abs(float(S['way'](np.array(a), np.array(b)))) < S.get('wide', 1.4) + .3 or max(abs(a), abs(b)) > 20: continue
            s = get(names[g.randint(len(names))]); s is not None and L.append(at(copy(s), (a, b, float(S['hill'](np.array(a), np.array(b)))), (0, 0, g.uniform(0, 360)), g.uniform(.85, 1.25)))
    still(AD + '/work/build_a/scene_%s.glb' % name, fuse(L))
flat_ = lambda k=.25: (lambda x, y: k * np.sin(np.asarray(x) * .17 + 1) * np.cos(np.asarray(y) * .14) + 1.8 * ss(13, 21, np.asarray(y, float)))
M, H, N, P, Q = 'town/millbrook/', 'town/hearthglade/', 'nature/sunblossom/', 'props/', 'town/lanternroot/'; SCENES = {}
fl = [N + q for q in ('daisy_a', 'poppy_a', 'buttercup_a', 'tulip_a', 'bluebell_a', 'clover_a')]; gr = [N + 'tallgrass_a', N + 'fern_a']
row = lambda n, x0, y0, x1, y1, step: [(n, x0 + (x1 - x0) * (i + .5) / k, y0 + (y1 - y0) * (i + .5) / k, math.degrees(math.atan2(y1 - y0, x1 - x0))) for k in [max(1, round(math.hypot(x1 - x0, y1 - y0) / step))] for i in range(k)]
SCENES['millbrook'] = dict(hill=flat_(), ground=('#5cab49', '#7cc253', '#97cf5a', '#e6c48e'), wide=1.7, way=lambda x, y: np.minimum(np.abs(np.asarray(x) - 1.6 * np.sin(np.asarray(y) * .2)), np.maximum(np.hypot(np.asarray(x), np.asarray(y) - 2.0) - 3.4, 0)),
    things=[(M + 'inn', 0, 14.2, 0), (M + 'cottage_a', -9.8, 5.6, 48), (M + 'cottage_b', 9.6, 4.4, -58), (M + 'cottage_c', -9.4, -5.2, 74), (M + 'windmill', 13.6, 13.4, -24), (M + 'windmill_sails', 13.6 - 3.9 * math.sin(math.radians(24)), 13.4 - 3.9 * math.cos(math.radians(24)), -24, 1, 10.2), (M + 'barn', 12.6, -7.0, -76), (M + 'well', .2, 2.2, 20), (M + 'stall_a', -4.9, .6, 62), (M + 'stall_b', 5.0, -.6, -64), (M + 'signpost', 2.6, -6.2, 10), (M + 'lamp', -2.9, 6.6, 0), (M + 'lamp', 3.4, 6.2, 180), (M + 'lamp', -2.6, -8.4, 0), (M + 'lamp', 3.0, -12.4, 180), (M + 'haystack', 8.0, -12.6, 0), (M + 'arbor', -4.4, -8.6, 80), (P + 'cart_a', 5.6, -9.4, 30), (P + 'barrel_a', -4.6, 9.8, 0), (P + 'barrel_b', -5.5, 9.6, 40), (P + 'crate_b', -4.8, 8.9, 20), (P + 'bench_a', 3.0, 8.8, -8), (P + 'quest_board', -3.8, 8.0, 14) if 0 else (P + 'quest_board', 4.4, 9.4, -16), (P + 'laundry', -13.2, .4, 70), (P + 'bunting', 0, 8.6, 0, 1, 3.5),
        (N + 'oak_a', -16.0, 13.0, 0), (N + 'blossom_a', -13.8, -11.4, 0), (N + 'appletree_a', 16.4, -14.4, 0), (N + 'poplar_a', 19, 6, 0), (N + 'blossom_b', -7.0, 15.4, 90), (N + 'flowerbush_a', -6.6, 2.4, 0), (N + 'flowerbush_b', 6.0, 1.6, 0), (N + 'bush_a', 6.6, 8.6, 0)] + row(M + 'fence', -5.4, -11.0, -17.4, -8.6, 3.0) + row(M + 'fence', 4.6, -14.0, 16.6, -15.4, 3.0) + [(M + 'fence_gate', -4.0, -12.4, 90)],
    drifts=[(fl, 40, -9, -10, 9, 4), (fl, 34, 9, -13, 7, 3), (fl, 26, -7, 10.5, 5, 3), (fl, 26, 7.5, 9.0, 5, 3), (gr, 26, 0, -4, 26, 24)])
SCENES['hearthglade'] = dict(hill=flat_(), ground=('#4fa04a', '#6fb850', '#8fca5a', '#d9b27c'), wide=1.5, way=lambda x, y: np.minimum(np.abs(np.asarray(x) - 1.2 * np.sin(np.asarray(y) * .25)) + 9 * (np.asarray(y) > 2), np.maximum(np.hypot(np.asarray(x), np.asarray(y) - 3.0) - 3.8, 0)),
    things=[(H + 'fireplace', 0, 3.0, 0), (H + 'tent_a', -8.0, 5.0, 56), (H + 'tent_b', 7.8, 5.4, -60), (H + 'tent_c', -6.0, 11.4, 28), (H + 'bigtent', 5.4, 13.2, -18), (H + 'treehouse_a', -13.4, -2.4, 66), (H + 'treehouse_b', 13.4, -3.0, -62), (H + 'bower', -5.6, -4.6, 60), (H + 'log_bench', -2.6, 1.4, 60), (H + 'log_bench', 2.7, 1.5, -60), (H + 'log_bench', 0, 6.0, 180), (H + 'herb_rack', 5.0, 8.4, -30), (H + 'gate', 0, -19.6, 0), (H + 'totem', 3.4, -8.6, -16), (H + 'banner', -3.4, -9.0, 0), (H + 'banner', 2.8, 9.6, 0), (H + 'lantern_string', -3.6, 7.6, 24), (H + 'lantern_string', 4.6, -1.6, 74), (P + 'quest_board', -3.6, -6.6, 24), (P + 'waystone', 7.4, -7.0, 0), (P + 'chest', 6.4, 1.6, -50), (P + 'cauldron_a', 6.6, 9.6, 0), (P + 'cart_a', 9.6, 0.4, 110), (P + 'weapon_rack_a', -7.6, 1.2, 70), (N + 'oak_a', -16.6, 13.4, 0), (N + 'oak_c', 16.4, 12.6, 60), (N + 'blossom_a', -13.0, -13.4, 0), (N + 'birch_a', 14.8, -13.4, 0), (N + 'flowerbush_a', -4.8, -8.4, 0), (N + 'bush_b', 5.6, -10.2, 0)] + row(H + 'palisade', -3.4, -11.8, -18.4, -11.0, 3.0) + row(H + 'palisade', 3.4, -11.8, 18.4, -11.0, 3.0),
    drifts=[(fl, 30, -9, -8, 7, 4), (fl, 30, 9, -9.6, 7, 3), (fl, 22, -1, 12, 6, 4), (gr, 26, 0, 0, 30, 30)])
SCENES['lanternroot'] = dict(hill=flat_(), ground=('#3a6a8a', '#3f8a8c', '#5aa89a', '#a98fb8'), wide=1.5, way=lambda x, y: np.minimum(np.abs(np.asarray(x) - 1.6 * np.sin(np.asarray(y) * .22)), np.maximum(np.hypot(np.asarray(x), np.asarray(y) - 3.0) - 3.2, 0)),
    things=[(Q + 'roothouse_a', -9.2, 6.0, 46), (Q + 'roothouse_b', 9.6, 7.0, -46), (Q + 'roothouse_c', 0.4, 14.6, 0), (Q + 'mushroom_house_a', -8.6, -4.8, 66), (Q + 'mushroom_house_b', 8.4, -3.6, -64), (Q + 'gate', 0, -19.6, 0), (Q + 'well', .4, 3.4, 0), (Q + 'bench', -3.6, 4.0, 50), (Q + 'bench', 4.0, 4.4, -52), (Q + 'spiral_stair', 5.4, 12.6, 20), (Q + 'lantern_string', -3.6, 9.4, 14), (Q + 'lantern_string', 4.2, 0.4, 78), (P + 'quest_board', -3.2, -7.2, 24)] + [(Q + 'mushroom_lamp_' + 'abc'[i % 3], x, y, i * 70) for i, (x, y) in enumerate(((-2.6, -9), (2.6, -8), (-2.8, -4), (3.2, -5), (-3.4, 0), (3.2, 8), (-2.6, 8.4), (-6, 10)))], drifts=[([N + 'fern_a', N + 'fern_b', N + 'bluebell_a'], 60, 0, 0, 28, 28)])
W = 'town/stiltmere/'; MV = 'nature/mistveil/'
bank = lambda x, y: 1.1 * ss(17.5, 21, np.asarray(y, float)) + .9 * ss(17, 20.5, np.abs(np.asarray(x, float)))
SCENES['stiltmere'] = dict(hill=bank, ground=('#1fa396', '#2bb8a4', '#4accb0', '#36c0aa'), wide=1.5, way=lambda x, y: np.abs(np.asarray(x) + 2.0 * np.sin(np.asarray(y) * .3)) + 3,
    things=[(W + 'deck', x, y, t, 1, 1.0) for x, y, t in ((-4, 2, 0), (4, 2, 90), (-4, 10, 90), (4, 10, 0))] + [(W + 'walkway', 0, y, 90, 1, 1.0) for y in (-5, -11, -17)] + [(W + 'stilt_house_a', -12.4, 3.4, 66), (W + 'stilt_house_b', 12.6, 4.2, -64), (W + 'stilt_house_c', .6, 18.0, 0), (W + 'witch_hut', -11.2, -7.6, 58), (W + 'lizard_hut_a', 11.4, -7.4, -58), (W + 'jetty', 5.0, -4.6, 0, 1, .6), (W + 'boat', 3.3, -8.6, 24), (W + 'boat', -4.4, -4.4, -50), (W + 'boat', 7.8, -11.6, 70), (W + 'net_rack', -6.4, 9.0, 74, 1, 2.2), (P + 'quest_board', -3.6, .6, 24, 1, 2.2), (W + 'lizard_totem', 7.0, 12.4, -30, 1, 2.2)]
    + [(W + 'lamp', x, y, t, 1, u) for x, y, t, u in ((-1.35, -13.6, 90, .7), (1.35, -9.2, -90, .7), (-1.35, -5.0, 90, .7), (-7.4, -1.4, 40, 2.2), (7.4, -1.4, -40, 2.2), (-3.0, 13.2, 0, 2.2), (3.8, 13.2, 0, 2.2), (-7.4, 6.0, 90, 2.2), (7.4, 7.6, -90, 2.2))],
    drifts=[([MV + q for q in ('reeds_a', 'reeds_b', 'cattail_a')], 26, -16, -12, 7, 8), ([MV + q for q in ('reeds_a', 'reeds_b', 'cattail_a')], 26, 16, -13, 7, 8), ([MV + q for q in ('lily_a', 'lilypad_a', 'lily_b')], 30, 0, -10, 18, 10)])
RM = 'ruins/mistveil/'
SCENES['mistveil'] = dict(hill=lambda x, y: .25 * np.sin(np.asarray(x) * .3 + 1) * np.cos(np.asarray(y) * .26) + 1.5 * ss(14, 21, np.asarray(y, float)), ground=('#3f8a5a', '#5aa04e', '#7ab84a', '#8a6a7a'), wide=1.3, way=lambda x, y: np.minimum(np.abs(np.asarray(x) - 1.8 * np.sin(np.asarray(y) * .24)), np.maximum(np.hypot(np.asarray(x) - .5, np.asarray(y) - 4.0) - 3.2, 0)),
    things=[(RM + 'witch_hat_hut', -7.4, 3.6, 38), (RM + 'cauldron_great', .8, 4.4, 0), (RM + 'bell_tower', 8.6, 13.0, -14), (RM + 'troll_mound', 10.0, -1.0, -58), (MV + 'willow_a', -13.5, 12.0, 0), (MV + 'willow_b', 17.0, 6.0, 40), (MV + 'deadtree_a', -14.5, -5.5, 0), (MV + 'mangrove_a', -4.0, 16.0, 0), (MV + 'ruin_arch_a', -1.0, 12.6, 8), (MV + 'grave_a', -6.0, -5.6, 30), (MV + 'grave_b', -7.6, -4.4, 10), (W + 'lamp', -2.4, -7.6, 60, 1, -.1), (W + 'lamp', 2.9, -2.0, -70, 1, -.1), (W + 'lamp', -3.0, 7.6, 20, 1, -.1), (MV + 'rock_a', 5.6, -8.0, 0), (MV + 'log_a', -9.5, -8.6, 20)],
    drifts=[([MV + q for q in ('fern_a', 'mushrooms_a', 'mushrooms_b', 'glowmoss_a')], 34, 0, 0, 26, 24), ([MV + q for q in ('reeds_a', 'cattail_a', 'pitcher_a')], 22, -2, 9, 26, 12)])
E = 'town/emberhall/'; R = 'town/rime/'; F = 'nature/frostfang/'
SCENES['emberhall'] = dict(hill=lambda x, y: .22 * np.sin(np.asarray(x) * .33 + 2) * np.cos(np.asarray(y) * .28) * ss(5, 9, np.abs(np.asarray(x, float))) + 2.2 * ss(15, 23, np.abs(np.asarray(x, float))), ground=('#a9c2f4', '#cddcfb', '#f1f5ff', '#e2d2e4'), wide=1.9, way=lambda x, y: np.minimum(np.abs(np.asarray(x) - 1.2 * np.sin(np.asarray(y) * .24)), np.maximum(np.hypot(np.asarray(x), np.asarray(y) - 1.5) - 3.6, 0)),
    things=[(E + 'great_hall', 0, 17.5, 0), (E + 'longhouse_a', -12.8, 2.2, 58), (E + 'longhouse_b', 13.0, 1.4, -58), (E + 'watchtower', -13.6, 14.0, 24), (E + 'giant_tent', 15.6, 13.6, -34), (E + 'totem', 5.4, 6.8, -18), (E + 'brazier', 0, 1.6, 0), (E + 'brazier', -4.6, 7.6, 40), (E + 'sled', -4.6, -4.6, -30), (E + 'fur_rack', 6.4, -7.4, -52), (E + 'gate', 0, -19.6, 180), (P + 'quest_board', 4.6, -2.4, -34)]
    + [(E + 'lamp', x, y, t) for x, y, t in ((-2.7, -8.4, 60), (2.9, -11.0, -70), (-3.6, 1.8, 40), (3.9, 3.0, -40), (-3.9, 10.2, 0), (3.9, 10.2, 0), (-8.0, -5.2, 40), (8.2, -4.2, -40))] + [(E + 'palisade', x, y, t) for x, y, t in ((-17.6, -7.4, 62), (-15.2, -11.8, 62), (17.6, -8.0, -62), (15.2, -12.4, -62))]
    + [(F + 'fir_a', -19, 20, 0), (F + 'fir_b', -17.4, 25, 40), (F + 'fir_c', 19.4, 21, 0), (F + 'fir_a', 21, 9, 70), (F + 'fir_b', -21, 8, 0), (F + 'fir_c', -9, 27, 0), (F + 'fir_a', 11, 28, 0)],
    drifts=[([F + q for q in ('snowdrift_a', 'snowdrift_b', 'rock_a')], 16, 0, 2, 26, 24), ([F + q for q in ('frostflower_a', 'bush_a')], 26, 0, 0, 24, 24)])
SCENES['rime'] = dict(hill=flat_(), ground=('#6f9cec', '#9cc2f8', '#c6dcfc', '#b2c6f8'), wide=2.4, way=lambda x, y: np.minimum(np.abs(np.asarray(x, float)), np.maximum(np.hypot(np.asarray(x), np.asarray(y) - 3.0) - 5.4, 0)),
    things=[(R + 'keep', 0, 32, 0), (R + 'tower', -20.5, 21, 0), (R + 'tower', 20.5, 21, 60), (R + 'wall', -17.6, 8.6, 78), (R + 'wall', 17.6, 8.6, -78), (R + 'wall', -15.4, -3.0, 80), (R + 'wall', 15.4, -3.0, -80), (R + 'arch', 0, 14.5, 0), (R + 'statue', -4.4, 2.2, 14), (R + 'statue', 5.2, 6.0, -30), (R + 'gate', 0, -22.5, 180)]
    + [(R + 'column', s * 9.0, y, 0) for s in (-1, 1) for y in (-5.0, 3.0, 11.0)] + [(R + 'lamp', x, y, t) for x, y, t in ((-3.0, -8.6, 60), (3.2, -5.4, -60), (-6.6, 7.8, 40), (2.2, 10.4, -20), (-3.2, 17.6, 40), (3.6, 17.6, -40))],
    drifts=[([F + q for q in ('iceshard_a', 'iceshard_b', 'iceshard_c')], 16, -12.5, 6, 3, 20), ([F + q for q in ('iceshard_a', 'iceshard_b', 'iceshard_c')], 16, 12.5, 6, 3, 20), ([F + 'frostflower_a'], 20, 0, 4, 20, 22)])
# from within: the camera stands inside the door of the short side and looks along the hearth
SCENES['inside'] = dict(hill=flat_(), ground=('#a9c2f4', '#cddcfb', '#f1f5ff', '#e2d2e4'), wide=1.0, way=lambda x, y: np.abs(np.asarray(x, float)), things=[(E + 'great_hall', 0, -6.0, 90)], drifts=[])
SCENES['inside2'] = dict(SCENES['inside'], things=[(E + 'giants_hall', 0, -4.0, 90)])
if __name__ == '__main__':
    a = args(); src = next((q[5:] for q in a if q.startswith('from=')), None)
    for q in a:
        if '=' not in q: build_(q, src)
