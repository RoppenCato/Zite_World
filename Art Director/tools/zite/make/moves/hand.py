"""How the movements of more.py are written: a pose says where things are (tools/zite/moves.py says how a pose reads: x to his LEFT, y up, z before him, metres of a man of 1.8 m and degrees).
What is added here to the Person there:
    haft    both hands on one shaft: the right one is placed, the left lies so many metres below it on whatever way the shaft really points, turned round it as its wrist likes best
    turn    the whole man, feet and all, turned about the upright line through his middle (the whirl)
    M(name, secs, keys, ...)    one movement into the book; hit: when it lands or lets go; wear: what the test figure holds in the pictures"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ZITE = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, ZITE)
from moves import *
TAU = 2 * math.pi; GR, BR, XR = V(-.108, -.031, .012), unit(V(-.34, 0, .94)), unit(V(-.94, 0, -.34))      # in the right hand at rest: the grip, the way of the shaft, its edge
MAN = np.load(os.path.join(ZITE, 'lend', 'man.npz')); N = [str(n) for n in MAN['names']]; C_ = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
class Bones:
    """a figure of bones alone: what Person asks of one"""
    def __init__(s): s.P0 = {n: C_ @ p for n, p in zip(N, MAN['at'])}; s.now = []; s.done = {}
    def put(s, name, frames, bones): s.done[name] = frames
class Hero(Person):
    gap = None; after = None
    def solve(s, v):
        if not s.gap: return super().solve(v)
        keep = dict(s.short), dict(s.off); T, P = super().solve(v); s.short, s.off = keep; H = T['RightHand']; g = P['RightHand'] + H @ GR; b = H @ BR; x = H @ XR; k = s.gap(s.t) if callable(s.gap) else s.gap; p = g - b * k; e = unit(v[AT['Le']]); a = P['LeftArm']; P0 = s.P0; l1, l2 = np.linalg.norm(P0['LeftForeArm'] - P0['LeftArm']), np.linalg.norm(P0['LeftHand'] - P0['LeftForeArm']); c = []; F = np.arange(-120, 121, 10.0)
        for r in F:
            f = spin(b, r) @ x; m = np.cross(f, b); HL = frame(f, m) @ frame(V(1, 0, 0), V(0, -1, 0)).T; E, W = joint(a, p - HL @ V(.108, -.031, .012), l1, l2, e); q = HL.T @ unit(W - E); u = math.degrees(math.asin(np.clip(q[1], -1, 1))); t = -math.degrees(math.atan2(q[2], q[0])); c.append((max(0, abs(u) - 30) / 25) ** 2 + (max(0, t - 12, -t - 25) / 20) ** 2 + (abs(u) / 90) ** 2 * .3 + (r / 90) ** 2 * .25)
        c = np.array(c); w = np.exp(-(c - c.min()) / .15); f = spin(b, float((F * w).sum() / w.sum())) @ x; v = v.copy(); v[AT['Lp']] = p; v[AT['Lf']] = f; v[AT['Lm']] = np.cross(f, b); v[AT['Ls']] = 0; v[AT['Lw']] = 1; return super().solve(v)
    def clip(s, name, secs, keys, loop=True, base=None, more=None, lag=None, tall=None):
        def m(t, u, v): more and more(t, u, v); s.after and s.after(t, u, v); s.turn and whirl(v, s.turn(t))
        super().clip(name, secs, keys, loop, base, m, lag, tall)
    turn = None
def whirl(v, a):
    """all of a pose turned a degrees to his left"""
    M = ry(a)
    for k in ('hr', 'c', 'hd', 'fLr', 'fRr'): v[AT[k]][0] += a
    for k in ('h', 'fLp', 'fLk', 'fRp', 'fRk'): v[AT[k]] = M @ v[AT[k]]
    for h in 'LR':
        if v[AT[h + 's']][0] < .5:
            for k in 'pfme': v[AT[h + k]] = M @ v[AT[h + k]]
BOOK = {}
def M(name, secs, keys, loop=False, base=None, more=None, hit=None, haft=None, turn=None, wear='body', lag=None, own=None, after=None, tall=None, floor=False, lim=46): BOOK[name] = dict(secs=secs, keys=keys, loop=loop, base=base, more=more, hit=hit, haft=haft, turn=turn, wear=wear, lag=lag, own=own, after=after, tall=tall, floor=floor, lim=lim)
def write(p, name):
    q = BOOK[name]
    if q['own']: p.gap = p.turn = p.after = None; p.after = q['after']; q['own'](p); p.after = None; calmed(p, name, q['lim'], None, q['loop']); return
    p.gap, p.turn, p.after = q['haft'], q['turn'], q['after']; p.clip(name, q['secs'], q['keys'], q['loop'], q['base'], q['more'], q['lag'], q['tall']); p.gap = p.turn = p.after = None
    calmed(p, name, q['lim'], q['haft'], q['loop'])
    if q['floor']: raised(p, name)
PAR_ = {'Spine': 'Hips', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck'}
for _s in ('Left', 'Right'): PAR_.update({_s + 'Shoulder': 'Spine2', _s + 'Arm': _s + 'Shoulder', _s + 'ForeArm': _s + 'Arm', _s + 'Hand': _s + 'ForeArm', _s + 'UpLeg': 'Hips', _s + 'Leg': _s + 'UpLeg', _s + 'Foot': _s + 'Leg', _s + 'ToeBase': _s + 'Foot'})
ROUND = {**{s + b: r for s in ('Left', 'Right') for b, r in (('UpLeg', .105), ('Leg', .062), ('Foot', .045), ('ToeBase', .016), ('Arm', .07), ('ForeArm', .045), ('Hand', .045))}, 'Hips': .115, 'Spine1': .115, 'Spine2': .115}      # how thick he is about each joint
def raised(p, name):
    """falls: wherever a joint would lie under the ground, all of him is lifted by so much"""
    fr = p.f.done[name]; P0 = p.P0; need = []
    for T, P in fr:
        Q = {'Hips': P['Hips']}
        for b in BONES[1:]: Q[b] = Q[PAR_[b]] + T[PAR_[b]] @ (P0[b] - P0[PAR_[b]])
        hd = Q['Head'] + T['Head'] @ V(0, .115, .01); need.append(max(0, *(r - Q[b][1] for b, r in ROUND.items()), .125 - hd[1]))
    n = np.array(need); w = np.pad(n, 3, 'edge'); w = np.max([w[i:len(w) - 2 + i] for i in range(3)], 0); w = np.convolve(w, [.25, .5, .25], 'same')[2:-2]; w = np.maximum(w, n)
    for (T, P), k in zip(fr, w): P['Hips'] = P['Hips'] + V(0, k, 0)
    if n.max() > .02: print('%16sheld up from the ground by at most %.0f cm at %.2f' % ('', n.max() * 100, n.argmax() / 30))
def spread(R, lim, loop, mean, angle):
    """a row of turns (or ways): where one is more than lim degrees from the one before it, the change is spread over its neighbours until it is not"""
    n = len(R); R = list(R); at_ = (lambda i: i % n) if loop else (lambda i: min(n - 1, max(0, i)))
    for _ in range(400):
        d = np.array([angle(R[i], R[at_(i + 1)]) for i in range(n if loop else n - 1)]); hot = np.where(d > lim)[0]
        if not len(hot): break
        near = {at_(i + k) for i in hot for k in (-1, 0, 1, 2)} - (set() if loop else {0, n - 1}); R = [mean(R[at_(i - 1)], R[i], R[at_(i + 1)]) if i in near else R[i] for i in range(n)]
    return R
def _mid(a, b, c): return slerp(slerp(a, c, .5), b, .5)
def _ang(a, b): return math.degrees(math.acos(np.clip((np.trace(a.T @ b) - 1) / 2, -1, 1)))
def _along(x, loop):
    """angles in degrees without the leap from 180 to -180"""
    y = np.degrees(np.unwrap(np.radians(np.array(x)))); return y - 360 * round(float(np.median(y)) / 360)
def calmed(p, name, lim, haft, loop):
    """No arm snaps from one pose to the next. A hand that turns or an elbow that swings round more than lim degrees in one pose takes several for it; what is in the hand stays at its place, and with a haft the left hand stays on the shaft of the right one"""
    fr = p.f.done[name]; P0 = p.P0; n = len(fr); Q = []
    for T, P in fr:
        q = {'Hips': P['Hips']}
        for b in BONES[1:]: q[b] = q[PAR_[b]] + T[PAR_[b]] @ (P0[b] - P0[PAR_[b]])
        Q.append(q)
    shaft = None
    for S, sg in (('Right', -1), ('Left', 1)):
        sh, ar, fo, ha = S + 'Shoulder', S + 'Arm', S + 'ForeArm', S + 'Hand'; gp = V(sg * .108, -.031, .012); l1, l2 = np.linalg.norm(P0[fo] - P0[ar]), np.linalg.norm(P0[ha] - P0[fo]); C = [T['Spine2'] for T, _ in fr]
        G = [Q[i][ha] + fr[i][0][ha] @ gp for i in range(n)]; H = spread([C[i].T @ fr[i][0][ha] for i in range(n)], lim, loop, _mid, _ang); H = [C[i] @ H[i] for i in range(n)]
        if shaft: G = [g - b * k for g, b, k in shaft]
        if S == 'Right' and haft: shaft = [(G[i], H[i] @ BR, haft(i / 30) if callable(haft) else haft) for i in range(n)]
        A = [Q[i][ar] for i in range(n)]; W = [G[i] - H[i] @ gp for i in range(n)]; e = []
        for i in range(n): ax = unit(W[i] - A[i]); q = Q[i][fo] - Q[i][ar]; q = q - ax * (q @ ax); e.append(C[i].T @ (unit(q) if np.linalg.norm(q) > .012 else (C[i] @ e[-1] if e else unit(np.cross(ax, V(1, 0, 0))))))
        go = lambda a, b: least(a[1], b[1]) @ a[0]; e = [(e[i] - x * (e[i] @ x), x) for i, x in enumerate(C[i].T @ unit(W[i] - A[i]) for i in range(n))]; e = [(unit(a), x) for a, x in e]      # the elbow's way is carried along with the arm before it is compared
        e = [a for a, _ in spread(e, lim * .8, loop, lambda a, b, c: (unit(go(a, b) + 2 * b[0] + go(c, b) + V(1e-4, 2e-4, 0)), b[1]), lambda a, b: math.degrees(math.acos(np.clip(go(a, b) @ b[0], -1, 1))))]
        u0 = unit(P0[fo] - P0[ar]); d0 = unit(P0[ha] - P0[fo]); a0 = V(0, -sg, 0); base = []; t1 = []; low = []; t2 = []
        for i in range(n):
            E, w = joint(A[i], W[i], l1, l2, C[i] @ e[i]); ax = unit(np.cross(E - A[i], w - E)); d = unit(E - A[i]); B = fr[i][0][sh]; c = B @ u0; k = np.cross(c, d); st = (spin(unit(k), math.degrees(math.acos(np.clip(c @ d, -1, 1)))) if np.linalg.norm(k) > 1e-6 else np.eye(3)) @ B
            base.append((d, st)); t1.append(twist_of(frame(E - A[i], ax) @ frame(u0, a0).T @ st.T, d)); d = unit(w - E); f = frame(w - E, ax) @ frame(d0, a0).T; low.append((d, f)); t2.append(twist_of(H[i] @ f.T, d))
        t1, t2 = _along(t1, loop), _along(t2, loop)
        for i in range(n): T = fr[i][0]; T[ar] = spin(base[i][0], t1[i] * .72) @ base[i][1]; T[fo] = spin(low[i][0], float(np.clip(t2[i], -110, 110)) * .5) @ low[i][1]; T[ha] = H[i]
def D_of(frames):
    """[poses, 22, 3, 3] turns in the world, z up, and the hips"""
    return np.array([[C_.T @ T[n] @ C_ for n in N] for T, _ in frames]), np.array([P['Hips'] @ C_ for _, P in frames])
def frames_of(D, h): return [({n: C_ @ D[f, i] @ C_.T for i, n in enumerate(N)}, {'Hips': C_ @ h[f]}) for f in range(len(D))]
# ---------------------------------------------------------------- short words for poses
R_ = lambda p, b, x, e=(-.8, -.7, -.3), **k: hold('R', p, b, x, e, **k)
L_ = lambda p, b, x, e=(.8, -.7, -.3), **k: hold('L', p, b, x, e, **k)
def at(p, f, m, e, s=0, w=1): return {'p': list(p), 'f': list(f), 'm': list(m), 'e': list(e), 's': s, 'w': w}
def two(p, f, m, e, s=0, w=1): d = at(p, f, m, e, s, w); return {'L': d, 'R': mirror(d)}
def F(x, z, yaw=0, heel=0, lift=0, k=None, t=None): sg = 1 if x > 0 else -1; return {'p': [x, lift, z], 'r': [yaw, heel, 0], 'k': list(k) if k else [.28 * sg, 0, 1], 't': (max(0, heel) if lift < .02 else 0) if t is None else t}
def knee(x, z, yaw=0): return {'p': [x, .004, z], 'r': [yaw, 78, 0], 'k': [(.18 if x > 0 else -.18), -1, .55], 't': 66}      # its knee on the ground, .42 before the ball
sn = lambda t, every, off=0.0: math.sin(TAU * (t / every + off))
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def bell(t, a, b, soft=.08): return ss(a, a + soft, t) * (1 - ss(b - soft, b, t))
def life(every, k=1.0, hands=1.0, both_=False):
    """what goes on in one who stands: breath, the weight a little from foot to foot, the hands each in its own time. `every` must go into the loop a whole number of times"""
    def f(t, u, v):
        a, b = sn(t, every), sn(t, every, .22); v[AT['c']] += [1.6 * k * b, -1.4 * k * a, .8 * k * b]; v[AT['hd']] += [-1.0 * k * b, .8 * k * sn(t, every, .1), 0]; v[AT['sh']][0] += 1.8 * k * a; v[AT['sh']][2] += 1.8 * k * sn(t, every, -.06); v[AT['h']] += [.007 * k * b, .006 * k * a, .004 * k * a]; v[AT['hr']][0] += -1.2 * k * b
        v[AT['Rp']] += V(.006 * b, .014 * a, .008 * sn(t, every, .4)) * k * hands; v[AT['Rf']] += V(.02 * b, .05 * sn(t, every, .15), 0) * k * hands
        if not both_: v[AT['Lp']] += V(-.006 * b, .012 * sn(t, every, .12), .008 * sn(t, every, .6)) * k * hands
    return f
def tremble(a, b, k=1.0, hz=11.0):
    """strain, between the seconds a and b"""
    def f(t, u, v):
        w = bell(t, a, b) * k
        if w > 0: q = math.sin(TAU * hz * t), math.sin(TAU * hz * .8 * t + 1); v[AT['Rp']] += V(.005 * q[0], .007 * q[1], 0) * w; v[AT['Lp']] += V(.005 * q[1], -.007 * q[0], 0) * w; v[AT['c']] += V(.6 * q[0], .7 * q[1], 0) * w; v[AT['hd']] += V(.9 * q[1], .8 * q[0], .5 * q[0]) * w
    return f
def also(*fs): return lambda t, u, v: [f(t, u, v) for f in fs]
