"""The boards' pieces: night-blue glass, soft gold filigree, a turquoise crystal, warm parchment.   python tools/ui/pieces.py [name,name]
Each is a picture in game/ui/art with its colours in it; those named *_rim, glow, rays and fill are white and take the colour they are drawn with. pieces.json tells how large each is in units of the interface
(the picture is 900 of them high) and how far its corners reach. Run it only to change a shape; then let Godot import once (sh tools/check.sh). Owner: Glenn.
"""
import json, os, sys
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "../../game/ui/art/")
K = 3                       # pixels a unit
spec, only = {}, set(",".join(sys.argv[1:]).split(",")) - {""}
C = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
GOLD = [(0.0, C("3a2210")), (0.30, C("8a5a24")), (0.55, C("d9a24a")), (0.78, C("ffdf94")), (1.0, C("fffbe6"))]
CRYSTAL = [(0.0, C("0b4a66")), (0.35, C("1fa3a8")), (0.62, C("4fe6d2")), (0.85, C("bffff2")), (1.0, C("ffffff"))]


def grid(w, h):
    y, x = np.mgrid[0:round(h * K), 0:round(w * K)].astype(float)
    return (x + 0.5) / K, (y + 0.5) / K


def rbox(x, y, w, h, r=0.0, inset=0.0):
    """How far inside a rounded rectangle each point lies; under 0 outside."""
    ax, ay = np.abs(x - w / 2) - (w / 2 - inset - r), np.abs(y - h / 2) - (h / 2 - inset - r)
    return -(np.hypot(np.maximum(ax, 0), np.maximum(ay, 0)) + np.minimum(np.maximum(ax, ay), 0) - r)


def s(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def edge(d): return np.clip(d * K + 0.5, 0, 1)
def mix(a, b, t): return a + (b - a) * np.asarray(t)[..., None]
def bump(d, at, wide): return np.sqrt(np.clip(1 - ((d - at) / (wide / 2)) ** 2, 0, 1)) * wide / 2      # a raised cord along the frame


def ramp(v, R):
    o = np.zeros(v.shape + (3,))
    for i in range(3):
        o[..., i] = np.interp(v, [q[0] for q in R], [q[1][i] for q in R])
    return o


def lit(h, gloss=0.8):
    """A height seen from above, lit from the upper left: 0 dark to 1 bright."""
    gy, gx = np.gradient(h, 1 / K)
    n = np.sqrt(gx * gx + gy * gy + 1)
    d = np.clip((gx * 0.45 + gy * 0.65 + 0.62) / n, 0, 1)
    return np.clip(0.10 + 0.62 * d + gloss * 0.55 * np.clip((gx * 0.26 + gy * 0.38 + 0.89) / n, 0, 1) ** 22 * (h > 0.02), 0, 1)


class Pic:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.x, self.y = grid(w, h)
        self.c = np.zeros(self.x.shape + (3,))
        self.a = np.zeros(self.x.shape)

    def over(self, colour, a):
        """Lays a colour (one, or one a point) over what is there."""
        a = np.clip(np.broadcast_to(a, self.a.shape), 0, 1)
        colour = np.broadcast_to(colour, self.c.shape)
        o = a + self.a * (1 - a)
        self.c = np.where(o[..., None] > 1e-5, (colour * a[..., None] + self.c * (self.a * (1 - a))[..., None]) / np.maximum(o, 1e-5)[..., None], colour)
        self.a = o
        return self

    def light(self, colour, a):      # light on what is there
        self.c = np.clip(self.c + np.asarray(colour) * np.broadcast_to(a, self.a.shape)[..., None], 0, 1)
        return self

    def metal(self, h, a, R=GOLD, gloss=0.8):
        self.over(C("050716"), np.roll(np.roll(a, K, 0), K // 2, 1) * 0.55 * (self.a > 0.3))      # its small shade
        return self.over(ramp(lit(h, gloss), R), a)

    def save(self, name, corner=0):
        c = corner if isinstance(corner, list) else [corner] * 4
        spec[name] = {"w": self.w, "h": self.h, "slice": c}
        if only and name not in only:
            return
        q = np.dstack([np.clip(self.c, 0, 1), np.clip(self.a, 0, 1)]) * 255
        Image.fromarray(q.round().astype(np.uint8), "RGBA").save(f"{OUT}{name}.png", optimize=True)


def noise(w, h, cells, seed, octaves=4):
    r = np.random.default_rng(seed)
    o, k, a = np.zeros((h, w)), cells, 1.0
    for _ in range(octaves):
        g = r.random((k, k))
        Y, X = np.arange(h) * k / h, np.arange(w) * k / w
        i, j = Y.astype(int), X.astype(int)
        fy, fx = s(0, 1, Y - i)[:, None], s(0, 1, X - j)[None, :]
        q = lambda a_, b_: g[np.ix_(a_ % k, b_ % k)]
        o += a * ((q(i, j) * (1 - fx) + q(i, j + 1) * fx) * (1 - fy) + (q(i + 1, j) * (1 - fx) + q(i + 1, j + 1) * fx) * fy - 0.5)
        k, a = k * 2, a * 0.5
    return o


def vine(x, y, pts, w0, w1):
    """A tapering cord through many points: its height and where it is."""
    p = np.array(pts, float)
    best, wide = np.full(x.shape, 1e9), np.zeros(x.shape)
    n = len(p) - 1
    for i in range(n):
        a, b = p[i], p[i + 1]
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
        q = np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t)
        w = w0 + (w1 - w0) * (i + t) / n
        m = q / w < best / np.maximum(wide, 1e-6)
        best, wide = np.where(m, q, best), np.where(m, w, wide)
    h = np.sqrt(np.clip(1 - (best / (wide / 2)) ** 2, 0, 1)) * wide / 2
    return h, edge(wide / 2 - best)


def curve(*p, n=14):      # a smooth line through points (Catmull and Rom)
    p = [p[0], *p, p[-1]]
    o = []
    for i in range(1, len(p) - 2):
        a, b, c, d = (np.array(q, float) for q in p[i - 1:i + 3])
        for t in np.linspace(0, 1, n, endpoint=False):
            o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [np.array(p[-2], float)]


def curl(cx, cy, r0, r1, a0, turns, n=40):
    return [(cx + np.cos(a0 + turns * np.pi * 2 * t) * (r0 + (r1 - r0) * t), cy + np.sin(a0 + turns * np.pi * 2 * t) * (r0 + (r1 - r0) * t)) for t in np.linspace(0, 1, n)]


def gem(P, cx, cy, w, h, R=CRYSTAL, bright=1.0):
    """A long crystal with six faces, points up and down."""
    x, y = (P.x - cx) / (w / 2), (P.y - cy) / (h / 2)
    sh = 0.42
    inside = np.minimum(1 - np.abs(x), (1 - np.abs(y) - np.abs(x) * (1 - sh)))
    a = edge(inside * min(w, h) / 2 * 0.8)
    top = y < -sh * (1 - 0.0 * x) - 0.0
    v = np.where(np.abs(x) < 0.38, 0.66, np.where(x < 0, 0.84, 0.36))
    v = np.where(y < -sh - (0.38 - np.abs(x)).clip(0) * 0.35, v + np.where(x < 0, 0.12, 0.05), v)
    v = np.where(y > sh + (0.38 - np.abs(x)).clip(0) * 0.35, v - 0.20, v)
    v = v + 0.10 * (1 - s(-1, 1, y))
    ridge = np.exp(-((np.abs(x) - 0.38) * w / 2 / 0.35) ** 2) * (np.abs(y) < 0.72)
    P.over(C("02161f"), edge(inside * min(w, h) / 2 * 0.8 + 0.9) * 0.9)
    P.over(ramp(np.clip(v * bright + ridge * 0.22, 0, 1), R), a)
    P.over(C("ffffff"), np.exp(-(((x + 0.22) / 0.13) ** 2 + ((y + 0.30) / 0.26) ** 2)) * 0.85 * a)
    return P


def glass(P, d, w, h, top="22356f", low="0b1130", a=0.94, sheen=0.10):
    c = mix(C(top), C(low), s(0, 1, P.y / h) ** 0.75)
    P.over(c, edge(d) * a)
    P.light(C("3f8fd6"), np.exp(-np.clip(d, 0, None) / 6.0) * 0.30 * (d > 0))
    P.light(C("8fb4ff"), (1 - s(0, 0.34, P.y / h)) * sheen * (d > 0))
    return P


# ---------------------------------------------------------------- the board, 220 units a side, corners 78

P = Pic(220, 220)
x, y = P.x, P.y
d = rbox(x, y, 220, 220, 20, 7)
glass(P, d, 220, 220)
u, v = np.minimum(x, 220 - x), np.minimum(y, 220 - y)      # from the nearest corner
swap = v > u
p, q = np.where(swap, v, u), np.where(swap, u, v)            # along the longer, across: both halves of a corner alike
h = bump(d, 1.4, 3.0)
a = edge(1.5 - np.abs(d - 1.4))
P.metal(h, a)
hair = np.where(p > 74, 1.0, s(66, 74, p))
P.metal(bump(d, 7.0, 1.2), edge(0.6 - np.abs(d - 7.0)) * hair, gloss=0.5)
H, A = np.zeros_like(x), np.zeros_like(x)
for pts, w0, w1 in ((curve((20, 20), (30, 15.2), (44, 14.6), (58, 15.6), (76, 14)), 2.4, 1.1),
                    (curl(48.5, 24.0, 8.6, 1.6, -np.pi * 0.56, 1.30), 2.0, 1.5),
                    (curl(31.5, 25.0, 5.6, 1.2, -np.pi * 0.70, 1.05), 1.7, 1.3),
                    (curve((58, 15.6), (63, 19), (69, 19.5), n=8), 1.8, 0.6)):
    h1, a1 = vine(p, q, pts, w0, w1)
    H, A = np.maximum(H, h1), np.maximum(A, a1)
for cx, cy, r in ((48.5, 24.0, 2.2), (31.5, 25.0, 1.7), (71, 19.3, 1.3)):
    r1 = np.hypot(p - cx, q - cy)
    H, A = np.maximum(H, np.sqrt(np.clip(r * r - r1 * r1, 0, None))), np.maximum(A, edge(r - r1))
P.metal(H, A)
G = Pic(220, 220)      # a small crystal in each corner, set aslant
for gx, gy in ((0, 0), (1, 0), (0, 1), (1, 1)):
    G.x, G.y = x, y
    cx, cy = (19.5 if not gx else 200.5), (19.5 if not gy else 200.5)
    r1 = np.abs(x - cx) + np.abs(y - cy)
    a = edge((8.2 - r1) / 1.3)
    P.metal(np.clip(8.2 - r1, 0, 2.2) * 0.9, a)
    k = np.where(x - cx + (y - cy) < 0, 0.85, 0.45) + np.where((x - cx) - (y - cy) < 0, 0.10, -0.06)
    P.over(ramp(k, CRYSTAL), edge((5.0 - r1) / 1.3))
P.save("board", 78)

# a smaller board: no curls, for questions, cards on the glass
P = Pic(96, 96)
d = rbox(P.x, P.y, 96, 96, 14, 5)
glass(P, d, 96, 96, a=0.95)
P.metal(bump(d, 1.4, 2.8), edge(1.4 - np.abs(d - 1.4)))
P.metal(bump(d, 5.4, 0.9), edge(0.45 - np.abs(d - 5.4)) * 0.8, gloss=0.4)
P.save("board_low", 30)

# the crest over a board: the crystal between two gold leaves
P = Pic(170, 50)
x, y = np.abs(P.x - 85), P.y
H, A = np.zeros_like(x), np.zeros_like(x)
for pts, w0, w1 in ((curve((4, 34), (16, 26), (34, 24), (52, 30), (78, 31)), 4.4, 1.0), (curl(27, 33.5, 7.4, 1.6, -np.pi * 0.62, 1.2), 2.2, 1.6), (curve((8, 24), (17, 15), (31, 13), (40, 17), n=10), 3.4, 0.9),
                    (curl(48, 24.5, 4.8, 1.3, np.pi * 0.62, -1.1), 1.8, 1.3), (curve((4, 40), (12, 43), (22, 42), n=8), 3.0, 0.8)):
    h1, a1 = vine(x, y, pts, w0, w1)
    H, A = np.maximum(H, h1), np.maximum(A, a1)
P.metal(H * 1.2, A)
r1 = np.hypot(x / 12.5, (y - 25) / 22.5)
P.metal(np.clip(1 - np.abs(r1 - 0.90) / 0.12, 0, 1) * 2.0, edge((0.11 - np.abs(r1 - 0.90)) * 12))
gem(P, 85, 25, 19, 41)
P.save("crest")

P = Pic(24, 34)
gem(P, 12, 17, 15, 29)
P.save("gem")

# ---------------------------------------------------------------- what lies on a board

P = Pic(72, 72)      # a well: darker glass for what stands in rows
d = rbox(P.x, P.y, 72, 72, 11, 0.5)
P.over(mix(C("070b20"), C("0c1434"), P.y / 72), edge(d) * 0.66)
P.over(C("000208"), np.exp(-np.clip(d, 0, None) / 4.5) * 0.42 * edge(d) * (1 - s(0, 1, P.y / 72) * 0.6))
P.over(C("6d86d8"), edge(0.5 - np.abs(d - 0.6)) * 0.42)
P.save("well", 20)

P = Pic(160, 160)      # parchment
wob = noise(480, 480, 9, 5, 4) * 2.6
d = rbox(P.x, P.y, 160, 160, 7, 3) + wob * 0.55
tone = noise(480, 480, 5, 6, 5)
P.over(mix(C("f6e8c6"), C("e8d3a2"), s(-0.5, 0.6, tone)), edge(d))
P.over(C("a9783c"), np.exp(-np.clip(d, 0, None) / 7.0) * 0.55 * edge(d))
P.over(C("6b3f1a"), np.exp(-np.clip(d, 0, None) / 1.6) * 0.75 * edge(d))
P.save("parch", 44)
P = Pic(256, 256)      # its grain, laid side by side
g = noise(768, 768, 5, 11, 5) * 0.5 + noise(768, 768, 90, 12, 2) * 0.35
P.over(C("7a4f22"), np.clip(g * 0.34 + 0.05, 0, 0.3))
P.save("grain")
P = Pic(256, 256)      # the night in the glass: clouds of light and small stars, laid side by side
g = noise(768, 768, 3, 21, 5)
P.over(mix(C("5a4bd0"), C("2fb7c8"), s(-0.5, 0.5, noise(768, 768, 2, 22, 3))), s(0.0, 0.9, g) * 0.15)
r = np.random.default_rng(4)
for i in range(120):
    cx, cy, w = r.random() * 256, r.random() * 256, r.random() ** 4 * 0.75 + 0.22
    dx, dy = np.abs(P.x - cx), np.abs(P.y - cy)
    P.over(C("dff2ff"), np.exp(-(np.minimum(dx, 256 - dx) ** 2 + np.minimum(dy, 256 - dy) ** 2) / (w * w)) * (0.18 + 0.42 * w))
P.save("night")

# ---------------------------------------------------------------- buttons

for name, top, low, sheen, sink in (("button", "4a66c8", "1f2c78", 0.16, 0), ("button_over", "6a8cf0", "2d44a8", 0.24, 0), ("button_down", "1b2766", "2b3f98", 0.0, 1), ("button_off", "39406a", "262b4c", 0.04, 0),
                                     ("go", "35b9b4", "0f5c74", 0.20, 0), ("go_over", "5fe4d6", "1a8094", 0.28, 0), ("go_down", "0d4d62", "1c8a90", 0.0, 1)):
    P = Pic(72, 46)
    d = rbox(P.x, P.y, 72, 46, 15, 1.5)
    P.over(C("02040f"), edge(rbox(P.x, P.y - 1.4, 72, 46, 15, 0.6)) * 0.55)
    P.over(mix(C(top), C(low), s(0, 1, P.y / 46)), edge(d))
    P.light(C("ffffff"), np.exp(-((P.y - 12) / 6.0) ** 2) * sheen * s(2.5, 6, d))
    P.over(C("02040f"), sink * np.exp(-np.clip(d - 2, 0, None) / 4) * 0.5 * edge(d))
    if name == "button_off": P.over(C("7e86ad"), edge(0.7 - np.abs(d - 1.2)) * 0.6)
    else:
        P.metal(bump(d, 1.4, 2.6), edge(1.3 - np.abs(d - 1.4)))
        P.over(C("02040f"), edge(0.4 - np.abs(d - 3.1)) * 0.45)
    P.save(name, [22, 20, 22, 20])
for name, top, low, rim, a in (("chip", "1b2a5e", "121b42", "5e76c4", 0.85), ("chip_over", "2c4290", "1b2a64", "a9bcff", 0.95), ("chip_on", "2fa9ae", "125a70", "ffe29a", 1.0)):
    P = Pic(56, 38)
    d = rbox(P.x, P.y, 56, 38, 12, 1)
    P.over(mix(C(top), C(low), P.y / 38), edge(d) * a)
    P.light(C("ffffff"), np.exp(-((P.y - 9) / 5.0) ** 2) * 0.10 * (d > 1))
    P.over(C(rim), edge(0.75 - np.abs(d - 0.9)) * (0.75 if name != "chip_on" else 1.0))
    P.save(name, 17)

# ---------------------------------------------------------------- places for things, 56 units a side

P = Pic(56, 56)
d = rbox(P.x, P.y, 56, 56, 9, 1)
P.over(mix(C("0a1030"), C("18224f"), P.y / 56), edge(d) * 0.92)
P.over(C("00020c"), np.exp(-np.clip(d - 2.4, 0, None) / 4) * 0.55 * edge(d))
P.metal(bump(d, 1.3, 2.4) * 0.8, edge(1.2 - np.abs(d - 1.3)), [(0, C("1a2350")), (0.5, C("5468b4")), (0.8, C("a9b9f0")), (1, C("ffffff"))], 0.5)
P.save("cell", 18)
P = Pic(56, 56)      # the coloured frame round a thing that is more than common
d = rbox(P.x, P.y, 56, 56, 9, 1)
hh = lit(bump(d, 2.0, 3.8), 0.7)
P.over(np.repeat((0.35 + 0.75 * hh)[..., None], 3, 2), edge(1.9 - np.abs(d - 2.0)))
P.over(C("ffffff"), np.exp(-np.clip(d - 3.6, 0, None) / 3.2) * 0.36 * (d > 3.4))
P.save("cell_rim", 18)
P = Pic(56, 56)      # the one under the pointer
d = rbox(P.x, P.y, 56, 56, 9, 1)
P.over(C("ffffff"), np.clip(np.exp(-np.clip(d, 0, None) / 5.0) * 0.62 + edge(0.9 - np.abs(d - 1.2)) * 0.5, 0, 1) * edge(d))
P.save("cell_on", 18)
P = Pic(88, 88)      # his moment: light all round it (56 of place, 16 of light on each side)
d = rbox(P.x, P.y, 88, 88, 10, 16)
P.over(C("ffffff"), np.where(d < 0, np.exp(d / 4.6), np.exp(-d / 2.6)) * s(-15.5, -9, d))
P.save("cell_glow", 34)

# ---------------------------------------------------------------- bars, rings

P = Pic(72, 26)
d = rbox(P.x, P.y, 72, 26, 9, 0.6)
P.over(mix(C("04071a"), C("121a3e"), P.y / 26), edge(d) * 0.88)
P.save("bar", 11)
P = Pic(72, 26)
d = rbox(P.x, P.y, 72, 26, 9, 0.6)
P.metal(bump(d, 1.3, 2.6), edge(1.3 - np.abs(d - 1.3)))
P.over(C("00020c"), np.clip(np.exp(-np.clip(d - 2.6, 0, None) / 1.4) * 0.5 * (d > 2.6), 0, 1))
P.save("bar_rim", 11)
P = Pic(48, 20)      # what fills a bar, white
d = rbox(P.x, P.y, 48, 20, 6, 0)
g = 0.70 + 0.30 * np.exp(-((P.y - 5.2) / 3.6) ** 2) - 0.26 * s(9, 20, P.y)
P.over(np.repeat(np.broadcast_to(g, d.shape)[..., None], 3, 2), edge(d))
P.save("fill", 7)
P = Pic(28, 28)
r = np.hypot(P.x - 14, P.y - 14)
P.metal(np.sqrt(np.clip(144 - r * r, 0, None)) * 0.5, edge(12 - r))
P.over(ramp(0.75 - (P.x + P.y - 28) / 40, CRYSTAL), edge(6.5 - r))
P.save("knob")


def ring(name, w, r0, gems, thick, badge=0.0):
    P = Pic(w, w)
    m = w / 2
    r = np.hypot(P.x - m, P.y - m)
    t = np.arctan2(P.y - m, P.x - m)
    P.over(C("060a20"), np.exp(-np.abs(r - r0) / (thick * 1.3)) * 0.55 * (r > r0 - thick * 3))
    P.metal(bump(r, r0, thick), edge(thick / 2 - np.abs(r - r0)))
    P.metal(bump(r, r0 - thick * 0.95, thick * 0.28), edge(thick * 0.14 - np.abs(r - r0 + thick * 0.95)), gloss=0.4)
    if gems:
        k = np.abs(((t / (np.pi / 2)) + 0.5) % 1 - 0.5) * (np.pi / 2) * r0      # metres along the ring from the nearest quarter
        H, A = np.zeros_like(r), np.zeros_like(r)
        for pts, w0, w1 in ((curve((0, 0), (9, 2.2), (19, 1.2), (30, 0)), thick * 0.75, thick * 0.3), (curl(13.5, -5.6, 4.6, 1.1, np.pi * 0.5, -1.1), 1.8, 1.2)):
            h1, a1 = vine(k, r0 - r, [(q[0], -q[1]) for q in pts], w0, w1)
            H, A = np.maximum(H, h1), np.maximum(A, a1)
        P.metal(H + bump(r, r0, thick) * 0.4, A)
        for i in range(4):
            a = i * np.pi / 2
            cx, cy = m + np.cos(a) * r0, m + np.sin(a) * r0
            q = np.abs(P.x - cx) + np.abs(P.y - cy)
            P.metal(np.clip(gems - q, 0, 2.4), edge((gems - q) / 1.3))
            v = np.where(P.x - cx + P.y - cy < 0, 0.86, 0.46) + np.where(P.x - cx - (P.y - cy) < 0, 0.10, -0.06)
            P.over(ramp(v, CRYSTAL), edge((gems - 3.4 - q) / 1.3))
    P.save(name)


ring("ring", 240, 106, 10.5, 6.5)
ring("portrait", 108, 46, 0, 5.0)
P = Pic(44, 44)      # a round place for a level or a sign
r = np.hypot(P.x - 22, P.y - 22)
P.over(mix(C("2b3f8e"), C("0b1130"), s(0, 1, P.y / 44)), edge(20 - r))
P.metal(bump(r, 18.4, 3.0), edge(1.5 - np.abs(r - 18.4)))
P.save("badge")

# ---------------------------------------------------------------- lights and lines

P = Pic(64, 40)      # soft dark behind words on the glass
d = rbox(P.x, P.y, 64, 40, 12, 0)
P.over(mix(C("101a44"), C("070b22"), P.y / 40), s(0, 3.0, d) * 0.72)
P.save("plate", 16)
P = Pic(96, 96)
d = rbox(P.x, P.y, 96, 96, 14, 22)
P.over(C("01020a"), 0.62 * s(-22, 6, d) ** 1.6)
P.save("shadow", 40)
P = Pic(256, 64)
P.over(C("070b24"), np.exp(-((P.x - 128) / 64) ** 2) * np.exp(-((P.y - 32) / 17) ** 2))
P.save("strip")
P = Pic(320, 22)      # a gold line with the crystal in its middle
k = np.abs(P.x - 160)
wide = 1.5 * (1 - s(30, 158, k)) + 0.25
h1 = np.sqrt(np.clip(1 - ((P.y - 11) / wide) ** 2, 0, 1)) * wide
P.metal(h1, np.clip((wide - np.abs(P.y - 11)) * K + 0.5, 0, 1) * (1 - s(110, 159, k)) * (k > 13))
for pts in (curl(24, 11 - 4.6, 4.2, 1.0, np.pi * 0.5, 1.05), curl(24, 11 + 4.6, 4.2, 1.0, -np.pi * 0.5, -1.05)):
    h1, a1 = vine(k, P.y, pts, 1.6, 1.0)
    P.metal(h1, a1)
q = k * 0.72 + np.abs(P.y - 11)
P.metal(np.clip(10 - q, 0, 2.2), edge((10 - q) / 1.3))
P.over(ramp(np.where(P.x < 160, 0.80, 0.42) + np.where(P.y < 11, 0.14, -0.08), CRYSTAL), edge((6.8 - q) / 1.3))
P.save("rule")
P = Pic(128, 128)
r = np.hypot(P.x - 64, P.y - 64) / 64
P.over(C("ffffff"), np.clip(1 - r, 0, 1) ** 2.2)
P.save("glow")
P = Pic(320, 320)      # rays behind something great
t, r = np.arctan2(P.y - 160, P.x - 160), np.hypot(P.x - 160, P.y - 160) / 160
v = sum(np.clip(np.cos(t * n + o), 0, 1) ** e * k for n, o, e, k in ((7, 0.4, 14, 0.8), (5, 1.9, 24, 1.0), (11, 0.9, 30, 0.6), (3, 2.6, 60, 0.9)))
P.over(C("ffffff"), np.clip(v, 0, 1) * np.clip(1 - r, 0, 1) ** 1.5 * s(0.02, 0.2, r) + np.exp(-(r / 0.22) ** 2) * 0.6)
P.save("rays")
P = Pic(30, 60)      # the spark at the end of a cast bar
P.over(C("ffffff"), np.clip(np.exp(-((P.x - 15) / 1.6) ** 2 - ((P.y - 30) / 15) ** 2) + 0.55 * np.exp(-((P.x - 15) / 8) ** 2 - ((P.y - 30) / 10) ** 2), 0, 1))
P.save("spark")
for name, R, b in (("charge", [(0, C("3a1f8a")), (0.35, C("7a55ff")), (0.62, C("b9a2ff")), (0.85, C("efe6ff")), (1, C("ffffff"))], 1.0), ("charge_off", [(0, C("0c1130")), (0.4, C("28315e")), (0.8, C("4d5a94")), (1, C("7f8cc4"))], 0.8)):
    P = Pic(30, 42)
    if name == "charge": P.over(C("8f6bff"), np.exp(-(((P.x - 15) / 9) ** 2 + ((P.y - 21) / 14) ** 2)) * 0.75)
    gem(P, 15, 21, 16, 32, R, b)
    if name == "charge":
        h1, a1 = vine(P.x, P.y, [(17.5, 11), (12.5, 21.5), (17.0, 20.5), (12.5, 31)], 1.9, 1.2)
        P.over(C("ffffff"), a1)
    P.save(name)

with open(OUT + "pieces.json", "w", newline="\n") as f_:
    f_.write("{\n" + ",\n".join(f'"{k}": {json.dumps(v)}' for k, v in spec.items()) + "\n}\n")
if not only:      # what is no longer made goes
    for q in os.listdir(OUT):
        if q.split(".")[0] not in spec and q != "pieces.json" and not q.startswith("logo"):
            os.remove(OUT + q)
print(len(spec), "pieces,", sum(os.path.getsize(OUT + q) for q in os.listdir(OUT) if q.endswith(".png")) // 1024, "kB")
