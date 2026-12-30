"""Gull's Rest as the game lays it out (Game Developer, world/places/gullsrest.json; read only), with the Stormcoast's sky over it: the storm breaks up. Only for looking at:
    python tools/zite/bl.py tools/zite/make/nature/scene_gullsrest.py [day] [night]        -> work/nature/scene_gullsrest_<day|night>.glb
    python tools/zite/look.py one work/nature/scene_gullsrest_day.glb work/nature/scene_gullsrest_day.png view=0:6 air=1 fov=50 high=66 mid=8 w=1600 h=900      (night: night=1)
The sky, the light on the water and the lighthouse's beam are painted for this one eye. The land's height is my guess: the town level with the quay, a hill behind."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow import *
import scene
O_ = V(880, 0, -845); EYE, LOOK, FAR, MID, PITCH = V(46, 36, 0), 226.5, 66 / (2 * math.tan(math.radians(25))), 8.0, 6.0      # the eye's place in the town's own measure, which way it looks, how far its middle is
D = V(math.cos(math.radians(LOOK)), math.sin(math.radians(LOOK)), 0); T = EYE + D * FAR * math.cos(math.radians(PITCH)); TURN = R(0, 0, 90 - LOOK); E = V(0, -FAR * math.cos(math.radians(PITCH)), MID + FAR * math.sin(math.radians(PITCH)))
QY = np.array([-37, -33, -25, -17, -9, -1, 7, 15, 23, 31, 35.0]); QX = np.array([9.5, 9.5, 5.5, 1.5, 1.5, 1.5, 3.5, 5.5, 7.5, 7.5, 7.5]); LH = V(10, -63, 0); G = 3.55
def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.interp(y, QY, QX); wild = np.clip(np.maximum(-37 - y, y - 35), 0, None); soft = .5 + np.minimum(wild, 14) * .75; edge = q + 1.0 - x + 2.2 * (noise(x * .09, y * .09, 3) - .5) * np.minimum(wild / 6, 1) - wild * .22
    h = -3.0 + (G + 3.0) * ss(-soft * .55, soft * .75, edge); d = np.hypot(x - LH[0], y - LH[1]); h = np.maximum(h, -3 + (G + 3.0) * ss(17, 11.0, d + 3 * (noise(x * .2, y * .2, 8) - .5))); return h + (7.5 * ss(-42, -100, x) + .35 * (noise(x * .12, y * .12, 5) - .5)) * ss(-14, -24, x)
def load(f):
    g = scene.Glb(f); o = []
    for nd in g.j['nodes']:
        if 'mesh' not in nd: continue
        t = nd.get('translation', [0, 0, 0])
        for p in g.j['meshes'][nd['mesh']]['primitives']:
            A = p['attributes']; q = g.acc(A['POSITION']); n = g.acc(A['NORMAL']); c = g.acc(A['COLOR_0']); s = Skin(np.stack([q[:, 0] + t[0], -q[:, 2] - t[2], q[:, 1] + t[1]], 1), g.acc(p['indices'])[:, 0].astype(int).reshape(-1, 3)); s.n = unit(np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1)); l = c[:, :3]; s.c = np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055); s.a = c[:, 3].copy(); o.append(s)
    return fuse(o)
def field(x0, x1, y0, y1, n, m): X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, m), indexing='ij'); i, k = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'); a = (i * m + k).ravel(); return X.ravel(), Y.ravel(), np.concatenate([np.stack([a, a + m, a + m + 1], 1), np.stack([a, a + m + 1, a + 1], 1)])
wash = lambda s, c, t: mix(s.c, np.broadcast_to(C(c), s.p.shape), t)
def town():
    J = json.load(open(AD + '/../Game Developer/game/world/places/gullsrest.json', encoding='utf8')); memo = {}; L = []; no = set(); g = rng(11)
    def get(m):
        if m not in memo: f = AD + '/out/game/models/%s.glb' % m; memo[m] = load(f) if os.path.exists(f) else None; no.add(m) if memo[m] is None else None
        return memo[m]
    def seen(p): r = (p - EYE)[:2]; d = np.hypot(*r); return d < 150 and (r @ D[:2]) > .55 * d
    for q in J['things']:
        p = V(q['x'] - O_[0], O_[2] - q['z'], 0)
        if not seen(p) or get(q['m']) is None: continue
        p[2] = q['Y'] if 'Y' in q else float(height(p[0], p[1])) + q.get('y', 0); L.append(at(get(q['m']), p, (0, 0, math.degrees(q.get('yaw', 0))), q.get('s', 1)))
    N = 'nature/stormcoast/'
    for m, x, y, t, k in (('cliff_a', 20, -76, 200, 1), ('seastack_a', 34, -86, 0, 1.1), ('seastack_b', 58, -70, 30, .9), ('boulder_a', 21, -55, 40, 1.2), ('boulder_a', 23.5, -66, 190, 1), ('rock_a', 16, -49, 0, 1.5), ('rock_b', 22, -60, 80, 1.6), ('barnacle_rock_a', 14.5, -47, 0, 1.2), ('barnacle_rock_a', 24, -51, 90, 1), ('windpine_a', 1.5, -58, 0, 1), ('windpine_b', 3, -70, 40, 1.1)): L.append(at(get(N + m), (x, y, max(-1.2, float(height(x, y)) - .3)), (0, 0, t), k))
    for i in range(170):
        x, y = g.uniform(-95, 20), g.uniform(-90, 45); h = float(height(x, y))
        if h < G - .6 or (np.interp(y, QY, QX) - 11 < x and -40 < y < 38) or not seen(V(x, y, 0)): continue
        L.append(at(get(N + ('thrift_a', 'seagrass_a', 'thrift_a', 'bush_a')[g.randint(4)]), (x, y, h), (0, 0, g.uniform(0, 360)), g.uniform(.9, 1.5)))
    for i in range(16): x, y = g.uniform(-110, -52), g.uniform(-90, 50); L.append(at(get(N + 'windpine_' + 'abc'[i % 3]), (x, y, float(height(x, y))), (0, 0, g.uniform(-30, 30)), g.uniform(.9, 1.3)))
    x, y, f = field(-125, 34, -98, 72, 190, 200); s = Skin(np.stack([x, y, height(x, y)], 1), f); s.c = mix('#4fa06c', '#86c26a', ss(.35, .65, fbm(x * .1, y * .1, 0, 3))); s.normals(); quay = np.interp(y, QY, QX) - x; inn = ss(40, 34, np.abs(y + 1)); s.c = wash(s, '#cfc0dc', inn * ss(15, 10, quay + 3 * (noise(x * .3, y * .3, 2) - .5))); st = .5 + .5 * np.sign(np.sin(x * 2.2 + np.sin(y * 1.9)) * np.sin(y * 2.4)); s.c = tone(s.c, 1 - .05 * st * inn * (quay < 10)); s.c = wash(s, '#f4dca6', ss(2.9, 1.7, s.p[:, 2]) * (1 - inn * (quay < 6))); s.c = wash(s, '#7f8fb8', ss(.80, .60, s.n[:, 2]) * ss(16, 21, np.hypot(x - 28, y)) * .8)
    L.append(s); print('not there:', sorted(no)); return fuse(L)
def sea(night):
    a, l, f = field(-60, 60, math.log(7), math.log(272), 260, 230); x, y = E[0] + np.sin(np.radians(a)) * np.exp(l), E[1] + np.cos(np.radians(a)) * np.exp(l); f = f[:, ::-1]; p = np.stack([x, y, x * 0], 1); d = np.linalg.norm(p[:, :2] - E[:2], axis=1); w = (p @ TURN) + T; h = height(w[:, 0], w[:, 1]); q = noise(x * .10 + y * .05, y * .26, 5); q2 = noise(x * .55 + y * .1, y * 1.5, 9); q3 = noise(x * 1.6, y * 3.6, 4); s = Skin(p, f)
    s.c = mix(mix('#1d6fa6', '#2fa6b4', ss(.35, .7, q)), np.broadcast_to(C('#7fd6cc'), p.shape), ss(-2.6, .2, h) * .7); s.c = wash(s, '#5f93c4' if not night else '#4458b0', ss(60, 230, d) * .7); s.c = tone(s.c, .93 + .14 * q3); foam = ss(.64, .84, q2 * .55 + q * .30 + noise(x * .9 + y * .3, y * 2.2, 6) * .15) * .55 * ss(8, 40, d) + ss(-1.1, -.1, h) * ss(.35, .6, q2 * .6 + q3 * .4); s.c = wash(s, '#f4fffb', np.clip(foam, 0, 1) * .85)
    b = np.degrees(np.arctan2(x - E[0], y - E[1])); g = np.exp(-((b - GLOW[night][0]) / 5.5) ** 2) * ss(30, 120, d) * ss(.46, .60, q2 * .5 + q3 * .5); s.c = wash(s, GLOW[night][1], g * .8); s.a = 1 - .35 * g; s.p[:, 2] = .22 * (q - .5) + .16 * (q2 - .5); s.n = unit(np.stack([.5 * (q2 - .5), -.8 * (q - .5), np.ones(len(x))], 1)); return s
GLOW = {False: (12, '#ffe6a4'), True: (15, '#dfe8ff')}      # where the light breaks through (degrees to the right), its colour on the water
def sky(night):
    n, m, R_ = 260, 110, 268; A = np.radians(np.linspace(-50, 50, n)); U = np.linspace(-6, 40, m); a, u = (q.ravel() for q in np.meshgrid(A, U, indexing='ij')); b = np.degrees(a); e = np.radians(u); p = np.stack([E[0] + np.sin(a) * np.cos(e) * R_, E[1] + np.cos(a) * np.cos(e) * R_, E[2] + np.sin(e) * R_], 1); i, k = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'); q = (i * m + k).ravel(); s = Skin(p, np.concatenate([np.stack([q, q + m + 1, q + m], 1), np.stack([q, q + 1, q + m + 1], 1)])); s.n = np.broadcast_to(V(0, 0, 1.0), p.shape).copy(); g0 = GLOW[night][0]
    K = np.array([lab(C(c)) for c in (('#f2b866', '#eeb088', '#86b4dc', '#4a86c8', '#3566b0') if not night else ('#6a58b8', '#4a48a8', '#2c3288', '#1d2268', '#161a54'))]); s.c = unlab(np.stack([np.interp(u, (0, 5, 12, 24, 40), K[:, j]) for j in range(3)], 1)); al = np.full(len(u), .97 if not night else .72)
    sun = np.exp(-(((b - g0) / 13) ** 2 + ((u - 7) / 7) ** 2)); s.c = wash(s, '#ffd98a' if not night else '#8f9cf0', sun * .8)
    if night:      # the moon in the gap, stars above
        r = np.hypot(b - g0, u - 15.5); s.c = wash(s, '#b8c4ff', np.exp(-(r / 5) ** 2) * .7); 
    v = u + 3.2 * (fbm(b * .07, u * .10, 3, 3) - .5); c = fbm(b * .075 + 7, v * .16, 1, 4) + .30 * ss(9, 30, v) * ss(2, 22, np.abs(b - g0) + (v - 14) * .5) + .10 * ss(-10, -45, b) - .34 * np.exp(-(((b - g0) / 19) ** 2 + ((u - 12) / 8) ** 2)); body = ss(.56, .66, c); core = ss(.62, .86, c); lo, mi, hi = ('#46549a', '#7088c4', '#ffe6c0') if not night else ('#1a1c5a', '#343a92', '#93a0ec')
    edge = np.exp(-((c - .585) / .035) ** 2); to = np.exp(-(((b - g0) / 34) ** 2 + ((u - 10) / 22) ** 2)); s.c = mix(s.c, mix(np.broadcast_to(C(mi), p.shape), np.broadcast_to(C(lo), p.shape), core), body * .94); s.c = wash(s, hi, edge * (.20 + .60 * to)); al = al + body * .2
    if not night:      # rain far out on the left, and light falling through the gap
        s.c = wash(s, '#5a6cae', ss(-14, -24, b) * ss(15, 7, u) * (.72 + .10 * np.sin(b * 2.1 + u * .5) + .08 * np.sin(b * 5.3 + u * .5))); sh = ss(20, 9, u) * np.clip(np.sin((b - g0) * .62 - (u - 16) * .10 * (b - g0) * .12), 0, 1) ** 2 * np.exp(-((b - g0) / 14) ** 2); s.c = wash(s, '#ffeab4', sh * .40)
    s.a = np.clip(al, 0, 1); s.free = np.nonzero((body < .05) & (u > 9) & (np.abs(b) < 46) & (np.hypot(b - g0, u - 15.5) > 5))[0]; return s, a, u
def beam(s, a, u, lamp):      # the lighthouse's light, painted on the sky behind it: two arms, one to the sea and one inland
    g = rng(5); st = []; to = lambda b, u, q: E + V(math.sin(math.radians(b)) * math.cos(math.radians(u)), math.cos(math.radians(b)) * math.cos(math.radians(u)), math.sin(math.radians(u))) * q
    for i in s.free[g.permutation(len(s.free))[:130]]: st.append(ball(E + (s.p[i] - E) * .97, g.choice([.28, .40, .62], p=[.55, .33, .12]), ('#ffffff', '#ffe9b8', '#c4dcff')[g.randint(3)], 5, 3)); st[-1].a[:] = .25
    mo = ball(to(GLOW[True][0], 15.5, 255), 9.5, '#fff6dc', 40, 24); mo.a[:] = .45; q = noise(mo.p[:, 0] * .28, mo.p[:, 2] * .28, 3); mo.c = mix(mo.c, np.broadcast_to(C('#d8d0ee'), mo.p.shape), ss(.55, .75, q) * .8); r = lamp - E; a0 = math.degrees(math.atan2(r[0], r[1])); u0 = math.degrees(math.atan2(r[2], np.hypot(r[0], r[1]))); x, y = np.degrees(a) - a0, u - u0; t = np.zeros(len(a))
    for w, l, k in ((V(.985, -.12), 62, 1.0), (V(-.985, .10), 40, .7)): w = unit(np.append(w, 0))[:2]; d = x * w[0] + y * w[1]; o = np.abs(-x * w[1] + y * w[0]); wid = .35 + np.clip(d, 0, None) * .075; t = np.maximum(t, (d > 0) * ss(wid, wid * .25, o) * np.exp(-d / l) * k)
    t = np.maximum(t, np.exp(-(np.hypot(x, y) / 2.4) ** 2) * .9); s.c = mix(s.c, np.broadcast_to(C('#ffe08a'), s.p.shape), t * .80); s.a = s.a * (1 - .75 * t); return fuse([s, mo] + st)
def build(want):
    s = town(); s.p = (s.p - V(T[0], T[1], 0)) @ TURN.T; s.n = s.n @ TURN.T; d = np.linalg.norm(s.p - E, axis=1)
    for night in (False, True):
        if ('night' if night else 'day') not in want: continue
        q = copy(s); t = (.42 if not night else .50) * (1 - np.exp(-np.clip(d - 55, 0, None) / 90)); q.c = mix(q.c, np.broadcast_to(C('#b4cdea' if not night else '#4a4fae'), q.p.shape), t * np.clip(q.a, .15, 1)); w, a, u = sky(night); w = beam(w, a, u, (V(LH[0], LH[1], 36.4) - V(T[0], T[1], 0)) @ TURN.T) if night else w
        pins = [ball((x, y, -8), .01, 'sea' if 'sea' in PAL else 'cyan', 3, 2) for x in (-300, 300) for y in (-300, 300)]; still(AD + '/work/nature/scene_gullsrest_%s.glb' % ('night' if night else 'day'), fuse([q, sea(night), w] + pins))
if __name__ == '__main__': build([q for q in args() if q in ('day', 'night')] or ['day', 'night'])
