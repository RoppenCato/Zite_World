"""What the land must be like where something is built: level rounds, the city's terraces, cliffs behind gates, quays. Owner: Chuck. Read by Ross's bake (tools/worldgen):

    import sys; sys.path.insert(0, "<...>/tools/places"); import flat
    H, pave, bare = flat.apply(H, X, Z)      # after the hills and before water, paint and plants. X, Z: metres, same shape as H (any step)
        H     the heights with all of flat.json worked in
        pave  0..1 where the ground is paved or trodden (ground2.png, blue)
        bare  0..1 where no tree and no bush may stand (things of mine stand there); grass may, where pave is 0

Rows of flat.json: {"id", "x", "z", "r": level so far, "soft": metres until it is the land's own again, "y": height or null ("as it lies": the land's own mean in the round), "pave": radius or 0, "bare": radius}
    and "cliff": {"x","z","yaw","wide","high","steep"}: a rock face that rises behind that line (yaw: the way the face LOOKS, degrees, 0 = south, 90 = east), "bank": the same downwards (a quay)
The city is not a row but a shape: `city(x, z)` below. Lake 40, the outer town 45, the second terrace 53, the third 61, the plaza 65."""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = json.load(open(os.path.join(HERE, "flat.json"), encoding="utf-8"))["rows"]
LAKE, T1, T2, T3, TOP = 40.0, 45.0, 53.0, 61.0, 65.0
R1, SHORE = 203.0, 213.0          # the outer town's edge (the wall stands at 196), the lake's shore


def rw(f):
    """The middle of the city wall: 196 at the four gates, wandering in and out between them."""
    q = np.radians(f)
    return 196 + 7 * np.sin(2 * q) ** 2 * np.cos(3 * q + 1.0)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the city: angles in degrees, 0 = east, 90 = south, 180 = west, 270 = north
def r2(f):
    """The edge of the second terrace."""
    q = np.radians(f)
    return 121 + 6 * np.sin(2 * q + .6) + 4 * np.sin(3 * q - 1.1)


def r3(f):
    q = np.radians(f)
    return 72 + 4 * np.sin(2 * q - .5) + 2.5 * np.sin(3 * q + 2)


def r4(f):
    q = np.radians(f)
    return 34 + 1.2 * np.sin(3 * q + .4)


BAND = 6.0       # each terrace rises in two steps of 4 m with a garden band between them, so wide
# The main way's slopes: (from angle, to angle, radius at each end, height at each end, half width). They lie OUTSIDE the terrace's edge and climb along it.
RAMPS = [
    dict(id="a", f0=104.0, f1=152.0, r=lambda f: r2(f) + 8.0, y0=T1, y1=T2, half=4.6),
    dict(id="b", f0=222.0, f1=275.0, r=lambda f: r3(f) + 7.5, y0=T2, y1=T3, half=4.2),
    dict(id="c", f0=20.0, f1=62.0, r=lambda f: r3(f) + 7.5, y0=T2, y1=T3, half=4.0),
    dict(id="d", f0=318.0, f1=352.0, r=lambda f: r2(f) + 8.0, y0=T1, y1=T2, half=4.4),
]


def city(x, z):
    """Height and how far it holds (0..1) for places round 0, 0."""
    x = np.asarray(x, float); z = np.asarray(z, float)
    r = np.hypot(x, z); f = np.degrees(np.arctan2(z, x)) % 360
    h = np.full(r.shape, T1)
    for e, lo, hi in ((r2(f), T1, T2), (r3(f), T2, T3)):
        mid = (lo + hi) / 2
        h = np.where(r < e + 1, np.maximum(h, lo + (mid - lo) * np.clip((e + 1 - r) / 2, 0, 1)), h)
        h = np.where(r < e - BAND + 1, np.maximum(h, mid + (hi - mid) * np.clip((e - BAND + 1 - r) / 2, 0, 1)), h)
    e = r4(f)
    h = np.where(r < e + 1, np.maximum(h, T3 + (TOP - T3) * np.clip((e + 1 - r) / 2, 0, 1)), h)
    for q in RAMPS:
        t = (f - q["f0"]) / (q["f1"] - q["f0"])
        c = q["r"](f)
        y = q["y0"] + (q["y1"] - q["y0"]) * np.clip(t, 0, 1)
        edge = r2(f) if q["y0"] == T1 else r3(f)
        on = (r > edge - BAND - 2) & (r < c + q["half"]) & (t >= -.02) & (t <= 1.0)
        h = np.where(on, np.maximum(h, y), h)
        # at its upper end the way turns in through the edge: a landing at the terrace's height
        land = (t > 1.0) & (np.radians(np.abs(f - q["f1"])) * c < 10.0) & (r < c + q["half"]) & (r > edge - BAND - 3)
        h = np.where(land, q["y1"], h)
    # shore: falls into the lake
    k = r - (rw(f) - 196)
    h = np.where(k > R1, T1 + (LAKE - 3.0 - T1) * ss(R1, SHORE + 3, k), h)
    # the harbour in the south-east: a level quay at the water, 41.2, outside the wall
    d = np.hypot(x - 158, z - 158)
    quay = (d < 26) & (k > R1 - 1)
    h = np.where(quay, np.maximum(h, 41.2 - 6 * np.clip((r - 226) / 2, 0, 1)), h)
    return h, 1 - ss(SHORE + 4, SHORE + 12, k)


def city_pave(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float)
    r = np.hypot(x, z)
    return (1 - ss(R1 - 6, R1 - 2, r)) * 1.0


def _face(q, x, z):
    """Along a line: how far before it (the way it looks) and how far to the side."""
    a = np.radians(q["yaw"])
    dx, dz = x - q["x"], z - q["z"]
    return dx * np.sin(a) + dz * np.cos(a), dx * np.cos(a) - dz * np.sin(a)


def apply(H, X, Z):
    H = np.array(H, dtype=float)
    pave = np.zeros(H.shape); bare = np.zeros(H.shape)
    for q in ROWS:
        d = np.hypot(X - q["x"], Z - q["z"])
        r, soft = q["r"], q.get("soft", 14)
        y = q.get("y")
        if y is None: y = float(H[d < r].mean())
        q["_y"] = y
        w = 1 - ss(r, r + soft, d)
        H = H + (y - H) * w
        if q.get("pave"): pave = np.maximum(pave, 1 - ss(q["pave"] - 2, q["pave"] + 2, d))
        bare = np.maximum(bare, 1 - ss(q.get("bare", r) - 1, q.get("bare", r) + 1, d))
        for kind in ("cliff", "bank"):
            for c in q.get(kind, []):
                v, u = _face(c, X, Z)
                side = 1 - ss(c["wide"] / 2, c["wide"] / 2 + c.get("fade", 14), np.abs(u))
                deep = 1 - ss(c.get("deep", 30), c.get("deep", 30) + 25, -v if kind == "cliff" else v)
                if kind == "cliff": H = np.where((v < 0) & (side * deep > 0), np.maximum(H, y + c["high"] * np.clip(-v / c.get("steep", 5), 0, 1) * side * deep), H)
                else: H = np.where((v > 0) & (side * deep > .02), np.minimum(H, y - c["low"] * np.clip(v / c.get("steep", 2), 0, 1) * np.minimum(1, side * deep * 3)), H)
    h, w = city(X, Z)
    H = H * (1 - w) + h * w
    pave = np.maximum(pave, city_pave(X, Z))
    r = np.hypot(X, Z)
    bare = np.maximum(bare, 1 - ss(208, 212, r))
    return H, np.clip(pave, 0, 1), np.clip(bare, 0, 1)
