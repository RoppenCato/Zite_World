"""The frames, buttons, places and grounds the boards are laid from, reckoned from heights and lit from the upper left:   python tools/ui/pieces.py [name,name]
They are grey: the colours come from the theme (game/ui/themes/*.json), so another colour needs nothing of this. Run it only to change a shape; then let Godot import once (sh tools/check.sh).
Each piece has a body (<name>.png) and, where it has metal on it, a trim (<name>_t.png). pieces.json tells how large each is in units of the interface (the picture is 900 of them high) and how far its corners reach.
"""
import json, os, sys
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "../../game/ui/art/")
K = 3                       # pixels a unit
FLAT = 0.74                 # how bright a surface is that lies flat: a theme's colour is what stands in the light
rng = np.random.default_rng(7)
spec, only = {}, set(",".join(sys.argv[1:]).split(",")) - {""}


def grid(w, h):
    y, x = np.mgrid[0:h * K, 0:w * K].astype(float)
    return (x + 0.5) / K, (y + 0.5) / K


def box(x, y, w, h, r=0.0, cut=0.0, inset=0.0):
    """How far inside a rounded (r) or cut-cornered (cut) rectangle each point lies; under 0 outside."""
    ax, ay = np.abs(x - w / 2) - (w / 2 - inset - r), np.abs(y - h / 2) - (h / 2 - inset - r)
    d = -(np.hypot(np.maximum(ax, 0), np.maximum(ay, 0)) + np.minimum(np.maximum(ax, ay), 0) - r)
    if cut:
        ax, ay = np.abs(x - w / 2), np.abs(y - h / 2)
        d = np.minimum(d, ((w / 2 - inset) + (h / 2 - inset) - cut - ax - ay) / np.sqrt(2))
    return d


def s(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(w, h, cells, seed, octaves=4, wide=1.0):
    """Clouds that join at the edges."""
    r = np.random.default_rng(seed)
    o, k, a = np.zeros((h, w)), cells, 1.0
    for _ in range(octaves):
        ny, nx = max(1, int(k)), max(1, int(k * wide))
        g = r.random((ny, nx))
        Y, X = np.arange(h) * ny / h, np.arange(w) * nx / w
        i, j = Y.astype(int), X.astype(int)
        fy, fx = s(0, 1, Y - i)[:, None], s(0, 1, X - j)[None, :]
        q = lambda a_, b_: g[np.ix_(a_ % ny, b_ % nx)]
        o += a * ((q(i, j) * (1 - fx) + q(i, j + 1) * fx) * (1 - fy) + (q(i + 1, j) * (1 - fx) + q(i + 1, j + 1) * fx) * fy - 0.5)
        k, a = k * 2, a * 0.5
    return o


def lit(h, gloss=0.0, wrap=False, deep=1.0):
    """A height (in units) seen from above, lit from the upper left. gloss: how much it shines, as metal."""
    if wrap:
        gy, gx = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * K, (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * K
    else:
        gy, gx = np.gradient(h, 1 / K)
    gx, gy = gx * deep, gy * deep
    n = np.sqrt(gx * gx + gy * gy + 1)
    l = np.array([-0.46, -0.66, 0.60])
    d = np.clip((-gx * l[0] - gy * l[1] + l[2]) / n, 0, 1)
    v = 0.22 + d * (FLAT - 0.22) / 0.60
    if gloss:
        half = np.array([-0.255, -0.366, 0.895])
        v = v * (1 - 0.35 * gloss) + gloss * np.clip((-gx * half[0] - gy * half[1] + half[2]) / n, 0, 1) ** 18 * 0.75
    return v


def save(name, w, h, corner, body=None, trim=None):
    c = corner if isinstance(corner, list) else [corner] * 4
    spec[name] = {"w": w, "h": h, "slice": c, "trim": trim is not None}
    if only and name not in only:
        return
    for q, end in ((body, ""), (trim, "_t")):
        if q is None:
            continue
        v, a = q
        g = np.clip(v, 0, 1) * 255
        Image.fromarray(np.dstack([g, np.broadcast_to(np.clip(a, 0, 1), g.shape) * 255]).astype(np.uint8), "LA").save(f"{OUT}{name}{end}.png", optimize=True)


def edge(d, soft=0.35):
    return np.clip(d / soft * 0.5 + 0.5, 0, 1)


def line(d, at, wide):
    """A raised line along the frame, so far in, so wide: its height, and where it is."""
    q = np.clip(1 - np.abs(d - at) / (wide / 2), 0, None)
    return np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) * wide * 0.4, np.clip((wide / 2 - np.abs(d - at)) * K + 0.5, 0, 1)


# ---------------------------------------------------------------- grounds, 256 units a side, that join at their edges

N = 256 * 2      # two pixels a unit are enough here


def ground(name, h, tone, deep=1.0):
    global K
    k, K = K, 2
    save(name, 256, 256, 0, (lit(h, 0, True, deep) * (1 + tone), np.ones_like(h)))
    K = k


Y, X = np.mgrid[0:N, 0:N] / 2.0
planks = 4
row = np.floor(Y / (256 / planks)).astype(int)
f = (Y % (256 / planks))
grain, long_ = np.zeros((N, N)), np.zeros((N, N))
for i in range(planks):
    a = noise(N, N, 28, 30 + i, 4, 0.07)
    b = noise(N, N, 5, 60 + i, 3, 0.4)
    rings = np.sin((a * 1.2 + b * 2.4 + Y / 256 * 9) * 9)
    grain = np.where(row == i, a * 0.9 + rings * 0.14, grain)
    long_ = np.where(row == i, b * 0.12 + (rng.random() - 0.5) * 0.11, long_)
seam = np.minimum(f, 256 / planks - f)
ground("wood", grain * 0.55 - 1.3 * (1 - s(0, 1.6, seam)), long_ + grain * 0.10 - 0.30 * (1 - s(0, 1.3, seam)))
a, b = noise(N, N, 6, 1, 6), noise(N, N, 34, 2, 4)
pits = s(0.30, 0.52, noise(N, N, 40, 3, 2))
ground("stone", a * 5.0 + b * 1.0 - pits * 0.9, a * 0.16 + b * 0.07 - pits * 0.08, 0.5)
a, b, c = noise(N, N, 4, 11, 4), noise(N, N, 60, 12, 3), noise(N, N, 90, 13, 2, 0.1)
ground("paper", b * 0.35 + c * 0.22, 0.24 + a * 0.13 + b * 0.05 + c * 0.04)
w = 2.0
weave = np.where((np.floor(X / w) + np.floor(Y / w)) % 2 == 0, np.sin((Y % w) / w * np.pi), np.sin((X % w) / w * np.pi))
ground("cloth", weave * 0.32, noise(N, N, 5, 21, 5) * 0.16 + weave * 0.05)

# ---------------------------------------------------------------- frames, 96 units a side, corners 32

x, y = grid(96, 96)

# carved: a rounded moulding with a rope cut along it, for wood
d = box(x, y, 96, 96, 5)
turn = np.where(np.abs(x - 48) - np.abs(y - 48) > 0, y * np.sign(x - 48), -x * np.sign(y - 48))      # along the edge
rope = 0.5 + 0.5 * np.cos((turn + (d - 7.2) * 0.9) * np.pi * 2 / 5.3333)
h = 3.2 * np.sqrt(np.clip(1 - ((d - 3.4) / 3.4) ** 2, 0, 1)) + (np.abs(d - 9.4) < 2.6) * np.sqrt(np.clip(1 - ((d - 9.4) / 2.6) ** 2, 0, 1)) * (1.3 + 1.2 * rope) + 1.4 * np.sqrt(np.clip(1 - ((d - 13.6) / 1.4) ** 2, 0, 1))
v = lit(h) * (0.82 + 0.18 * s(0, 2, np.minimum(np.abs(d - 6.8), np.abs(d - 12.1))))
body = (np.where(d > 15.0, 0.0, v), np.where(d < 15.0, edge(d), 0.55 * (1 - s(15, 24, d))))       # inside it a soft shade on the board
corner = np.minimum(np.abs(np.abs(x - 48) - 39.5), 99) ** 2 + (np.abs(np.abs(y - 48) - 39.5)) ** 2
r = np.sqrt(corner)
boss = 3.4 * np.sqrt(np.clip(1 - (r / 6.0) ** 2, 0, 1)) + 0.9 * np.sqrt(np.clip(1 - ((r - 6.6) / 1.2) ** 2, 0, 1))
save("carved", 96, 96, 32, body, (lit(boss * 0.8, 0.8), edge(7.6 - r)))

# chisel: a stone's edge cut in steps, gold laid into it, a stud and two leaves in each corner
d = box(x, y, 96, 96, 0, 7)
h = 3.0 * s(0, 3.0, d) - 2.4 * s(11, 13.5, d) + noise(96 * K, 96 * K, 40, 5, 3) * 0.5
body = (np.where(d > 14, 0.0, lit(h) * (1 + noise(96 * K, 96 * K, 12, 6, 4) * 0.15)), np.where(d < 14, edge(d), 0.6 * (1 - s(14, 26, d))))
h1, a1 = line(d, 5.0, 1.5)
h2, a2 = line(d, 9.2, 0.9)
u, w_ = np.abs(x - 48), np.abs(y - 48)
q = np.abs(u - 38.5) + np.abs(w_ - 38.5)
gem = 2.6 * np.clip(1 - q / 7.0, 0, 1)
leaf = np.zeros_like(x)
for p, o in ((u, w_), (w_, u)):      # a leaf along each side from the stud
    t = (30.5 - p) / 12.0
    wide = 2.6 * np.sin(np.clip(t, 0, 1) * np.pi) ** 0.8
    leaf = np.maximum(leaf, np.where((t > 0) & (t < 1), np.clip(wide - np.abs(o - 41.0), 0, None), 0))
knot = np.maximum(gem, np.minimum(leaf, 1.4) * 0.8)
save("chisel", 96, 96, 32, body, (lit(np.maximum(np.maximum(h1, h2), knot), 0.9), np.maximum(np.maximum(a1, a2), np.clip(knot * 3, 0, 1))))

# thin: a plain moulding, for the smaller boards on a board
d = box(x, y, 96, 96, 3)
h1, a1 = line(d, 1.4, 2.4)
save("thin", 96, 96, 12, (np.where(d < 2.6, lit(h1), 0), np.where(d < 2.6, edge(d), 0.45 * (1 - s(2.6, 9, d)))), (lit(h1, 0.8), a1 * edge(d)))

# shadow: what a board throws on the world behind
d = box(x, y, 96, 96, 14, 0, 22)
save("shadow", 96, 96, 40, (np.zeros_like(x), 0.62 * s(-22, 6, d) ** 1.6))

# ---------------------------------------------------------------- buttons, 64 by 44, corners 14

x, y = grid(64, 44)
n1, n2 = noise(64 * K, 44 * K, 22, 8, 4, 0.12), noise(64 * K, 44 * K, 14, 9, 4)
for kind, r, cut, rough in (("button", 6, 0, n1 * 0.35), ("slab", 0, 5, n2 * 0.6)):
    d = box(x, y, 64, 44, r, cut)
    face = 2.6 * s(0, 3.4, d)
    h1, a1 = line(d, 3.0, 1.1)
    save(kind, 64, 44, 14, (lit(face + rough) * (1 + rough * 0.25), edge(d)), (lit(h1, 0.9), a1))
    v = lit(1.4 * s(0, 1.6, d) - 2.4 * s(1.6, 4.4, d) + rough) * (0.66 + 0.34 * s(0, 16, d))
    save(kind + "_in", 64, 44, 14, (v, edge(d)), (lit(h1, 0.6), a1))

# ---------------------------------------------------------------- places for things, 56 units a side

x, y = grid(56, 56)
for kind, r, cut in (("cell", 5, 0), ("socket", 0, 6)):
    d = box(x, y, 56, 56, r, cut)
    h = 1.6 * s(0, 1.4, d) - 3.4 * s(1.6, 5.0, d)
    v = np.where(d < 4.4, lit(h), FLAT * (0.40 + 0.34 * s(4, 22, d)))
    v = v * (1 - 0.30 * (1 - s(4.4, 12, d)) * (d > 4.4)) + 0.05 * s(-10, 30, (x + y - 56)) * (d > 4.4)
    h1, a1 = line(d, 1.5, 1.6)
    save(kind, 56, 56, 14, (v, edge(d)), (lit(h1, 0.9), a1))
    glow = np.exp(-np.clip(d - 1.5, 0, None) / 4.5) * (d > 0)
    save(kind + "_on", 56, 56, 14, (np.ones_like(d), np.clip(glow * 0.75 + a1, 0, 1) * edge(d)))      # laid over the one the pointer is on, or the one in force

# ---------------------------------------------------------------- bars, knobs, round buttons, the ring of the map

x, y = grid(64, 24)
d = box(x, y, 64, 24, 7)
h = 2.0 * np.sqrt(np.clip(1 - ((d - 1.7) / 1.7) ** 2, 0, 1)) - 1.8 * s(3.2, 5.0, d)
h1, a1 = line(d, 1.7, 1.9)
save("bar", 64, 24, 11, (np.where(d < 3.6, lit(h), 0.16 + 0.10 * s(0, 24, y)), edge(d)), (lit(h1, 0.9), a1))
g = 0.60 + 0.40 * np.exp(-((y - 6.5) / 4.2) ** 2) - 0.22 * s(12, 24, y)
save("fill", 64, 24, 0, (np.broadcast_to(g, x.shape), np.ones_like(x)))

x, y = grid(24, 24)
r = np.hypot(x - 12, y - 12)
save("knob", 24, 24, 0, (lit(np.sqrt(np.clip(100 - r * r, 0, None)) * 0.55, 0.8), edge(10.4 - r)))

x, y = grid(96, 96)
r = np.hypot(x - 48, y - 48)
h1, a1 = line(47 - r, 3.0, 2.2)
save("round", 96, 96, 0, (lit(4.0 * s(47, 40, r) - 1.6 * s(41, 36, r) + 0.02 * np.sqrt(np.clip(36 ** 2 - r * r, 0, None))), edge(47 - r)), (lit(h1, 0.9), a1))
save("round_glow", 96, 96, 0, (np.ones_like(r), np.clip(1 - np.abs(r - 41) / 7, 0, 1) ** 1.5))

x, y = grid(240, 240)
r = np.hypot(x - 120, y - 120)
d = 118 - r
h = 3.4 * np.sqrt(np.clip(1 - ((d - 5.5) / 5.5) ** 2, 0, 1)) + 1.4 * np.sqrt(np.clip(1 - ((d - 12.4) / 1.5) ** 2, 0, 1))
h1, a1 = line(d, 12.4, 2.4)
h2, a2 = line(d, 5.5, 1.6)
t = np.arctan2(y - 120, x - 120)
k = np.abs(((t / (np.pi / 2)) + 0.5) % 1 - 0.5) * (np.pi / 2) * r
stud = 2.6 * np.clip(1 - (k + np.abs(d - 7.0)) / 8.0, 0, 1)
save("ring", 240, 240, 0, (np.where(d < 14, lit(h), 0), np.where(d < 14, edge(d), 0.5 * (1 - s(14, 26, d)))), (lit(np.maximum(np.maximum(h1, h2), stud), 0.9), np.maximum(np.maximum(a1, a2), np.clip(stud * 3, 0, 1))))

# a strip that fades out at both ends, behind great words
x, y = grid(256, 64)
save("strip", 256, 64, 0, (np.zeros_like(x), np.exp(-((x - 128) / 62) ** 2) * np.exp(-((y - 32) / 17) ** 2)))

with open(OUT + "pieces.json", "w", newline="\n") as f_:
    f_.write("{\n" + ",\n".join(f'"{k}": {json.dumps(v)}' for k, v in spec.items()) + "\n}\n")
print(len(spec), "pieces,", sum(os.path.getsize(OUT + q) for q in os.listdir(OUT) if q.endswith(".png")) // 1024, "kB")
