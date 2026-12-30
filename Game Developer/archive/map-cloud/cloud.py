"""The cloud on the great map, a tile: python tools/map/cloud.py game/ui/map/cloud.png        red: how thick, green: how the light from the upper left lies on it. Puffs seen from above. Owner: Vera."""
import sys
import numpy as np
from PIL import Image

n = 768
r = np.random.default_rng(11)
y, x = np.mgrid[0:n, 0:n].astype(np.float32)
h = np.zeros((n, n), np.float32)
for much, lo, hi, up in ((26, 95, 150, 0), (90, 42, 78, 1), (260, 18, 36, 1)):      # large ones, and smaller ones on their backs
    for _ in range(much):
        cx, cy, k = r.random() * n, r.random() * n, lo + r.random() * (hi - lo)
        dx = (x - cx + n / 2) % n - n / 2; dy = (y - cy + n / 2) % n - n / 2
        d = 1 - (dx * dx + dy * dy) / (k * k); top = np.sqrt(np.maximum(d, 0)) * k
        under = h[int(cy) % n, int(cx) % n] * 0.86 if up else 0
        h = np.where(d > 0, np.maximum(h, under + top * (0.62 if up else 0.7)), h)


def soft(a, s):      # over the edges too, so that it tiles
    k = np.fft.fftfreq(n); g = np.exp(-2 * (np.pi * s) ** 2 * (k[None, :] ** 2 + k[:, None] ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * g)).astype(np.float32)


def torn(lo, hi, seed):      # noise that tiles
    k = np.fft.fftfreq(n) * n; f = np.hypot(k[None, :], k[:, None]); a = np.random.default_rng(seed).normal(size=(n, n))
    a = np.real(np.fft.ifft2(np.fft.fft2(a) * np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1) ** 1.5, 0))); return a / a.std()


j = (y + torn(4, 90, 2) * 7.5).astype(int) % n; i = (x + torn(4, 90, 3) * 7.5).astype(int) % n      # no puff is a ball
h = soft(soft(h, 5)[j, i], 2.6) + torn(10, 160, 4) * 2.4
b = soft(h, 8); gx = np.roll(b, -1, 1) - np.roll(b, 1, 1); gy = np.roll(b, -1, 0) - np.roll(b, 1, 0)      # by its large shape only, else it looks like rock
light = np.clip((gx * 0.52 + gy * 0.62 + 2 * 0.62) / np.sqrt(gx * gx + gy * gy + 4), 0, 1)      # what rises to the right and down looks at the light
deep = np.clip((h - soft(h, 26)) / 40 + 0.5, 0, 1)      # the valleys between the puffs lie in shade
light = np.clip(0.55 * light + 0.45 * soft(deep, 2), 0, 1)
even = lambda a: (a - a.min()) / (a.max() - a.min())
u = lambda a: (even(a) * 255).astype(np.uint8)
Image.fromarray(np.dstack([u(h), u(light), np.zeros((n, n), np.uint8)])).save(sys.argv[1], optimize=True)
