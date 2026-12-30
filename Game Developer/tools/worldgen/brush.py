"""The hand that paints the maps: mountains, hills, dunes and clouds from polygons, trees and houses from their photographs (stamps.py), all with a lit side at the upper left and an inked edge. maps.py says where they stand. Owner: Ross.
Every sign is an RGBA picture with its foot: (image, x of the foot, y of the foot), in points of the canvas."""
import json, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "stamps")
_shot, _raw, _done = None, {}, {}
rgba = lambda c, a=255: tuple(int(np.clip(q, 0, 255)) for q in c[:3]) + (int(a),)
toward = lambda a, b, t: tuple(np.array(a[:3], float) * (1 - t) + np.array(b[:3], float) * t)


def shots():
    global _shot
    if _shot is None: _shot = json.load(open(os.path.join(SHOTS, "shot.json"), encoding="utf-8"))
    return _shot


def inked(im, ink, wide, a=235):
    """An edge of ink round a picture that stands on nothing; its room grows by the edge."""
    p = int(np.ceil(wide)) + 2; big = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); big.paste(im, (p, p)); al = big.getchannel("A")
    fat = np.zeros((big.height, big.width), np.uint8); src = np.asarray(al)
    for k in range(16):
        t = k * np.pi / 8; dx, dy = int(round(np.cos(t) * wide)), int(round(np.sin(t) * wide)); fat = np.maximum(fat, np.roll(np.roll(src, dy, 0), dx, 1))
    under = Image.new("RGBA", big.size, rgba(ink)); under.putalpha(Image.fromarray(fat).point(lambda v: int(v * a / 255))); under.alpha_composite(big); return under, p


def shot(key, high, ink, line=1.6, warm=0.0, dark=1.0, sat=1.12, tint=None, wide=None):
    """A photographed sign, `high` points high (or `wide` broad)."""
    k = (key, round(high or 0), round(wide or 0), ink, line, round(warm, 2), round(dark, 2), tint)
    if k in _done: return _done[k]
    q = shots()[key]
    if key not in _raw: _raw[key] = Image.open(os.path.join(SHOTS, "%d.png" % q["n"])).convert("RGBA")
    r = _raw[key]; f = (high / r.height) if high else wide / r.width; w, h = max(3, round(r.width * f)), max(3, round(r.height * f)); a = np.asarray(r, np.float32); a = np.dstack([a[..., :3] * (a[..., 3:] / 255), a[..., 3]])      # so that the empty round it does not darken the edge
    a = np.dstack([np.asarray(Image.fromarray(a[..., i]).resize((w, h), Image.LANCZOS if f < .5 else Image.BICUBIC)) for i in range(4)]); al = np.clip(a[..., 3:], 0, 255); c = a[..., :3] / np.maximum(al / 255, .02)
    g = c.mean(-1, keepdims=True); c = (g + (c - g) * sat) * dark
    if tint: c = c * .72 + np.array(tint, np.float32) * .28 * (.55 + g / 210)
    c = c + np.array([26, 14, -14], np.float32) * warm; im = Image.fromarray(np.clip(np.dstack([c, al]), 0, 255).astype(np.uint8), "RGBA"); im, p = inked(im, ink, line) if line else (im, 0)
    _done[k] = (im, q["foot"][0] * f + p, q["foot"][1] * f + p); return _done[k]


def _zig(rng, n, a): return rng.uniform(-a, a, n)


def _grain(w, h, rng, slant=.6):
    """Strokes of a dry brush, down and to the right, -1 .. 1."""
    if not slant: return np.asarray(Image.fromarray(rng.random((h // 2 + 4, w // 7 + 4), np.float32) * 2 - 1).resize((w, h), Image.BICUBIC))
    m = int(h * abs(slant)) + 4; n = rng.random((h // 11 + 4, (w + m) // 3 + 4), np.float32) * 2 - 1; return np.asarray(Image.fromarray(n).resize((w + m, h), Image.BICUBIC).transform((w, h), Image.AFFINE, (1, -slant, m if slant > 0 else 0, 0, 1, 0), Image.BILINEAR))


def _finish(im, rng, strokes, foot, k):
    """Drawn k times too large: brush strokes over it, its foot melting into the ground, and drawn together."""
    w, h = im.size; a = np.asarray(im, np.float32).copy(); a[..., :3] *= (1 + _grain(w, h, rng) * strokes)[..., None]
    if foot:
        y = np.linspace(0, 1, h, dtype=np.float32)[:, None] + _grain(w, h, rng, 0) * .05; a[..., 3] *= np.clip((1 - y) / foot, 0, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").resize((w // k, h // k), Image.LANCZOS)


def peak(high, rng, pal, snow=.45, broad=1.0, line=1.5, low=None):
    """One mountain. pal: lit, mid, dark, ink, snow, shade. snow: how far down from the top it lies, 0 none."""
    k = 2; h = high * k; w = h * rng.uniform(1.12, 1.42) * broad; m = 6 * k; W, H = int(w + 2 * m), int(h + 2 * m); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); at = lambda x, y: (m + (x * .5 + .5) * w, m + (1 - y) * h)
    t = rng.uniform(-.16, .12); n = 6; ys = np.sort(np.r_[1, rng.uniform(.10, .92, n), 0])[::-1]; pl, pr = rng.uniform(.82, 1.18, 2)
    side = lambda p, s: [(t + s * ((1 - y) ** p) * (1 - s * t) * (1 + (z if 0 < y < 1 else 0)), y) for y, z in zip(ys, _zig(rng, n + 2, .10) * np.clip(ys * 3, 0, 1))]
    L, R = side(pl, -1), side(pr, 1); b = rng.uniform(.02, .30); ry = np.linspace(1, 0, 8); rx = [t + (b - t) * (1 - y) ** 1.1 + z * (1 - y) * (.35 + y) for y, z in zip(ry, _zig(rng, 8, .22))]; rx[0] = t; mid = list(zip(rx, ry)); X = lambda y: float(np.interp(-y, -ry, rx)); left = lambda y: float(np.interp(-y, [-q[1] for q in L], [q[0] for q in L])); right = lambda y: float(np.interp(-y, [-q[1] for q in R], [q[0] for q in R]))
    P = lambda pts, c: d.polygon([at(*q) for q in pts], fill=rgba(c)); P(L + mid[::-1], pal["lit"]); P(R + mid[::-1], pal["dark"])
    for y in np.sort(rng.uniform(.30, .90, 4))[::-1]:                              # arms that run down the lit side, each with its own shadow
        x = X(y); lo = max(0, y - rng.uniform(.30, .55)); e = left(lo) * rng.uniform(.25, .80) + x * .3; P([(x, y), (x - (x - e) * .45 + rng.uniform(-.03, .03), (y + lo) / 2 + .03), (e, lo), (e + (X(lo) - e) * rng.uniform(.30, .55), lo), (x - (x - e) * .12, (y + lo) / 2)], toward(pal["mid"], pal["lit"], rng.uniform(0, .25)))
    for y in np.sort(rng.uniform(.25, .85, 3))[::-1]:                              # and on the dark side a little light
        x = X(y); lo = max(0, y - rng.uniform(.28, .5)); e = right(lo) * rng.uniform(.45, .85); P([(x, y), (x + (e - x) * .55, (y + lo) / 2 + .04), (e, lo), (x + (e - x) * .45, lo), (x + (e - x) * .22, (y + lo) / 2)], toward(pal["dark"], pal["mid"], rng.uniform(.30, .55)))
    if snow > 0:
        s = 1 - snow * rng.uniform(.85, 1.15); teeth = lambda x0, x1, c: [(x0 + (x1 - x0) * i / c, np.clip(s + (.13 if i % 2 else -.11) * rng.uniform(.5, 1.2), .05, .97)) for i in range(c + 1)]; edge = lambda S: [q for q in S if q[1] > s]
        a = teeth(left(s), X(s), 5); P(edge(L) + [(left(s), s)] + a[1:-1] + [(X(s - .06), s - .06)] + [q for q in mid if q[1] > s - .06][::-1], pal["snow"]); a = teeth(X(s), right(s), 5); P(edge(R) + [(right(s), s)] + a[1:-1][::-1] + [(X(s - .06), s - .06)] + [q for q in mid if q[1] > s - .06][::-1], pal["shade"])
        for _ in range(3): y = rng.uniform(s + .02, .92); x = X(y); e = left(y - .12) * .5 + x * .5; P([(x, y), (e, y - .13), (e + (x - e) * .5, y - .15)], toward(pal["snow"], pal["shade"], .45))
    if low is not None:                                                            # the ground climbs its feet
        a = np.asarray(im, np.float32).copy(); t = np.clip((np.arange(H, dtype=np.float32)[:, None] - m) / h, 0, 1) + _grain(W, H, rng) * .10; t = np.clip((t - .52) / .40, 0, 1)[..., None] * .82; g = a[..., :3].mean(-1, keepdims=True) / 165; a[..., :3] = a[..., :3] * (1 - t) + np.array(low, np.float32) * np.clip(g, .55, 1.15) * t; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    im = _finish(im, rng, .07 if snow < .3 else .042, .20, 1); d = ImageDraw.Draw(im); ink = rgba(pal["ink"], 235); d.line([at(*q) for q in L if q[1] > .16], fill=ink, width=int(line * k), joint="curve"); d.line([at(*q) for q in R if q[1] > .10], fill=ink, width=int(line * k * 1.35), joint="curve")
    d.line([at(*q) for q in mid[:5]], fill=rgba(pal["ink"], 90), width=max(1, int(line * k * .6)), joint="curve"); im = im.resize((W // k, H // k), Image.LANCZOS); return im, at(0, 0)[0] / k, (m + h) / k - high * .06


def hill(high, rng, lit, mid, dark, ink, line=1.4):
    """A round green hill; only its back is inked."""
    k = 2; h = high * k; w = h * rng.uniform(2.1, 2.9); m = 5 * k; W, H = int(w + 2 * m), int(h + 2 * m); y, x = np.mgrid[0:H, 0:W].astype(np.float32); u = (x - m) / w * 2 - 1; v = 1 - (y - m) / h; s = rng.uniform(-.25, .25); a, b = rng.uniform(1.7, 2.3), rng.uniform(1.7, 2.3); q = u - s; top = np.where(q < 0, 1 - np.abs(q / (1 + s)) ** a, 1 - np.abs(q / (1 - s)) ** b)
    e = rng.uniform(2, 5); top = top * (1 + .05 * np.sin(u * e + s * 9)) - .02; al = np.clip((top - v) * h / 2 + .5, 0, 1) * (v > -.02); deep = np.clip(1 - v / np.maximum(top, .05), 0, 1); shade = np.clip(.5 + q * .75 + deep * .35 + _grain(W, H, rng) * .10, 0, 1)[..., None]; c = np.where(shade < .5, np.array(lit) + (np.array(mid) - lit) * shade * 2, np.array(mid) + (np.array(dark) - mid) * (shade * 2 - 1))
    edge = np.clip(1 - np.abs((top - v) * h - line * k * .5) / (line * k * .75), 0, 1) * (v > .12); c = c + (np.array(ink, np.float32) - c) * (edge * .8)[..., None]; al = al * np.clip((v + .02) / .34 + _grain(W, H, rng, 0) * .15, 0, 1); return Image.fromarray(np.clip(np.dstack([c, al * 255]), 0, 255).astype(np.uint8), "RGBA").resize((W // k, H // k), Image.LANCZOS), W / 2 / k, (m + h) / k - 2


def dune(broad, rng, lit, mid, dark, ink, line=1.3):
    """A dune: a crest that swings, light on the wind's side, a cool shadow in its lee."""
    k = 2; w = broad * k; h = w * rng.uniform(.26, .36); m = 5 * k; W, H = int(w + 2 * m), int(h + 2 * m); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); at = lambda x, y: (m + x * w, m + (1 - y) * h); p = rng.uniform(.38, .60); t = np.linspace(0, 1, 40); up = np.where(t < p, np.clip(np.sin(np.minimum(t / p, 1) * np.pi / 2), 0, 1) ** 1.5, np.clip(np.cos((t - p) / (1 - p) * np.pi / 2), 0, 1) ** 1.25); back = list(zip(t, up))
    swing = [(p + (1 - p) * .10 * np.sin(s * 5) - s * .10 + s * s * .34, 1 - s) for s in np.linspace(0, 1, 16)]; d.polygon([at(*q) for q in back], fill=rgba(lit)); d.polygon([at(*q) for q in [b for b in back if b[0] >= p] + swing[::-1]], fill=rgba(dark)); s2 = [(x + .05 + .08 * (1 - y), y) for x, y in swing]; d.polygon([at(*q) for q in swing + s2[::-1]], fill=rgba(mid))
    im = _finish(im, rng, .05, .42, 1); d = ImageDraw.Draw(im); d.line([at(*q) for q in back if q[1] > .22], fill=rgba(ink, 215), width=int(line * k), joint="curve"); d.line([at(*q) for q in swing[:10]], fill=rgba(ink, 110), width=max(1, int(line * k * .7)), joint="curve"); return im.resize((W // k, H // k), Image.LANCZOS), W / 2 / k, (m + h) / k - 2


def cloud(broad, rng, lit, shade, ink, a=235):
    """A bank of cloud: round heads, a flat foot, its belly in the paper's shadow."""
    k = 2; w = broad * k; h = w * rng.uniform(.34, .46); m = 6 * k; W, H = int(w + 2 * m), int(h * 1.5 + 2 * m); n = int(rng.integers(6, 10)); ball = []
    for i in range(n): u = (i + .5) / n + rng.uniform(-.03, .03); r = h * (.20 + .30 * np.sin(np.pi * u) * rng.uniform(.75, 1.2)); ball.append((m + r + u * (w - 2 * r), m + h * 1.5 - r * rng.uniform(.85, 1.35) - h * .28 * np.sin(np.pi * u) * rng.uniform(0, 1), r))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); al = np.zeros((H, W), np.float32); val = np.zeros((H, W), np.float32); rim = np.zeros((H, W), np.float32)
    for bx, by, r in sorted(ball, key=lambda q: q[1]):
        d = np.hypot(x - bx, y - by); q = np.clip(r - d + .5, 0, 1); lum = np.clip(.62 - ((x - bx) * .45 + (y - by) * .72) / r * .55, 0, 1); val = val * (1 - q) + lum * q; al = np.maximum(al, q)
    low = np.clip((m + h * 1.5 - y) / (h * .30), 0, 1); al = al * low; val = np.floor(val * 4 + _grain(W, H, rng, 0) * .5) / 3; c = np.array(shade) + (np.array(lit) - shade) * np.clip(val, 0, 1)[..., None]
    f = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)), np.float32) / 255; c = c + (np.array(ink, np.float32) - c) * (np.clip(al - f, 0, 1) * .55)[..., None]; return Image.fromarray(np.clip(np.dstack([c, al * a]), 0, 255).astype(np.uint8), "RGBA").resize((W // k, H // k), Image.LANCZOS), W / 2 / k, (m + h * 1.5) / k
