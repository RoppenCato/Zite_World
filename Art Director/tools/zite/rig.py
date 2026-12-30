"""Bones, weights and movements for anything that lives. Used with zw.py in Blender's Python.
    from zw import *; from rig import *
    r = Rig({'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, .5), (0, 0, .9), .25), 'head': ('body', (0, -.2, .9), (0, -.6, 1.0), .15), ...})
         each bone: (its parent or None, where it turns (x, y, z), where it ends, about how thick what it carries is). z up, front -y, its left +x. Pairs end in L and R ('legL', 'wingR').
    W = r.weigh(skin.p)                     each corner to the bones it lies nearest, softly;  only=[..] these bones alone;  r.solid(skin, 'head') all of it to one bone;  r.smooth(skin, W) lets them run together
    r.add('body', skin, W)                  a mesh with its weights (a tuft of fur: W[:, tufts.root]). Several meshes may be added; usually one, 'body', is best (one draw)
    r.one([(skin, weights or a bone's name or None), ...], reach=..)    many parts painted by finish() and made one mesh 'body'. The usual way
    r.clip('idle', 2.4, f)                  a movement: f(u, p) sets the pose p for the part u (0..1) of it; loop=False for blows: then u reaches 1. 30 poses a second
    r.save('x.glb')
A POSE p, all in degrees and metres; whatever is said adds to what was said before:
    p.rot('head', pitch, yaw, roll)         pitch + nose down (an upright bone leans forward), yaw + to its left, roll + over to its right. Always against its parent
    p.lift('wingL', deg)                    a limb that stands out sideways raised (either side);  p.swing('armL', deg) the same limb forward
    p.move('body', x, y, z)                 moved, in its parent's space
    p.foot(('thighL', 'shinL', 'footL'), (x, y, z), pitch=0, yaw=0, knee=(0, -1, 0))      the ankle (where footL turns) brought to that place in the world, the knee pointing that way, the foot's own turn in the world
    p.wave(names, u, deg, lag, axis='yaw')  a wave down a chain (tail, tentacle, neck)
    key(u, (0, a), (.3, b), (1, c))         a number along keys, eased; S(u, phase) a sine; bump(u, a, b, c) nought - one at b - nought
    step(u, phase, stride, lift, duty)      a foot's round: (forward metres, up metres, pitch): planted it goes back as fast as the ground does. The speed a gait is made for = stride / (duty * seconds)
    r.marks['seat'] = ('spine', (x, y, z)) an empty node in the file on that bone (a mount's `seat`, a mouth the breath comes from)
NO SCALING of bones: the game's reader leaves it out. What squashes (a slime) has bones that move.
Every clip that goes round leaves its last pose out (the reader closes it). Names: idle walk run (or fly) attack attack2 cast hit death, and a special's own name."""
import math, os
import numpy as np
from zw import *
from zw import _skin, MAT, _up
from glb import _Bin, Glb
D_ = math.pi / 180
def rx(a): c, s = math.cos(a * D_), math.sin(a * D_); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a * D_), math.sin(a * D_); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a * D_), math.sin(a * D_); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def ypr(pitch=0, yaw=0, roll=0): return rz(yaw) @ ry(-roll) @ rx(pitch)
def about(ax, a): ax = unit(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a * D_) * K + (1 - math.cos(a * D_)) * K @ K
def least(a, b):
    a, b = unit(a), unit(b); n = np.cross(a, b); s = np.linalg.norm(n); return np.eye(3) if s < 1e-9 else about(n, math.degrees(math.atan2(s, a @ b)))
def frame2(a, b): a = unit(a); b = np.asarray(b, float); b = unit(b - a * (a @ b)); return np.stack([a, b, np.cross(a, b)], 1)
def quats(M):
    """[..., 3, 3] to [..., 4] (x y z w)"""
    M = np.asarray(M); m = M.reshape(-1, 3, 3); q = np.empty((len(m), 4)); t = np.stack([1 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] + m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] - m[:, 1, 1] + m[:, 2, 2], 1 + m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2]], 1); k = t.argmax(1); a, b, c = m[:, 2, 1], m[:, 0, 2], m[:, 1, 0]; d, e, f = m[:, 1, 2], m[:, 2, 0], m[:, 0, 1]
    C = np.stack([np.stack([t[:, 0], c + f, b + e, a - d], 1), np.stack([c + f, t[:, 1], a + d, b - e], 1), np.stack([b + e, a + d, t[:, 2], c - f], 1), np.stack([a - d, b - e, c - f, t[:, 3]], 1)], 1); q = C[np.arange(len(m)), k]; return (q / np.linalg.norm(q, axis=1, keepdims=True)).reshape(M.shape[:-2] + (4,))
def key(u, *k):
    if u <= k[0][0]: return np.asarray(k[0][1], float) if not np.isscalar(k[0][1]) else k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if u <= b: t = (u - a) / max(1e-9, b - a); t = t * t * (3 - 2 * t); return np.asarray(x, float) * (1 - t) + np.asarray(y, float) * t if not np.isscalar(x) else x + (y - x) * t
    return np.asarray(k[-1][1], float) if not np.isscalar(k[-1][1]) else k[-1][1]
def S(u, phase=0.0): return math.sin(TAU * (u + phase))
def bump(u, a, b, c): return 0.0 if u <= a or u >= c else float(ss(a, b, u)) if u < b else float(1 - ss(b, c, u))
def step(u, phase, stride, lift, duty=.55, heel=30, toe=-15):
    """(forward, up, pitch (heel up +)) of a foot in its round; it lands at u = phase"""
    q = (u - phase) % 1.0
    if q < duty: t = q / duty; return stride * (.5 - t), 0.0, key(t, (0, toe), (.18, 0), (.6, 0), (1, heel * .6))
    t = (q - duty) / (1 - duty); f = stride * (-.5 + (t - math.sin(TAU * t) / TAU * .55 if True else t)); return f, lift * math.sin(math.pi * t ** .85) ** 1.2, key(t, (0, heel * .6), (.25, heel), (.7, toe * .5), (1, toe))
def side_(b): return 1 if b.startswith('Left') or b.endswith('L') else -1 if b.startswith('Right') or b.endswith('R') else 0
class Pose:
    def __init__(s, rig): s.r = rig; s.R = {}; s.t = {}; s.ik = []
    def _put(s, b, M):
        if b not in s.r.bones: raise KeyError('no bone ' + b)
        s.R[b] = s.R.get(b, np.eye(3)) @ M
    def rot(s, b, pitch=0, yaw=0, roll=0): s._put(b, ypr(pitch, yaw, roll))
    def turn(s, b, axis, deg): s._put(b, about(axis, deg))
    def lift(s, b, deg): s._put(b, ry(-deg if side_(b) >= 0 else deg))
    def swing(s, b, deg): s._put(b, rz(-deg if side_(b) >= 0 else deg))
    def move(s, b, x=0, y=0, z=0): s.t[b] = s.t.get(b, np.zeros(3)) + np.array([x, y, z], float)
    def foot(s, chain, at_, pitch=0, yaw=0, roll=0, knee=(0, -1, 0)): s.ik.append((chain, np.asarray(at_, float), ypr(pitch, yaw, roll), np.asarray(knee, float)))
    def wave(s, names, u, deg, lag=.12, axis='yaw', grow=1.0, turns=1):
        for i, b in enumerate(names): s.rot(b, **{axis: deg * grow ** i * math.sin(TAU * (u * turns - lag * i))})
    def solve(s):
        r = s.r; G, P = {}, {}; done = 0
        def fk():
            for b in r.order: par, h = r.bones[b][0], r.head[b]; m = s.R.get(b, np.eye(3)); t = s.t.get(b, 0); G[b] = m if par is None else G[par] @ m; P[b] = h + t if par is None else P[par] + G[par] @ (h - r.head[par] + t)
        fk()
        for (up_, lo, ft), at_, F, pole in s.ik:
            a = P[up_]; l1, l2 = np.linalg.norm(r.head[lo] - r.head[up_]), np.linalg.norm(r.head[ft] - r.head[lo]); d = at_ - a; L = np.linalg.norm(d); q = min(max(L, abs(l1 - l2) + .02 * l1), (l1 + l2) * .998); r.short = max(r.short, L - q); n = unit(d); x = (l1 * l1 - l2 * l2 + q * q) / (2 * q); h = math.sqrt(max(1e-10, l1 * l1 - x * x)); o = pole - n * (pole @ n); o = unit(o) if np.linalg.norm(o) > 1e-6 else unit(np.cross(n, (1, 0, 0))); K = a + n * x + o * h; E = a + n * q; r0, r1 = r.head[lo] - r.head[up_], r.head[ft] - r.head[lo]; ax0 = np.cross(r0, r1); ax0 = ax0 if np.linalg.norm(ax0) > 1e-5 * l1 * l2 else np.cross(r0, pole) * -1; ax = np.cross(K - a, E - K); ax = ax if np.linalg.norm(ax) > 1e-8 else np.cross(K - a, pole) * -1
            g1 = frame2(K - a, ax) @ frame2(r0, ax0).T; g2 = frame2(E - K, ax) @ frame2(r1, ax0).T; par = r.bones[up_][0]; s.R[up_] = (G[par].T if par else np.eye(3)) @ g1; mid = r.bones[lo][0]; s.R[lo] = g1.T @ g2; s.R[ft] = g2.T @ F; fk()
        return G, P
class Rig:
    def __init__(s, bones):
        s.bones = {}; s.head, s.tip, s.rad = {}, {}, {}; s.parts = []; s.clips = {}; s.short = 0.0; s.marks = {}; s.axes = {}
        for b, q in bones.items(): s.bone(b, *q)
    def bone(s, name, parent, head, tip=None, r=.05):
        if parent is not None and parent not in s.bones: raise KeyError('%s: its parent %s must come before it' % (name, parent))
        s.bones[name] = (parent, head); s.head[name] = np.asarray(head, float); s.tip[name] = np.asarray(tip if tip is not None else np.asarray(head, float) + [0, 0, .01], float); s.rad[name] = r; s.order = list(s.bones); s.noskin = getattr(s, 'noskin', set())
        if tip is None: s.noskin.add(name)
    def pair(s, name, parent, head, tip=None, r=.05):
        """a bone and its twin: name + 'L' (as given) and name + 'R'; the parent likewise if it has a twin"""
        for q, k in (('L', 1), ('R', -1)): p = parent + q if parent and parent + q in s.bones else parent; s.bone(name + q, p, np.asarray(head, float) * [k, 1, 1], None if tip is None else np.asarray(tip, float) * [k, 1, 1], r)
    def ix(s, b): return s.order.index(b)
    def weigh(s, p, only=None, tau=None, but=()):
        p = p.p if isinstance(p, Skin) else np.asarray(p, float); N = [b for b in (only or s.order) if b not in but and (only or b not in s.noskin)]; Q = []
        for b in N:
            a, t = s.head[b], s.tip[b]; d = t - a; u = np.clip(((p - a) @ d) / (d @ d + 1e-12), 0, 1); k = np.linalg.norm(p - a - u[:, None] * d, axis=1) - s.rad[b]
            if side_(b) and abs(a[0]) > 1e-4: k = k + np.maximum(0, -np.sign(a[0]) * p[:, 0]) * 4      # a limb only with its own side
            Q.append(k)
        Q = np.array(Q); tau = tau or .035 * float(np.linalg.norm(np.ptp(np.array(list(s.head.values())), 0))) ; Z = np.exp(-(Q - Q.min(0)) / tau); Z[Z < .03] = 0; Z /= Z.sum(0); W = np.zeros((len(s.order), len(p)))
        for b, z in zip(N, Z): W[s.ix(b)] = z
        return W
    def solid(s, k, b): n = len(k.p) if isinstance(k, Skin) else len(k); W = np.zeros((len(s.order), n)); W[s.ix(b)] = 1; return W
    def share(s, k, d): n = len(k.p); W = np.zeros((len(s.order), n)); [W.__setitem__(s.ix(b), W[s.ix(b)] + np.broadcast_to(np.asarray(v, float), (n,))) for b, v in d.items()]; return W / np.maximum(W.sum(0), 1e-9)
    def smooth(s, k, W, n=4, keep=.4):
        _, i, w = np.unique(np.round(k.p / 1e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); w = w.ravel(); f = w[k.f]; Z = W[:, i].copy(); m = len(i); deg = np.zeros(m); E = [(a, b) for a in range(3) for b in range(3) if a != b]
        for a, b in E: np.add.at(deg, f[:, a], 1)
        for _ in range(n):
            o = np.zeros_like(Z)
            for a, b in E: np.add.at(o.T, f[:, a], Z.T[f[:, b]])
            Z = keep * Z + (1 - keep) * o / np.maximum(deg, 1)
        return (Z / Z.sum(0))[:, w]
    def add(s, name, k, W):
        if isinstance(W, str): W = s.solid(k, W)
        assert W.shape == (len(s.order), len(k.p)), 'weights %s for %d corners and %d bones' % (W.shape, len(k.p), len(s.order)); s.parts.append((name, k, W))
    def clip(s, name, secs, fn, loop=True):
        n = max(2, int(round(secs * 30))) + (0 if loop else 1); Q, T = np.zeros((n, len(s.order), 3, 3)), np.zeros((n, len(s.order), 3)); s.short = 0.0
        for f in range(n):
            p = Pose(s); fn(f / n if loop else f / (n - 1), p); p.solve()
            for i, b in enumerate(s.order): Q[f, i] = p.R.get(b, np.eye(3)); T[f, i] = p.t.get(b, 0)
        s.clips[name] = (Q, T); print('  %-10s %.2f s%s' % (name, n / 30, '   a foot %.0f cm short' % (s.short * 100) if s.short > .02 else ''))
    def posed(s, name, f):
        """the corners of all meshes in one pose (for finding what touches the ground)"""
        Q, T = s.clips[name]; G, P = {}, {}; out = []
        for i, b in enumerate(s.order): par = s.bones[b][0]; G[b] = Q[f, i] if par is None else G[par] @ Q[f, i]; P[b] = s.head[b] + T[f, i] if par is None else P[par] + G[par] @ (s.head[b] - s.head[par] + T[f, i])
        for _, k, W in s.parts: o = np.zeros_like(k.p); [o.__iadd__(W[i][:, None] * ((k.p - s.head[b]) @ G[b].T + P[b])) for i, b in enumerate(s.order) if W[i].any()]; out.append(o)
        return np.concatenate(out)
    def ground(s, name, root=None, at_=0.0, only=None, both=True):
        """the clip moved up or down on each pose until its lowest corner lies on the ground: for falls and deaths. only(u): which poses"""
        Q, T = s.clips[name]; root = root or s.order[0]; n = len(Q)
        for f in range(n):
            if only and not only(f / max(1, n - 1)): continue
            z = np.partition(s.posed(name, f)[:, 2], 8)[8]
            if both or z < at_: T[f, s.ix(root), 2] += at_ - z
    def whole(s):
        """before saving: a bone that moves in any clip gets a track in all of them, a hair (.06 degrees, .2 mm) off its rest. Godot's import throws away tracks that lie at rest, and the bone would stay where the clip before left it: a mouth open, a hat in the air (found by the helper of the marsh)"""
        a = math.radians(.06); h = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); E = np.eye(3); C = list(s.clips.values())
        for i in range(len(s.order)):
            turned = any(np.abs(Q[:, i] - E).max() > 2e-5 for Q, _ in C); moved = any(np.abs(T[:, i]).max() > 2e-5 for _, T in C)
            for Q, T in C:
                if turned and np.abs(Q[:, i] - E).max() <= 1e-3: Q[:, i] = h
                if moved and np.abs(T[:, i]).max() <= 1e-4: T[:, i, 2] = 2e-4
    def save(s, path, small=False):
        s.whole()
        b = _Bin(); ix = {n: i for i, n in enumerate(s.order)}; C_ = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); nodes = []; H = {n: C_ @ s.head[n] for n in s.order}
        A = {n: s.axes.get(n, np.eye(3)) for n in s.order}; turned = bool(s.axes); Lr = {}
        for n in s.order: p = s.bones[n][0]; ap = A[p] if p else np.eye(3); Lr[n] = ap; nodes.append({'name': n, 'translation': (ap.T @ (H[n] - (H[p] if p else 0))).tolist(), **({'rotation': quats(ap.T @ A[n]).tolist()} if turned else {})})
        for n, (par, at_) in s.marks.items(): nodes.append({'name': n, 'translation': (A[par].T @ (C_ @ np.asarray(at_, float) - H[par])).tolist()}); nodes[ix[par]].setdefault('children', []).append(len(nodes) - 1)
        for n in s.order:
            if s.bones[n][0]: nodes[ix[s.bones[n][0]]].setdefault('children', []).append(ix[n])
        inv = np.tile(np.eye(4), (len(s.order), 1, 1)); inv[:, :3, :3] = np.array([A[n] for n in s.order]); inv[:, 3, :3] = -np.array([A[n].T @ H[n] for n in s.order]); ib = b.put(inv.astype('<f4').reshape(-1, 16), 'MAT4', 5126); M = []; tops = [ix[n] for n in s.order if not s.bones[n][0]]; tot = 0
        for name, k, W in s.parts:
            o = np.argsort(-W, 0)[:4].T; w = np.take_along_axis(W.T, o, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); a, i = _skin(b, k, small); a['JOINTS_0'] = b.put(np.where(w > 0, o, 0).astype('u1'), 'VEC4', 5121, target=34962); a['WEIGHTS_0'] = b.put(w.astype('<f4'), 'VEC4', 5126, target=34962); nodes.append({'name': name, 'mesh': len(M), 'skin': 0}); tops.append(len(nodes) - 1); M.append({'name': name, 'primitives': [{'attributes': a, 'indices': i, 'material': 0}]}); tot += len(k.f)
        times, an = {}, []
        for name, (Q, T) in s.clips.items():
            n = len(Q); times.setdefault(n, None); times[n] = b.put((np.arange(n) / 30).astype('<f4').reshape(-1, 1), 'SCALAR', 5126, box=True) if times[n] is None else times[n]; times.setdefault(1, None); times[1] = b.put(np.zeros((1, 1), '<f4'), 'SCALAR', 5126, box=True) if times[1] is None else times[1]; ch, sa = [], []
            for i, bn in enumerate(s.order):
                q = quats(Lr[bn].T @ (C_ @ Q[:, i] @ C_.T) @ A[bn])
                for f in range(1, n):
                    if q[f] @ q[f - 1] < 0: q[f] = -q[f]
                p = s.bones[bn][0]; t = np.array(nodes[i]['translation']) + T[:, i] @ C_.T @ Lr[bn]
                for v, way, kind in ((q, 'rotation', 'VEC4'), (t, 'translation', 'VEC3')):
                    still_ = np.abs(v - v[0]).max() < 1e-5
                    if still_ and way == 'translation' and np.abs(T[:, i]).max() < 1e-6 and i: continue
                    still_ = still_ and i > 0; v = v[:1] if still_ else v; sa.append({'input': times[len(v)], 'output': b.put(v.astype('<f4'), kind, 5126), 'interpolation': 'LINEAR'}); ch.append({'sampler': len(sa) - 1, 'target': {'node': i, 'path': way}})
            an.append({'name': name, 'channels': ch, 'samplers': sa})
        j = {'scenes': [{'nodes': tops}], 'nodes': nodes, 'meshes': M, 'skins': [{'joints': list(range(len(s.order))), 'inverseBindMatrices': ib, 'skeleton': tops[0]}], 'materials': MAT}
        if an: j['animations'] = an
        b.save(path, j); al = np.concatenate([k.p for _, k, _ in s.parts]); print('  %s: %d triangles, %d bones, %.2f wide %.2f deep %.2f high; %s' % (os.path.basename(path), tot, len(s.order), *np.ptp(al, 0), ' '.join('%s %.2f' % (n, len(q[0]) / 30) for n, q in s.clips.items())))
def _one(s, parts, name='body', budget=None, **how):
    """[(Skin, its weights: an array, a bone's name, or None to be weighed)] made one mesh and painted last with finish(**how): one draw, one hand"""
    K = [k for k, _ in parts]; W = [s.solid(k, w) if isinstance(w, str) else s.weigh(k.p) if w is None else w for k, w in parts]; o = fuse(K); o.leaf = False; finish(o, **how); s.add(name, o, np.concatenate(W, 1)); print('  %s: %d triangles of %d parts' % (name, len(o.f), len(K))); return o
Rig.one = _one
