"""The galaxy (a band that repeats sideways) and the moon's face.      python tools/worldart/heaven.py        writes game/world/tex/galaxy.png (2048 x 1024), moon.png (512)"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from brush import ss, noise, blur
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'game', 'world', 'tex')
def galaxy():
    n = 2048; y, x = np.mgrid[0:1024, 0:n].astype(np.float32); g = lambda s, *a, **k: noise(n, s, *a, **k)[:1024]
    w = (g(1, 2.2, 1, 12) - .5) * 260 + (g(2, 1.9, 4) - .5) * 120; v = (y + w - 512) / 512
    a = g(3, 1.9, 3); b = g(4, 1.7, 8); c = g(5, 2.2, 2, 20); d = g(6, 1.6, 10)
    band = np.exp(-(v / .34) ** 2); core = np.exp(-(v / .15) ** 2) * (.45 + .55 * ss(.3, .8, c)); dust = ss(.42, .66, a * .6 + d * .4) * np.exp(-((v + .03) / .20) ** 2)
    col = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    o = np.zeros((1024, n, 3))
    o += (band * (.25 + .75 * b))[..., None] * col('3a2a9a') * 1.0
    o += (band * ss(.50, .85, a))[..., None] * col('c04ad0') * .75; o += (np.exp(-((v - .16) / .22) ** 2) * ss(.45, .85, c * .6 + b * .4))[..., None] * col('1fa8c8') * .70
    o += (np.exp(-((v + .15) / .16) ** 2) * ss(.52, .9, d * .5 + c * .5))[..., None] * col('ff7a8a') * .55; o += (core * ss(.25, .8, b))[..., None] * col('ffd8e8') * .75
    o *= (1 - .78 * dust)[..., None]; r = np.random.default_rng(8)
    for i in range(9000):      # its stars: thick in the band
        X, Y = r.integers(n), r.integers(1024); p = band[Y, X] * (1 - dust[Y, X]) + .05
        if r.random() > p: continue
        s = r.random() ** 6; t = np.array([1, .9 + .1 * r.random(), .85 + .15 * r.random()]) * (.25 + 1.2 * s); o[Y, X] += t
        if s > .35:
            for q in (-1, 1): o[Y, (X + q) % n] += t * .4; o[(Y + q) % 1024, X] += t * .4
    e = np.clip(np.minimum(y, 1023 - y) / 160, 0, 1); o *= (e * e * (3 - 2 * e))[..., None]
    Image.fromarray((np.clip(o, 0, 1) ** .9 * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, 'galaxy.png'))
def moon():
    n = 512; y, x = np.mgrid[0:n, 0:n].astype(np.float32); u = (x - 255.5) / 240; v = (y - 255.5) / 240; r = np.hypot(u, v); z = np.sqrt(np.clip(1 - r * r, 0, 1)); a = noise(n, 1, 2.3, 2, 14); b = noise(n, 2, 1.7, 6); R = np.random.default_rng(3)
    c = .80 + (b - .5) * .10 - ss(.50, .72, a) * .26
    for i in range(70):
        t = R.random() * 6.28; q = R.random() ** .6 * .95; cx, cy = np.cos(t) * q, np.sin(t) * q; s = R.uniform(.02, .055) if i > 9 else R.uniform(.07, .16); k = np.sqrt(max(.1, 1 - q * q)); du = (u - cx); dv = (v - cy); ra = du * np.cos(t) + dv * np.sin(t); ta = -du * np.sin(t) + dv * np.cos(t); d = np.hypot(ra / k, ta) / s
        c += np.exp(-((d - 1) / .16) ** 2) * .10 * np.clip(1 + (du + dv) / s * .6, 0, 2) - ss(1., .6, d) * .07
    c = blur(c, .8); al = np.clip((1 - r) * 240 / 1.5, 0, 1); lim = .72 + .28 * z
    o = np.stack([c * lim * .97, c * lim, np.clip(c * lim * 1.06 + .02, 0, 1), al], -1); Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, 'moon.png'))
galaxy(); moon()
