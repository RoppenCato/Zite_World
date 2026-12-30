"""Laying out a place: the tools all of the layouts use. Owner: Chuck.
    L = Lay("millbrook", 80, 900, 60)                 its middle and how far its picture and its check reach
    L.put("town/millbrook/inn", x, z, yaw)            yaw in degrees, 0: its door looks south (+z), 90: east. y= over the ground, Y= at a height of its own, s= size, sx= stretched along its front
    f = L.frame(x, z, yaw); f.put(...)                the same, seen from a place turned that way
    L.run("town/millbrook/fence", points, 3)          pieces end to end along a line, stretched a little to fit; their front to the left of the way (turn=180: to the right)
    L.strew([ids], n, inside, gap)                    n of them anywhere inside(x, z) where nothing stands and no way goes
    L.way(points, half)                               a way that stays free;   L.free(x, z, r)   a round that stays free
    L.spot("inn", x, z, yaw)                          where people stand (docs/folk-ids.md, 2)
    L.done()                                          checks it on foot, draws it from above into tools/places/out/<id>.png, writes game/world/places/<id>.json
In the file: x, z, yaw in radians (as spots.json), y over the ground or Y; "spin": [axis, how fast], "bob": metres, "say": words on it, "lean": how much it rises for each metre towards its front (upright things stay upright).
Heights: Ross's bake in game/world/land/, or where LAND= says."""
import collections, heapq, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.normpath(os.path.join(HERE, "..", "..", "game"))
LAND = os.environ.get("LAND") or os.path.join(GAME, "world", "land")
if not os.path.exists(LAND + "/height.bin"): LAND = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "ross", "Game Developer", "game", "world", "land"))
KIT = json.load(open(os.path.join(GAME, "world", "places", "kit.json")))
for _k in KIT.values(): _k.update({a: b for a, b in _k.get("his", {}).items() if a in ("solids", "box")})      # Percy, AD's model as he made it (his.py)
# Ruins that Percy, AD made again after all was laid out: the dice go on falling by the footprint of then, or half a coast would move for a wider rib. Their walls are the new ones (kit.json); what stood in those is pushed aside (Wild.aside, Lay.out_of).
LAID = {"ruins/stormcoast/sea_arch": [[-13.61, -3.25, -4.71], [12.96, 17.58, 4.42]],
        "ruins/goldsands/rock_gate": [[-13.87, -3.14, -4.93], [14.69, 17.7, 4.88]],
        "ruins/dragonspine/storm_spike": [[-1.99, -1.5, -1.83], [1.9, 18.0, 1.97]],
        "ruins/stormcoast/wreck_ribs": [[-4.36, -0.89, -9.0], [4.36, 6.4, 10.58]],
        "ruins/stormcoast/siren_shell": [[-2.96, -0.23, -1.78], [2.96, 4.89, 1.9]],
        "ruins/moonwhisper/hollow_tree": [[-21.05, -3.12, -18.8], [21.0, 39.78, 18.39]]}
H = np.fromfile(LAND + "/height.bin", "<f4").reshape(1537, 1537); W = np.fromfile(LAND + "/water.bin", "<f4").reshape(1537, 1537)
STEP, BODY, TALL = .35, .38, 1.9
rad, deg = math.radians, math.degrees


def _at(A, x, z):
    x = np.clip((np.asarray(x, float) + 1536) / 2, 0, 1535.999); z = np.clip((np.asarray(z, float) + 1536) / 2, 0, 1535.999); i = x.astype(int); j = z.astype(int); u, v = x - i, z - j
    a, b, c, d = A[j, i], A[j, i + 1], A[j + 1, i], A[j + 1, i + 1]
    return np.where(u + v < 1, a + (b - a) * u + (c - a) * v, d + (c - d) * (1 - u) + (b - d) * (1 - v))


def high(x, z): return float(_at(H, x, z))
def wet(x, z): i, j = int(round((x + 1536) / 2)), int(round((z + 1536) / 2)); return W[min(1536, max(0, j)), min(1536, max(0, i))] > high(x, z) + .05
def polar(cx, cz, r, a): return cx + r * math.cos(rad(a)), cz + r * math.sin(rad(a))      # a: 0 east, 90 south, 180 west, 270 north
def look(x, z, tx, tz): return deg(math.atan2(tx - x, tz - z))
def trunks(cx, cz, r):
    """What of the land's own plants is solid within r (plants.bin, but for those cut.json takes out), in the form of Lay.solids()."""
    global _trunks
    if _trunks is None:
        D = json.load(open(LAND + "/plants.json")); B = np.fromfile(LAND + "/plants.bin", "<f4").reshape(-1, 6); f = os.path.join(GAME, "world", "places", "cut.json"); c = json.load(open(f)) if os.path.exists(f) else {}; gone = np.zeros(len(B), bool)
        if c.get("count") == len(B): gone[c["rows"]] = True
        _trunks = []
        for m, q in D["models"].items():
            if q["solid"] > 0:
                i = np.concatenate([np.arange(a, a + n) for a, n in q["blocks"].values()]); i = i[~gone[i]]; _trunks += [(float(b[0]), float(b[2]), float(b[1]), q["solid"] * float(b[4]), m) for b in B[i]]
    return [("r", x, z, 0, w, w, y - .5, y + 3., m) for x, z, y, w, m in _trunks if math.hypot(x - cx, z - cz) < r]
_trunks = None


def roads(): return json.load(open(LAND + "/roads.json"))
def spots(): return {s["id"]: s for s in json.load(open(LAND + "/spots.json"))["spots"]}


class Lay:
    def __init__(self, id, cx, cz, r, seed=1, home=None, roads_=True):
        self.id, self.cx, self.cz, self.r = id, cx, cz, r; self.things = []; self.spots = {}; self.ways = []; self.rounds = []; self.occ = []; self.g = np.random.default_rng(seed); self.home = home; self.goals = []; self.behind = set(); self.notes = []
        for w in roads()["roads"] if roads_ else []:      # Ross's ways stay free by themselves
            P = [(p[0], p[2]) for p in w["pts"] if math.hypot(p[0] - cx, p[2] - cz) < r * 1.5]
            if len(P) > 1: self.way(P, w["wide"] * .62)

    def put(self, m, x, z, yaw=0., y=None, Y=None, s=1., sx=None, clear=True, **more):
        if m not in KIT: raise KeyError("no such model: " + m)
        if m.startswith(("nature/stormcoast/windpine", "nature/stormcoast/seagrass")): yaw = ((yaw + 180) % 360 - 180) * 25 / 180      # they all lean before the same wind (Percy, AD)
        t = {"m": m, "x": round(float(x), 2), "z": round(float(z), 2)}
        if yaw % 360: t["yaw"] = round(rad((yaw + 180) % 360 - 180), 3)
        if Y is not None: t["Y"] = round(float(Y), 2)
        elif y: t["y"] = round(float(y), 2)
        if s != 1: t["s"] = round(float(s), 3)
        if sx and abs(sx - 1) > .004: t["sx"] = round(float(sx), 3)
        t.update(more); self.things.append(t)
        if clear: self.occ.append(self.foot(t))
        return t

    def frame(self, x, z, yaw=0., Y=None): return Frame(self, x, z, yaw, Y)

    def base(self, t): return t["Y"] if "Y" in t else high(t["x"], t["z"]) + t.get("y", 0)

    def foot(self, t, grow=0.):
        (x0, _, z0), (x1, _, z1) = LAID.get(t["m"]) or KIT[t["m"]]["box"]; s = t.get("s", 1); k = s * t.get("sx", 1); a = t.get("yaw", 0); c, n = math.cos(a), math.sin(a)
        S = KIT[t["m"]]["solids"]      # what stands on the ground counts, not what hangs over
        if S and not any(w in t["m"] for w in ("tree", "oak", "blossom", "palm", "elder", "willow")): x0, x1, z0, z1 = max(x0, -99), min(x1, 99), z0, z1
        elif S: r = max((q[3] if q[0] == "r" else .5) for q in S); x0, x1, z0, z1 = -r, r, -r, r
        P = [(px * k, pz * s) for px, pz in ((x0 - grow, z0 - grow), (x1 + grow, z0 - grow), (x1 + grow, z1 + grow), (x0 - grow, z1 + grow))]
        return [(t["x"] + px * c + pz * n, t["z"] - px * n + pz * c) for px, pz in P]

    def way(self, pts, half=1.6): self.ways.append((np.array(pts, float), half))
    def free(self, x, z, r): self.rounds.append((x, z, r))

    def spot(self, name, x, z, yaw=0., y=None, Y=None, behind=False):
        s = {"x": round(float(x), 2), "z": round(float(z), 2), "yaw": round(rad((yaw + 180) % 360 - 180), 3)}
        if Y is not None: s["y"] = round(float(Y), 2)
        elif y: s["y"] = round(high(x, z) + y, 2)
        self.spots[name] = s
        if behind: self.behind.add(name)

    def run(self, m, pts, L, turn=0., skip=None, closed=False, Y=None, y=None, ends=0., s=1., stretch=1.0, **more):
        """Pieces along a line of points, each corner met; skip: [(x, z, r)] rounds left open."""
        P = [np.array(p[:2], float) for p in pts]; P += [P[0]] if closed else []
        for a, b in zip(P, P[1:]):
            d = float(np.hypot(*(b - a)))
            if d < .3: continue
            n = max(1, round(d / (L * s * stretch))); u = (b - a) / d
            for k in range(n):
                c = a + u * d * (k + .5) / n
                if skip and any(math.hypot(c[0] - q[0], c[1] - q[1]) < q[2] for q in skip): continue
                self.put(m, c[0], c[1], deg(math.atan2(-u[1], u[0])) + turn, sx=d / n / (L * s), s=s, Y=Y(c[0], c[1]) if callable(Y) else Y, y=y, **more)

    def away(self, word, *rounds):
        """Last of all: what is called so and stands within r of (x, z, r) goes; the dice of the others stay as they fell."""
        self.things = [t for t in self.things if word not in t["m"] or not any(math.hypot(t["x"] - x, t["z"] - z) < r for x, z, r in rounds)]

    def shift(self, words, x, z, r, dx, dz):
        """Last of all too: a small group (what is called so within r of the place) goes elsewhere as it stands."""
        for t in self.things:
            if math.hypot(t["x"] - x, t["z"] - z) < r and any(w in t["m"] for w in words):
                if "Y" in t: t["Y"] = round(t["Y"] + high(t["x"] + dx, t["z"] + dz) - high(t["x"], t["z"]), 2)
                t["x"], t["z"] = round(t["x"] + dx, 2), round(t["z"] + dz, 2)

    def _cells(self, x0, z0, x1, z1): return [(i, j) for i in range(int(x0 // 8), int(x1 // 8) + 1) for j in range(int(z0 // 8), int(z1 // 8) + 1)]

    def _index(self):
        """What is new since the last look goes into squares of 8 m, so that a look sees only its own surroundings."""
        if not hasattr(self, "_sq"): self._sq = {}; self._wq = {}; self._no = self._nw = 0
        for k in range(self._no, len(self.occ)):
            F = self.occ[k]; X = [p[0] for p in F]; Z = [p[1] for p in F]
            for c in self._cells(min(X), min(Z), max(X), max(Z)): self._sq.setdefault(c, []).append(F)
        for k in range(self._nw, len(self.ways)):
            P, h = self.ways[k]
            for a, b in zip(P, P[1:]):
                for c in self._cells(min(a[0], b[0]) - h, min(a[1], b[1]) - h, max(a[0], b[0]) + h, max(a[1], b[1]) + h): self._wq.setdefault(c, []).append((float(a[0]), float(a[1]), float(b[0]), float(b[1]), h))
        self._no, self._nw = len(self.occ), len(self.ways)

    def near(self, x, z, r):
        """Does something stand, or a way go, within r of the place?"""
        if any(math.hypot(x - a, z - b) < r + q for a, b, q in self.rounds): return True
        self._index(); C = self._cells(x - r, z - r, x + r, z + r)
        for c in C:
            for ax, az, bx, bz, h in self._wq.get(c, ()):
                dx, dz = bx - ax, bz - az; t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / max(1e-9, dx * dx + dz * dz)))
                if math.hypot(ax + dx * t - x, az + dz * t - z) < h + r: return True
        return self.on(x, z, r)

    def on(self, x, z, r=0.):
        """Does something stand within r of the place?"""
        self._index()
        for c in self._cells(x - r, z - r, x + r, z + r):
            for F in self._sq.get(c, ()):
                inside = True; turn = self._turn(F)
                for (ax, az), (bx, bz) in zip(F, F[1:] + F[:1]):
                    dx, dz = bx - ax, bz - az; q = dx * dx + dz * dz or 1e-9; t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / q))
                    if math.hypot(ax + dx * t - x, az + dz * t - z) < r: return True
                    if (dx * (z - az) - dz * (x - ax)) * turn < 0: inside = False
                if inside: return True
        return False

    @staticmethod
    def _turn(F): return 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(F, F[1:] + F[:1])) > 0 else -1

    def strew(self, ids, n, inside=None, gap=1., tries=40, s=(.85, 1.2), y=None, dry=True, **more):
        k = 0
        for _ in range(n * tries):
            if k >= n: break
            x = self.cx + (self.g.random() * 2 - 1) * self.r; z = self.cz + (self.g.random() * 2 - 1) * self.r
            if inside and not inside(x, z): continue
            if dry and wet(x, z): continue
            if self.near(x, z, gap): continue
            self.put(ids[self.g.integers(len(ids))], x, z, self.g.random() * 360, s=s[0] + (s[1] - s[0]) * self.g.random(), y=y, **more); k += 1
        return k

    # ---------------------------------------------------------------- on foot
    def solids(self):
        out = []
        for t in self.things:
            if t.get("solid") == "no": continue
            b0 = self.base(t); s = t.get("s", 1); k = s * t.get("sx", 1); a = t.get("yaw", 0); c, n = math.cos(a), math.sin(a); lean = t.get("lean", 0)
            for q in KIT[t["m"]]["solids"]:
                x, z = q[1] * k, q[2] * s; X, Z = t["x"] + x * c + z * n, t["z"] - x * n + z * c; b = b0 + lean * z
                if lean and q[0] != "r" and abs(math.sin(rad(q[3]))) < .7:      # what lies along a leaning piece leans with it
                    hz = q[5] * s; out.append(("s", X, Z, a + rad(q[3]), q[4] * k, hz, b + (q[6] if q[0] == "s" else q[7]) * s + lean * hz, b + q[7] * s - lean * hz, t["m"])); continue
                if q[0] == "r": out.append(("r", X, Z, 0, q[3] * s, q[3] * s, b + q[4] * s, b + q[5] * s, t["m"]))
                else:
                    turned = abs(math.sin(rad(q[3]))) > .7; hx, hz = q[4] * (s if turned else k), q[5] * (k if turned else s); out.append((q[0], X, Z, a + rad(q[3]), hx, hz, b + q[6] * s, b + q[7] * s, t["m"]))
        return out

    def check(self, cell=.5, start=None):
        """Floods the place from its start: where can one stand, and what of it can be reached? Every spot and every door must be."""
        R = self.r; n = int(2 * R / cell) + 1; x0, z0 = self.cx - R, self.cz - R; X, Z = np.meshgrid(x0 + np.arange(n) * cell, z0 + np.arange(n) * cell); G = _at(H, X, Z); Wt = _at(W, X, Z)
        tops = [[] for _ in range(0)]; layers = [(G, np.ones_like(G, bool))]; S = self.solids(); T = {}; S = S + trunks(self.cx, self.cz, R * 1.45)
        def window(q, grow):
            r = (max(q[4], q[5]) if q[0] == "r" else math.hypot(q[4], q[5])) + grow; i0, i1 = max(0, int((q[1] - r - x0) / cell)), min(n, int((q[1] + r - x0) / cell) + 2); j0, j1 = max(0, int((q[2] - r - z0) / cell)), min(n, int((q[2] + r - z0) / cell) + 2)
            if i0 >= i1 or j0 >= j1: return None
            dx, dz = X[j0:j1, i0:i1] - q[1], Z[j0:j1, i0:i1] - q[2]
            if q[0] == "r": return (slice(j0, j1), slice(i0, i1)), np.hypot(dx, dz) < q[4] + grow, None
            c, s = math.cos(q[3]), math.sin(q[3]); u, v = dx * c - dz * s, dx * s + dz * c; ou, ov = np.abs(u) - q[4], np.abs(v) - q[5]; return (slice(j0, j1), slice(i0, i1)), np.hypot(np.maximum(ou, 0), np.maximum(ov, 0)) <= grow, v
        F = [[] for _ in range(n * n)]      # floors over the ground at each cell
        for q in S:
            w = window(q, .02)
            if w is None: continue
            (sj, si), m, v = w; top = np.full(m.shape, q[7]) if q[0] != "s" else q[6] + (q[7] - q[6]) * np.clip(.5 - v / (2 * q[5]), 0, 1); g = G[sj, si]
            for a, b in zip(*np.nonzero(m & (top > g))): F[(a + sj.start) * n + b + si.start].append(float(top[a, b]))
        K = 1 + max((len(f) for f in F), default=0); Fl = np.full((n * n, K), np.nan); Fl[:, 0] = G.ravel()
        for i, f in enumerate(F):
            if f: Fl[i, 1:1 + len(f)] = f
        ok = ~np.isnan(Fl); ok[:, 0] &= (Wt.ravel() < G.ravel() + 1.1)
        for q in S:      # who stands in the way at which floor
            w = window(q, BODY)
            if w is None: continue
            (sj, si), m, v = w; J, I = np.nonzero(m); id_ = (J + sj.start) * n + I + si.start; y = Fl[id_]; top = q[7] if q[0] != "s" else (q[6] + (q[7] - q[6]) * np.clip(.5 - v / (2 * q[5]), 0, 1))[J, I][:, None]
            with np.errstate(invalid="ignore"): ok[id_] &= ~((y > q[6] - TALL) & (y < top - STEP - .02))
        self.grid = (x0, z0, n, cell, Fl, ok); seen = np.zeros_like(ok); sx, sz = start or self.home or (self.cx, self.cz); st = self._cell(sx, sz)
        if st is None: self.notes.append("!! the start %d, %d is blocked" % (sx, sz)); return False
        # what lies near a wall, an edge or a rail costs more: the ways keep to the middle, as people do
        near = np.zeros(Fl.shape, np.float32); far = max(1, round(.5 / cell)); A2 = np.where(ok, Fl, np.nan).reshape(n, n, K)
        for w, m in ((far, 1.6), (2 * far, .7)):
            for da, db in ((0, w), (0, -w), (w, 0), (-w, 0)):
                B2 = np.full_like(A2, np.nan); B2[max(0, -da):n - max(0, da), max(0, -db):n - max(0, db)] = A2[max(0, da):n - max(0, -da), max(0, db):n - max(0, -db)]
                level = np.zeros((n, n, K), bool)
                with np.errstate(invalid="ignore"):
                    for h in range(K): level |= np.abs(A2 - B2[:, :, h:h + 1]) < .45 * w / far
                near += (~level).reshape(n * n, K) * m
        NE = near.tolist(); FL = Fl.tolist(); OK = ok.tolist(); SE = seen.tolist(); todo = [(0., *st)]; self.came = {st: None}; cost = {st: 0.}
        while todo:
            c0, i, k = heapq.heappop(todo)
            if SE[i][k]: continue
            SE[i][k] = True; y = FL[i][k]; a, b = divmod(i, n); ground = k == 0
            for da, db in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                p, q = a + da, b + db
                if not (0 <= p < n and 0 <= q < n): continue
                j = p * n + q; best = None      # he comes to stand on the highest floor within a step
                for h in range(K):
                    e = FL[j][h]
                    if e != e: break
                    if e <= y + (cell * 1.1 if ground and h == 0 else .37) and (best is None or e > FL[j][best]): best = h
                if best is not None and OK[j][best] and not SE[j][best] and FL[j][best] > y - 3:
                    c1 = c0 + 1 + NE[j][best] + (4 if FL[j][best] < y - .5 else 0)
                    if c1 < cost.get((j, best), 1e9): cost[(j, best)] = c1; self.came[(j, best)] = (i, k); heapq.heappush(todo, (c1, j, best))
        self.seen = np.array(SE); good = True
        for name, s in self.spots.items():
            c = self._cell(s["x"], s["z"], s.get("y"))
            if c is None: self.notes.append("!! spot %s stands in something" % name); good = False
            elif not self._been(s["x"], s["z"], s.get("y")) and name not in self.behind: self.notes.append("!! spot %s cannot be reached" % name); good = False
        for x, z, y, name in self.goals:
            c = self._cell(x, z, y)
            if c is None or not self._been(x, z, y): self.notes.append("!! %s at %d, %d cannot be reached" % (name, x, z)); good = False
        for t in self.things:
            for d in KIT[t["m"]].get("doors", []):
                if t.get("solid") == "no" or "door" in t: continue
                s = t.get("s", 1); a = t.get("yaw", 0); x, z = d[0] * s, d[1] * s; f = a + rad(d[2]); X_, Z_ = t["x"] + x * math.cos(a) + z * math.sin(a) + 1.5 * math.sin(f), t["z"] - x * math.sin(a) + z * math.cos(a) + 1.5 * math.cos(f); c = self._cell(X_, Z_, self.base(t) + .4)
                if abs(X_ - self.cx) > R - 2 or abs(Z_ - self.cz) > R - 2: continue
                if c is None or not self._been(X_, Z_, self.base(t) + .4): self.notes.append("!! the door of %s at %d, %d is %s" % (t["m"], t["x"], t["z"], "blocked" if c is None else "not reached")); good = False
        return good

    def route(self, x, z, y=None):
        """The way on foot from the start to a place, a point every metre and a half: [[x, z, y]]"""
        x0, z0, n, cell, Fl, ok = self.grid; y = high(x, z) if y is None else y; best = None
        for da in range(-3, 4):
            for db in range(-3, 4):
                a, b = int(round((z - z0) / cell)) + da, int(round((x - x0) / cell)) + db
                for k in range(Fl.shape[1]):
                    if (a * n + b, k) in self.came and abs(Fl[a * n + b, k] - y) < 1.2 and (best is None or abs(da) + abs(db) < best[0]): best = (abs(da) + abs(db), (a * n + b, k))
        if not best: return None
        c = best[1]; P = []
        while c is not None: P.append([round(x0 + (c[0] % n) * cell, 1), round(z0 + (c[0] // n) * cell, 1), round(float(Fl[c]), 2)]); c = self.came[c]
        P = P[::-1]; stair = [abs(p[2] - q[2]) > .1 for p, q in zip(P, P[1:])] + [False]; return [p for i, p in enumerate(P) if i % 3 == 0 or i == len(P) - 1 or stair[i] or stair[i - 1]]      # on stairs every step of it

    def _been(self, x, z, y=None):
        """Did the walk come within a metre of it, at its height?"""
        x0, z0, n, cell, Fl, ok = self.grid; y = high(x, z) if y is None else y
        for da in range(-2, 3):
            for db in range(-2, 3):
                a, b = int(round((z - z0) / cell)) + da, int(round((x - x0) / cell)) + db
                if 0 <= a < n and 0 <= b < n and any(self.seen[a * n + b, k] and abs(Fl[a * n + b, k] - y) < 1.0 for k in range(Fl.shape[1])): return True
        return False

    def _cell(self, x, z, y=None):
        x0, z0, n, cell, Fl, ok = self.grid; best = None
        for da in range(-2, 3):
            for db in range(-2, 3):
                a, b = int(round((z - z0) / cell)) + da, int(round((x - x0) / cell)) + db
                if not (0 <= a < n and 0 <= b < n): continue
                for k in range(Fl.shape[1]):
                    if ok[a * n + b, k]:
                        e = Fl[a * n + b, k]; d = abs(da) + abs(db) + (abs(e - y) * 3 if y is not None else k * .01)
                        if y is not None and abs(e - y) > 1.2: continue
                        if best is None or d < best[0]: best = (d, (a * n + b, k))
        return best and best[1]

    def settle(self):
        """Small things on a slope go down until no corner floats."""
        for t in self.things:
            b = KIT[t["m"]]["box"]; s = t.get("s", 1)
            if t.get("Y") is not None or t.get("y") or "lean" in t or max(b[1][0] - b[0][0], b[1][2] - b[0][2]) * s > 4.6 or t.get("solid") == "no": continue
            h = high(t["x"], t["z"]); d = h - min(high(*q) for q in self.foot(t, -.1 * s))
            if d > .06: t["y"] = -round(min(d, .5), 2)

    def seat(self, most=.4):
        """Great things on uneven ground go down until no corner floats, at most so much of their height."""
        for t in self.things:
            b = KIT[t["m"]]["box"]; s = t.get("s", 1)
            if t.get("Y") is not None or "lean" in t or t.get("solid") == "no" or t.get("y", 0) > .3 or max(b[1][0] - b[0][0], b[1][2] - b[0][2]) * s < 2.4: continue
            d = self.base(t) + (b[0][1] + .15) * s - min(high(*q) for q in self.foot(t, -.3))
            if d > .1: t["y"] = round(t.get("y", 0) - min(d, most * b[1][1] * s), 2)

    JOIN = ("dawn_floor", "dawn_landing", "wall", "terrace", "stairs", "bridge", "deck", "walkway", "balustrade", "canal", "gate", "palisade", "fence", "jetty", "quay", "plaza", "zite_anchor", "waystone")
    def clash(self):
        """Things that stand in one another: a point of one's solid well inside the other's. A small one goes; two great ones are told of."""
        A = []; gone = set()
        for t in self.things:
            if t.get("solid") == "no" or any(q in t["m"].split("/")[-1] for q in self.JOIN): continue
            one = Lay.solids.__get__(type("o", (), {"things": [t], "base": self.base})())(); P = []
            for q in one:
                if q[0] == "r": P += [(q[1], q[2])] + [(q[1] + q[4] * .8 * math.cos(a), q[2] + q[4] * .8 * math.sin(a)) for a in (0, 1.57, 3.14, 4.71)] if q[4] > .5 else [(q[1], q[2])]
                else: c, n = math.cos(q[3]), math.sin(q[3]); P += [(q[1] + u * q[4] * .85 * c + v * q[5] * .85 * n, q[2] - u * q[4] * .85 * n + v * q[5] * .85 * c) for u in (-1, 0, 1) for v in (-1, 0, 1)]
            if P: A.append((t, one, P, min(q[6] for q in one), max(q[7] for q in one)))
        for k, (t, S, P, lo, hi) in enumerate(A):
            for t2, S2, P2, lo2, hi2 in A[k + 1:]:
                if abs(t["x"] - t2["x"]) + abs(t["z"] - t2["z"]) > 45 or lo > hi2 - .3 or lo2 > hi - .3: continue
                def inside(P, S):
                    for x, z in P:
                        for q in S:
                            dx, dz = x - q[1], z - q[2]
                            if q[0] == "r":
                                if math.hypot(dx, dz) < q[4] - .12: return True
                            else:
                                c, n = math.cos(q[3]), math.sin(q[3])
                                if abs(dx * c - dz * n) < q[4] - .12 and abs(dx * n + dz * c) < q[5] - .12: return True
                if not (inside(P, S2) or inside(P2, S)): continue
                b, b2 = KIT[t["m"]]["box"], KIT[t2["m"]]["box"]; w, w2 = [(q[1][0] - q[0][0]) * (q[1][2] - q[0][2]) * o.get("s", 1) ** 2 for q, o in ((b, t), (b2, t2))]; o = t if w < w2 else t2
                if min(w, w2) < 9 and (o["m"].startswith(("props/", "nature/")) or o["m"].split("/")[-1] in ("lamp", "brazier", "banner", "totem", "flower_urn", "flowerbox")) and "say" not in o and (not o.get("Y") or o["m"].startswith("nature/")): gone.add(id(o)); continue
                self.notes.append("!! %s at %d, %d stands in %s at %d, %d" % (t["m"], t["x"], t["z"], t2["m"], t2["x"], t2["z"]))
        self.things = [t for t in self.things if id(t) not in gone]

    def ground(self):
        """What floats and what sinks: under each thing's feet the land may not fall away."""
        for t in self.things:
            if "Y" in t or t.get("y", 0) or t["m"].startswith("nature/") or "solid" in t: continue
            lo = KIT[t["m"]]["box"][0][1]; F = self.foot(t, -.3); g = [high(*p) for p in F]; b = self.base(t)
            if b + lo * t.get("s", 1) > min(g) + .1: self.notes.append("!! %s at %d, %d floats %.1f m at a corner" % (t["m"], t["x"], t["z"], b + lo - min(g)))
            if max(g) - b > .7: self.notes.append("!! %s at %d, %d sinks %.1f m at a corner" % (t["m"], t["x"], t["z"], max(g) - b))

    # ---------------------------------------------------------------- seen from above
    def picture(self, k=None):
        k = k or min(10, 1800 / (2 * self.r)); S = int(2 * self.r * k); x0, z0 = self.cx - self.r, self.cz - self.r
        box = [(x0 + 1536) / 2, (z0 + 1536) / 2, (x0 + 2 * self.r + 1536) / 2, (z0 + 2 * self.r + 1536) / 2]; im = Image.open(LAND + "/tint.png").convert("RGB").transform((S, S), Image.EXTENT, box, Image.BILINEAR)
        g = np.arange(S) / k; X, Z = np.meshgrid(x0 + g, z0 + g); h = _at(H, X, Z); s = np.clip(1 + (np.gradient(h, axis=1) + np.gradient(h, axis=0)) * k * -.5, .55, 1.4); w = _at(W, X, Z) > h; a = np.asarray(im, float) * s[..., None]; a[w] = a[w] * .3 + np.array([60, 150, 190]) * .7; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); D = ImageDraw.Draw(im, "RGBA"); q = lambda x, z: ((x - x0) * k, (z - z0) * k)
        try:
            P = np.fromfile(LAND + "/plants.bin", "<f4").reshape(-1, 6); J = json.load(open(LAND + "/plants.json"))["models"]
            for m, d in J.items():
                if not d.get("solid"): continue
                for b, (f, c) in d["blocks"].items():
                    bx, bz = map(int, b.split("_"))
                    if abs(bx * 64 - 1504 - self.cx) > self.r + 40 or abs(bz * 64 - 1504 - self.cz) > self.r + 40: continue
                    for p in P[f:f + c]: r = (2.4 if any(w in m for w in "oak birch blossom poplar elder moon willow pine fir palm".split()) else d["solid"]) * p[4]; u, v = q(p[0], p[2]); D.ellipse([u - r * k, v - r * k, u + r * k, v + r * k], fill=(40, 110, 50, 90), outline=(20, 70, 30, 160))
        except FileNotFoundError: pass
        for P, hh in self.ways: D.line([q(*p[:2]) for p in P], fill=(255, 240, 200, 90), width=max(1, int(2 * hh * k)), joint="curve")
        col = lambda m: "#" + ("d9534a" if "house" in m or "cottage" in m or "hall" in m or "inn" in m or "tent" in m or "hut" in m or "smith" in m else "e8d8c8" if "wall" in m or "gate" in m or "tower" in m or "stair" in m or "bridge" in m else "ffb030" if "lamp" in m or "lantern" in m or "fire" in m else "3f9a4a" if m.startswith("nature") else "c89a60")
        for t in sorted(self.things, key=lambda t: self.base(t)):
            c = col(t["m"])
            if t["m"].startswith("nature"): x, z = q(t["x"], t["z"]); r = max(.5, (KIT[t["m"]]["box"][1][0]) * t.get("s", 1) * .8) * k; D.ellipse([x - r, z - r, x + r, z + r], fill=c + "a0", outline="#205020")
            else:
                F = [q(*p) for p in self.foot(t)]; D.polygon(F, fill=c + "d0", outline="#302020"); D.line([F[2], F[3]], fill="#ffffff", width=2)
        if hasattr(self, "seen") and k >= 3:
            x1, z1, n, cell, Fl, ok = self.grid; s = self.seen.any(1).reshape(n, n); m = Image.fromarray((~s * 90).astype(np.uint8)).resize((int(n * cell * k),) * 2, Image.NEAREST).crop((0, 0, S, S)); im.paste(Image.new("RGB", (S, S), "#401020"), (0, 0), m); D = ImageDraw.Draw(im, "RGBA")
        for name, s in self.spots.items(): u, v = q(s["x"], s["z"]); D.ellipse([u - 4, v - 4, u + 4, v + 4], fill="#20c0ff", outline="#fff"); D.line([u, v, u + 14 * math.sin(s["yaw"]), v + 14 * math.cos(s["yaw"])], fill="#fff", width=2); D.text((u + 7, v - 5), name, fill="#fff", stroke_width=2, stroke_fill="#000")
        os.makedirs(HERE + "/out", exist_ok=True); im.save(HERE + "/out/%s.png" % self.id); return im

    trails = (); paths = False
    def trail(self, points, r=1.3):
        """A footpath, trodden bare: places.gd thins the grass there and lays the road's own earth."""
        self.trails = list(self.trails) + [(points, r)]
    def earth(self):
        """Where the road of this place shows its plainest earth."""
        im = np.asarray(Image.open(LAND + "/ground.png")).astype(float); s = (im.shape[0] - 1) / 3072; best = max(((im[round((z + 1536) * s), round((x + 1536) * s), 1], -math.hypot(x - self.cx, z - self.cz), x, z) for x in np.arange(self.cx - self.r, self.cx + self.r, 3.) for z in np.arange(self.cz - self.r, self.cz + self.r, 3.)))
        return [round(float(best[2]), 1), round(float(best[3]), 1)]
    def trod(self, routes):
        """[[x, z, r], ...]: the trails asked for and, with paths on, the ways to every spot, drawn soft."""
        out = []
        def lay(P, r):
            Q = [P[0]]
            for a, b in zip(P, P[1:]):
                n = max(1, round(math.dist(a, b) / .8)); Q += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
            w = 4; S = [tuple(sum(q[i] for q in Q[max(0, k - min(w, k, len(Q) - 1 - k)):k + min(w, k, len(Q) - 1 - k) + 1]) / (2 * min(w, k, len(Q) - 1 - k) + 1) for i in (0, 1)) for k in range(len(Q))]
            for q in S:
                if all((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2 > .8 for o in out): out.append([round(q[0], 1), round(q[1], 1), r])
        for P, r in self.trails: lay(P, r)
        if self.paths:
            for w in routes.values():
                P = [(q[0], q[1]) for q in (w or []) if abs(q[2] - high(q[0], q[1])) < .4]
                if len(P) > 3: lay(P, 1.0)
        return out

    def write_ways(self, routes):
        """The ways to every spot, for the bot who walks them (game/tests/errands.gd), into the repo beside what made them; "of" says which layout they belong to."""
        os.makedirs(HERE + "/ways", exist_ok=True); f = HERE + "/ways/%s.json" % self.id
        if not routes: return os.path.exists(f) and os.remove(f)
        of = [len(self.things), round(sum(round(t["x"], 2) + round(t["z"], 2) for t in self.things))]
        with open(f, "w", newline="\n") as o: o.write('{"of":%s,\n"ways":{\n%s\n}}\n' % (json.dumps(of), ",\n".join('"%s":%s' % (k, json.dumps(v, separators=(",", ":"))) for k, v in routes.items())))

    def open_eyes(self):
        """Nobody has a lamp, a small tree or flags between himself and the eye of him who stands before him: lamps go aside, trees go, flags are hung higher (eye.py tells what is left)."""
        import eye
        for n, s in self.spots.items():
            if n == "waystone" or n.startswith("gate"): continue
            a = s["yaw"]; sx, sz = math.sin(a), math.cos(a); y = s.get("y", high(s["x"], s["z"])); free = lambda T: not any(True for _ in eye.meets(list(eye.boxes(T)), s["x"] + sx * (eye.BACK + 2.2), y + 1.6 + eye.UP, s["z"] + sz * (eye.BACK + 2.2), -sx, -sz))
            for t in [t for t in self.things if math.hypot(t["x"] - s["x"], t["z"] - s["z"]) < 24 and not free([t])]:
                k = t["m"].split("/")[-1]
                if t["m"].startswith("nature/") and "crystal" not in k and t.get("Y") is None: self.things.remove(t); self.notes.append("   out of the eye's way before %s: %s" % (n, t["m"]))
                elif "bunting" in k: t["y"] = round(t.get("y", 0) + 2.0, 2)
                elif k.startswith(("lamp", "mushroom_lamp", "sign_arm", "signpost")) and "sign" not in k:
                    for d in (1.5, -1.5, 2.2, -2.2, 3., -3., 4., -4.):
                        q = dict(t, x=round(t["x"] + sz * d, 2), z=round(t["z"] - sx * d, 2))
                        if free([q]) and not self.on(q["x"], q["z"], .35) and abs(high(q["x"], q["z"]) - high(t["x"], t["z"])) < .3: t.update(q); self.notes.append("   a lamp stands aside before %s" % n); break

    def done(self, check=True, picture=True, cell=.5, seat=False):
        self.settle(); self.open_eyes()
        if seat: self.seat()
        if check: self.check(cell); self.ground(); self.clash()
        if picture: self.picture()
        f = os.path.join(GAME, "world", "places", self.id + ".json"); row = lambda q: json.dumps(q, separators=(",", ":"))
        routes = {k: self.route(v["x"], v["z"], v.get("y")) for k, v in self.spots.items()} if check else {}; t = self.trod(routes); worn = '"earth":%s,\n"trod":%s,\n' % (row(self.earth()), row(t)) if t else ""
        if getattr(self, "paved", None): worn += '"paved":%s,\n' % row(self.paved)      # under slabs that lie on the ground no loose stones come up
        with open(f, "w", newline="\n") as o: o.write('{"id":"%s","x":%g,"z":%g,"r":%g,\n%s"spots":{%s},\n"things":[\n%s\n]}\n' % (self.id, self.cx, self.cz, self.r, worn, ",\n".join('"%s":%s' % (k, row(v)) for k, v in self.spots.items()), ",\n".join(row(t) for t in self.things)))
        if check: self.write_ways(routes)
        tri = sum(KIT[t["m"]]["tris"] for t in self.things); print("%s: %d things, %d kinds, %dk triangles, %d solids, %d spots%s" % (self.id, len(self.things), len({t["m"] for t in self.things}), tri / 1000, len(self.solids()), len(self.spots), "".join("\n   " + n for n in self.notes[:60])))
        return not any(n.startswith("!!") for n in self.notes)


class Frame:
    def __init__(self, L, x, z, yaw, Y=None): self.L, self.x, self.z, self.yaw, self.Y = L, x, z, yaw, Y; self.c, self.s = math.cos(rad(yaw)), math.sin(rad(yaw))
    def at(self, x, z): return self.x + x * self.c + z * self.s, self.z - x * self.s + z * self.c
    def put(self, m, x, z, yaw=0., **k):
        if self.Y is not None and "Y" not in k: k["Y"] = self.Y + (k.pop("y", 0) or 0)
        return self.L.put(m, *self.at(x, z), self.yaw + yaw, **k)
    def spot(self, name, x, z, yaw=0., **k):
        if self.Y is not None and "Y" not in k: k["Y"] = self.Y + (k.pop("y", 0) or 0)
        self.L.spot(name, *self.at(x, z), self.yaw + yaw, **k)
    def frame(self, x, z, yaw=0.): return Frame(self.L, *self.at(x, z), self.yaw + yaw, self.Y)
