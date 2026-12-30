"""The name of the game for the start screen: game/ui/art/logo.png. Letters cut from gold with night in their shade, a great turquoise crystal in the middle and gold tendrils.   python tools/ui/logo.py
Owner: Glenn. Drawn at three times its size with numpy and PIL; the letters are Alegreya (OFL), game/ui/fonts."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', '..', 'game', 'ui', 'art')
W, H, S = 1320, 470, 2

def font(px):
    f = ImageFont.truetype(os.path.join(HERE, '..', '..', 'game', 'ui', 'fonts', 'alegreya-latin.woff2'), px)
    try: f.set_variation_by_axes([850])
    except Exception: pass
    return f

def blur(m, r): return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r * S)), float) / 255.0
def grow(m, r):
    b = blur(m, r * 0.62)
    return np.clip((b - 0.06) / 0.10, 0, 1)

def letters():
    """Every letter by itself, the first of each word larger, on a gentle arc."""
    im = Image.new('L', (W * S, H * S), 0)
    row = [('Z', 268), ('ite', 190), (None, 150), ('W', 268), ('orld', 190)]
    parts = []
    x = 0
    for t, px in row:
        if t is None:
            x += px * S
            parts.append((None, x - px * S * 0.5, None, 0)); continue
        f = font(px * S)
        for c in t:
            parts.append((c, x, f, px)); x += f.getlength(c) + 2 * S
    wide = x
    x0 = (W * S - wide) / 2
    base = 318 * S
    gem = 0
    for c, at, f, px in parts:
        if c is None:
            gem = x0 + at; continue
        w = f.getlength(c)
        u = (x0 + at + w / 2 - W * S / 2) / (W * S / 2)
        dy = 26 * S * u * u
        g = Image.new('L', im.size, 0)
        ImageDraw.Draw(g).text((x0 + at, base + dy - (8 * S if px > 200 else 0) * 0), c, font=f, fill=255, anchor='ls')
        im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(g.rotate(-u * 5.0, center=(x0 + at + w / 2, base + dy), resample=Image.BICUBIC))))
    return np.asarray(im, float) / 255.0, gem

def tendrils(gem):
    """Two gold vines out of the crystal under the words, with curls."""
    im = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(im)
    def line(p, a, b):
        n = len(p)
        for i, (x, y) in enumerate(p):
            r = (a + (b - a) * i / n) * S
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    for k in (-1, 1):
        p = []
        for i in range(900):
            t = i / 899
            p.append((gem + k * (50 + (500 if k > 0 else 415) * t) * S, (386 + 20 * math.sin(t * 5.2) - 14 * t) * S))
        line(p, 3.6, 1.0)
        for at, up, r in ((0.22, -1, 20), (0.47, 1, 17), (0.72, -1, 14)):
            i0 = int(at * 899); x, y = p[i0]
            q = []
            for i in range(420):
                t = i / 419
                a = t * 4.9
                rr = r * (1 - t * 0.72) * S
                q.append((x + k * (r * S * 0.2 + math.sin(a) * rr + t * 6 * S), y + up * (r * S * 0.95 - math.cos(a) * rr)))
            line(q, 3.0, 1.3)
            d.ellipse([q[-1][0] - 3.6 * S, q[-1][1] - 3.6 * S, q[-1][0] + 3.6 * S, q[-1][1] + 3.6 * S], fill=255)
    return np.asarray(im, float) / 255.0

def ramp(y, stops):
    o = np.zeros(y.shape + (3,))
    xs = [s[0] for s in stops]
    for c in range(3): o[..., c] = np.interp(y, xs, [s[1][c] for s in stops])
    return o

def main():
    m, gem = letters()
    v = tendrils(gem)
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w] / S
    col = np.zeros((h, w, 3)); a = np.zeros((h, w))
    def over(c, k):
        nonlocal col, a
        k = np.clip(k, 0, 1)
        o = k + a * (1 - k)
        col = np.where(o[..., None] > 1e-4, (np.asarray(c) * k[..., None] + col * (a * (1 - k))[..., None]) / np.maximum(o, 1e-4)[..., None], col)
        a = o
    both = np.maximum(m, v)
    over([0.10, 0.45, 0.85], blur(grow(both, 9), 15) * 0.55)                 # a cold light round it
    over([0.015, 0.03, 0.12], np.roll(blur(grow(both, 8), 6), 7 * S, 0) * 0.85)
    over([0.035, 0.06, 0.24], grow(m, 11))                                    # night behind the letters
    over([0.85, 0.62, 0.25], np.clip(grow(m, 11) - grow(m, 8.6), 0, 1) * 0.9) # with a thin gold rim
    gold = [(118, (1.0, 0.98, 0.84)), (190, (1.0, 0.88, 0.52)), (236, (0.93, 0.66, 0.26)), (262, (0.70, 0.40, 0.13)), (276, (0.98, 0.78, 0.40)), (345, (1.0, 0.94, 0.70))]
    G = ramp(yy, gold)
    b = blur(m, 4.5) * 0.6 + blur(m, 2.0) * 0.4                                # raised: light from above left
    gx = np.roll(b, 2, 1) - np.roll(b, -2, 1); gy = np.roll(b, 2, 0) - np.roll(b, -2, 0)
    lit = -(gx * 0.45 + gy * 1.0) * 5.2 * -1
    G = np.clip(G * (1 + np.clip(-lit, -0.45, 0.0)[..., None]) + np.clip(lit, 0, 0.0)[..., None], 0, 1)
    G = np.clip(G + np.clip(-lit * -1, -0.32, 0.38)[..., None] * np.array([1.0, 0.92, 0.70]), 0, 1)
    over([0.24, 0.10, 0.04], grow(m, 2.0))
    over(G, m)
    over([0.10, 0.06, 0.12], grow(v, 2.6) * (1 - grow(m, 9)) * 0.9)
    over(ramp(yy, [(330, (1.0, 0.90, 0.58)), (420, (0.80, 0.52, 0.20))]), v * (1 - grow(m, 9)))
    # the Zite: a long crystal of six faces, in the middle, higher than the words
    def poly(p):
        q = Image.new('L', (w, h), 0); ImageDraw.Draw(q).polygon([(gem + x * S, y * S) for x, y in p], fill=255); return np.asarray(q, float) / 255
    T, B, X, u, l = 66, 412, 47, 142, 330
    whole = poly([(0, T), (X, u), (X * 0.86, l), (0, B), (-X * 0.86, l), (-X, u)])
    over([0.25, 0.95, 1.0], blur(grow(whole, 8), 26) * 0.75)
    over([0.03, 0.10, 0.24], grow(whole, 9))
    over([1.0, 0.84, 0.48], np.clip(grow(whole, 9) - grow(whole, 5.4), 0, 1))
    faces = [([(0, T), (-X, u), (-13, u + 18)], (0.72, 1.0, 0.98)), ([(0, T), (-13, u + 18), (17, u + 12)], (0.93, 1.0, 1.0)), ([(0, T), (17, u + 12), (X, u)], (0.35, 0.86, 0.90)),
        ([(-X, u), (-13, u + 18), (-11, l - 14), (-X * 0.86, l)], (0.22, 0.78, 0.84)), ([(-13, u + 18), (17, u + 12), (14, l - 20), (-11, l - 14)], (0.50, 0.96, 0.95)), ([(17, u + 12), (X, u), (X * 0.86, l), (14, l - 20)], (0.08, 0.50, 0.68)),
        ([(-X * 0.86, l), (-11, l - 14), (0, B)], (0.10, 0.55, 0.70)), ([(-11, l - 14), (14, l - 20), (0, B)], (0.26, 0.80, 0.86)), ([(14, l - 20), (X * 0.86, l), (0, B)], (0.04, 0.34, 0.54))]
    for p, c in faces:
        k = poly(p); shade = np.clip(1.12 - (yy - T) / (B - T) * 0.35, 0, 1.2)[..., None]
        over(np.clip(np.array(c) * shade, 0, 1), k)
    edges = Image.new('L', (w, h), 0); d = ImageDraw.Draw(edges)
    for p, _ in faces: d.line([(gem + x * S, y * S) for x, y in p + p[:1]], fill=255, width=int(1.6 * S))
    over([0.90, 1.0, 1.0], blur(np.asarray(edges, float) / 255, 0.5) * 0.75 * grow(whole, 1))
    for x, y, r in ((-17, 128, 26), (gem / S * 0 + 9, 300, 11)):              # a spark on it
        dx, dy = xx - gem / S - x, yy - y
        over([1, 1, 1], np.exp(-(np.abs(dx) * 1.0 + np.abs(dy) * 9) / r * 2.2) + np.exp(-(np.abs(dy) * 1.0 + np.abs(dx) * 9) / r * 2.2))
    out = Image.fromarray((np.dstack([np.clip(col, 0, 1), a]) * 255).astype('uint8'), 'RGBA').resize((W, H), Image.LANCZOS)
    out.save(os.path.join(ART, 'logo.png'))
    if len(sys.argv) > 1:
        bg = Image.new('RGBA', out.size, (70, 110, 150, 255)); bg.alpha_composite(out); bg.convert('RGB').save(sys.argv[1])
main()
