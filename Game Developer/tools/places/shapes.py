"""Shapes for the stand-ins: soft painted forms, written as .glb (metres, y up, front to +z, COLOR_0 linear, alpha 0 shines by itself). Only numpy. Owner: Chuck.
    m = M(); m.box(...); m.lathe(...); m.save(path)
Every shape takes `c`: "rrggbb" or ("rrggbb", glow 0..1). m.on(x, y, z, yaw) moves what comes after it; m.part = "cloth" puts what comes after into a mesh of its own."""
import json, math, struct, os
import numpy as np

rng = np.random.default_rng(7)


def lin(c):
    glow = 0.0
    if isinstance(c, tuple): c, glow = c
    v = np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    return np.array([*v, 1 - glow])


def mixc(a, b, t):
    f = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)
    v = f(a) + (f(b) - f(a)) * t
    return "%02x%02x%02x" % tuple(int(round(min(255, max(0, q)))) for q in v)


def shade(c, k):
    """k < 0 darker (and cooler), k > 0 lighter (and warmer)."""
    return mixc(c, "2a2350", -k) if k < 0 else mixc(c, "fff6e0", k)


class M:
    def __init__(self):
        self.parts = {}
        self.part = "body"
        self.T = np.eye(4)
        self.solids = []
        self.lights = []      # [x, y, z, kind, colour, reach, strength, size]: kind "lamp" of an evening, "glow" always, "fire" always and with a flame
        self.smokes = []      # [x, y, z, how much]
        self.doors = []       # [x, z, the way it looks, degrees]: nothing may stand before it
        self.wob = 0.0

    def spot(self, x, y, z): return [float(v) for v in self.T[:3, :3] @ np.array([x, y, z], float) + self.T[:3, 3]]
    def light(self, x, y, z, kind="lamp", c="ffc488", reach=9., strength=1., size=.8): self.lights.append([*self.spot(x, y, z), kind, c, reach, strength, size])
    def smoke(self, x, y, z, much=.5): self.smokes.append([*self.spot(x, y, z), much])

    # ---- where
    def on(self, x=0., y=0., z=0., yaw=0., s=1., pitch=0., roll=0.):
        a, p, r = math.radians(yaw), math.radians(pitch), math.radians(roll)
        Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
        Rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
        T = np.eye(4); T[:3, :3] = Ry @ Rx @ Rz * s; T[:3, 3] = [x, y, z]
        self.T = T
        return self

    def raw(self, V, I, c, smooth=False, N=None, uv=None):
        V = np.asarray(V, float).reshape(-1, 3); I = np.asarray(I, int).reshape(-1, 3)
        C = c if isinstance(c, np.ndarray) and c.ndim == 2 else np.tile(lin(c), (len(V), 1))
        W = V @ self.T[:3, :3].T + self.T[:3, 3]
        U = np.zeros((len(V), 2)) if uv is None else np.asarray(uv, float)
        fn = np.cross(W[I[:, 1]] - W[I[:, 0]], W[I[:, 2]] - W[I[:, 0]])
        ok = np.linalg.norm(fn, axis=1) > 1e-10
        I, fn = I[ok], fn[ok]
        if smooth:
            n = np.zeros_like(W)
            for k in range(3): np.add.at(n, I[:, k], fn)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            self._put(W, n, C, U, I)
        else:
            fn = fn / np.linalg.norm(fn, axis=1, keepdims=True)
            self._put(W[I].reshape(-1, 3), np.repeat(fn, 3, axis=0), C[I].reshape(-1, 4), U[I].reshape(-1, 2), np.arange(len(I) * 3).reshape(-1, 3))
        return self

    def leaves(self, x, y, z, r, n, cols, g, size=.26, deep=.35):
        """A tuft of leaves (or petals) on a wall that looks to +z: four-cornered, each a little otherwise."""
        for k in range(n):
            a, q = g.random() * 6.283, r * math.sqrt(g.random()); cx, cy, cz = x + q * math.cos(a), y + q * math.sin(a), z + deep * r * (1 - (q / r) ** 2) * (.5 + .5 * g.random()); l = size * (.7 + .6 * g.random()); t = g.random() * 6.283; u = np.array([math.cos(t), math.sin(t), .5 * g.random() - .1]); v = np.array([-math.sin(t), math.cos(t), .5 * g.random() - .1]); c = np.array([cx, cy, cz])
            self.raw([c - u * l, c - v * l * .55 + [0, 0, .04], c + u * l, c + v * l * .55 + [0, 0, .04]], [(0, 1, 2), (0, 2, 3)], cols[int(g.integers(len(cols)))])

    def crown(self, x, y, z, r, c, g, n=34, sy=.78, low=None, glow=0., leaf=None, core=True):
        """A head of leaves: a dark heart, leaves all over it that share its roundness in the light, lighter above. For small tufts core=False."""
        low = low or shade(c, -.3); leaf = leaf or r * .42; O = np.array([x, y, z], float)
        if core: self.ball(x, y, z, r * .84, (shade(c, -.12), glow), 7, sy, low=(shade(low, -.12), glow))
        V, N, C, I = [], [], [], []; a, b = lin((shade(c, .12), glow)), lin((low, glow))
        for k in range(n):
            t = k * 2.39996 + g.random() * .5; q = 1 - 2 * (k + .5) / n; w = math.sqrt(1 - q * q); d = np.array([w * math.cos(t), q, w * math.sin(t)]); u = np.cross(d, [.3, .9, .2]); u /= np.linalg.norm(u) + 1e-9; v = np.cross(d, u); e = g.random() * 6.283; u, v = u * math.cos(e) + v * math.sin(e), v * math.cos(e) - u * math.sin(e); l = leaf * (.75 + .5 * g.random()); o = O + d * [r, r * sy, r] * (.9 + .16 * g.random()); u = u + d * (.5 * g.random() - .1); f = (b + (a - b) * min(1, max(0, .5 + .5 * q + .24 * (g.random() - .5)))); i = len(V)
            V += [o - u * l, o - v * l * .62, o + u * l, o + v * l * .62]; N += [d] * 4; C += [f] * 4; I += [(i, i + 1, i + 2), (i, i + 2, i + 3)] if np.dot(np.cross(-v * .62 + u, u * 2), d) > 0 else [(i, i + 2, i + 1), (i, i + 3, i + 2)]
        R = self.T[:3, :3]; N = np.array(N) @ R.T; N /= np.linalg.norm(N, axis=1, keepdims=True); self._put(np.array(V) @ R.T + self.T[:3, 3], N, np.array(C), np.zeros((len(V), 2)), np.array(I)); return self

    def _put(self, V, N, C, U, I):
        p = self.parts.setdefault(self.part, [[], [], [], [], [], 0])
        p[0].append(V); p[1].append(N); p[2].append(C); p[3].append(U); p[4].append(I + p[5]); p[5] += len(V)

    # ---- forms
    def box(self, x, y, z, w, h, d, c, taper=0., bev=None, yaw=0., top=None):
        """Its foot's middle at x, y, z. taper: how much narrower at the top (m, each side)."""
        bev = min(.12, w * .12, h * .2, d * .12) if bev is None else bev
        hw, hd = w / 2, d / 2
        rings = []
        for (yy, k) in ((0, bev), (bev, 0), (h - bev, 0), (h, bev)):
            t = taper * yy / h
            a, b = hw - t, hd - t
            q = bev
            rings.append([(a - q - k * .0, yy, b - k), (a - k, yy, b - q), (a - k, yy, -b + q), (a - q, yy, -b + k), (-a + q, yy, -b + k), (-a + k, yy, -b + q), (-a + k, yy, b - q), (-a + q, yy, b - k)])
        V = [p for r in rings for p in r]
        I = []
        for k in range(3):
            for i in range(8):
                a, b = k * 8 + i, k * 8 + (i + 1) % 8
                I += [(a, b, a + 8), (b, b + 8, a + 8)]
        for i in range(1, 7): I += [(24, 24 + i, 25 + i), (0, i + 1, i)]
        V = np.array(V, float)
        if yaw:
            a = math.radians(yaw); V = np.stack([V[:, 0] * math.cos(a) + V[:, 2] * math.sin(a), V[:, 1], -V[:, 0] * math.sin(a) + V[:, 2] * math.cos(a)], 1)
        V += [x, y, z]
        if top is not None:
            C = np.tile(lin(c), (32, 1)); C[16:] = lin(top); return self.raw(V, I, C)
        return self.raw(V, I, c)

    def lathe(self, x, y, z, prof, seg=14, c=None, smooth=True, a0=0., a1=360., sides=None, cap=True, ry=1.0, lean=(0, 0), twist=0.):
        """prof: [(r, y, colour)] from below upwards. sides: hard edged with so many."""
        if sides: seg, smooth = sides, False
        full = abs(a1 - a0) >= 359.9
        n = seg if full else seg + 1
        A = np.radians(a0 + (a1 - a0) * np.arange(n) / seg)
        V, C = [], []
        for k, p in enumerate(prof):
            r, yy = p[0], p[1]; col = lin(p[2] if len(p) > 2 else c)
            t = A + math.radians(twist) * k / max(1, len(prof) - 1)
            V.append(np.stack([x + np.sin(t) * r + lean[0] * yy, np.full(n, y + yy), z + np.cos(t) * r * ry + lean[1] * yy], 1)); C.append(np.tile(col, (n, 1)))
        V = np.concatenate(V); C = np.concatenate(C); I = []
        for k in range(len(prof) - 1):
            for i in range(seg):
                a, b = k * n + i, k * n + (i + 1) % n
                I += [(a, b, a + n), (b, b + n, a + n)]
        self.raw(V, I, C, smooth)
        if cap and full and prof[-1][0] > .01:
            r, yy = prof[-1][0], prof[-1][1]; t = A + math.radians(twist)
            W = np.concatenate([[[x + lean[0] * yy, y + yy, z + lean[1] * yy]], np.stack([x + np.sin(t) * r + lean[0] * yy, np.full(n, y + yy), z + np.cos(t) * r * ry + lean[1] * yy], 1)])
            self.raw(W, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], prof[-1][2] if len(prof[-1]) > 2 else c)
        return self

    def tube(self, path, r, c, seg=7, r1=None, smooth=True):
        P = np.asarray(path, float); n = len(P); r1 = r if r1 is None else r1
        D = np.gradient(P, axis=0); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9)
        up = np.array([0, 1, 0.]) if abs(D[0][1]) < .9 else np.array([1, 0, 0.])
        V = []
        for k in range(n):
            s = np.cross(D[k], up); s /= max(np.linalg.norm(s), 1e-9); u = np.cross(s, D[k]); up = u
            q = r + (r1 - r) * k / (n - 1)
            for i in range(seg):
                a = 2 * math.pi * i / seg
                V.append(P[k] + (s * math.cos(a) + u * math.sin(a)) * q)
        I = []
        for k in range(n - 1):
            for i in range(seg):
                a, b = k * seg + i, k * seg + (i + 1) % seg
                I += [(a, a + seg, b), (b, a + seg, b + seg)]
        for i in range(1, seg - 1): I += [(0, i, i + 1), ((n - 1) * seg, (n - 1) * seg + i + 1, (n - 1) * seg + i)]
        V = np.array(V)
        # outward: if the first face looks inward, turn all
        f = np.array(I[0]); nrm = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); mid = V[f].mean(0) - P[0]
        if np.dot(nrm, mid) < 0: I = [(a, cc, b) for a, b, cc in I]
        return self.raw(V, I, c, smooth)

    def slab(self, poly, y0, y1, c, side=None):
        """A flat polygon [(x, z)] with a thickness. Convex or starlike round its middle."""
        P = np.array(poly, float); n = len(P); m = P.mean(0)
        if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) > 0: P = P[::-1]
        V = [[m[0], y1, m[1]], *[[p[0], y1, p[1]] for p in P], [m[0], y0, m[1]], *[[p[0], y0, p[1]] for p in P]]
        self.raw(V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], c)
        S = side or c
        self.raw(V, [t for i in range(n) for t in ((n + 2 + i, 1 + (i + 1) % n, 1 + i), (n + 2 + i, n + 2 + (i + 1) % n, 1 + (i + 1) % n))], S)
        return self

    def prism(self, prof, z0, z1, c):
        """A profile [(x, y)] in the x-y plane drawn out from z0 to z1, closed. Counter-clockwise seen from +z."""
        P = np.array(prof, float); n = len(P)
        if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) < 0: P = P[::-1]
        V = [[*p, z1] for p in P] + [[*p, z0] for p in P]
        I = [t for i in range(n) for t in ((i, n + i, (i + 1) % n), ((i + 1) % n, n + i, n + (i + 1) % n))]
        self.raw(V, I, c)
        tri = ears(P)
        return self.raw(V, tri + [(n + a, n + cc, n + b) for a, b, cc in tri], c)

    def arch(self, w, h, d, way, hi, c, x=0, y=0, z=0, seg=10, point=.25, foot=0., trim=None, yaw=0.):
        """A wall w wide, h high, d thick with an arched way through (way wide, hi high) along z."""
        keep = self.T.copy()
        if yaw or x or y or z:
            t = M().on(x, y, z, yaw).T; self.T = keep @ t
        a = way / 2; sp = hi - a * (1 + point)
        L = [(a * math.cos(q), sp + a * (1 + point) * math.sin(q) ** (1 - .3 * point)) for q in np.linspace(0, math.pi, seg + 1)]
        prof = [(-w / 2, -foot), (-a, -foot), *L[::-1], (a, -foot), (w / 2, -foot), (w / 2, h), (-w / 2, h)]
        self.prism(prof, -d / 2, d / 2, c)
        if trim:
            for s in (1, -1):
                for i in range(seg):
                    p, q = L[i], L[i + 1]
                    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                    o = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
                    ln = math.hypot(q[0] - p[0], q[1] - p[1])
                    k = self.T.copy(); self.T = k @ M().on(m[0], m[1], s * d / 2, 0, 1, 0, o).T
                    self.box(0, -.26, 0, ln * 1.06, .34, .22, trim, bev=.03); self.T = k
        self.T = keep
        return self

    def gable(self, w, d, h, c, y=0, over=.5, swoop=.25, rows=7, thick=.16, x=0, z=0, yaw=0., gable=None, ridge=None, wave=0.):
        """A roof over w by d, the ridge along z, h high, its slopes hollow by `swoop`; in rows like shingles. gable: the colour of the wall under it."""
        keep = self.T.copy(); self.T = keep @ M().on(x, y, z, yaw).T
        W = w / 2 + over; L = d / 2 + over
        def at(t): return (W * (1 - t), -over * .55 + (h + over * .55) * (t + swoop * (t * t - t)))
        for s in (1, -1):
            for k in range(rows):
                t0, t1 = k / rows, (k + 1) / rows
                a, b = at(t0), at(min(1, t1 + .25 / rows))
                lift = thick * .55
                q = shade(c, .07 * math.sin(k * 2.3) + .02 * k)
                e = .10 * (rows - k) / rows + wave * math.sin(k * 1.7)
                V = [(s * a[0], a[1] + lift, L + e), (s * a[0], a[1] + lift, -L - e), (s * b[0], b[1], -L - e), (s * b[0], b[1], L + e)]
                V += [(p[0], p[1] - thick - (lift if i < 2 else 0), p[2]) for i, p in enumerate(V)]
                I = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 1), (1, 4, 5), (0, 3, 4), (3, 7, 4), (1, 5, 2), (2, 5, 6)]
                if s < 0: I = [(p, r, q_) for p, q_, r in I]
                C = np.tile(lin(q), (8, 1)); C[[2, 3]] = lin(shade(q, -.16)); C[4:] = lin(shade(q, -.35))
                self.raw(V, I, C)
        self.tube([(0, h + .02, z_) for z_ in np.linspace(-L - .12, L + .12, 5)], .13, ridge or shade(c, -.2), 6)
        if gable:
            n = 7; pr = [(-w / 2, -.02)] + [(-at(t)[0] * (w / 2) / W, max(0, at(t)[1] - .1)) for t in np.linspace(.12, 1, n)] + [(at(t)[0] * (w / 2) / W, max(0, at(t)[1] - .1)) for t in np.linspace(1, .12, n)][1:] + [(w / 2, -.02)]
            self.prism(pr, -d / 2 + .02, d / 2 - .02, gable)
        self.T = keep
        return self

    def hip(self, w, d, h, c, y=0, over=.5, swoop=.35, rows=7, ridge=.35, x=0, z=0):
        """A roof that slopes to all four sides; ridge: how much of the depth it keeps at the top (0: a point)."""
        for k in range(rows):
            t0, t1 = k / rows, min(1, (k + 1.2) / rows)
            def ring(t, lift):
                yy = -over * .5 + (h + over * .5) * (t + swoop * (t * t - t)) + lift
                a = (w / 2 + over) * (1 - t) + .05; b = (d / 2 + over) * (1 - t) + d * ridge / 2 * t + .05
                q = min(a, b) * .25
                return [(x + a - q, y + yy, z + b), (x + a, y + yy, z + b - q), (x + a, y + yy, z - b + q), (x + a - q, y + yy, z - b), (x - a + q, y + yy, z - b), (x - a, y + yy, z - b + q), (x - a, y + yy, z + b - q), (x - a + q, y + yy, z + b)]
            q = shade(c, .06 * math.sin(k * 2.1) + .02 * k)
            A, B, U = ring(t0, .12), ring(t1, 0), ring(t0, -.08)
            I = [t for i in range(8) for t in ((i, (i + 1) % 8, 8 + i), ((i + 1) % 8, 8 + (i + 1) % 8, 8 + i))]
            C = np.concatenate([np.tile(lin(q), (8, 1)), np.tile(lin(shade(q, -.15)), (8, 1))])
            self.raw(A + B, I, C); self.raw(U + A, I, shade(q, -.3))
        self.raw([(x, y - over * .5 - .05, z)] + U if rows == 1 else [(x, y - over * .5 - .05, z)] + [(p[0], y - over * .5 - .05, p[2]) for p in [(x + w / 2 + over, 0, z + d / 2 + over), (x + w / 2 + over, 0, z - d / 2 - over), (x - w / 2 - over, 0, z - d / 2 - over), (x - w / 2 - over, 0, z + d / 2 + over)]], [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4)], shade(c, -.4))
        return self

    def spike(self, x, y, z, r, h, c, seg=16, swoop=.45, rows=9, over=1.15, gold="e8b64a", tip=None):
        """A pointed, bell shaped roof on a round tower."""
        for k in range(rows):
            t0, t1 = k / rows, (k + 1) / rows
            f = lambda t: r * over * ((1 - t) ** (1 + swoop * 1.6)) * (1 + .12 * math.exp(-t * 14)) + .05
            q = shade(c, .06 * math.sin(k * 2.2) + .015 * k)
            self.lathe(x, y, z, [(f(t0) - .12, h * t0 - .1, shade(q, -.35)), (f(t0) + .04, h * t0 - .02, q), (f(t1), h * t1 + .02, shade(q, -.1))], seg, cap=False)
        t = tip or max(.6, h * .12)
        self.lathe(x, y + h * .97, z, [(.05, 0, gold), (.16, t * .2, gold), (.2, t * .32, gold), (.07, t * .5, gold), (.015, t * 1.1, gold)], 7)
        return self

    def ball(self, x, y, z, r, c, seg=10, sy=1., sx=1., sz=1., low=None, bumps=0., seed=0):
        n = max(4, seg // 2 + 1); V = []; C = []; a = lin(c); b = lin(low or c); g = np.random.default_rng(seed + 3)
        for i in range(n + 1):
            p = math.pi * i / n
            for j in range(seg):
                t = 2 * math.pi * j / seg; k = 1 + (g.random() - .5) * bumps * (0 < i < n)
                V.append((x + r * sx * math.sin(p) * math.sin(t) * k, y - r * sy * math.cos(p) * k, z + r * sz * math.sin(p) * math.cos(t) * k)); C.append(b + (a - b) * (i / n))
        V = np.array(V)
        I = [q for i in range(n) for j in range(seg) for q in ((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + j), (i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))]
        return self.raw(V, I, np.array(C), True)

    def rock(self, x, y, z, w, h, d, c, top=None, seed=0, seg=9, flat=True, lean=(0, 0)):
        g = np.random.default_rng(seed + 11); n = 6; V = []; C = []
        for i in range(n):
            t = i / (n - 1); k = [1.02, 1.0, .93, .8, .58, .2][i]
            for j in range(seg):
                a = 2 * math.pi * (j + .5 * (i % 2)) / seg; q = k * (1 + (g.random() - .5) * .34)
                V.append((x + math.sin(a) * w / 2 * q + lean[0] * t * h, y + (t * 1.0 - .12) * h + (g.random() - .5) * h * .07, z + math.cos(a) * d / 2 * q + lean[1] * t * h)); C.append(lin(mixc(shade(c, -.22), top or shade(c, .16), t ** 1.3)))
        V.append((x + lean[0] * h, y + h * .97, z + lean[1] * h)); C.append(lin(top or shade(c, .2)))
        I = [q for i in range(n - 1) for j in range(seg) for q in ((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + j), (i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))]
        I += [((n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg, n * seg) for j in range(seg)]
        return self.raw(V, I, np.array(C), not flat)

    def crystal(self, x, y, z, r, h, c, c2=None, glow=.75, lean=(0, 0), sides=6, turn=0.):
        """One splinter, its foot in the ground."""
        c2 = c2 or shade(c, .5)
        A = np.radians(turn + np.arange(sides) * 360 / sides); V = []; C = []
        for t, k, q in ((-.12, .75, c), (0, .86, c), (.72, 1, mixc(c, c2, .6)), (1, 0, c2)):
            for i, a in enumerate(A):
                kk = k * (1 + .14 * math.sin(i * 2.6)); V.append((x + math.sin(a) * r * kk + lean[0] * t * h, y + t * h + (.03 * h * math.sin(i * 1.9) if t == .72 else 0), z + math.cos(a) * r * kk + lean[1] * t * h))
                f = lin((shade(q, .12 * math.sin(i * 2.1)), glow)); C.append(f)
        I = [q for k in range(3) for i in range(sides) for q in ((k * sides + i, k * sides + (i + 1) % sides, (k + 1) * sides + i), (k * sides + (i + 1) % sides, (k + 1) * sides + (i + 1) % sides, (k + 1) * sides + i))]
        return self.raw(V, I, np.array(C))

    def cloth(self, fn, nu, nv, c, c2=None, stripes=0, part="cloth", hold="top"):
        """fn(u, v) -> (x, y, z); v 0 is held, 1 is free. Seen from both sides."""
        was = self.part
        if part: self.part = part
        V = []; C = []; U = []
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv; V.append(fn(u, v)); q = c
                if stripes and c2 and int(u * stripes) % 2: q = c2
                C.append(lin(q)); U.append((v if hold == "top" else 4 * u * (1 - u) * .8, rng.random() * .0))
        n = nu + 1; C = np.array(C); I = [q for j in range(nv) for i in range(nu) for q in ((j * n + i, (j + 1) * n + i, j * n + i + 1), (j * n + i + 1, (j + 1) * n + i, (j + 1) * n + i + 1))]
        if stripes and c2:       # sharp stripes: every strip its own corners
            V, C, U, I2 = np.array(V), C, np.array(U), np.array(I)
            W = V[I2].reshape(-1, 3); uu = np.repeat([(k % (nu * 2)) // 2 / nu for k in range(len(I2))], 3); CC = np.array([lin(c2 if int(q * stripes + 1e-6) % 2 else c) for q in uu])
            V, C, U, I = W, CC, U[I2].reshape(-1, 2), np.arange(len(W)).reshape(-1, 3)
        self.raw(V, I, np.asarray(C), not stripes, uv=U); self.raw(V, np.asarray(I)[:, ::-1], np.asarray(C) * [.82, .82, .9, 1], not stripes, uv=U)
        self.part = was
        return self

    def window(self, x, y, z, w, h, frame, glass=("ffd98a", .55), yaw=0., round_=False, bars=True, sill=None):
        """On a wall that looks along yaw, its foot's middle at x, y, z."""
        k = self.T.copy(); self.T = k @ M().on(x, y, z, yaw).T
        if round_:
            self.T = self.T @ M().on(0, h / 2, 0, 0, 1, 90).T
            self.lathe(0, 0, 0, [(h / 2 + .12, 0, frame), (h / 2 + .1, .1, frame), (h / 2 - .02, .12, frame)], 14, cap=False); self.lathe(0, 0, 0, [(h / 2, .05, glass)], 14); 
            if bars: self.box(0, .05, 0, .07, .05, h, frame, bev=.01); self.box(0, .05, 0, h, .05, .07, frame, bev=.01)
        else:
            a = w / 2; L = [(-a, 0), (a, 0), (a, h - a * .9)] + [(a * math.cos(q), h - a * .9 + a * .9 * math.sin(q)) for q in np.linspace(.4, math.pi - .4, 5)] + [(-a, h - a * .9)]
            self.prism([(p * 1.0, q) for p, q in L], 0, .05, glass)
            for i in range(len(L)):
                p, q = L[i], L[(i + 1) % len(L)]; ln = math.hypot(q[0] - p[0], q[1] - p[1]); kk = self.T.copy()
                self.T = kk @ M().on((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, .05, 0, 1, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))).T; self.box(0, -.06, 0, ln + .1, .12, .14, frame, bev=.02); self.T = kk
            if bars: self.box(0, 0, .05, .06, h * .97, .05, frame, bev=.01); self.box(0, h * .5, .05, w, .06, .05, frame, bev=.01)
            if sill: self.box(0, -.16, .12, w + .4, .14, .32, sill, bev=.03)
        self.T = k
        return self

    def door(self, x, y, z, w, h, c, frame, yaw=0., steps=0, stone="cfc6bb", point=.1, glow=None, knob="e8b64a"):
        if self.T[1, 3] + y < 1.2:
            q = self.spot(x, y, z); f = self.T[:3, :3] @ np.array([math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); self.doors.append([q[0], q[2], math.degrees(math.atan2(f[0], f[2]))])
        k = self.T.copy(); self.T = k @ M().on(x, y, z, yaw).T
        a = w / 2; sp = h - a * (1 + point); L = [(-a, 0), (a, 0)] + [(a * math.cos(q), sp + a * (1 + point) * math.sin(q)) for q in np.linspace(0, math.pi, 9)]
        self.prism(L, 0, .08, glow or c)
        for i in range(-1, 2): self.box(i * w * .3, .05, .08, .05, h * .8, .03, shade(c, -.3), bev=.005) if not glow else 0
        self.ball(a * .6, h * .45, .16, .07, knob, 6)
        LL = [(a, 0)] + L[2:] + [(-a, 0)]
        for i in range(len(LL) - 1):
            p, q = LL[i], LL[i + 1]; ln = math.hypot(q[0] - p[0], q[1] - p[1])
            if ln < .02: continue
            kk = self.T.copy(); self.T = kk @ M().on((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, .08, 0, 1, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))).T; self.box(0, -.12, 0, ln * 1.12, .24, .3, frame, bev=.04); self.T = kk
        for i in range(steps): self.box(0, -.2 * (i + 1), .35 + .32 * i, w + .7 + .3 * i, .2, .7 + .3 * i, stone, bev=.04)
        self.T = k
        return self

    def tent(self, w, d, h, c, c2=None, stripes=0, open_=True, sag=.12, y=0):
        """A ridge tent, open to +z."""
        for s in (1, -1):
            self.cloth(lambda u, v: (s * (w / 2) * v * (1 + .10 * v), y + h * (1 - v) - sag * h * math.sin(math.pi * v) * .8, (u - .5) * d * (1 + .06 * v)), 8 if not stripes else stripes, 6, c, c2, stripes, part=None)
        self.raw([(0, y + h, -d / 2 + .1), (-w / 2, y, -d / 2), (w / 2, y, -d / 2)], [(0, 1, 2), (0, 2, 1)], shade(c, -.25))
        return self

    # ---- done
    def paint(self, tall=None, low=.70, cool=.10):
        """Light above, cool and darker below and underneath: laid over the colours of all that does not shine."""
        for n, p in self.parts.items():
            if not p[0]: continue
            V, N, C = np.concatenate(p[0]), np.concatenate(p[1]), np.concatenate(p[2])
            U, I = np.concatenate(p[3]), np.concatenate(p[4])
            T = tall or max(1., V[:, 1].max())
            t = np.clip(V[:, 1] / T, 0, 1); lit = C[:, 3]
            k = low + (1.06 - low) * np.clip(t * 1.25 + .12, 0, 1) ** .7
            foot = np.clip(V[:, 1] / 1.2 + .25, 0, 1); k = k * (.80 + .20 * foot)
            down = np.clip(-N[:, 1], 0, 1); up = np.clip(N[:, 1], 0, 1); k = k * (1 - .28 * down) * (1 + .05 * up)
            w = (.5 + .5 * np.sin(V[:, 0] * 1.7 + V[:, 2] * 2.3 + V[:, 1] * 1.1)) * .07 - .035
            k = (k + w)[:, None]
            tint = np.stack([1 - cool * (1 - k[:, 0]), 1 - .5 * cool * (1 - k[:, 0]), 1 + 1.6 * cool * (1 - k[:, 0])], 1)
            D = C.copy(); D[:, :3] = np.clip(C[:, :3] * (k * tint * lit[:, None] + (1 - lit[:, None])), 0, 1)
            self.parts[n] = [[V], [N], [D], [U], [I], len(V)]
        return self

    def tris(self): return sum(sum(len(i) for i in p[4]) for p in self.parts.values())

    def bounds(self):
        V = np.concatenate([v for p in self.parts.values() for v in p[0]]); return V.min(0), V.max(0)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        blob = b""; views = []; acc = []; meshes = []; nodes = []
        def put(a, comp, typ, target, norm=False, mm=False):
            nonlocal blob
            while len(blob) % 4: blob += b"\0"
            b = a.tobytes(); views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(b), "target": target, **({"byteStride": a.shape[1] * a.itemsize} if target == 34962 else {})}); blob += b
            q = {"bufferView": len(views) - 1, "componentType": comp, "count": len(a), "type": typ}
            if norm: q["normalized"] = True
            if mm: q["min"] = [float(v) for v in a.min(0)]; q["max"] = [float(v) for v in a.max(0)]
            acc.append(q); return len(acc) - 1
        for name, p in self.parts.items():
            V, N, C, U, I = (np.concatenate(p[k]) for k in range(5))
            V = np.round(V * 1024) / 1024; N = np.round(N * 48) / 48; C = np.round(C * 1023) / 1023; U = np.round(U * 255) / 255      # fewer different numbers: half as large in the repo
            key = np.concatenate([np.round(V, 4), np.round(N, 2), np.round(C, 3), np.round(U, 3)], 1)
            _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            V, N, C, U = V[first], N[first], C[first], U[first]; I = inv.reshape(-1)[I]
            at = {"POSITION": put(V.astype("<f4"), 5126, "VEC3", 34962, mm=True), "NORMAL": put(N.astype("<f4"), 5126, "VEC3", 34962), "COLOR_0": put(np.round(np.clip(C, 0, 1) * 65535).astype("<u2"), 5123, "VEC4", 34962, True)}
            if np.any(U): at["TEXCOORD_0"] = put(U.astype("<f4"), 5126, "VEC2", 34962)
            idx = I.reshape(-1); wide = len(V) > 65535
            meshes.append({"name": name, "primitives": [{"attributes": at, "indices": put(idx.astype("<u4" if wide else "<u2").reshape(-1, 1), 5125 if wide else 5123, "SCALAR", 34963)}]})
            nodes.append({"name": name, "mesh": len(meshes) - 1})
        while len(blob) % 4: blob += b"\0"
        J = json.dumps({"asset": {"version": "2.0", "generator": "tools/places/shapes.py"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}, separators=(",", ":")).encode()
        while len(J) % 4: J += b" "
        with open(path, "wb") as f: f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(J) + 8 + len(blob)) + struct.pack("<II", len(J), 0x4E4F534A) + J + struct.pack("<II", len(blob), 0x004E4942) + blob)


def ears(P):
    """A simple polygon (counter-clockwise) into triangles."""
    P = np.asarray(P, float); idx = list(range(len(P))); out = []
    def area(a, b, c): return (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[c][0] - P[a][0]) * (P[b][1] - P[a][1])
    guard = 0
    while len(idx) > 3 and guard < 4000:
        guard += 1; done = False
        for k in range(len(idx)):
            a, b, c = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if area(a, b, c) <= 1e-9: continue
            if any(area(a, b, q) > -1e-9 and area(b, c, q) > -1e-9 and area(c, a, q) > -1e-9 for q in idx if q not in (a, b, c)): continue
            out.append((a, b, c)); idx.pop(k); done = True; break
        if not done: idx.pop(0)
    if len(idx) == 3: out.append(tuple(idx))
    return out
