"""The icons of weapons and armour, out of the finished models. Two steps:
    python tools/zite/bl.py tools/zite/make/icons/items.py new        (in Blender) photographs every model that has no photograph yet, or whose model is newer; or names: sword_04 staff_06; or: all
    python tools/zite/make/icons/make.py items                        lays each on the diagonal, on a ground in its tier's colours: out/game/ui/icons/<kind>_<tier>.png
Weapons: out/game/models/weapons/<kind>_<tier>.glb. Armour: out/game/models/armor/<class>_<tier>.glb with a mesh for each place (head shoulders chest hands legs feet, in its name): the icons are <class>_<place>_<tier>, as the game calls the things."""
import os, sys, glob, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))); M = os.path.join(ROOT, 'out', 'game', 'models')
TIERS = ["b08a5c", "5c9a52", "9a7fe0", "3fae98", "6f8fc4", "e0a63c", "c4a04a", "6aa56a", "9fc8e8", "62c4ee", "3f6fc0", "8a4fd0", "d9a6ff"]      # the same as the game's board has (src/ui/icons.gd)
PLACES = dict(head=('head', 'helm', 'hat'), shoulders=('shoulder', 'pauldron'), chest=('chest', 'body', 'robe', 'torso'), hands=('hand', 'glove'), legs=('leg', 'trouser'), feet=('feet', 'foot', 'boot'))
#          seen from (yaw, pitch), turned in the picture, how near a thing looks
VIEW = dict(sword=((-24, 6), -45), axe=((-14, 6), -42), mace=((-20, 8), -45), greatsword=((-24, 6), -45), greataxe=((-14, 6), -42), greatmace=((-20, 8), -45), staff=((-16, 6), -45), wand=((-16, 6), -45), shield=((156, 8), -10), orb=((-20, 14), 0),
            head=((-28, 6), 0), shoulders=((-14, 14), 0), chest=((-22, 4), 0), hands=((-20, 10), 0), legs=((-18, 4), 0), stride=((-26, 5), 0), feet=((-46, 14), 0))
#          where it lies in the picture and how large: a staff is shown by its head
HOLD = dict(staff=(-.66, -.66, 1.42), wand=(-.20, -.20, 1.10), sword=(-.02, -.02, 1.10), axe=(-.02, -.04, 1.10), mace=(-.06, -.06, 1.12), greatsword=(-.02, -.02, 1.16), greataxe=(-.18, -.18, 1.24), greatmace=(-.22, -.22, 1.28), shield=(0, 0, 1.10), orb=(0, 0, 1.08))
def models():
    """(icon's id, file, mesh name or None, kind)"""
    o = []
    for f in sorted(glob.glob(os.path.join(M, 'weapons', '*.glb'))):
        n = os.path.basename(f)[:-4]; k = re.match(r'([a-z]+)_(\d\d)$', n)
        if k and k[1] in VIEW: o.append((n, f, None, k[1]))
    for f in sorted(glob.glob(os.path.join(M, 'armor', '*.glb')) + glob.glob(os.path.join(M, 'armour', '*.glb'))):
        k = re.match(r'([a-z]+)_(\d\d)$', os.path.basename(f)[:-4])
        if k: o += [('%s_%s_%s' % (k[1], q, k[2]), f, q, q) for q in PLACES]
    return o
try: import bpy
except ImportError: bpy = None
if bpy:
    import studio
    from studio import *
    from glb import Glb
    def up_(q): q = np.asarray(q, float); return np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1)      # a model file has y up, we have z up
    def skins(path, place):
        g = Glb(path); ns = g.j['nodes'] if hasattr(g, 'j') else g.nodes; W = [q for q in ns if 'mesh' in q and (place is None or any(w in q.get('name', '').lower() for w in PLACES[place]))]; o = []
        if place is not None and not W: return []
        if any(q['name'].endswith('_m') for q in W): W = [q for q in W if not q['name'].endswith('_f')]      # his, not his and hers in one another
        for q in W:
            if re.search(r'_[123]$|lod[123]', q.get('name', '').lower()): continue      # the coarser ones
            for pr in (g.j if hasattr(g, 'j') else g.js)['meshes'][q['mesh']]['primitives']:
                A = pr['attributes']; p = up_(g.acc(A['POSITION'])) + up_(np.array(q.get('translation', [0, 0, 0]), float)[None]); s = Skin(p, np.asarray(g.acc(pr['indices'])).reshape(-1, 3)); s.n = up_(g.acc(A['NORMAL'])).astype(float); c = np.asarray(g.acc(A['COLOR_0']), float) if 'COLOR_0' in A else np.full((len(p), 4), .5); c = c / (65535. if c.max() > 255 else 255. if c.max() > 1.001 else 1.); c3 = np.clip(c[:, :3], 0, 1); s.c = np.where(c3 <= .0031308, c3 * 12.92, 1.055 * np.maximum(c3, 1e-9) ** (1 / 2.4) - .055); s.a = c[:, 3] if c.shape[1] > 3 else np.ones(len(p)); o.append(Part(s, 'gloss', .34))
        return o
    def together(parts):
        """gloves lie at the ends of outstretched arms: both are stood up, fingers to the sky, the back of the hand to us, side by side"""
        o = []
        for sd in (1, -1):
            for p in parts:
                q = p.s; m = q.p[:, 0] * sd > 0; f_ = q.f[m[q.f].all(1)]
                if not len(f_): continue
                u, ix = np.unique(f_, return_inverse=True); n = Skin(q.p[u], ix.reshape(-1, 3)); n.c, n.a, n.n = q.c[u], q.a[u], q.n[u]; a = math.radians(68 * sd); c_, s_ = math.cos(a), math.sin(a); B = np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1]]) @ np.array([[0, 0, -sd], [0, 1, 0], [sd, 0, 0]], float); n.p = n.p @ B.T; n.n = n.n @ B.T; o.append((sd, Part(n, p.mat, p.r)))
        for sd in (1, -1):
            W = [p for d, p in o if d == sd]
            if not W: continue
            al = np.concatenate([p.s.p for p in W]); mid = (al.min(0) + al.max(0)) / 2; w = np.ptp(al[:, 0])
            for p in W: p.s.p = p.s.p - mid + np.array([sd * w * .46, (0 if sd > 0 else w * .3), (0 if sd > 0 else w * .16)])
        return [p for _, p in o]
    def stride(parts, tier):
        """trousers stand with the feet apart, one a little before, in dull cloth and with a belt: a thing one can pick up, not a body"""
        al = np.concatenate([p.s.p for p in parts]); z1, z0 = al[:, 2].max(), al[:, 2].min(); H_ = z1 - z0; hip, knee, y0 = z1 - .10 * H_, z0 + .42 * H_, float(np.median(al[:, 1])); st = lambda a, b, z: (lambda t: t * t * (3 - 2 * t))(np.clip((z - a) / (b - a), 0, 1))
        def turn(P, N, a, i, j, o):
            c, s = np.cos(a), np.sin(a); P, N = P - o, N.copy(); u, v = P[:, i].copy(), P[:, j].copy(); P[:, i], P[:, j] = u * c - v * s, u * s + v * c; u, v = N[:, i].copy(), N[:, j].copy(); N[:, i], N[:, j] = u * c - v * s, u * s + v * c; return P + o, N
        for p in parts:
            P, N = p.s.p.copy(), p.s.n.copy(); w = np.clip(P[:, 0] / .03, -1, 1); z = P[:, 2].copy(); k = st(hip + .04 * H_, hip - .22 * H_, z)
            P, N = turn(P, N, -np.where(w < 0, -w, 0) * math.radians(22) * st(knee + .10 * H_, knee - .10 * H_, z), 1, 2, np.array([0, y0, knee]))
            P, N = turn(P, N, w * math.radians(11) * k, 1, 2, np.array([0, y0, hip])); P, N = turn(P, N, w * math.radians(12) * k, 0, 2, np.array([0, y0, hip])); p.s.p, p.s.n = P, N; p.mat, p.r = 'paint', .8
        m = al[:, 2] > z1 - .10 * H_; lo, hi = al[m].min(0), al[m].max(0); c, rx, ry = (lo + hi) / 2, (hi[0] - lo[0]) / 2 + .006, (hi[1] - lo[1]) / 2 + .006; n = 48; a = np.arange(n) / n * 2 * math.pi
        def band(e, zz, col, mat, r_, arc=None):
            R = [np.stack([c[0] + np.sin(a) * (rx + q), c[1] - np.cos(a) * (ry + q), np.full(n, z1 + h)], 1) for q, h in ((-.03, zz[1]), (e, zz[1]), (e + .004, (zz[0] + zz[1]) / 2), (e, zz[0]), (-.03, zz[0]))]
            F = [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for i in range(4) for q in range(n) if arc is None or arc[0] <= (q + n // 2) % n < arc[1]]; s = Skin(np.concatenate(R), np.array([t for f in F for t in ((f[0], f[2], f[1]), (f[0], f[3], f[2]))])); s.c = np.tile(np.array([int(col[i:i + 2], 16) / 255 for i in (0, 2, 4)]), (len(s.p), 1)); s.a = np.ones(len(s.p)); s.n = None; return Part(s, mat, r_)
        return parts + [band(.010, (-.085, .008), '8a4a2c', 'paint', .6), band(.016, (-.092, .015), TIERS[tier], 'metal', .3, (21, 28))]
    def main_(a):
        L = models(); at_ = lambda n: os.path.join(studio.OUT, 'item_' + n + '.npz')
        if a and a[0] == 'new': L = [q for q in L if not os.path.exists(at_(q[0])) or os.path.getmtime(at_(q[0])) < os.path.getmtime(q[1])]
        elif a and a[0] != 'all': L = [q for q in L if q[0] in a or q[3] in a]
        if not L: return print('nothing to take')
        R_ = studio.setup(spp=32); bad = []
        for n, f, place, kind in L:
            try:
                parts = skins(f, place)
                if not parts: bad.append(n + ' (no such mesh)'); continue
                if kind == 'hands': parts = together(parts)
                if kind == 'legs' and n.startswith('warrior'): parts = stride(parts, int(n[-2:])); kind = 'stride'
                v, r = VIEW[kind]; studio.shoot('item_' + n, dict(fn=lambda: parts, view=v, roll=r, fov=20, brush=0, fin=False, edge=0), *R_)
            except Exception as e:
                import traceback; bad.append(n); print('FAULT in', n, '|', ' / '.join(l.strip() for l in traceback.format_exc().splitlines()[-5:]))
                for q in [q for q in bpy.data.objects if q.type == 'MESH']: bpy.data.objects.remove(q, do_unlink=True)
        print(len(L) - len(bad), 'taken', ('FAILED: ' + ' '.join(bad)) if bad else '')
    if __name__ == '__main__': main_(args())
else:
    from paint import *
    ICONS = {}
    def item(n, kind, tier):
        def f():
            h = '#' + TIERS[min(tier, 12)]; c = C(h); hi = tier >= 6; top = tier >= 10; p = P(c * .035 + C('#0a0618') * .6, c * .62, at=(.12, .12), k=.62 + .03 * tier, seed=tier * 7 + len(kind))
            if tier == 11: p.glow(.12, .12, .95, '#b884ff', .95)      # its things are black: they need the light behind them
            if hi: p.rays(0, 0, 14, h, .22 + .05 * (tier - 6), .2, 1.7)
            x, y, z = HOLD.get(kind, (0, 0, 1.10)); p.obj('item_' + n, x, y, z, key=('#fff2e2', .52), amb=('#c8c0ff', .60), rl=(mix(h, '#ffffff', .35), 1.35), rr=(mix(h, '#ffd8a0', .45), 1.2), low=('#7a5aff', .22), glow=.85, sat=1.18, aura=(h, .18 + .06 * tier, .07), shadow=.8)
            if hi: p.sparks(10 + 5 * (tier - 6), mix(h, '#ffffff', .6), 1.4, 0, 0, 1.15)
            if top: p.flare(.46, .46, .28 + .10 * (tier - 10), mix(h, '#ffffff', .6), .9)
            return p
        return f
    for _f in sorted(glob.glob(os.path.join(OBJ, 'item_*.npz'))):
        _n = os.path.basename(_f)[5:-4]; _k = _n.split('_'); ICONS[_n] = item(_n, _k[-2], int(_k[-1]))
