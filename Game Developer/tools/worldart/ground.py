"""The kinds of ground, painted: eight squares one under the other (game/world/tex/ground.png), each 1024 points a side and repeating. Colour round a middle grey: the shader lays the land's own colour under it (0.5 leaves it as it is);
alpha is how high a point lies, so that sand runs into the hollows between stones first.      python tools/worldart/ground.py [only which]        Then: sh tools/check.sh
0 grass, 1 path, 2 rock, 3 sand, 4 snow, 5 mud and moss, 6 paving, 7 crystal ground"""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from brush import *
N = 1024
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'game', 'world', 'tex')

def even(c, to=.5, want=None):
    """The mean of the picture becomes the middle grey, colour by colour, so that the land keeps its own colour"""
    m = c.reshape(-1, 3).mean(0); c = c * (to / m)
    if want: c = to + (c - to) * want
    return c

def grass():
    r = np.random.default_rng(1); way = noise(N, 2, 2.2, 1, 9) * 6.283 * 1.6; lush = noise(N, 3, 2., 2, 30)
    k = Canvas(N, (.30, .36, .30), .1)
    for i in range(17000):
        x, y = r.random(2) * N; t = i / 17000; a = way[int(y), int(x)] + r.normal() * .55; l = lush[int(y), int(x)]
        b = .55 + .55 * t + r.normal() * .09; warm = r.normal() * .10 + (l - .5) * .30
        root = np.array([.78 + warm, .95, .72 - warm]) * b * .62; tip = np.array([1.02 + warm * 1.4, 1.10, .74 - warm]) * b * (.86 + .3 * l)
        k.stroke(x, y, r.uniform(34, 92), r.uniform(5, 10), a, root, high=.15 + .8 * t, tip=tip, bend=r.normal() * .16, rnd=r, bristle=.25)
    return even(k.c, want=.62), k.h

def path():
    r = np.random.default_rng(11); a = noise(N, 12, 1.7, 2); b = noise(N, 13, 1.1, 8)
    base = np.stack([.52 + (a - .5) * .22, .50 + (a - .5) * .20, .48 + (a - .5) * .12], -1) * (1 + (b - .5) * .22)[..., None]
    k = Canvas(N); k.c[:] = base; k.h[:] = a * .35
    for i in range(1500):      # broad dry strokes, as if swept by feet
        x, y = r.random(2) * N; s = 1 + r.normal() * .10
        k.stroke(x, y, r.uniform(60, 200), r.uniform(10, 30), r.normal() * .5 + .2, np.array([.55, .51, .46]) * s, much=.30, rnd=r, bristle=.5, pointed=.3)
    y, x = np.mgrid[0:N, 0:N]
    for i in range(330):      # pebbles, each with its light and its shadow
        cx, cy = r.random(2) * N; s = r.uniform(5, 13) if i > 45 else r.uniform(15, 26); q = r.uniform(.6, .95); t = r.random() * 3.14
        R = int(s * 1.7) + 3; gx = np.arange(int(cx) - R, int(cx) + R); gy = np.arange(int(cy) - R, int(cy) + R); px = gx[None] - cx; py = gy[:, None] - cy
        u = (px * np.cos(t) + py * np.sin(t)) / s; v = (-px * np.sin(t) + py * np.cos(t)) / (s * q); d = np.hypot(u, v); sh = np.hypot((px - s * .28) / s, (py - s * .32) / s)
        ix = np.ix_(gy % N, gx % N); k.c[ix] *= (1 - .42 * np.clip((1.12 - sh) * 4, 0, 1))[..., None]
        al = np.clip((1 - d) * s / 1.6, 0, 1)[..., None]; li = .5 - (px + py * 1.2) / s * .26 + (1 - d) * .10; tone = r.normal() * .07; hue = r.choice([-.05, 0, .06])
        k.c[ix] = k.c[ix] * (1 - al) + np.stack([li + tone + hue, li + tone, li + tone - hue + .02], -1) * 1.12 * al; k.h[ix] = np.maximum(k.h[ix], al[..., 0] * (.5 + .5 * np.clip(1 - d, 0, 1)))
    return even(k.c, want=.8), k.h

def rock():
    w = (noise(N, 21, 2., 2, 20, False) - .5) * 60, (noise(N, 22, 2., 2, 20, False) - .5) * 60
    r = np.random.default_rng(23); h = np.zeros((N, N), np.float32); c = np.full((N, N, 3), .5, np.float32); crack = np.zeros((N, N), np.float32)
    for many, much, seed, sq in ((25, .8, 31, (1.35, .8)), (100, .6, 32, (1.3, .85)), (400, .32, 33, (1.2, .9))):
        f1, f2, who, dx, dy = cells(N, many, seed, .95, sq, w); m = who.max() + 1; tilt = r.normal(size=(m, 2)) * .62; up = r.random(m)
        pl = up[who] * .6 + dx * tilt[who][..., 0] + dy * tilt[who][..., 1]; e = f2 - f1
        light = np.tanh((tilt[who][..., 0] * .62 + tilt[who][..., 1] * .78) * -.9) * .34
        c += (light * much)[..., None] * np.array([1.06, 1., .92]); c += ((r.random((m, 3)) - .5)[who]) * .045 * much
        own = (r.random(m) ** 2.2)[who]; edge = ss(.10, .0, e) * own; c -= (edge * .30 * much)[..., None] * np.array([1.05, 1, .85]); hi = ss(.24, .10, e) * ss(.04, .10, e) * ((dx + dy) < 0); c += (hi * .16 * much)[..., None] * np.array([1.1, 1, .85])
        h += pl * much * .5 - edge * .5 * much; crack = np.maximum(crack, edge * much)
    k = Canvas(N); k.c[:] = blur(c, 1.1); r2 = np.random.default_rng(24)
    for i in range(5200):      # painted over with short flat strokes that take the colour from under them, so the facets are brushwork, not glass
        x, y = r2.random(2) * N; q = c[int(y), int(x)]; k.stroke(x, y, r2.uniform(20, 70), r2.uniform(6, 20), r2.normal() * .35 + .5, q * (1 + r2.normal() * .055) + r2.normal(size=3) * .014, much=.55, rnd=r2, bristle=.22, pointed=.35)
    c2 = k.c; cr = blur(crack, .8); c2 = c2 * (1 - .20 * ss(.45, 1., cr))[..., None]; h = (h - h.min()) / np.ptp(h)
    return even(c2, want=.62), h

def sand():
    a = noise(N, 41, 2.3, 1, 8, False) - .5; b = noise(N, 42, 1.0, 20); y, x = np.mgrid[0:N, 0:N] / N
    ph = (y * 17 + x * 4 + a * 7.) % 1.; rip = np.where(ph < .72, ph / .72, (1 - ph) / .28); rip = blur(rip.astype(np.float32), 2.2); fade = .35 + .65 * noise(N, 43, 2., 2, 7)
    l = relief(blur(rip, 1.5), 3.2) * fade; h = rip * fade * .7 + a * .3 + .15
    c = np.stack([.5 + l * 1.05 + (b - .5) * .055, .5 + l + (b - .5) * .05, .5 + l * .75 + (b - .5) * .04], -1); c += ((rip - .5) * fade * .13)[..., None] * np.array([1.1, .95, .6])
    r = np.random.default_rng(44); k = Canvas(N); k.c[:] = c
    for i in range(1500):
        X, Y = r.random(2) * N; k.stroke(X, Y, r.uniform(50, 150), r.uniform(5, 13), .22 + r.normal() * .16, np.array([.55, .51, .44]) * (1 + r.normal() * .10), much=.20, rnd=r, bristle=.4, pointed=.6)
    return even(k.c, want=1.0), np.clip(h, 0, 1)

def snow():
    a = noise(N, 51, 2.6, 1, 14, False); b = noise(N, 52, 1.2, 16); l = relief(blur(a, 3), 30.); l2 = relief(blur(noise(N, 53, 2., 6, 60, False), 2), 12.)
    t = np.clip(l + l2 * .6, -.3, .3)[..., None]; c = .5 + t * np.array([.62, .42, .18]) + ((b - .5) * .03)[..., None]; r = np.random.default_rng(54); k = Canvas(N); k.c[:] = c
    for i in range(700):
        X, Y = r.random(2) * N; q = k.c[int(Y), int(X)]; k.stroke(X, Y, r.uniform(70, 220), r.uniform(12, 34), .35 + r.normal() * .3, q * (1 + r.normal() * .035), much=.4, rnd=r, bristle=.10, pointed=.5)
    return even(k.c, want=.9), np.clip(a, 0, 1)

def mud():
    a = noise(N, 61, 1.9, 2, 40); b = noise(N, 62, 1.2, 12); c = np.stack([.42 + a * .16, .42 + a * .14, .40 + a * .10], -1) * (1 + (b - .5) * .16)[..., None] + relief(blur(a, 2), 5.)[..., None] * .8
    k = Canvas(N); k.c[:] = c; k.h[:] = a * .55; r = np.random.default_rng(63); wet = noise(N, 64, 2., 2, 10); n = 0
    while n < 7000:      # cushions of moss on what lies high
        x, y = r.random(2) * N; q = a[int(y), int(x)] * .6 + wet[int(y), int(x)] * .4
        if q < .48: n += .35; continue
        n += 1; s = .72 + n / 7000 * .5 + r.normal() * .08; k.stroke(x, y, r.uniform(9, 26), r.uniform(8, 20), r.random() * 6.28, np.array([.44, .58, .30]) * s, high=.5 + .5 * n / 7000, tip=np.array([.60, .72, .36]) * s, much=.85, rnd=r, bristle=.3, pointed=.25)
    return even(k.c, want=.85), k.h

def paving():
    w = (noise(N, 71, 2., 3, 24, False) - .5) * 60, (noise(N, 72, 2., 3, 24, False) - .5) * 60; f1, f2, who, dx, dy = cells(N, 100, 73, .72, (1, 1.12), w); r = np.random.default_rng(74); m = who.max() + 1
    e = f2 - f1; stone = ss(.07, .17, e); top = blur(ss(.05, .42, e), 2.); tone = r.random(m) * .20 - .10; hue = (r.random((m, 3)) - .5) * .07; tilt = r.normal(size=(m, 2)) * .10
    l = relief(top, 5.5); c = .52 + tone[who][..., None] + hue[who] + (dx * tilt[who][..., 0] + dy * tilt[who][..., 1])[..., None] + l[..., None] * np.array([1.05, 1, .85]); b = noise(N, 75, 1.4, 6); c = c * (1 + (b - .5) * .12)[..., None]
    k = Canvas(N); k.c[:] = c
    for i in range(3600):
        x, y = r.random(2) * N; q = c[int(y), int(x)]; k.stroke(x, y, r.uniform(16, 52), r.uniform(6, 14), r.normal() * .5 + .3, q * (1 + r.normal() * .05), much=.4 * float(stone[int(y), int(x)]), rnd=r, bristle=.25, pointed=.3)
    gap = np.array([.27, .30, .24]) * (1 + (noise(N, 76, 1.2, 10) - .5) * .5)[..., None]; c = k.c * stone[..., None] + gap * (1 - stone)[..., None]
    return even(c, want=.95), stone * (.55 + .45 * top)

def crystal():
    r = np.random.default_rng(81); w = (noise(N, 82, 2., 2, 14, False) - .5) * 110, (noise(N, 83, 2., 2, 14, False) - .5) * 110; c = np.full((N, N, 3), .42, np.float32); h = np.zeros((N, N), np.float32)
    for many, much, seed in ((49, 1., 84), (260, .6, 85)):
        f1, f2, who, dx, dy = cells(N, many, seed, 1., (.75, 1.3), w); m = who.max() + 1; tilt = r.normal(size=(m, 2)); e = f2 - f1; q = dx * tilt[who][..., 0] + dy * tilt[who][..., 1]
        c += (q * .20 * much)[..., None] * np.array([.9, .85, 1.2]) + (r.random((m, 3))[who] - .5) * .16 * much; c += (ss(.05, .015, e) * .30 * much)[..., None] * np.array([.9, .8, 1.3]); h += (q * .3 + r.random(m)[who] * .5) * much
    k = Canvas(N); k.c[:] = blur(c, .8)
    for i in range(3000):
        x, y = r.random(2) * N; q = c[int(y), int(x)]; k.stroke(x, y, r.uniform(20, 60), r.uniform(5, 13), r.normal() * .5 + 1.1, q * (1 + r.normal() * .08), much=.35, rnd=r, bristle=.2, pointed=.5)
    return even(k.c, want=.9), (h - h.min()) / np.ptp(h)

ALL = [grass, path, rock, sand, snow, mud, paving, crystal]
if __name__ == '__main__':
    f = os.path.join(OUT, 'ground.png'); old = np.asarray(Image.open(f)).copy() if os.path.exists(f) else np.zeros((N * 8, N, 4), np.uint8)
    for i, k in enumerate(ALL):
        if len(sys.argv) > 1 and k.__name__ not in sys.argv[1:]: continue
        c, h = k(); lo, hi = np.percentile(h, [1, 99]); old[i * N:i * N + N, :, :3] = (np.clip(c, 0, 1) * 255 + .5); old[i * N:i * N + N, :, 3] = np.clip((h - lo) / (hi - lo), 0, 1) * 255; print(k.__name__)
    Image.fromarray(old).save(f)
