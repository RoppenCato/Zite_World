"""The five of ruins/evernight on the violet meadow by night, the hero among them: the castle's sky and meadow (build_e/scene_e.py, only imported), written to work/build_a/scene_<name>.glb
    python tools/zite/bl.py tools/zite/make/build_a/scene_night.py evernight [from=work/build_a/t]
then look.py one <that> <png> night=1 air=1 w=1600 h=900 <the view it prints>"""
import os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.normpath(os.path.join(H_, '..', 'build_e'))); sys.path.insert(0, H_)
import scene as mine, scene_e as E
from zw import args, still as write
import numpy as np
AD = E.AD; src = next((q[5:] for q in args() if q.startswith('from=')), None)
def hero(who, suit, skin, hair, clip='idle', wear=('chest', 'legs', 'feet', 'hands', 'shoulders')):
    """a hero of ours in his armour, standing as he does in the game"""
    from glb import Glb
    from craft import Skin, C, fuse
    from zw import _srgb
    m = who[-1]; g = Glb(mine.MODELS + '/hero/hero_%s.glb' % m); G = g.clip(clip)[0]; names = {q.get('name'): i for i, q in enumerate(g.nodes)}; o = []
    def take(h, n, dye_=None):
        nd = next(q for q in h.nodes if q.get('name') == n); sk = h.j['skins'][nd['skin']]; J = [names[h.nodes[j]['name']] for j in sk['joints']]; IB = h.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); M = np.einsum('nij,njk->nik', G[J], IB)
        for p in h.j['meshes'][nd['mesh']]['primitives']:
            A = p['attributes']; P = h.acc(A['POSITION']); N_ = h.acc(A['NORMAL']); W = h.acc(A['WEIGHTS_0']); K = M[h.acc(A['JOINTS_0']).astype(int)]; q = np.einsum('vk,vkij,vj->vi', W, K, np.c_[P, np.ones(len(P))])[:, :3]; nn = np.einsum('vk,vkij,vj->vi', W, K[..., :3, :3], N_)
            s = Skin(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1), h.acc(p['indices'])[:, 0].astype(int).reshape(-1, 3)); nn = np.stack([nn[:, 0], -nn[:, 2], nn[:, 1]], 1); s.n = nn / np.linalg.norm(nn, axis=1, keepdims=True).clip(1e-6); c = h.acc(A['COLOR_0']); s.c = _srgb(c[:, :3]) * (C(dye_) if dye_ else 1); s.a = c[:, 3].copy(); o.append(s)
    for n, d in (('body', skin), ('under', None), ('face_1', skin), ('eyes_1', None), ('iris_1', '#4f9fd8'), ('brows_1', hair), ('hair_2', hair)): take(g, n, d)
    if suit:
        a = Glb(mine.MODELS + '/armor/%s.glb' % suit)
        for w in wear: take(a, w + '_' + m)
    return fuse(o)
def load(f):
    if '/hero/' in f.replace('\\', '/'): return hero(f[:-4], *(('warrior_05', '#fef0e3', '#945f43') if f.endswith('_m.glb') else ('magician_05', '#f2deca', '#f87c3e')))
    n = f.replace('\\', '/').split('/models/')[-1]; t = '%s/%s/%s' % (AD, src, n.replace('ruins/evernight', 'evernight')) if src else ''
    return mine.load(t if src and os.path.exists(t) else f)
E.load = load; E.still = lambda p, s: write(AD + '/work/build_a/' + p.split('/')[-1], s)
N, V_, X = 'nature/evernight/', 'ruins/evernight/', 'hero/'
way = lambda x, y: np.asarray(x, float) - 2.6 * np.sin((np.asarray(y, float) + 6) * .09)
E.SCENES['evernight'] = dict(files=[], mid=(0, 0), view=(-4, -4, 25, 6.0, 50), way=way, wide=2.2, moon=(-24, 24, 8), r=150, sky=230,
    things=[(V_ + 'moon_gate', 1.0, 13, 0, 1), (V_ + 'armillary', 15.5, 21, 20, 1, 12.5), (V_ + 'dragon_skull', 10.2, -2.0, -34, 1), (V_ + 'great_sword', -11.6, 3.5, 18, 1), (V_ + 'great_sword', -20, 17, -40, .75), (V_ + 'safe_light', -4.4, -7.5, 14, 1), (X + 'hero_m', -.6, -8.6, 200, 1), (X + 'hero_f', -5.9, -6.6, 60, 1),
            (N + 'moonwood_a', -27, 9, 0, 1), (N + 'moonwood_b', 28, 6, 0, 1), (N + 'moonwood_c', 24, 32, 0, 1.2), (N + 'moonwood_a', -16, 36, 90, 1.2), (N + 'shard_b', 17.5, -6, 20, .7), (N + 'ruin_column_a', -10, 24, 0, 1)],
    drifts=[([N + 'violetgrass_a', N + 'starflower_a'], 150, 0, -2, 40, 24), ([N + 'nightrose_a', N + 'glowbush_a'], 26, 0, 4, 44, 26)])
E.SCENES['evernight_far'] = dict(E.SCENES['evernight'], view=(-4, -5, 40, 8.0, 50))
if __name__ == '__main__':
    for n in args():
        if '=' not in n: E.build(n, E.SCENES[n], False)
