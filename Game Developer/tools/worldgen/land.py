"""The shape of the land: zones and their borders, roads and trails, the floor they lie on, hills and mountains by each zone's own way, rain, the coast, rivers and lakes. Owner: Ross.
How it is thought: every place and way has a height (plan.py). The smoothest land through all of them is the floor. Whatever stands above it grows with the distance from where one walks, so that ways and places are always free
and mountains always frame them. build() gives a Land with all fields; paint.py, plants.py, spots.py and picture.py read it."""
import numpy as np
import sys, os
from nz import *
from plan import *
sys.path.insert(0, os.path.join(HERE, "..", "places"))
import shore
import flat                                   # Chuck's: what must be level where something is built, and the city's hill


FLAT = {r["id"]: r["r"] + r.get("soft", 14) * .7 for r in flat.ROWS}


class Land: pass


def warp(a, x, z, seed, most):
    return look(a, x + noise(x, z, 60, seed) * most, z + noise(x, z, 60, seed + 1) * most)


def zones(L):
    """Whose the land is. Not boxes: each zone reaches from its own places outward till it meets the next, with a large slow wander, a small one on top, and here and there a river between (BORDER_RIVERS).
    What is a zone's own (areas, hubs, lairs, trails) holds its ground whatever the wander says."""
    q = []; own = {z["id"]: [] for z in DATA["zones"]}; trail = {z["id"]: [] for z in DATA["zones"]}
    for a in list(AREAS.values()) + list(HUBS.values()): own[a["zone"]].append(a)
    for name, wide, pts in TRAILS:
        zn = next((PLACE[p]["zone"] for p in pts if isinstance(p, str)), None)
        if zn: trail[zn].append(np.array([(spot(p) if isinstance(p, str) else p[:2]) for p in pts], float))
    for i, z in enumerate(DATA["zones"]):
        n = noise(X, Z, 430, 11 + i * 4) * BORDER[0] + noise(X, Z, 165, 12 + i * 4) * BORDER[1] + noise(X, Z, 52, 13 + i * 4) * BORDER[2] + noise(X, Z, 19, 14 + i * 4) * BORDER[3]
        ax, az = np.abs(X - z["x"]) - z["w"] / 2 + 130, np.abs(Z - z["z"]) - z["h"] / 2 + 130
        box = np.hypot(X, Z) - 400 if z["id"] == "crownlands" else np.hypot(np.maximum(ax, 0), np.maximum(az, 0)) + np.minimum(np.maximum(ax, az), 0) - 130
        d = np.full((N, N), f32(2000), f32)
        for a in own[z["id"]]: d = np.minimum(d, np.hypot(X - a["x"], Z - a["z"]) - (330 if a["id"] == "aurenhal" else a["r"]))
        s = box * .45 + d * .55 + n
        hold = ss(62, 26, d)
        if trail[z["id"]]: t, = near_line([curve(p, 8) for p in trail[z["id"]]], 90, 0); hold = np.maximum(hold, ss(58, 24, t) * .75)
        q.append((s - 1200 * hold).astype(f32))
    for id_, x, z, r, m in TONGUES: q[ZI[id_]] = q[ZI[id_]] - 2 * m * ss(r * 1.5, r * .3, np.hypot(X - x, Z - z) + noise(X, Z, 70, 60) * 30)
    for name, x0, x1, left, right in BORDER_RIVERS:          # flowing on, `left` lies on its left hand
        p = np.array([r[:2] for r in next(r for r in RIVERS if r[0] == name)[2]], float); c = curve(p, 4.0); c = c[(c[:, 0] >= x0) & (c[:, 0] <= x1)]
        side, w = river_side(c)
        for ids, sign in ((left, 1), (right, -1)):
            for k in ids: q[ZI[k]] = q[ZI[k]] - w * np.clip(side * 6, -900, 900) * sign
    q = whole(np.stack(q)); L.zone = np.argmin(q, 0).astype(np.uint8)
    L.w = []
    for i in range(len(ZONES)): L.w.append(blur((L.zone == i).astype(f32), 26))
    t = sum(L.w)
    L.w = [w / t for w in L.w]
    e = np.zeros((N, N), bool)
    e[:, 1:] |= L.zone[:, 1:] != L.zone[:, :-1]; e[1:] |= L.zone[1:] != L.zone[:-1]
    L.edge = away(e[::2, ::2], 255, 4); L.edge = up(L.edge, 2, (N, N))


def river_side(c):
    """Metres from this line, above nought on its left hand (flowing on), and how much that counts: near it, and less past its two ends."""
    t = np.gradient(c, axis=0); t /= np.hypot(t[:, 0], t[:, 1])[:, None] + 1e-9; x, z = X[::4, ::4], Z[::4, ::4]; best = np.full(x.shape, 1e9); k = np.zeros(x.shape, int)
    for i in range(len(c)): d = np.hypot(x - c[i, 0], z - c[i, 1]); m = d < best; best[m] = d[m]; k[m] = i
    s = (x - c[k, 0]) * t[k, 1] - (z - c[k, 1]) * t[k, 0]; past = np.where((k == 0) | (k == len(c) - 1), np.abs((x - c[k, 0]) * t[k, 0] + (z - c[k, 1]) * t[k, 1]), 0)
    return up(np.clip(s, -400, 400).astype(f32), 4, (N, N)), up((ss(150, 50, best) * ss(110, 5, past)).astype(f32), 4, (N, N))


def whole(q):
    """Every zone in one piece, about its own places: what lies cut off from them goes to a neighbour."""
    for _ in range(4):
        zone = np.argmin(q, 0); lost = 0
        for i, n in enumerate(ZONES):
            m = zone == i; c = m[::4, ::4]; seen = np.zeros(c.shape, bool)
            for a in list(AREAS.values()) + list(HUBS.values()):
                if a["zone"] == n: seen[int((a["z"] + HALF) / STEP / 4), int((a["x"] + HALF) / STEP / 4)] = True
            old = -1
            while old != seen.sum():
                old = seen.sum()
                for _k in range(12):
                    g = seen.copy(); g[1:] |= seen[:-1]; g[:-1] |= seen[1:]; g[:, 1:] |= seen[:, :-1]; g[:, :-1] |= seen[:, 1:]; seen = g & c
            cut = m & ~(np.kron(seen, np.ones((4, 4), bool))[:N, :N] | (away(seen, 24, 2 * 4 / STEP * 1.0)[:, :].repeat(4, 0).repeat(4, 1)[:N, :N] < 9)); lost += int(cut.sum()); q[i][cut] = 9e5
        if lost == 0: break
    return q


def z_(L, **k):
    """A field from one number a zone: z_(L, dragonspine=1, frostfang=.5), else 0 (or `other`)."""
    o = k.pop("other", 0.0); out = np.zeros((N, N), f32)
    for i, n in enumerate(ZONES): out += L.w[i] * f32(k.get(n, o))
    return out


def discs(ids, grow=0.0, ragged=0.0, narrow={}):
    """Metres outside the nearest of these places (under nought: inside), and its height."""
    d = np.full((N, N), f32(400), f32); h = np.zeros((N, N), f32)
    rx = X + noise(X, Z, 90, 21) * ragged * .3; rz = Z + noise(X, Z, 90, 22) * ragged * .3; bump = (noise(X, Z, 84, 23) * .62 + noise(X, Z, 31, 24) * .24) * ragged
    for i in ids:
        x, z = spot(i); q = np.hypot(rx - x, rz - z) - (narrow.get(i, PLACE[i]["r"]) + grow) + bump; m = q < d
        d[m] = q[m]; h[m] = HIGH[i]
    return d, h


def even(h, s, steep, pins, hold=None):
    """A way's heights: soft, and nowhere steeper than `steep` where that can be."""
    keep = ~np.isnan(pins); h = np.where(keep, pins, h)
    k = np.flatnonzero(keep); lo = np.interp(s, s[k], pins[k]) if len(k) else h
    for r in range(570):
        m = h.copy(); m[1:-1] = (h[:-2] + h[2:]) * 0.5
        h = h + (m - h) * 0.8
        if r < 500: h[keep] = pins[keep]
        else:
            h[0] = pins[0] if keep[0] else h[0]; h[-1] = pins[-1] if keep[-1] else h[-1]
            if hold is not None: h[hold] = pins[hold]
        if r % 40 == 39:                 # what is too steep leans towards the even way between the pins
            g = np.abs(np.diff(h)) / np.maximum(np.diff(s), .1); bad = np.zeros(len(h)); bad[1:] = g > steep; bad = np.convolve(np.pad(bad, 20), np.ones(41) / 20, "valid").clip(0, 1)
            h = h + (lo - h) * bad * 0.35
            if r < 500: h[keep] = pins[keep]
    return h


def ways(L, F0):
    """Roads, then trails, then rivers: lines of x, z, height (and half width, face)."""
    L.roads = []; L.trails = []; L.rivers = []
    rng = np.random.default_rng(3)

    def wiggle(p, much, wide=42):
        s = length(p); n = np.stack([np.gradient(p[:, 1]), -np.gradient(p[:, 0])], 1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-6
        a = noise(s[None].repeat(2, 0).astype(f32), np.full((2, len(s)), rng.random() * 900, f32), wide, 31)[0] * much * ss(0, 30, np.minimum(s, s[-1] - s))
        p = p.copy(); p[:, :2] += n * a[:, None]; return p

    for r in RIVERS:
        name, deep, pts = r; p = np.array([(q[0], q[1], q[2], q[3] if len(q) > 3 else np.nan) for q in pts], float)
        c = curve(p[:, :3], 4.0); c = wiggle(wiggle(c, 13.0 if name in ("sun_river", "troll_water", "moon_out", "night_water") else 7.0, 105), 4.0); s = length(c)
        k = np.flatnonzero(~np.isnan(p[:, 3])); at_ = [np.argmin(np.hypot(c[:, 0] - p[i, 0], c[:, 1] - p[i, 1])) for i in k]
        f = np.interp(s, s[at_], p[k, 3]); f = np.minimum.accumulate(f)
        g = f.copy()
        for _ in range(60): g[1:-1] = (g[:-2] + g[1:-1] * 2 + g[2:]) * .25
        L.rivers.append(dict(name=name, deep=deep, p=np.column_stack([c[:, 0], c[:, 1], np.maximum(c[:, 2], 1.2), np.minimum.accumulate(g)])))

    L.bridges = []

    def cross(p, wide, name):
        """Where a way goes over a river: the way comes to the water's face and the river grows narrow."""
        s = length(p); out = []
        for r in L.rivers:
            q = r["p"]
            for i in range(0, len(p) - 1):
                a, b = p[i, :2], p[i + 1, :2]; d = np.hypot(q[:, 0] - a[0], q[:, 1] - a[1])
                j = int(np.argmin(d))
                if d[j] > 9: continue
                for j2 in (j - 1, j):
                    if j2 < 0 or j2 + 1 >= len(q): continue
                    c, e = q[j2, :2], q[j2 + 1, :2]; m = np.array([b - a, c - e]).T
                    if abs(np.linalg.det(m)) < 1e-6: continue
                    t = np.linalg.solve(m, c - a)
                    if 0 <= t[0] < 1 and 0 <= t[1] < 1:
                        out.append((i, r["name"], j2, float(q[j2, 3]), a + (b - a) * t[0], float(np.degrees(np.arctan2(*(b - a))))))
        return out

    def way(name, pts, wide, much, steep, road):
        p0 = points(pts); c = wiggle(curve(p0[:, :2], 3.0), much); s = length(c)
        h = look(F0, c[:, 0], c[:, 1]).astype(float); pins = np.full(len(c), np.nan)
        for i, q in enumerate(p0):
            j = int(np.argmin(np.hypot(c[:, 0] - q[0], c[:, 1] - q[1])))
            if not np.isnan(q[2]):                      # a place: level all over its middle
                r = FLAT.get(pts[i], PLACE[pts[i]]["r"] * .3) if isinstance(pts[i], str) else 1
                m = np.hypot(c[:, 0] - q[0], c[:, 1] - q[1]) < r; pins[m] = q[2]; pins[j] = q[2]
            elif i in (0, len(p0) - 1) and L._lines:     # it leaves another way: at its height
                best = min(((np.hypot(l[:, 0] - q[0], l[:, 1] - q[1]).min(), k) for k, l in enumerate(L._lines))); l = L._lines[best[1]]
                if best[0] < 26:
                    k = int(np.argmin(np.hypot(l[:, 0] - q[0], l[:, 1] - q[1]))); c[j, :2] = l[k, :2]; pins[j] = l[k, 2]
        for hub in HUBS.values():
            if hub["id"] == "aurenhal": continue
            m = np.hypot(c[:, 0] - hub["x"], c[:, 1] - hub["z"]) < hub["r"] * 0.8; pins[m] = HIGH[hub["id"]]
        m = np.hypot(c[:, 0], c[:, 1]) < 296; pins[m] = 45.0
        for i, rn, j, f, at_, yaw in cross(c, wide, name):
            deep = rn == "troll_water" and at_[0] < -1000
            m = np.abs(s - s[i]) < (12 if not deep else 5)
            if deep:                                       # straight over a hanging bridge, or he steps off its side
                a = np.radians(yaw); u, v = c[:, 0] - at_[0], c[:, 1] - at_[1]; o = (u * np.cos(a) - v * np.sin(a)) * ss(44, 28, np.abs(s - s[i])); c[:, 0] -= o * np.cos(a); c[:, 1] += o * np.sin(a)
            else: pins[m] = f + (1.5 if road else 0.35)
            L.bridges.append(dict(id="%s_%d" % (name, len(L.bridges)), way=name, river=rn, x=float(at_[0]), z=float(at_[1]), yaw=yaw % 180, face=f, road=road, gorge=deep, j=j))
        hold = np.zeros(len(c), bool)
        if not road:                                       # where a trail goes over an earlier one: at its height, or there is a wall in the way
            for l in L._lines:
                d = np.hypot(c[:, 0, None] - l[None, :, 0], c[:, 1, None] - l[None, :, 1]); j = int(d.min(1).argmin()); k = int(d[j].argmin())
                if d[j, k] < 3 and 12 < s[j] < s[-1] - 12 and np.isnan(pins[max(0, j - 8):j + 9]).all(): m = np.abs(s - s[j]) < 5; pins[m] = l[k, 2]; hold |= m
        h = even(h, s, steep, pins, hold)
        g = np.abs(np.diff(h)) / np.maximum(np.diff(s), .1)
        if g.max() > steep * 1.7: L.faults.append("way %s is steep: %.0f %% near %d, %d" % (name, g.max() * 100, c[g.argmax(), 0], c[g.argmax(), 1]))
        l = np.column_stack([c, h]); L._lines.append(l)
        return dict(name=name, wide=wide, p=l)

    L._lines = []
    for (a, b), mid in ROADS.items():
        A = [a] + list(mid) + [b]
        if a == "aurenhal": A = A[1:]
        if b == "aurenhal": A = A[:-1]
        L.roads.append(way(a + "-" + b, A, 4.2, 3.5, 0.12, True))
    for name, wide, pts in TRAILS: L.trails.append(way(name, pts, wide, 3.0, 0.24, False))
    for b in L.bridges:                                    # the river is narrow under its bridge
        r = next(r for r in L.rivers if r["name"] == b["river"])["p"]; s = length(r); d = np.abs(s - s[b["j"]])
        want = 4.4 if b["road"] else 3.0
        r[:, 2] = np.minimum(r[:, 2], want + np.maximum(0, d - 8) * 0.22) if b["road"] else r[:, 2]
        b["half"] = 12.0 if b["gorge"] else float(r[b["j"], 2])


def kept_away():
    m = np.zeros((N, N), bool)
    for x, z in KEPT.values(): m[int(round((z + HALF) / STEP)), int(round((x + HALF) / STEP))] = True
    return away(m, 30)


def build(quick=False, say=print):
    L = Land(); L.faults = []
    L.kd = kept_away(); zones(L); say("  zones")
    base = z_(L, sunblossom=27, moonwhisper=46, dragonspine=125, crownlands=46, goldsands=36, mistveil=1.2, frostfang=140, stormcoast=18, evernight=74)
    # the coast, first as a line
    wx = X + noise(X, Z, 130, 41) * 16 + noise(X, Z, 34, 42) * 6; wz = Z + noise(X, Z, 130, 43) * 16 + noise(X, Z, 34, 44) * 6
    land = inside(COAST, wx, wz)
    for x, z, r, g in ISLES: land |= np.hypot(X - x, Z - z) < r * (1 + noise(X, Z, r * 1.1, 45) * g * 1.6 + noise(X, Z, r * .4, 46) * g * .5)
    for x, z, r, g in SOUNDS: land &= ~(np.hypot(X - x, Z - z) < r * (1 + noise(X, Z, r * 1.1, 47) * g * 1.6))
    C = signed(land, 190)
    L.coast = C
    base = np.where(C < 60, mix(np.minimum(base, 4), base, ss(-10, 60, C)), base).astype(f32)

    # the floor: once through the places, then through the ways as well
    da, ha = discs(FIELDS, 0, 36); dw, _ = discs(FIELDS, 0, 60, NARROW); dl, hl = discs(LAIRS); dh, hh = discs(HUBS)
    val = np.zeros((N, N), f32); wei = np.zeros((N, N), f32)

    def pin(d, h, w): m = w > wei; val[m] = h[m]; wei[m] = w[m]
    pin(da, ha, ss(-8, -34, da)); pin(dl, hl, ss(8, -4, dl)); pin(dh, hh, ss(12, -6, dh))
    v8 = lambda: (down(val * wei, 4) / (down(wei, 4) + 1e-6), np.clip(down(wei, 4) * 1.6, 0, 1) * (down(wei, 4) > .02))
    v, w = v8(); b8 = down(base, 4)
    F0 = up(floor_through(v, w, b8, 1 / 210 ** 2, 8.0), 4, (N, N)); say("  floor, places")
    ways(L, F0); say("  ways: %d roads, %d trails, %d crossings" % (len(L.roads), len(L.trails), len(L.bridges)))
    dr, hr = near_line([r["p"] for r in L.roads], 210); dt, ht = near_line([r["p"] for r in L.trails], 210)
    dv, vw, vf, vd = near_line([np.column_stack([r["p"], np.full(len(r["p"]), r["deep"])]) for r in L.rivers], 210, 3)
    L.dr, L.dt, L.dv, L.da, L.dl, L.dh = dr, dt, dv, da, dl, dh
    pin(dr, hr, ss(20, 6, dr)); pin(dt, ht, ss(16, 5, dt)); pin(dv, vf + 1.4, ss(vw + 12, vw + 2, dv) * 0.98)
    v, w = v8(); F = up(floor_through(v, w, b8, 1 / 230 ** 2, 8.0), 4, (N, N)); F = blur(F, 9); L.floor = F; say("  floor, ways")

    # how far from where one walks
    rag = noise(X, Z, 48, 25) * 7 + noise(X, Z, 19, 26) * 2.5; cx, cz = spot("stinger_canyon"); can = ss(185, 120, np.hypot(X - cx, Z - cz)); L.canyon = can
    d_way = np.minimum(dr - 17 + rag, dt - 11 + rag * .8 - can * 7); d_way = np.minimum(d_way, dv - vw - 8 + rag * .7)
    W = np.minimum(np.minimum(d_way, dw + 2), np.minimum(dl - 7 + np.maximum(rag, -4), dh - 14 + rag)); W = np.minimum(W, 200)
    a_ = np.clip(W * .5, 0, 24); W2 = look(np.maximum(W, 0), X + noise(X, Z, 75, 51) * a_ * 1.5, Z + noise(X, Z, 75, 52) * a_ * 1.5); W2 = np.where(W < 2, np.maximum(W, 0), W2); L.walk = W
    free = ss(0, 30, np.minimum(np.minimum(dr - 5, dt - 4), np.minimum(dl - 2, dh)))            # nought on ways, at lairs and hubs
    inn = ss(8, -20, da)                                                                              # in an area
    calm = free * (1 - 0.5 * inn)

    # masses between and round the zones
    A = np.zeros((N, N), f32)
    bx = X + noise(X, Z, 160, 53) * 34; bz = Z + noise(X, Z, 160, 54) * 34
    for x, z, rx, rz, t, h in MASSIF:
        if h <= 0: continue
        c, s = np.cos(np.radians(t)), np.sin(np.radians(t)); u = ((bx - x) * c + (bz - z) * s) / rx; q = (-(bx - x) * s + (bz - z) * c) / rz
        A += (ss(1.25, .25, np.sqrt(u * u + q * q)) * h) ** 3
    sw = np.interp(AX, *np.array(RIM_WEST).T).astype(f32)[:, None]; sn = np.interp(AX, *np.array(RIM_NORTH).T).astype(f32)[None]
    ex, ez = X + HALF, Z + HALF; ex = ex + (noise(X, Z, 210, 64) * 95 + noise(X, Z, 70, 65) * 26) * ss(20, 110, ex); ez = ez + (noise(X, Z, 210, 66) * 95 + noise(X, Z, 70, 67) * 26) * ss(20, 110, ez)      # the rim's foot wanders
    A += (ss(250, 30, ex) * sw * 250) ** 3 + (ss(220, 30, ez) * sn * 230) ** 3
    hb = z_(L, dragonspine=78, frostfang=88, evernight=62, goldsands=44, crownlands=36, stormcoast=44, moonwhisper=34, sunblossom=24, mistveil=8)      # hills that follow the borders, with gaps
    A += (ss(90, 14, L.edge + noise(X, Z, 60, 68) * 24) * ss(-.24, .2, noise(X, Z, 240, 69)) * hb) ** 3
    A = np.cbrt(A); rug = z_(L, dragonspine=1, frostfang=1, evernight=.75, stormcoast=.6, crownlands=.25, moonwhisper=.3, goldsands=.35)
    A *= ss(-5, 50, C)
    A += z_(L, dragonspine=70, frostfang=52) * ss(20, 80, W2)                                 # in the mountains whatever is no way is a mountain
    R = ridged(X + noise(X, Z, 120, 55) * 24, Z + noise(X, Z, 120, 56) * 24, 270, 5, 57); R2 = ridged(X, Z, 95, 4, 63)
    steep = mix(0.42, 1.5, rug); lift = A * (1 - np.exp(-W2 * steep / np.maximum(A, 6)))
    M = lift * mix(0.85 + 0.35 * fbm(X, Z, 150, 3, 58), 0.42 + 0.72 * R + 0.22 * R2, np.clip(rug * 1.3, 0, 1))
    sand = L.w[ZI["goldsands"]]
    # mesas: flat tops, walls in layers
    mn = fbm(X, Z, 210, 3, 59) * .8 + noise(X, Z, 48, 60) * .12; top = ss(0, 1, np.clip((mn + ss(12, 70, W2) * .55 + A / 160 - .42 + can * .5) / .16, 0, 1)) * ss(mix(8, 1, can), mix(26, 9, can), W2)
    lay = top * 3.0; k = np.floor(lay); lay = (k + ss(.12, .62, lay - k)) / 3.0
    mesa = lay * (20 + 30 * ss(-.3, .6, noise(X, Z, 330, 61)) + A * .35)
    M = mix(M * .5, mesa, np.clip(sand * 1.5 - .3, 0, 1)) * np.clip(sand * 3, 0, 1) + M * (1 - np.clip(sand * 3, 0, 1))
    say("  masses")

    # each zone's own unevenness
    H = F.copy(); w = L.w
    g = lambda i: w[ZI[i]]
    H += g("sunblossom") * calm * (fbm(X, Z, 270, 3, 71) * 15 + noise(X, Z, 85, 74) * 3.2)
    hollow = noise(X, Z, 95, 75); H += g("moonwhisper") * calm * (fbm(X, Z, 210, 3, 76) * 13 - ss(.1, .75, hollow) * 6.5 + ss(.15, .7, -hollow) * 3.5)
    H += g("crownlands") * calm * fbm(X, Z, 230, 3, 80) * 9
    H += (g("dragonspine") + g("frostfang")) * calm * (fbm(X, Z, 170, 3, 83) * 12)
    H += g("stormcoast") * calm * (fbm(X, Z, 160, 3, 86) * 11) * ss(0, 60, C)
    H += g("evernight") * calm * (fbm(X, Z, 200, 3, 89) * 15 + noise(X, Z, 60, 92) * 2)
    # dunes: long, one side soft, one steep, their crests broken
    ph = (X * .82 + Z * .57 + noise(X, Z, 260, 94) * 95 + noise(X, Z, 70, 95) * 10) / 118; s = ph - np.floor(ph)
    dune = np.where(s < .74, ss(0, .74, s), 1 - ss(.74, 1.0, s) ** .9); big = np.clip(.62 + fbm(X, Z, 230, 2, 96) * 1.1, .1, 1.2)
    ph2 = (X * .7 + Z * .71 + noise(X, Z, 120, 97) * 40) / 41; s2 = ph2 - np.floor(ph2); d2 = np.where(s2 < .7, ss(0, .7, s2), 1 - ss(.7, 1, s2))
    H += g("goldsands") * (dune * big * 10.5 + d2 * 1.5 - 3) * calm * ss(60, 5, M)
    # the marsh: humps and pools at the sea's own height
    mar = g("mistveil"); wet = fbm(X, Z, 58, 3, 98, .55) * 4.6 + noise(X, Z, 170, 101) * 1.2; chan = np.minimum(np.abs(noise(X + noise(X, Z, 60, 103) * 16, Z, 150, 102)), np.abs(noise(X, Z + noise(X, Z, 50, 105) * 14, 115, 104)) * 1.2); wet = wet - ss(.115, .02, chan) * 2.6 * (1 - inn * .55) * ss(5, 2.2, F)
    marsh = np.maximum(F + (wet - 1.0 + inn * .75) * free, -1.5 + wet * .12)
    H = mix(H, marsh, ss(.35, .8, mar))
    say("  each zone's own")

    H += M
    # terraces of ice and broken cliffs: the slope drawn together into steps along bent lines, never on a way
    for zone, tall, much, sd in (("frostfang", 15.0, .8, 110), ("evernight", 11.0, .62, 113), ("dragonspine", 17.0, .45, 116)):
        q = (H + noise(X, Z, 130, sd) * 9 + noise(X, Z, 24, sd + 1) * 1.6) / tall; k = np.floor(q); st = (k + ss(.36, .66, q - k)) * tall - (H + (q * tall - H)) + 0
        amount = g(zone) * much * free * (1 - inn * .55) * ss(-.25, .25, noise(X, Z, 240, sd + 2)) * ss(120, 40, M)
        H += st * amount
    L.mount = M

    # rain on the mountains
    big = ss(4, 26, M); where = np.clip(big * (.05 + .95 * rug ** 1.5) * (1 - np.clip(sand * 2, 0, 1) * .8), 0, 1) * ss(-4, 14, C)
    H = slide(H, where, 1.7, 12)
    if not quick:
        H = rain(H, where, 1500000, 52, 75000); say("  rain")
    H = slide(H, where, 1.9, 8)
    # crags and mounds in the areas, the great trees' roots
    rng = np.random.default_rng(12); L.knolls = []
    for id_, (cnt, r0, r1, h0, h1, hard) in KNOLLS.items():
        x, z = spot(id_); got = []
        for _ in range(400):
            if len(got) >= cnt: break
            a = rng.random() * 6.283; q = PLACE[id_]["r"] * (.28 + .68 * rng.random() ** .7); r = rng.uniform(r0, r1); x1, z1 = x + np.cos(a) * q, z + np.sin(a) * q
            if at(L.kd, x1, z1) < 7 or min(at(dr, x1, z1), at(dt, x1, z1)) < r + 6 or at(dv - vw, x1, z1) < r + 5 or any(np.hypot(x1 - b, z1 - c) < r + d + 9 for b, c, d in got): continue
            got.append((x1, z1, r)); d = np.hypot(X - x1, Z - z1); m = d < r * 1.6; t = rng.uniform(h0, h1); e = d[m] / r + noise(X[m][None], Z[m][None], r * .9, 125)[0] * .34 + noise(X[m][None], Z[m][None], r * .35, 126)[0] * .10
            H[m] += t * (ss(1.0, .62, e) * .82 + ss(.7, .2, e) * .18 if hard else ss(1.1, .1, e)); L.knolls.append((x1, z1, r, hard))
    L.crag = np.zeros((N, N), f32)
    for x1, z1, r, hard in L.knolls:
        if hard: L.crag = np.maximum(L.crag, ss(1.18, .78, np.hypot(X - x1, Z - z1) / r + noise(X, Z, 9, 128) * .22))
    L.greats = []; ls = []; moon = g("moonwhisper")
    for a in np.arange(-HALF, HALF, 44.0):
        for b in np.arange(-HALF, HALF, 44.0):
            x, z = a + rng.uniform(0, 30), b + rng.uniform(0, 30)
            if at(moon, x, z) < .7 or at(L.kd, x, z) < 9 or at(M, x, z) > 14 or min(at(dr, x, z), at(dt, x, z)) < 13 or at(dl, x, z) < 14 or at(dh, x, z) < 4 or at(dv - vw, x, z) < 12 or at(C, x, z) < 40 or at(noise(X, Z, 130, 127), x, z) < -.12 or any(np.hypot(x - q[1], z - q[2]) < q[3] + 9 for q in LAKES): continue
            big_ = rng.uniform(.9, 1.4); L.greats.append((x, z, big_)); t0 = rng.random() * 6.283; k = int(rng.integers(5, 8))
            for i in range(k):
                an = t0 + i * 6.283 / k + rng.uniform(-.25, .25); ln = rng.uniform(12, 25) * big_; bend = rng.uniform(-.75, .75); ls.append(np.array([(x + np.cos(an + bend * u * u) * ln * u, z + np.sin(an + bend * u * u) * ln * u, (1.9 * (1 - u) ** .8 + .12) * big_, 3.4 * (1 - u * .55)) for u in (.06, .25, .45, .65, .85, 1.0)]))
    r2 = np.random.default_rng(13)
    for id_, (cnt, r0, r1, h0, h1, hard) in CRAGS.items():
        x, z = spot(id_); got = [(a_, b_, c_) for a_, b_, c_, _h in L.knolls]; new = 0
        for _ in range(500):
            if new >= cnt: break
            a = r2.random() * 6.283; q = PLACE[id_]["r"] * (.3 + .85 * r2.random()); r = r2.uniform(r0, r1); x1, z1 = x + np.cos(a) * q, z + np.sin(a) * q
            if at(L.kd, x1, z1) < r + 8 or min(at(dr, x1, z1), at(dt, x1, z1)) < r + 5 or at(C, x1, z1) < 5 or at(dl, x1, z1) < r + 8 or any(np.hypot(x1 - b, z1 - c) < r + d + 7 for b, c, d in got): continue
            got.append((x1, z1, r)); new += 1; L.knolls.append((x1, z1, r, 1)); d = np.hypot(X - x1, Z - z1); m = d < r * 1.6; t = r2.uniform(h0, h1); e = d[m] / r + noise(X[m][None], Z[m][None], r * .9, 125)[0] * .34 + noise(X[m][None], Z[m][None], r * .35, 126)[0] * .10
            H[m] += t * (ss(1.0, .55, e) * .8 + ss(.6, .2, e) * .2); L.crag = np.maximum(L.crag, ss(1.18, .78, d / r + noise(X, Z, 9, 128) * .22))
    d, rh, rw_ = near_line(ls, 6, 2); H += rh * ss(1, .12, d / np.maximum(rw_, .5)) * ss(3, 8, np.minimum(dr, dt)); L.root = ss(1.1, .5, d / np.maximum(rw_, .5)) * (rh > .1)
    # small things of the ground, everywhere but on ways
    H += (fbm(X, Z, 24, 3, 120) * 1.1 + noise(X, Z, 7, 123) * .12) * free * mix(1, 1.8, np.clip(big, 0, 1)) * mix(1, .35, np.maximum(mar, sand)) * ss(-3, 10, C)

    # the coast: here a beach, there a cliff
    cl = ss(-.12, .3, noise(X, Z, 210, 130) + z_(L, moonwhisper=.3, evernight=.6, goldsands=.45, stormcoast=.28, sunblossom=-.12, mistveil=-1))
    for x, z, r, a in ((840, -1090, 150, 1), (1452, -962, 80, 1), (660, -900, 130, -1), (880, -880, 90, -1), (1090, -900, 150, -1), (1270, -1060, 130, -.6), (1080, -1196, 130, -.5), (1206, -1376, 90, -1), (1350, -800, 150, -1), (560, 1440, 140, -1), (-60, 1450, 90, -1)):
        cl = np.clip(cl + a * ss(r * 1.2, r * .6, np.hypot(X - x, Z - z)), 0, 1)
    c = np.maximum(C, 0); gs = g("stormcoast"); H += gs * cl * ss(3, 15, c) * ss(125, 40, c) * ss(10, 45, np.minimum(np.minimum(dr, dt), dl)) * (1 - inn * .75) * (9 + 10 * ss(-.2, .4, noise(X, Z, 120, 133)))      # bluffs over the surf
    low = .25 + c * .06 + (c / 42) ** 2.6 * 6; high = .4 + np.minimum(c, 6) * .25 + np.maximum(c - 4, 0) * 1.7
    cap = mix(low, high, cl); m = cap < H + 3
    L.cliff = cl; k = np.clip(.5 + .5 * (H - cap) / 3, 0, 1); H = np.where(C < 188, mix(H, cap, k) - 3 * k * (1 - k) * ss(0, 6, c), H)
    sea = -.3 + np.minimum(C, 0) * mix(.075, .2, cl) + noise(X, Z, 55, 131) * .8 * ss(0, -30, C); sea = np.maximum(sea, -26 + noise(X, Z, 90, 132) * 3)
    rim = np.minimum(HALF - np.abs(X), HALF - np.abs(Z)); n5 = noise(X, Z, 58, 134) + noise(X, Z, 17, 135) * .25; sk = ss(.27, .42, n5) * ss(-12, -30, C) * ss(-175, -120, C) * ss(70, 120, rim) * gs
    sea = mix(sea, 1.2 + 11 * ss(.3, .75, n5) + noise(X, Z, 9, 136) * 1.3, sk); L.crag = np.maximum(L.crag, ss(.4, .8, sk)); sea = sea - ss(70, 8, rim) * 7; H = np.where(C < 0, sea, H).astype(f32); say("  coast")      # and nobody wades out

    rg = noise(X, Z, 46, 27) * 14 + noise(X, Z, 15, 28) * 4; H += np.maximum(ss(30, 4, X + HALF + rg) * (sw > .01), ss(30, 4, Z + HALF + rg) * (sn > .01)) * 90 * ss(-4, 3, C)      # nobody climbs out
    # chasms and the gorge
    for pts, hw, deep in CHASMS:
        d, = near_line([curve(np.array(pts, float), 4)], 60, 0); e = hw * (1 + noise(X, Z, 26, 140) * .55) - ss(16, 5, np.minimum(np.minimum(dr, dt), dl + 8)) * 40
        L.chasm = np.minimum(getattr(L, "chasm", np.full((N, N), f32(60), f32)), d - e)
        H -= ss(1.5, -hw * .75, d - e) * deep
    for name, x_to, hw, deep in GORGES:
        p = next(r for r in L.rivers if r["name"] == name)["p"]; d, = near_line([p[p[:, 0] < x_to]], 90, 0); e = hw * (1 + noise(X, Z, 34, 141) * .3); L.gorge = d - e

    # level ground: hubs, lairs, areas a little, ways
    small = noise(X, Z, 19, 142) * .10
    inner = blur(H, 14); H = mix(H, inner, inn * .45 * (1 - np.clip(mar * 1.4, 0, 1)))
    # the round lake, with four tongues of land on which the roads come to the bridges (two of 40 m, r 204 to 284: Chuck)
    q = np.hypot(X, Z); av = np.minimum(np.abs(X), np.abs(Z)) + noise(X, Z, 34, 153) * 3.0
    ro = 334 + noise(X, Z, 130, 151) * 28 + noise(X, Z, 40, 152) * 6
    end = 270 + ss(9, 22, av) * 64; ro = np.where(av < 60, np.minimum(ro, end + np.maximum(av - 12, 0) * .9), ro)
    ds = np.minimum(blur(ro - q, 4), q - 206); L.lake = ds
    bed = LAKE - .1 - ss(0, 44, ds) * 7.5; bank = LAKE + .05 + np.minimum(np.maximum(-ds, 0) * .15, 2.8)
    H = np.where(ds > 0, bed, np.where(q > 250, mix(bank, H, ss(5, 48, -ds)), H))
    ax_ = np.minimum(np.abs(X), np.abs(Z)); H = np.where((ds > 0) & (ax_ < 9), np.maximum(H, LAKE - .85 - 4 * (1 - ss(9, 4.5, ax_))), H)      # shallow under the bridges
    m = ss(24, 0, dh) * (q > 420); H = mix(H, hh + small, m)
    m = ss(12, -6, dl); H = mix(H, hl + small * .6, m)
    out = ss(6, -10, C) * (4.5 * ss(-.1, .5, noise(X, Z, 17, 154)) + 1.5 * ss(0, .4, noise(X, Z, 7, 155)))      # through the sea on a bank that is now broad, now narrow
    m = ss(11, 0, dt - 2.6 - out) * (dl > -6); H = mix(H, np.maximum(ht, .75) + small - .5 * ss(2, 9, dt) * (out > 0) * ss(6, -10, C), m * .96)
    m = ss(15, 0, dr - 3.6) * (q > 268); H = mix(H, np.maximum(hr, 1.0) + small, m * .97)
    keep_ = H
    H, L.pave, L.bare = (v.astype(f32) for v in flat.apply(H, X, Z)); L.flat = np.zeros((N, N), f32)
    for r in flat.ROWS: L.flat = np.maximum(L.flat, ss(r["r"] + 4, r["r"] - 3, np.hypot(X - r["x"], Z - r["z"])))
    # about every lair a broken rise, open where one comes in between two horns, an alcove for the throne and a high back behind it
    L.den = np.full((N, N), f32(400), f32)
    for id_ in LAIRS:
        x, z = spot(id_); d = np.hypot(X - x, Z - z); L.den = np.minimum(L.den, d); k = np.argmin(np.where((d > 24) & (d < 34), dt, 999)); j, i = divmod(int(k), N); e = np.arctan2(AX[i] - x, AX[j] - z); tall, hard = RIMS[PLACE[id_]["zone"]]
        m = d < 70; xx, zz, dd = X[m], Z[m], d[m]; nn = lambda wide, sd: noise(xx[None], zz[None], wide, sd)[0]; off = np.abs((np.arctan2(xx - x, zz - z) - e + np.pi) % (2 * np.pi) - np.pi); back = ss(2.35, 2.8, off); foot = FLOOR + 1.5 + 7.5 * back; q = dd + np.maximum(nn(17, 170), -.1) * 7
        up1 = ss(foot, foot + 8, np.minimum(q, dd + 3)) * ss(66, 48, q); brk = np.maximum(.22 + .78 * ss(-.28, .12, nn(24, 171)), back); rise = tall * up1 * brk * (1 + .7 * back + .25 * nn(11, 172))
        for s_ in (-1, 1): a = e + s_ * .37; rise = np.maximum(rise, tall * 1.25 * ss(8.5, 3.0, np.hypot(xx - x - np.sin(a) * 38, zz - z - np.cos(a) * 38) + nn(7, 173) * 2) * ss(FLOOR, FLOOR + 3, dd))
        rise = rise * ss(5.5, 11, dt[m]) * ss(2, 12, C[m]) * ss(4, 9, L.kd[m]); H[m] += rise; L.crag[m] = np.maximum(L.crag[m], ss(.42, .75, rise / tall + nn(9, 174) * .2) * hard)
    # pools among the rocks where the tide comes in
    x, z = spot("tidepools"); near_ = ss(135, 100, np.hypot(X - x, Z - z)); tp = ss(.20, .34, noise(X, Z, 17, 175) + noise(X, Z, 6, 176) * .12) * np.maximum(near_, ss(60, 30, C) * ss(6, 14, C) * ss(3.2, 2.2, H) * L.w[ZI["stormcoast"]] * (cl < .4)) * ss(4, 10, np.minimum(np.minimum(dr, dt), L.kd - 4)) * ss(6, 16, np.minimum(dl, dh)) * (H < 4.5) * (C > 5)
    H = mix(H, -.55, tp); L.pools = tp > .2; L.crag = np.maximum(L.crag, ss(.02, .2, tp) * ss(.75, .4, tp) * .8)
    for r in flat.ROWS:                                 # what is cut square there grows into the land: a hill behind a cliff, a deep harbour before a quay, a ragged shore round Stiltmere
        for c_ in r.get("cliff", []):
            v, u = flat._face(c_, X, Z); v = -v; u = np.abs(u) + noise(X, Z, 34, 29) * 12 * ss(3, 14, v); roof = r["_y"] + c_["high"] * ss(-1, c_.get("steep", 5), v) + np.clip(v - 5, 0, 34) * 1.0 - np.maximum(v - 52, 0) * .9 - np.maximum(u - c_["wide"] / 2 + 8, 0) * 1.25 + (noise(X, Z, 36, 30) * 12 + noise(X, Z, 13, 32) * 3.5) * ss(5, 18, v)
            m = (v > 0) & (v < 130); H = np.where(m, np.maximum(H, np.minimum(roof, H + ss(5, 16, np.minimum(dr, dt)) * 200)), H)
        for c_ in r.get("bank", []):
            d = np.hypot(X - c_["x"], Z - c_["z"]); m = (d < 130) & (C < 0); H = np.where(m, np.minimum(H, -.35 + np.maximum(C, -14) * .34 * ss(130, 90, d)), H); H = np.where((C < 0) & (d < 130), np.maximum(H, -5.2 + noise(X, Z, 24, 33) * .8), H)
    sx, sz = spot("stiltmere"); q = np.hypot(X - sx, Z - sz) + noise(X, Z, 44, 34) * 26 + noise(X, Z, 15, 35) * 6; H = np.where(q < 74, np.minimum(H, mix(H, -.8, ss(74, 66, q) * ss(1, 7, np.minimum(dr, dt)))), H)
    if hasattr(L, "gorge"):
        k = ss(3, -11, L.gorge) * ss(-1, 8, dl) * ss(-1330, -1255, X); H = H - k * GORGES[0][3]
    say("  level ground")

    # rivers and lakes
    face = np.full((N, N), f32(-1000), f32)
    dg = L.gorge < 60
    e = dv - vw; near = e < 60
    bank = vf + .35 + np.maximum(e - 1, 0) * mix(.16, .5, ss(20, 60, M)); up_ = np.where(H > bank, mix(np.minimum(H, bank), H, ss(4, 46, e)), H)
    low_ = mix(vf + .3 + np.minimum(np.maximum(e, 0), 6) * .03, up_, ss(8, 26, e)); up_ = np.where(up_ < vf + .3, mix(up_, low_, ss(-4, 22, C)), up_)
    up_ = np.where(dg, np.where(H < vf + .3, mix(vf + .3, H, ss(5, 15, e)), np.where(e < 2, vf + .3, H)), up_)
    bed = vf - .08 - vd * np.clip(1 - (dv / np.maximum(vw, .5)) ** 2, 0, 1) ** .7; bed = np.where(e < 0, bed, mix(vf - .08, up_, ss(0, 2.6, e)))
    H = np.where(near & (C > -25), bed, H); H = np.where(near & (C <= -25) & (e < 0), np.minimum(H, bed), H)
    face = np.where((e < 7) & near, vf, face)
    face = np.where((L.lake > -8) & (q > 200), LAKE, face); L.river = e
    for name, x, z, r, f, deep, rag in LAKES:
        q = np.hypot(X - x, Z - z) / (r * (1 + noise(X, Z, r * 1.3, 160) * rag * 1.5 + noise(X, Z, r * .5, 161) * rag * .5)); o = (q - 1) * r
        m = o < 26
        b = np.where(q < 1, f - .05 - deep * (1 - q * q), mix(f + .02 + np.maximum(o, 0) * .11, H, ss(3, 24, o)))
        H = np.where(m, b, H); face = np.where(o < 6, f, face)
    x, z = spot("mirror_lake"); q = np.hypot(X - x, Z - z) + noise(X, Z, 60, 162) * 22 + noise(X, Z, 17, 163) * 4; L.ice = ss(100, 94, q)    # the frozen lake: level ground of ice
    H = mix(H, np.where(q < 100, HIGH["mirror_lake"] + noise(X, Z, 30, 164) * .05, HIGH["mirror_lake"] + .4 + (q - 100) * .1), ss(124, 101, q) * ss(0, 4, np.minimum(dr, dl)) * ss(1, 9, dt))
    # fords and what stands under a bridge
    for b in L.bridges:
        d = np.hypot(X - b["x"], Z - b["z"]); a = np.radians(b["yaw"]); along = (X - b["x"]) * np.sin(a) + (Z - b["z"]) * np.cos(a); side = np.abs((X - b["x"]) * np.cos(a) - (Z - b["z"]) * np.sin(a))
        if b["gorge"]: continue
        m = ss(7.5, 4, side) * ss(b["half"] + 12, b["half"] + 5, np.abs(along)); H = mix(H, np.maximum(H, b["face"] - (.55 if b["road"] else .3)), m)
    # the sea lies wherever the land is under it by the coast or in the marsh
    s0 = (H < 0) & ((C < 40) | (mar > .3) | L.pools); s0 = away(s0, 10) < 7; face = np.where(s0 & (face < -900), 0, face)
    H = np.where((H < .12) & (face < -900) & (C > 0), .12, H)
    wet_ = face > H; near6 = away(wet_, 12) <= 6.01; L.face = np.where(near6, face, f32(-1000)); L.water = wet_
    # points by the shore that the face does not reach yet take it from beside them
    miss = near6 & (L.face < -900)
    for _ in range(4):
        if not miss.any(): break
        p = np.pad(L.face, 1, constant_values=-1000); n_ = np.maximum.reduce([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]); L.face = np.where(miss, n_, L.face); miss = near6 & (L.face < -900)
    L.h = np.round(H.astype(f32) * 128) / 128; L.face = np.round(L.face * 128) / 128; L.F = F; L.free = free; L.inn = inn; L.mesa = mesa * np.clip(sand * 2, 0, 1); L.rug = rug
    L.face = shore.trim(L.face.astype(f32), L.h, say)      # what of the face would come out of dry ground
    L.vf = vf; L.vw = vw; L.hr = hr
    say("  water")
    return L
