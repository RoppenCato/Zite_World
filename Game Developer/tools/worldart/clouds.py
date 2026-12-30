"""Eight great clouds, heaps upon heaps, for shaders/cloud.gdshader: r, g which way a point of the cloud faces (to the right, up), b how open it lies (dark in the folds), a how thick. The sun is laid on them in the game, so one picture
serves every hour.      python tools/worldart/clouds.py        writes game/world/tex/clouds.png, two across, four down, each 1024 by 512"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from brush import ss, noise, blur
W, H = 1024, 512

def soft(a, r):
    k = np.exp(-.5 * (np.arange(-int(r * 3), int(r * 3) + 1) / r) ** 2); k /= k.sum()
    p = len(k) // 2; q = np.pad(a, p, mode='edge')
    q = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, q); return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, q)

def cloud(seed, kind):
    r = np.random.default_rng(seed); wx = (noise(1024, seed + 50, 1.7, 6, None, False)[:H] - .5) * 18; wy = (noise(1024, seed + 80, 1.7, 6, None, False)[:H] - .5) * 18
    fx = (noise(1024, seed + 51, 1.2, 24, None, False)[:H] - .5) * 4; fy = (noise(1024, seed + 81, 1.2, 24, None, False)[:H] - .5) * 4
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); X = x + wx + fx; Y = (H - 1 - y) + wy + fy; base = 92.
    P = []; towers = {'tower': [(.5, 1.0, .20)], 'twin': [(.36, .95, .17), (.66, .68, .19)], 'long': [(.25, .42, .16), (.5, .55, .2), (.76, .40, .16)], 'heap': [(.42, .70, .24), (.68, .5, .2)]}[kind]
    for i in range(38):
        u = r.uniform(.10, .90); top = max(t[1] * np.exp(-((u - t[0]) / t[2]) ** 2) for t in towers) * 330 + 20; q = r.uniform(26, 60) * (.6 + .5 * top / 330) * min(1, min(u - .04, .96 - u) * 6 + .35)
        for k in range(int(1 + top / 85)): v = r.random(); P.append((u * W + r.normal() * 14, base + v * max(0, top - q), r.normal() * 40, q * (1.08 - .30 * v)))
    L = [P]
    for much, n in ((.52, 6), (.46, 5)):
        c = []
        for (px, py, pz, pr) in L[-1]:
            for _ in range(n):
                a = r.uniform(-.35, 3.5); e = r.uniform(-.2, 1.2); d = (np.cos(a) * np.cos(e), np.sin(a) * np.cos(e) * .95, np.sin(e)); s = pr * much * r.uniform(.62, 1.15)
                if s > 5: c.append((px + d[0] * pr * .84, py + d[1] * pr * .84, pz + d[2] * pr * .84, s))
        L.append(c)
    Z = np.full((H, W), -1e4, np.float32)
    for ps in L:
        for (px, py, pz, pr) in ps:
            if py + pr < base - 6: continue
            a0, a1, b0, b1 = max(0, int(H - 1 - py - pr - 40)), min(H, int(H - 1 - py + pr + 40)), max(0, int(px - pr - 40)), min(W, int(px + pr + 40))
            if a0 >= a1 or b0 >= b1: continue
            q = pr * pr - (X[a0:a1, b0:b1] - px) ** 2 - (Y[a0:a1, b0:b1] - py) ** 2; z = pz + np.sqrt(np.maximum(q, 0)); z = np.where(q > 0, z, -1e4); Z[a0:a1, b0:b1] = np.maximum(Z[a0:a1, b0:b1], z)
    m = (Z > -9e3).astype(np.float32); flat = np.clip((Y - base + 22) / 40, 0, 1); lo = Z[Z > -9e3].min(); z = np.where(Z > -9e3, Z, lo - 40)
    nx = np.zeros((H, W)); ny = nx.copy(); nz = nx.copy()
    for s, k in ((1.6, .35), (6, .8), (20, 1.1), (48, .8)):
        b = soft(z, s); gy, gx = np.gradient(b); l = np.sqrt(gx * gx + gy * gy + 1 * (1 + s * .02)); nx += -gx / l * k; ny += gy / l * k; nz += k / l
    l = np.sqrt(nx * nx + ny * ny + nz * nz); nx /= l; ny /= l
    ao = np.clip(1 - (soft(z, 11) - z) / 42, 0, 1) * .55 + np.clip(1 - (soft(z, 34) - z) / 110, 0, 1) * .45
    a = soft(m, 1.3); a = np.clip(a * 1.25 - .12, 0, 1) * flat ** 1.4; wis = noise(1024, seed + 7, 1.8, 5)[:H]; a *= np.clip((Y - base + 10) / 60 + wis * 1.5 - .35, 0, 1)
    e = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) / 14; a *= np.clip(e, 0, 1)
    return np.stack([nx * .5 + .5, ny * .5 + .5, np.clip(ao, 0, 1), a], -1)

if __name__ == '__main__':
    o = np.zeros((H * 4, W * 2, 4), np.float32)
    for i, (s, k) in enumerate(((11, 'tower'), (12, 'heap'), (13, 'long'), (14, 'twin'), (15, 'heap'), (16, 'long'), (17, 'tower'), (18, 'twin'))): o[(i // 2) * H:(i // 2 + 1) * H, (i % 2) * W:(i % 2 + 1) * W] = cloud(s, k); print(i)
    Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(os.path.dirname(__file__), '..', '..', 'game', 'world', 'tex', 'clouds.png'))
