"""Every picture the effects are painted with, made here from nothing but sums: python tools/fx/textures.py [preview folder]
Writes game/world/fx/: noise.png (four tiling noises), sprites.png (16 small shapes), runes_a.png and runes_b.png (eight circles, one in each channel),
ground.png (cracks, frost, web, splash), streak.png (a brush's stroke, for blades and trails). In sprites R is how hot a point is (the shader turns it into colour), G how dense."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "game", "world", "fx")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def norm(a, lo=0.5, hi=99.5):
    p, q = np.percentile(a, [lo, hi])
    return np.clip((a - p) / (q - p), 0, 1)

def blur(a, s, wrap=True):
    n, m = a.shape
    if not wrap:
        pad = int(s * 3) + 1
        return blur(np.pad(a, pad), s)[pad:-pad, pad:-pad]
    fy, fx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(m)[None, :]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy)), s=a.shape)

def perlin(n, f, seed):
    """tiles; f squares a side"""
    r = np.random.default_rng(seed)
    a = r.random((f, f)) * 2 * np.pi
    gx, gy = np.cos(a), np.sin(a)
    y, x = np.mgrid[0:n, 0:n] * (f / n)
    xi, yi = x.astype(int), y.astype(int)
    xf, yf = x - xi, y - yi
    u, v = xf ** 3 * (xf * (xf * 6 - 15) + 10), yf ** 3 * (yf * (yf * 6 - 15) + 10)
    def g(i, j):
        X, Y = (xi + i) % f, (yi + j) % f
        return gx[Y, X] * (xf - i) + gy[Y, X] * (yf - j)
    return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v

def fbm(n, f, octaves, seed, gain=0.5):
    return sum(perlin(n, f * 2 ** o, seed + o) * gain ** o for o in range(octaves))

def worley(n, f, seed):
    """tiles; how far to the nearest and the next point"""
    r = np.random.default_rng(seed)
    px, py = r.random((f, f)), r.random((f, f))
    y, x = np.mgrid[0:n, 0:n] * (f / n)
    xi, yi = x.astype(int), y.astype(int)
    a = np.full((n, n), 9.0); b = a.copy()
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            X, Y = (xi + i) % f, (yi + j) % f
            d = np.hypot(xi + i + px[Y, X] - x, yi + j + py[Y, X] - y)
            b = np.minimum(b, np.maximum(a, d)); a = np.minimum(a, d)
    return a, b

def warp(a, dx, dy, k):
    n = a.shape[0]
    y, x = np.mgrid[0:n, 0:n].astype(float)
    x = (x + dx * k) % n; y = (y + dy * k) % n
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    xf, yf = x - xi, y - yi
    g = lambda i, j: a[(yi + j) % n, (xi + i) % n]
    return (g(0, 0) * (1 - xf) + g(1, 0) * xf) * (1 - yf) + (g(0, 1) * (1 - xf) + g(1, 1) * xf) * yf

def save(name, *ch):
    im = np.stack([np.clip(c * 255 + 0.5, 0, 255).astype(np.uint8) for c in ch], -1)
    Image.fromarray(im, "RGBA" if len(ch) == 4 else "RGB").save(os.path.join(OUT, name), optimize=True)
    print(name, im.shape)

# ---------------------------------------------------------------- noise: R clouds, G cells (holes in a flame), B veins (threads of energy), A fine
N = 512
R = norm(fbm(N, 4, 5, 1))
f1, f2 = worley(N, 7, 20); g1, _ = worley(N, 15, 21)
G = norm(1 - f1 * 0.75 - g1 * 0.35)
wx, wy = fbm(N, 3, 3, 40), fbm(N, 3, 3, 50)
rid = sum((1 - np.abs(perlin(N, 5 * 2 ** o, 60 + o)) * 2.6) * 0.55 ** o for o in range(4))
B = norm(warp(rid, wx, wy, 60)) ** 1.6
A = norm(warp(fbm(N, 14, 4, 80, 0.6), wx, wy, 25))
save("noise.png", R, G, B, A)

# ---------------------------------------------------------------- sprites
S = 256
y, x = np.mgrid[0:S, 0:S]
X, Y = (x + 0.5) / S * 2 - 1, 1 - (y + 0.5) / S * 2      # Y up
rad, ang = np.hypot(X, Y), np.arctan2(Y, X)
edge = ss(1.0, 0.86, np.maximum(np.abs(X), np.abs(Y)))   # nothing reaches a neighbour
n1 = norm(fbm(S, 3, 5, 200)) * 2 - 1; n2 = norm(fbm(S, 5, 4, 210)) * 2 - 1; n3 = norm(fbm(S, 9, 4, 220)) * 2 - 1
cells = []
def cell(hot, dense): cells.append((np.clip(hot, 0, 1) * edge, np.clip(dense, 0, 1) * edge))

# 0 a soft light with a heart
cell(np.exp(-(rad / 0.20) ** 2) + 0.55 * np.exp(-(rad / 0.46) ** 2), np.exp(-(rad / 0.42) ** 2) * ss(1, 0.6, rad))
# 1 a streak: a hot needle that thins to its tail (the head is up)
w = 0.16 * np.clip(1 - np.abs(Y - 0.25) / np.where(Y > 0.25, 0.62, 1.15), 0, 1) ** 0.8 + 1e-3
d = np.abs(X) / w
cell(np.exp(-(d * 0.75) ** 2) * ss(-1, 0.4, Y), np.exp(-(d * 0.45) ** 2) * ss(-1, 0.1, Y))
# 2, 3 tongues of flame
def tongue(lean, seed, split):
    a = norm(fbm(S, 3, 4, seed)) * 2 - 1; b = norm(fbm(S, 6, 3, seed + 9)) * 2 - 1
    h = (Y + 0.9) / 1.8
    cx = lean * np.sin(h * 2.6) * h + a * 0.16 * h
    w = 0.92 * np.clip(h, 0, 1) ** 0.42 * np.clip(1 - h, 0, 1) ** 0.92 + 1e-3
    d = np.abs(X - cx) / w
    body = 1 - d
    if split: body -= 0.9 * np.exp(-((X - cx - 0.05) / 0.07) ** 2) * ss(0.42, 0.8, h)
    body += b * 0.34 * ss(0.05, 0.6, h)
    dense = ss(0.0, 0.16, body) * (h > 0) * (h < 1)
    hot = ss(0.02, 0.95, body * (1.25 - 0.75 * h)) 
    return hot, dense
cell(*tongue(0.30, 230, False)); cell(*tongue(-0.36, 260, True))
# 4, 5 puffs: many round heads, light from above
def puff(seed, n):
    r = np.random.default_rng(seed)
    top = np.full((S, S), -9.0); lit = np.zeros((S, S)); dense = np.zeros((S, S))
    XX, YY = X + n2 * 0.05 + n3 * 0.02, Y + n1 * 0.05 - n3 * 0.02
    for i in range(n):
        a, q = r.random() * 6.28, r.random() ** 0.6 * 0.44
        cx, cy, rr = np.cos(a) * q, np.sin(a) * q * 0.85, 0.22 + r.random() * 0.22
        dx, dy = (XX - cx) / rr, (YY - cy) / rr
        s = 1 - dx * dx - dy * dy
        nz = np.sqrt(np.clip(s, 0, 1)); z = np.where(s > 0, nz * rr + r.random() * 0.16, -9)
        l = np.clip(0.42 + 0.50 * dy - 0.28 * dx + 0.18 * nz, 0, 1)
        lit = np.where(z > top, l, lit); top = np.maximum(top, z)
        dense = 1 - (1 - dense) * (1 - ss(0.0, 0.75, s) * 0.85)
    lit = blur(lit * (top > -5), 5, False) / np.maximum(blur((top > -5) * 1.0, 5, False), 0.05)
    return 0.12 + 0.88 * np.clip(lit + 0.08 * n3, 0, 1), dense * ss(1.0, 0.7, rad)
cell(*puff(301, 16)); cell(*puff(302, 11))
# 6 a splinter of ice: a kite in four faces
kx, ky = np.abs(X) / 0.34, np.where(Y > -0.25, (Y + 0.25) / 1.15, -(Y + 0.25) / 0.65)
k = 1 - (kx + ky)
face = np.where(X > 0.04 * (1 - Y), 0.36, 0.72) + np.where(Y < -0.25, -0.16, 0.0)
rim = np.exp(-(k / 0.07) ** 2) * 0.55 + np.exp(-((X - 0.04 * (1 - Y)) / 0.02) ** 2) * 0.35
cell(np.where(k > 0, face + rim, 0), ss(-0.01, 0.03, k))
# 7 a flake with six arms
t = (ang + np.pi / 6) % (np.pi / 3) - np.pi / 6
px, py = rad * np.cos(t), np.abs(rad * np.sin(t))
arm = np.exp(-(py / 0.030) ** 2) * (px < 0.86)
for b, l in ((0.30, 0.16), (0.50, 0.22), (0.68, 0.12)):
    u = (px - b) * 0.5 + py * 0.866; v = np.abs(-(px - b) * 0.866 + py * 0.5)
    arm = np.maximum(arm, np.exp(-(v / 0.026) ** 2) * (u > 0) * (u < l))
hexa = np.exp(-((px - 0.17) / 0.025) ** 2)
flake = np.maximum(arm, hexa * (py < 0.11))
cell(np.clip(flake * 0.95 + 0.5 * np.exp(-(rad / 0.18) ** 2), 0, 1), np.clip(flake + 0.35 * np.exp(-(rad / 0.45) ** 2), 0, 1))
# 8 a glint with four long rays and four short
r4 = np.exp(-(np.abs(X) / (0.045 * np.clip(1 - np.abs(Y), 0, 1) + 1e-4)) ** 1.3) + np.exp(-(np.abs(Y) / (0.045 * np.clip(1 - np.abs(X) / 0.8, 0, 1) + 1e-4)) ** 1.3)
u, v = (X + Y) / 1.414, (X - Y) / 1.414
r8 = np.exp(-(np.abs(u) / (0.03 * np.clip(1 - np.abs(v) / 0.42, 0, 1) + 1e-4)) ** 1.3) + np.exp(-(np.abs(v) / (0.03 * np.clip(1 - np.abs(u) / 0.42, 0, 1) + 1e-4)) ** 1.3)
gl = np.clip(r4 * ss(1.0, 0.75, rad) + 0.7 * r8 * ss(0.5, 0.1, rad) + np.exp(-(rad / 0.11) ** 2), 0, 1)
cell(gl, np.clip(gl + 0.25 * np.exp(-(rad / 0.35) ** 2), 0, 1))
# 9 a petal, 10 a leaf
h = (Y + 0.8) / 1.6
w = 0.80 * np.clip(h, 0, 1) ** 0.75 * np.clip(1.02 - h, 0, 1) ** 0.42 * (1 - 0.30 * np.exp(-(X / 0.10) ** 2) * ss(0.8, 1.0, h)) + 1e-3
k = 1 - np.abs(X) / w
cell(np.where(k > 0, 0.40 + 0.40 * h + 0.12 * np.cos(X * 26) * (1 - h) + 0.1 * n1, 0), ss(0, 0.08, k) * (h > 0) * (h < 1))
w = 0.36 * np.sin(np.pi * np.clip(h, 0, 1)) ** 0.9 * (1.25 - 0.5 * h) + 1e-3
k = 1 - np.abs(X) / w
vein = np.exp(-(X / 0.02) ** 2) + 0.6 * np.exp(-((np.abs(X) * 0.9 - (Y * 1.0 % 0.26)) / 0.018) ** 2) * (np.abs(X) < w * 0.85)
cell(np.where(k > 0, np.where(X > 0, 0.62, 0.42) + 0.28 * vein, 0), ss(0, 0.06, k) * (h > 0) * (h < 1))
# 11 a chip of stone
pts = [(0.62, 0.10), (0.30, 0.62), (-0.28, 0.56), (-0.64, 0.05), (-0.36, -0.52), (0.34, -0.48)]
k = np.full((S, S), 9.0)
for i in range(6):
    (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 6]
    ex, ey = bx - ax, by - ay; L = np.hypot(ex, ey)
    k = np.minimum(k, (-(ey) * (X - ax) + ex * (Y - ay)) / L)
f = np.where(Y > 0.15 * X + 0.12, 0.85, np.where(X > 0.05 - 0.4 * Y, 0.32, 0.55)) + 0.10 * n3
cell(np.where(k > 0, f, 0), ss(0, 0.03, k))
# 12 a ring, a bubble
rr = np.exp(-((rad - 0.74) / 0.055) ** 2)
shine = np.exp(-(((X + 0.32) / 0.16) ** 2 + ((Y - 0.36) / 0.10) ** 2))
cell(np.clip(rr * 0.9 + shine, 0, 1), np.clip(rr + 0.16 * ss(0.80, 0.70, rad) + shine, 0, 1))
# 13 four signs of no known writing (the shader takes one of the four)
im = Image.new("L", (S * 4, S * 4)); dr = ImageDraw.Draw(im)
bow = lambda x0, x1, y, h: [(x0 + (x1 - x0) * t, y + h * np.sin(np.pi * t)) for t in np.linspace(0, 1, 17)]
SIGNS = ((bow(-.52, .52, 0., .40), bow(-.52, .52, 0., -.40), bow(-.10, .10, 0., .02), [(0., .56), (0., .80)], [(-.34, .46), (-.46, .64)], [(.34, .46), (.46, .64)]),      # an eye that shines
         ([(-.45, .15), (0., .72), (.45, .15)], [(-.45, -.62), (0., -.05), (.45, -.62)], [(-.05, -.64), (.05, -.64)]),
         ([(r * np.cos(b), r * np.sin(b)) for b in np.linspace(.6, 11.5, 60) for r in [.06 + .052 * b]], [(-.05, -.78), (.40, -.72)]),
         ([(.34, .74), (-.22, .46), (-.40, -.12), (-.10, -.66), (.42, -.60)], [(.04, .10), (.34, -.12)]))
for i, sg_ in enumerate(SIGNS):
    ox, oy = (i % 2 - .5), (.5 - i // 2)
    for q in sg_: dr.line([((a * .46 + ox + 1) * S * 2, (1 - b * .46 - oy) * S * 2) for a, b in q], fill=255, width=38, joint="curve")
sg = np.asarray(im.resize((S, S), Image.LANCZOS)) / 255.0
gs = blur(sg, 5, False)
cell(np.clip(sg * 0.95 + gs * 0.3, 0, 1), np.clip(sg + gs * 0.8, 0, 1))
# 14 a feather
h = (Y + 0.92) / 1.84
cx = 0.16 * np.sin(h * 2.4)
w = 0.25 * np.clip(h - 0.12, 0, 1) ** 0.4 * np.clip(1 - h, 0, 1) ** 0.5 + 1e-3
barb = 0.5 + 0.5 * np.cos((Y - np.abs(X - cx) * 0.9) * 60)
k = 1 - np.abs(X - cx) / w
cell(np.where(k > 0, 0.45 + 0.35 * k + 0.18 * barb, 0) + np.exp(-((X - cx) / 0.018) ** 2) * (h > 0) * (h < 0.97), np.maximum(ss(0, 0.10 + 0.25 * barb, k), np.exp(-((X - cx) / 0.02) ** 2)) * (h > 0) * (h < 1))
# 15 a crackle: three short crooked threads out of one point
c = np.zeros((S, S))
for a0 in (0.4, 2.3, 4.5):
    p = np.array([0.0, 0.0]); a = a0; prev = p.copy()
    r = np.random.default_rng(int(a0 * 10))
    for i in range(9):
        a = a0 + r.uniform(-0.95, 0.95); p = prev + 0.105 * np.array([np.cos(a), np.sin(a)])
        ex, ey = p - prev; t = np.clip(((X - prev[0]) * ex + (Y - prev[1]) * ey) / (ex * ex + ey * ey), 0, 1)
        dd = np.hypot(X - prev[0] - t * ex, Y - prev[1] - t * ey)
        c = np.maximum(c, np.exp(-(dd / (0.030 * (1 - i / 11))) ** 2) + 0.22 * np.exp(-(dd / 0.10) ** 2) * (1 - i / 11)); prev = p
cell(c, np.clip(c * 1.3, 0, 1))
grid = lambda q: np.vstack([np.hstack([cells[j * 4 + i][q] for i in range(4)]) for j in range(4)])
save("sprites.png", grid(0), grid(1), np.zeros((S * 4, S * 4)))

# ---------------------------------------------------------------- eight circles of signs
M = 1024; Q = 2
def circle(draw):
    im = Image.new("L", (M * Q, M * Q)); draw(ImageDraw.Draw(im))
    return np.asarray(im.resize((M, M), Image.LANCZOS)) / 255.0
C = M * Q / 2
def pt(r, a): return (C + np.cos(a) * r * C * 0.97, C - np.sin(a) * r * C * 0.97)
def ring(d, r, w, fill=255): d.ellipse([C - r * C * .97, C - r * C * .97, C + r * C * .97, C + r * C * .97], outline=fill, width=int(w * C))
def arc(d, r, a, b, w): d.arc([C - r * C * .97, C - r * C * .97, C + r * C * .97, C + r * C * .97], -np.degrees(b), -np.degrees(a), fill=255, width=int(w * C))
def poly(d, q, w, close=True):
    q = [pt(*p) for p in q]
    d.line(q + ([q[0], q[1]] if close else []), fill=255, width=int(w * C), joint="curve")
def dot(d, r, a, s, w=0):
    cx, cy = pt(r, a); s *= C
    d.ellipse([cx - s, cy - s, cx + s, cy + s], outline=255, width=int(w * C)) if w else d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=255)
def signs(d, r0, r1, n, seed, w=0.0075, straight=False):
    g = np.random.default_rng(seed)
    half = np.pi / n * 0.52
    for i in range(n):
        a = 2 * np.pi * i / n; m = (r0 + r1) / 2
        P = [(r0, a - half), (r0, a + half), (r1, a - half), (r1, a + half), (m, a), (r1, a), (r0, a), (m, a - half), (m, a + half)]
        poly(d, [P[6], P[5]] if g.random() < 0.6 else [P[0], P[2]], w, False)
        for _ in range(2 + int(g.integers(0, 2))):
            i0, i1 = g.choice(9, 2, replace=False); poly(d, [P[i0], P[i1]], w, False)
        if not straight and g.random() < 0.35: dot(d, m, a + half * 0.6, 0.008)
T = 2 * np.pi
def arcane(d):
    ring(d, 0.99, 0.014); ring(d, 0.95, 0.005); ring(d, 0.78, 0.008); signs(d, 0.82, 0.91, 36, 1)
    for k in range(2): poly(d, [(0.77, np.pi / 2 + T * (i * 3 % 7) / 7) for i in range(7)], 0.007)
    for i in range(7): dot(d, 0.77, np.pi / 2 + T * i / 7, 0.030, 0.007); dot(d, 0.77, np.pi / 2 + T * i / 7, 0.010)
    ring(d, 0.33, 0.007); ring(d, 0.29, 0.004); signs(d, 0.17, 0.25, 9, 2); dot(d, 0, 0, 0.04, 0.007)
def sun(d):
    ring(d, 0.98, 0.016); ring(d, 0.74, 0.010); signs(d, 0.79, 0.90, 24, 3)
    for i in range(16):
        a = T * i / 16; l = 0.70 if i % 2 == 0 else 0.55
        q = [(0.34 + (l - 0.34) * t, a + 0.16 * np.sin(t * 5.2) * (1 - t * 0.6)) for t in np.linspace(0, 1, 14)]
        p = [(r, b + 0.10 * (1 - t) ** 0.8) for (r, b), t in zip(q, np.linspace(0, 1, 14))]; m = [(r, b - 0.10 * (1 - t) ** 0.8) for (r, b), t in zip(q, np.linspace(0, 1, 14))]
        poly(d, p + m[::-1], 0.007, False)
    ring(d, 0.33, 0.012); ring(d, 0.26, 0.005); poly(d, [(0.25, np.pi / 2 + T * i / 3) for i in range(3)], 0.007); dot(d, 0, 0, 0.05)
def snow(d):
    for i in range(24): arc(d, 0.98, T * i / 24 + 0.03, T * (i + 1) / 24 - 0.03, 0.014)
    ring(d, 0.92, 0.005); poly(d, [(0.90, T * i / 6) for i in range(6)], 0.007); poly(d, [(0.90, T * (i + 0.5) / 6) for i in range(6)], 0.004)
    for i in range(6):
        a = T * i / 6; poly(d, [(0.10, a), (0.88, a)], 0.012, False)
        for r, l in ((0.30, 0.13), (0.46, 0.19), (0.62, 0.16), (0.76, 0.09)):
            x0, y0 = r * np.cos(a), r * np.sin(a)
            for s in (1, -1):
                xx, yy = x0 + l * np.cos(a + s * 1.05), y0 + l * np.sin(a + s * 1.05); poly(d, [(r, a), (np.hypot(xx, yy), np.arctan2(yy, xx))], 0.009, False)
        dot(d, 0.66, a + T / 12, 0.018, 0.006)
    poly(d, [(0.17, T * i / 6) for i in range(6)], 0.009)
def storm(d):
    ring(d, 0.98, 0.012); ring(d, 0.70, 0.007)
    poly(d, [(0.94 if i % 2 else 0.80, T * i / 48) for i in range(48)], 0.010)
    for i in range(3):
        a = T * i / 3
        poly(d, [(0.08, a), (0.26, a + 0.55), (0.28, a + 0.15), (0.50, a + 0.55), (0.51, a + 0.28), (0.69, a + 0.52)], 0.016, False)
        poly(d, [(0.62 - 0.5 * t, a + 1.35 + t * 1.5) for t in np.linspace(0, 1, 20)], 0.008, False); dot(d, 0.60, a + 1.50, 0.03, 0.007)
    ring(d, 0.10, 0.008)
def shield(d):
    ring(d, 0.98, 0.030); ring(d, 0.90, 0.007); ring(d, 0.66, 0.018); signs(d, 0.71, 0.86, 16, 7, 0.016, True)
    for k in range(2): poly(d, [(0.65, np.pi / 4 * (2 * i + k)) for i in range(4)], 0.016)
    for i in range(8):
        a = T * (i + 0.5) / 8; poly(d, [(0.22, a), (0.35, a + 0.20), (0.46, a), (0.35, a - 0.20)], 0.014)
    ring(d, 0.17, 0.014); dot(d, 0, 0, 0.05)
def rose(d):
    ring(d, 0.98, 0.010); ring(d, 0.95, 0.004)
    for n, r, s in ((12, 0.46, 0.44), (8, 0.24, 0.22)):
        for i in range(n):
            cx, cy = pt(r, T * i / n); q = s * C * .97; d.ellipse([cx - q, cy - q, cx + q, cy + q], outline=255, width=int(0.006 * C))
    for i in range(24): dot(d, 0.93, T * (i + 0.5) / 24, 0.010)
    ring(d, 0.12, 0.010)
def wreath(d):
    ring(d, 0.60, 0.006); ring(d, 0.55, 0.004)
    for i in range(30):
        a = T * i / 30; s = 1 if i % 2 else -1
        q = [(0.80 + s * 0.13 * t * 1.1, a + 0.20 * t + 0.055 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 9)]; p = [(0.80 + s * 0.13 * t * 1.1, a + 0.20 * t - 0.055 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 9)]
        d.polygon([pt(*w) for w in q + p[::-1]], fill=190); poly(d, q + p[::-1], 0.005, False)
    ring(d, 0.80, 0.012)
    for i in range(5):
        a = np.pi / 2 + T * i / 5
        q = [(0.50 * np.sin(np.pi * t) ** 0.8, a + (t - 0.5) * 1.05) for t in np.linspace(0, 1, 24)]; poly(d, q, 0.009, False)
    dot(d, 0, 0, 0.07, 0.010)
def night(d):
    ring(d, 0.97, 0.010); ring(d, 0.68, 0.012); signs(d, 0.72, 0.80, 28, 9)
    for i in range(12):
        a = T * i / 12; d.polygon([pt(0.84, a - 0.10), pt(0.99, a), pt(0.84, a + 0.10), pt(0.88, a)], fill=255)
    for i in range(3):
        a = np.pi / 2 + T * i / 3; cx, cy = pt(0.42, a); s = 0.21 * C
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=255); ox, oy = pt(0.35, a); s *= 0.90; d.ellipse([ox - s, oy - s, ox + s, oy + s], fill=0)
    poly(d, [(0.67, np.pi / 2 + T * (i * 4 % 9) / 9) for i in range(9)], 0.007)
    d.polygon([pt(0.16, 0), pt(0.07, np.pi / 2), pt(0.16, np.pi), pt(0.07, -np.pi / 2)], fill=255); dot(d, 0, 0, 0.0)
save("runes_a.png", *[circle(f) for f in (arcane, sun, snow, storm)])
save("runes_b.png", *[circle(f) for f in (shield, rose, wreath, night)])

# ---------------------------------------------------------------- what lies on the ground: R cracks, G frost, B web, A splash
y, x = np.mgrid[0:M, 0:M]
X, Y = (x + 0.5) / M * 2 - 1, (y + 0.5) / M * 2 - 1
rad, ang = np.hypot(X, Y), np.arctan2(Y, X)
def lines(paths):
    im = Image.new("L", (M * 2, M * 2)); d = ImageDraw.Draw(im)
    for q, w0, w1 in paths:
        q = [((a + 1) * M, (b + 1) * M) for a, b in q]
        for i in range(len(q) - 1):
            w = max(1, int((w0 + (w1 - w0) * i / max(1, len(q) - 2)) * M)); d.line([q[i], q[i + 1]], fill=255, width=w)
            d.ellipse([q[i][0] - w / 2, q[i][1] - w / 2, q[i][0] + w / 2, q[i][1] + w / 2], fill=255)
    return np.asarray(im.resize((M, M), Image.LANCZOS)) / 255.0
r = np.random.default_rng(5); paths = []
def crack(p, a, l, w, deep):
    q = [p]; n = max(3, int(l / 0.045)); b = a
    for i in range(n):
        b = a + r.normal(0, 0.42); p = (p[0] + np.cos(b) * l / n, p[1] + np.sin(b) * l / n)
        if np.hypot(*p) > 0.97: break
        q.append(p)
        if deep and r.random() < 0.26: crack(p, a + r.choice([-1, 1]) * r.uniform(0.4, 1.0), l * r.uniform(0.2, 0.45), w * 0.55, deep - 1)
    if len(q) > 1: paths.append((q, w, w * 0.12))
for i in range(11): crack((0.0, 0.0), T * i / 11 + r.normal(0, 0.16), r.uniform(0.66, 0.96), 0.034, 2)
cr = lines(paths)
cracks = np.clip(cr * 0.85 + blur(cr, 7, False) * 0.5, 0, 1)
r = np.random.default_rng(8); paths = []
def fern(p, a, l, w, deep):
    n = max(3, int(l / 0.028)); q = [p]
    for i in range(n):
        a += r.normal(0, 0.05); p = (p[0] + np.cos(a) * l / n, p[1] + np.sin(a) * l / n)
        if np.hypot(*p) > 0.98: break
        q.append(p)
        if deep and i > 0:
            for s in (1, -1): fern(p, a + s * 1.02, l * 0.36 * (1 - i / n) + 0.012, w * 0.6, deep - 1)
    if len(q) > 1: paths.append((q, w, w * 0.3))
for i in range(18): fern((np.cos(T * i / 18) * 0.05, np.sin(T * i / 18) * 0.05), T * i / 18 + r.normal(0, 0.12), r.uniform(0.62, 0.96), 0.0085, 2)
fr = lines(paths)
frost = np.clip(fr * 0.9 + blur(fr, 5, False) * 0.5, 0, 1)
paths = []; n = 15; rays = [T * i / n + r.normal(0, 0.05) for i in range(n)]
for a in rays: paths.append(([(np.cos(a) * t, np.sin(a) * t) for t in np.linspace(0, r.uniform(0.86, 0.98), 12)], 0.007, 0.005))
for R0 in np.linspace(0.10, 0.90, 12):
    for i in range(n):
        a, b = rays[i], rays[(i + 1) % n] + (T if i == n - 1 else 0); s = R0 * (1 + r.normal(0, 0.015))
        paths.append(([(np.cos(a + (b - a) * t) * s * (1 - 0.13 * np.sin(np.pi * t)), np.sin(a + (b - a) * t) * s * (1 - 0.13 * np.sin(np.pi * t))) for t in np.linspace(0, 1, 7)], 0.005, 0.005))
web = np.clip(lines(paths) + blur(lines(paths), 4, False) * 0.35, 0, 1)
na = norm(fbm(M, 4, 5, 400)); arms = 0
for i, (k, p) in enumerate(((7, 0.4), (13, 1.9), (23, 0.7))): arms = arms + np.cos(ang * k + p + na * 3) * (0.10, 0.06, 0.03)[i]
splash = ss(0.0, 0.30, 0.80 + arms - rad + (na - 0.5) * 0.22)
save("ground.png", cracks, frost, web, splash)

# ---------------------------------------------------------------- a stroke of the brush: x along it (its head at the right), y across. R hot, G dense
w, h = 1024, 256
r = np.random.default_rng(9)
row = np.zeros(h)
for f, k in ((6, 1.0), (14, 0.8), (31, 0.6), (64, 0.35)): row += k * np.interp(np.linspace(0, f, h), np.arange(f + 1), r.random(f + 1))
row = norm(row, 0, 100)
base = np.zeros((h, w)); start = np.interp(np.linspace(0, 40, h), np.arange(41), r.random(41))
u = np.linspace(0, 1, w)[None, :]; v = np.linspace(0, 1, h)[:, None]
fine = norm(blur(r.random((h, w)), 1.2)); fine = norm(np.fft.irfft2(np.fft.rfft2(fine) * np.exp(-2 * (np.pi * 40 * np.fft.rfftfreq(w)[None, :]) ** 2), s=(h, w)))
dense = ss(0.0, 0.35, u - start[:, None] * 0.62) * (0.45 + 0.55 * row[:, None]) * (0.55 + 0.45 * fine)
hot = dense * (0.35 + 0.65 * u) * (0.5 + 0.5 * row[:, None])
save("streak.png", norm(hot, 0, 99.8), np.clip(dense * 1.25, 0, 1), fine)

if len(sys.argv) > 1:
    P = sys.argv[1]; os.makedirs(P, exist_ok=True)
    def show(name, w):
        im = Image.open(os.path.join(OUT, name)); ch = im.split()
        o = Image.new("L", (w * len(ch), int(w * im.height / im.width)))
        for i, c in enumerate(ch): o.paste(c.resize((w, o.height), Image.LANCZOS), (w * i, 0))
        return o
    a = [show("noise.png", 380), show("sprites.png", 506), show("runes_a.png", 380), show("runes_b.png", 380), show("ground.png", 380), show("streak.png", 506)]
    s = Image.new("L", (1520, sum(q.height for q in a))); yy = 0
    for q in a: s.paste(q, (0, yy)); yy += q.height
    s.save(os.path.join(P, "textures.png"))
