"""What is one plane thick gets a second face that looks the other way, a hair behind it: for the pieces that the game draws from one side only (stones, crystals, ice: Game Developer, src/world/places.gd STONE and GLASS). Done after the painting, so that the two do not shade each other."""
import numpy as np
from zw import Skin, unit
STONE = ('rock', 'boulder', 'ruin', 'column', 'stone', 'statue', 'grave', 'bones', 'skull', 'ribs', 'drift'); GLASS = ('crystal', 'shard', 'ice')
MINE = ('sunblossom', 'moonwhisper', 'crownlands', 'dragonspine', 'goldsands', 'frostfang', 'mistveil', 'stormcoast', 'evernight')
def glassy(n): return any(n.startswith(w) for w in GLASS)
def one_sided(n): return glassy(n) or any(w in n for w in STONE)
def sheets(s, open_=.35):
    """which triangles belong to pieces that are open sheets (leaves, blades, petals), not bodies"""
    _, w = np.unique(np.round(s.p, 4), axis=0, return_inverse=True); F = w.reshape(-1)[np.asarray(s.f)]; par = np.arange(F.max() + 1)
    def top(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for a, b, c in F: r = top(a); par[top(b)] = r; par[top(c)] = r
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, n = np.unique(E, axis=0, return_counts=True); R = np.array([top(x) for x in u[:, 0]]); m = F.max() + 1; al = np.bincount(R, minlength=m); op = np.bincount(R, n == 1, minlength=m); ok = op > open_ * np.maximum(al, 1)
    f = np.array([ok[top(a)] for a in F[:, 0]]); lies = (s.a[s.f].mean(1) < .5) & (s.w[s.f].max(1) < .01); return f & ~lies      # signs and cracks of light lie on their stone: one side is enough
def twin(s, hair=.005, turn=False):
    """s with its sheets doubled; turn: the light turned over too (for ice and crystal, which shine toward the eye), else as the front has it, like the plants about"""
    if s.n is None: s.normals()
    f = np.asarray(s.f)[sheets(s)]
    if not len(f): return s
    i, j = np.unique(f, return_inverse=True); g = j.reshape(-1, 3); q = np.cross(s.p[f[:, 1]] - s.p[f[:, 0]], s.p[f[:, 2]] - s.p[f[:, 0]]); fn = np.zeros((len(i), 3))
    for k in range(3): np.add.at(fn, g[:, k], q)
    fn = fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; n = unit(s.n[i]); n = n - 2 * (n * fn).sum(1)[:, None] * fn if turn else n; m = len(s.p); o = Skin(np.concatenate([s.p, s.p[i] - fn * hair]), np.concatenate([np.asarray(s.f), g[:, ::-1] + m]))
    o.n = np.concatenate([s.n, n]); o.c = np.concatenate([s.c, s.c[i]]); o.a = np.concatenate([s.a, s.a[i]]); o.w = np.concatenate([s.w, s.w[i]]); o.k = np.concatenate([s.k, s.k[i]]); return o
def last(still):
    """the writer of files, with the doubling before it"""
    def go(path, s, *a, **k):
        z, n = path.replace('\\', '/').split('/')[-2:]; n = n[:-4]; return still(path, twin(s, turn=glassy(n)) if z in MINE and one_sided(n) and isinstance(s, Skin) else s, *a, **k)
    return go
