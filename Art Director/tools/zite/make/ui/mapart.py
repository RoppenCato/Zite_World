"""The great map's art: corners, rails, ribbons, signs, cloud (after corners.py).   python tools/zite/make/ui/mapart.py look | out"""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cut import *
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))); RAW = os.path.join(ROOT, 'work', 'mapart'); OUT = os.path.join(ROOT, 'out', 'game', 'ui', 'map')
LANDS = ['sunblossom', 'moonwhisper', 'dragonspine', 'crownlands', 'goldsands', 'mistveil', 'frostfang', 'stormcoast', 'evernight', 'world']
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def soft(a, r):
    n = int(r * 3) + 1; k = np.exp(-.5 * (np.arange(-n, n + 1) / r) ** 2); k /= k.sum(); p = np.pad(a, n)
    p = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, p); return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, p)
def grow(m, r):
    """how much of each point lies within r of the shape"""
    return np.clip(r + .5 - far(~(m > .5)), 0, 1)
def painted(name, line=3.4, ink='#24123c', shade=.5, size=None, gain=1.0):
    z = np.load(os.path.join(RAW, name + '.npz')); a = z['a'].astype(np.float32); c = z['rgb'].astype(np.float32) / np.maximum(a, 1e-3)[..., None] * gain; d = z['d']
    c = c * 1.02; hot = np.maximum(c.max(-1, keepdims=True) - 1, 0); c = srgb(c / (1 + hot * .8) + hot * .22); g = c @ np.array([.3, .59, .11], np.float32); c = np.clip(g[..., None] + (c - g[..., None]) * 1.14, 0, 1)
    d = np.where(a > .5, d, 0); e = np.zeros_like(a)
    for s in ((0, 2), (2, 0), (0, -2), (-2, 0)): e = np.maximum(e, np.clip((np.roll(d, s, (0, 1)) - d) / .006 - .6, 0, 1))      # behind something nearer
    c = c * (1 - soft(e * a, .8)[..., None] * .55) + C(ink) * (soft(e * a, .8)[..., None] * .55); o = grow(a, line); al = np.maximum(o, a)
    c = c * a[..., None] + C(ink) * (1 - a[..., None]); sh = np.pad(soft(al, 7), ((9, 0), (6, 0)))[:-9, :-6] * shade; A = al + sh * (1 - al); c = (c * al[..., None] + C('#170b30') * (sh * (1 - al))[..., None]) / np.maximum(A, 1e-4)[..., None]
    im = Image.fromarray((np.dstack([np.clip(c, 0, 1), A]) * 255 + .5).astype(np.uint8), 'RGBA'); return im if size is None else shrink(im, size)
def shrink(im, size):
    a = np.asarray(im).astype(np.float32) / 255; p = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); h, w = p.shape[:2]; W, H = size if isinstance(size, tuple) else (size, size)
    o = np.dstack([np.asarray(Image.fromarray(p[..., i], 'F').resize((W, H), Image.LANCZOS)) for i in range(4)]); A = np.clip(o[..., 3:], 0, 1); return Image.fromarray((np.dstack([np.clip(o[..., :3] / np.maximum(A, 1e-3), 0, 1), A]) * 255 + .5).astype(np.uint8), 'RGBA')
# ---- the rails: ten bands, each a height and a colour, lit as a whole ----
K, SS_ = 2, 3; U = K * SS_      # points a unit in the file, and drawn larger
LONG, HIGH = 192, 26      # a rail's piece that repeats, and how thick it is, in units
class Band:
    """what lies on a rail: marks (shape, colour, how high it stands, how much it shines), and its ground"""
    def __init__(s, ground, dark, gold=('#fff0b8', '#e9a93c', '#7c4a14'), rough=.0, grain=0): s.g, s.d, s.gold, s.rough, s.grain, s.m = ground, dark, gold, rough, grain, []
    def add(s, col, polys=(), rise=.8, shine=0.0, lines=(), discs=()):
        n, h = LONG * U, HIGH * U; im = Image.new('L', (n * 3, h)); d = ImageDraw.Draw(im); q = lambda x, y: ((x + LONG) * U, y * U)
        for k in (-LONG, 0, LONG):
            for p in polys: d.polygon([q(x + k, y) for x, y in p], fill=255)
            for p, w in lines:
                for a, b in zip(p, p[1:]): d.line([q(a[0] + k, a[1]), q(b[0] + k, b[1])], fill=255, width=max(1, int(w * U)))
                for a in p: d.ellipse([(a[0] + k + LONG - w / 2) * U, (a[1] - w / 2) * U, (a[0] + k + LONG + w / 2) * U, (a[1] + w / 2) * U], fill=255)
            for x, y, r in discs: d.ellipse([(x + k + LONG - r) * U, (y - r) * U, (x + k + LONG + r) * U, (y + r) * U], fill=255)
        s.m.append((np.asarray(im)[:, n:2 * n] / 255.0, col, rise, shine)); return s
def leaf(x, y, l, w, turn): t = np.radians(turn); return [(x + u * np.cos(t) - v * np.sin(t), y + u * np.sin(t) + v * np.cos(t)) for u, v in ((0, 0), (l * .25, -w * .42), (l * .55, -w * .5), (l, 0), (l * .55, w * .5), (l * .25, w * .42))]
def star(x, y, R, r, n=4, turn=0): return [(x + (R if i % 2 == 0 else r) * np.sin(np.pi * i / n + turn), y - (R if i % 2 == 0 else r) * np.cos(np.pi * i / n + turn)) for i in range(2 * n)]
def wave(per, amp, y=13, f=0, step=2): return [(x, y + amp * np.sin(2 * np.pi * x / per + f)) for x in np.arange(0, LONG + step, step)]
def bands():
    B = {}; P = range
    b = B['sunblossom'] = Band('#9c5a2c', '#6a3418', rough=.5, grain=7); w = wave(48, 3.6); b.add('#4f9a2a', lines=[(w, 1.7)], rise=.7)
    b.add('#7ccb3a', [leaf(x, 13 + 3.6 * np.sin(2 * np.pi * x / 48), 7.4, 5, t) for i, x in enumerate(P(4, 192, 12)) for t in ((-58, 40)[i % 2],)]); b.add('#ff8fb8', discs=[(x + 3 * np.cos(a), y + 3 * np.sin(a), 2.2) for x, y in ((12, 16), (60, 16), (108, 16), (156, 16)) for a in np.arange(5) * 2 * np.pi / 5]); b.add('#fff6e0', discs=[(x + 2.7 * np.cos(a), y + 2.7 * np.sin(a), 1.9) for x, y in ((36, 9.6), (84, 9.6), (132, 9.6), (180, 9.6)) for a in np.arange(5) * 2 * np.pi / 5]); b.add('#ffd23a', discs=[(x, y, 1.7) for x in P(12, 192, 24) for y in ((16,) if x % 48 == 12 else (9.6,))], rise=1.4)
    b = B['moonwhisper'] = Band('#38449c', '#1c1c5e', gold=('#e8f4ff', '#8fb4e0', '#38406e'), rough=.25, grain=3); b.add('#2fb8b0', lines=[(wave(64, 4.4), 1.0), (wave(64, 4.4, f=np.pi), 1.0)], rise=.5, shine=.3)
    moon = lambda x: [(x + 5 * np.sin(a), 13 - 5 * np.cos(a)) for a in np.linspace(.35, 2 * np.pi - 1.9, 20)] + [(x + 1.5 + 4 * np.sin(a), 13 - 1.0 - 4 * np.cos(a)) for a in np.linspace(2 * np.pi - 2.0, .5, 20)]
    b.add('#dff6ff', [moon(x) for x in P(16, 192, 64)], shine=.7); b.add('#7df5ea', [star(x, 13, 4.6, 1.3) for x in P(48, 192, 64)], shine=.8); b.add('#c79bff', discs=[(x, 13, 1.3) for x in P(0, 192, 32)], shine=.6)
    b = B['dragonspine'] = Band('#6a4a9e', '#35205e', rough=.4, grain=0)
    for y, o in ((19.5, 0), (14, 4), (8.5, 0)): b.add(('#8a5cc0', '#a066c8', '#b878d0')[int((19.5 - y) / 5.5)], [[(x + o + 3.9 * np.cos(a) , y - 1.0 + 4.6 * np.sin(a) * (1 if np.sin(a) > 0 else .2)) for a in np.linspace(0, 2 * np.pi, 18)] for x in P(0, 192, 8)], rise=.8)
    b.add('#ff7cc4', [star(x, 13, 7, 3.4, 2) for x in P(24, 192, 48)], rise=1.6, shine=.5); b.add('#ffd9f0', [star(x - .8, 11.6, 3, 1.2, 2) for x in P(24, 192, 48)], rise=.2, shine=.6)
    b = B['crownlands'] = Band('#2c62c8', '#16307c', rough=.1, grain=2); b.add('#ffd772', [leaf(x, 13, 7.4, 4.0, t) for x in list(P(6, 42, 6)) + list(P(102, 138, 6)) for t in (-38, 38)] + [leaf(x, 13, 7.4, 4.0, 180 + t) for x in list(P(54, 91, 6)) + list(P(150, 187, 6)) for t in (-38, 38)], rise=.8); b.add('#ffd772', lines=[([(0, 13), (192, 13)], 1.2)], rise=.6); b.add('#fff2c4', [star(x, 13, 6.4, 4.6, 8) for x in (0, 96)], rise=1.0); b.add('#35e6d8', [star(x, 13, 4.4, 2.6, 2) for x in (0, 48, 96, 144)], rise=1.4, shine=.5)
    b = B['goldsands'] = Band('#e0a456', '#a8642c', rough=.45, grain=2); b.add('#2aa8b8', [[(x, 20), (x + 6, 20), (x + 3, 14.4)] for x in P(0, 192, 6)], rise=.4); b.add('#c8482c', [[(x, 6), (x + 6, 6), (x + 3, 11.4)] for x in P(0, 192, 6)], rise=.4)
    b.add('#ffe08a', [star(x, 13, 7.6, 4.2, 9) for x in P(24, 192, 48)], rise=1.2); b.add('#fff6cc', discs=[(x, 13, 3) for x in P(24, 192, 48)], rise=1); b.add('#1f7fae', [star(x, 13, 6.4, 3, 2) for x in P(0, 192, 48)], rise=1.2)
    b = B['mistveil'] = Band('#3f6e4c', '#1f3a3c', gold=('#e6eab0', '#a8a050', '#3e4422'), rough=.45, grain=4)
    sp = lambda x, m: [(x + m * r * np.cos(a), 13 + r * np.sin(a)) for a, r in zip(np.linspace(0, 4.3 * np.pi, 46), np.linspace(.4, 6.2, 46))]
    b.add('#a8d06a', lines=[(sp(x, 1 if x % 48 else -1), 1.35) for x in P(0, 192, 24)], rise=.8); b.add('#c58ae8', discs=[(x, 13, 2.0) for x in P(12, 192, 24)], rise=1.2, shine=.45)
    b = B['frostfang'] = Band('#8cc4f2', '#4a78c0', gold=('#ffffff', '#c4d8f4', '#5f74ac'), rough=.3, grain=2); b.add('#c8ecff', [star(x, 13, 7.6, 7.6 * .55, 2, 0) for x in P(0, 192, 16)], rise=.6); b.add('#5a94dc', [star(x, 13, 4.6, 2.6, 2) for x in P(0, 192, 16)], rise=-.5)
    b.add('#ffffff', lines=[([(x - 6 * np.cos(a), 13 - 6 * np.sin(a)), (x + 6 * np.cos(a), 13 + 6 * np.sin(a))], 1.5) for x in P(24, 192, 48) for a in (0, np.pi / 3, 2 * np.pi / 3)] + [([(x + 3.6 * np.cos(a) + 2 * np.cos(a + s), 13 + 3.6 * np.sin(a) + 2 * np.sin(a + s)), (x + 3.4 * np.cos(a), 13 + 3.4 * np.sin(a))], 1.0) for x in P(24, 192, 48) for a in np.arange(6) * np.pi / 3 for s in (.9, -.9)], rise=1.0, shine=.4)
    b = B['stormcoast'] = Band('#1f5c8c', '#123058', rough=.2, grain=2)
    curl = lambda x: [(x, 20.4), (x + 3, 17), (x + 6, 12.4), (x + 10, 8.6), (x + 14.6, 7.4), (x + 18.6, 9.4), (x + 19, 12.8), (x + 16.6, 14.2), (x + 16.4, 11.8), (x + 13.8, 11.2), (x + 12.2, 13.4), (x + 13.6, 17), (x + 18, 19.4), (x + 24, 20.4)]
    b.add('#35b8c4', [curl(x) for x in P(0, 192, 24)], rise=.9); b.add('#eafcff', lines=[(curl(x)[1:7], 1.2) for x in P(0, 192, 24)], rise=.8); b.add('#eafcff', discs=[(x + 21.4, 9.0, 1.2) for x in P(0, 192, 24)] + [(x + 1, 10.4, .8) for x in P(0, 192, 24)], rise=.8)
    b = B['evernight'] = Band('#3a2270', '#180c3a', gold=('#f0d8ff', '#a47ad8', '#38205e'), rough=.35, grain=3); w = wave(48, 4.0); b.add('#7a4ac0', lines=[(w, 2.0), (wave(48, 4.0, f=np.pi), 1.4)], rise=.9)
    b.add('#b88cf0', [[(x - 1.3, y), (x + 1.3, y), (x + s * 1.2, y + s * 4.4)] for i, x in enumerate(P(6, 192, 12)) for s in ((-1, 1)[i % 2],) for y in (13 + 4 * np.sin(2 * np.pi * x / 48),)], rise=.9); b.add('#ff5fae', [star(x, 13, 5.0, 3.0, 5) for x in P(0, 192, 48)], rise=1.1, shine=.45); b.add('#ffd0ea', discs=[(x, 13, 1.5) for x in P(0, 192, 48)], rise=1, shine=.6); b.add('#e8f0ff', [star(x, 13, 3.8, .9) for x in P(24, 192, 48)], shine=.9, rise=.4)
    b = B['world'] = Band('#2a2c86', '#12124a', rough=.12, grain=2); b.add('#ffd772', [star(x, 13, 7.2, 2.0) for x in P(0, 192, 48)] + [star(x, 13, 4.4, 1.8, 4, np.pi / 4) for x in P(0, 192, 48)], rise=1.0); b.add('#ffd772', lines=[([(x + 11, 13), (x + 37, 13)], .9) for x in P(0, 192, 48)], rise=.7); b.add('#41ecdf', [star(x, 13, 4.6, 2.7, 2) for x in P(24, 192, 48)], rise=1.4, shine=.55); b.add('#fff2c4', discs=[(x + o, 13, 1.1) for x in P(24, 192, 48) for o in (-8, 8)], rise=.9)
    return B
def noise(h, w, a, b, seed):
    """a field that repeats at its edges; a, b: how long its grains are along and across, in points"""
    r = np.random.default_rng(seed).standard_normal((h, w)); u, v = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]; f = np.fft.irfft2(np.fft.rfft2(r) * np.exp(-2 * np.pi ** 2 * ((u * b) ** 2 + (v * a) ** 2)), (h, w)); return (f / (np.abs(f).max() + 1e-9)).astype(np.float32)
def frame(land, B):
    """512 x 512: the outer 64 points a side are the corners, the 384 between them repeat"""
    n = 512 * SS_; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x = (x + .5) / U; y = (y + .5) / U; W = 512 / K; d = np.minimum(np.minimum(x, W - x), np.minimum(y, W - y)); b = B[land]
    r = 5.0; u = np.maximum(r - np.minimum(x, W - x), 0); v = np.maximum(r - np.minimum(y, W - y), 0); d = np.where((u > 0) & (v > 0), r - np.hypot(u, v), d)
    d = np.maximum(d, 0); rim = np.interp(d, [1.0, 2.4, 3.6, 4.6], [0, 1.4, 1.4, .1]) * (d < 4.8) + np.interp(d, [20.6, 21.6, 23.0, 24.4], [.1, 1.3, 1.3, 0]) * (d > 20.4); body = (d > 4.8) & (d < 20.4); H = np.where(body, np.maximum(np.sin(np.clip((d - 4.8) / 15.6, 0, 1) * np.pi), 0) ** .6 * 1.5, rim)
    t = np.clip((d - 4.8) / 15.6, 0, 1)[..., None]; col = np.where(body[..., None], C(b.g) * (1 - t) + C(b.d) * t, C(b.gold[1])); shine = np.zeros((n, n), np.float32)
    N_ = noise(HIGH * U, LONG * U, (5 + b.grain * 9) * U / 3, 1.6 * U / 3, 5); lo, hi = 64 * SS_, 448 * SS_; T = HIGH * U
    def lay(f):
        o = np.zeros((n, n), np.float32); o[:T, lo:hi] = f; o[n - T:, lo:hi] = f[::-1]; o[lo:hi, :T] = f.T; o[lo:hi, n - T:] = f[::-1].T; return o
    full = lay(np.ones((T, LONG * U), np.float32)); g = lay(N_); col = np.where(body[..., None], np.clip(col * (1 + b.rough * g[..., None]), 0, 1), col); H = H + np.where(body, g * b.rough * .5, 0)
    for m, c, rise, sh in b.m:
        q = lay(gauss(m.astype(np.float32), .8)) * body; e = lay(np.clip(gauss(m.astype(np.float32), 1.0 * U / 2) * 1.2, 0, 1)) * body; col = col * (1 - (e * .55)[..., None]) + C('#140a2c') * (e * .55)[..., None]; col = col * (1 - q[..., None]) + C(c) * q[..., None]
        p = np.minimum(far(m > .5) / U, 1.2) / 1.2; H = H + lay(np.sin(p * np.pi / 2).astype(np.float32)) * rise * body; shine = np.maximum(shine * (1 - q), q * sh)
    gy, gx = np.gradient(gauss(H.astype(np.float32), .45 * U), 1 / U); lit = -(gx * .62 + gy * .78); up = np.clip(lit, 0, 1.2)[..., None]; dn = np.clip(-lit, 0, 1.2)[..., None]; hot = (C(b.gold[0]) - .02)
    k = np.where(body, .55, 1.0)[..., None]; c = col * (1 - np.clip(dn * .75, 0, .72)) + (C('#1c0f3c') * np.clip(dn * .30, 0, .3)); c = c * (1 - np.clip(up * .7 * k, 0, .85)) + np.where(body[..., None], np.clip(col * 1.35 + .25, 0, 1), hot) * np.clip(up * .7 * k, 0, .85)
    gold = ~body & (d > 1); c = np.where((gold & (H < .5))[..., None], C(b.gold[2]) * .7, c); c = c * (1 - shine[..., None]) + np.clip(col * 1.08 + .04, 0, 1) * shine[..., None]
    line = (d < 1.0) | ((d > 4.3) & (d < 5.1)) | ((d > 20.0) & (d < 20.9)) | ((d > 24.0) & (d < 25.4)); c = np.where(line[..., None], C('#160c2e'), c); a = np.clip((25.4 - d) * U / 2 + .5, 0, 1); ins = np.clip(1 - (d - 25.4) / 6.4, 0, 1) ** 2 * .42; A = np.maximum(a, ins); c = c * a[..., None] + C('#1c0c30') * (1 - a[..., None])
    A = A * np.clip(d * U, 0, 1); im = Image.fromarray((np.dstack([np.clip(c, 0, 1), A]) * 255 + .5).astype(np.uint8), 'RGBA'); return shrink(im, 512)
RIB = {'sunblossom': '#3f8a34', 'moonwhisper': '#2a5a9c', 'dragonspine': '#7a3a94', 'crownlands': '#1f56b8', 'goldsands': '#b4532a', 'mistveil': '#2f6650', 'frostfang': '#3a72bc', 'stormcoast': '#17607c', 'evernight': '#4a2a94', 'world': '#2c2c84'}
def ribbon(land, B):
    """640 x 176, 320 x 88 units: 112 points at each end stay as they are, the middle may be drawn out. The cloth for the words: 12 to 72 of 88 units down"""
    s = 4; w, h = 640 * s // 2, 176 * s // 2; q = s; y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = (x + .5) / q, (y + .5) / q; X = np.minimum(X, 320 - X); c0 = C(RIB[land]); o = np.zeros((h, w, 3), np.float32); A = np.zeros((h, w), np.float32); b = B[land]
    def poly(p, mir=True):
        im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); d.polygon([(a * q, c * q) for a, c in p], fill=255)
        if mir: d.polygon([((320 - a) * q, c * q) for a, c in p], fill=255)
        return np.asarray(im) > 127
    def lay(c, a): nonlocal o, A; a = np.clip(a, 0, 1); t = a + A * (1 - a); o = (np.broadcast_to(c, o.shape) * a[..., None] + o * (A * (1 - a))[..., None]) / np.maximum(t, 1e-5)[..., None]; A = t
    def cloth(m, dark, fold):
        D = far(m) / q; O = far(~m) / q; aa = lambda v: np.clip(v * q / 2 + .5, 0, 1); lay(C('#160c2e'), np.where(m, 1, aa(1.4 - O))); c = c0 * dark; c = np.broadcast_to(c, o.shape) * (1 + fold)[..., None]; c = np.clip(c + np.maximum(fold, 0)[..., None] * .10, 0, 1); lay(c, aa(D - .1) * m)
        g = np.clip(np.where((D > 2.2) & (D < 4.6), 1, 0), 0, 1).astype(np.float32); gy, gx = np.gradient(gauss(D, 1.2)); l = -(gx + gy) * .7; lay(C('#160c2e'), gauss(((D > 1.8) & (D < 5.1)).astype(np.float32), 1) * m); lay(C(b.gold[1]) * dark ** .5 + (l * np.where(D < 3.4, -1, 1) * .22)[..., None], gauss(g, .8) * m)
    sh = gauss((poly([(34, 13), (286, 13), (286, 75), (34, 75)], False) | poly([(3, 24), (46, 24), (46, 84), (3, 84)])).astype(np.float32), 3 * q) * .5; lay(C('#1c0c30'), np.pad(sh, ((3 * q, 0), (0, 0)))[:h])
    cloth(poly([(3, 23), (52, 23), (52, 84), (3, 84), (14, 53.5)]), .74, .10 * np.sin((X - 6) / 9) - .25 * np.clip((X - 24) / 14, 0, 1)); lay(C('#0f0724') * .9 + c0 * .18, gauss(poly([(34, 74), (52, 84), (52, 74)]).astype(np.float32), .8))
    m = poly([(34, 12), (286, 12), (286, 74), (34, 74)], False); cloth(m, 1.0, .16 * np.cos((Y - 34) / 40 * np.pi) - .10 + .05 * np.sin(X / 11) * np.clip(1 - (X - 34) / 40, 0, 1))
    for cx in (47, 273):
        for R, r, col in ((9, 3.0, '#160c2e'), (7.4, 2.2, b.gold[1]), (4.0, 1.4, b.gold[0])): lay(C(col), poly(star(cx, 43, R, r), False).astype(np.float32))
    im = Image.fromarray((np.dstack([np.clip(o, 0, 1), A]) * 255 + .5).astype(np.uint8), 'RGBA'); return shrink(im, (640, 176))
SHIELD = {'town': ('#5aa0e8', '#2c4fa8'), 'city': ('#6a5ae0', '#2c2488'), 'camp': ('#6fc05a', '#2c6e40'), 'stone': ('#48e0d8', '#1c5f9c'), 'lair': ('#e0482c', '#5c1024'), 'dark': ('#6a6c94', '#33345c')}
LAND = {'sunblossom': ('#8adcff', '#3f8fe0'), 'moonwhisper': ('#4a5ac8', '#1c1c6a'), 'dragonspine': ('#8a6ad8', '#3c2478'), 'crownlands': ('#7cc4ff', '#2c5ac8'), 'goldsands': ('#ffd890', '#e8803c'), 'mistveil': ('#8ac8a8', '#2c5c5c'), 'frostfang': ('#5a8ce0', '#2c3c94'), 'stormcoast': ('#58d0dc', '#185c94'), 'evernight': ('#6a3ab8', '#200c4c'), 'world': ('#5a50d0', '#1c1450')}
def sign(name, back, dark=False, size=96, gain=1.12):
    """a round shield with a rim of gold and the thing itself before it, standing out over its edge"""
    p = Pen(size, 100, 6); s = Sheet(p); m = p.disc(50, 52, 41); s.lay(C('#160c2e'), s.blur(p.disc(51, 55, 44), 3.5) * .7); s.cut(m, body=back, rim=('#fff3c4', '#d08a28') if not dark else ('#c8cce4', '#6c7094'), line='#160c2e', out=4.2, wide=5.2, inner=2.2, bevel=12, gloss=.22)
    if not dark: s.glow(p.disc(50, 56, 22) & m, '#ffffff', 12, .28)
    base = s.small(); t = painted(name, 13, size=size, shade=.6, gain=gain); a = np.asarray(t).astype(np.float32) / 255
    if dark: g = a[..., :3] @ np.array([.3, .59, .11], np.float32); a = np.dstack([np.clip(g[..., None] * np.array([.60, .64, .86]) * .95 + .05, 0, 1), a[..., 3]]); t = Image.fromarray((a * 255).astype(np.uint8), 'RGBA')
    base.alpha_composite(t); return base
def me(size=96):
    p = Pen(size, 64, 8); s = Sheet(p); m = p.poly([(32, 5), (53, 55), (32, 44), (11, 55)]); m = p.soft(m, 1.2); s.glow(m, '#fff2b0', 4, .5); s.chisel(m, cols=('#fffbe0', '#ffd23a', '#e08414'), line='#1a0c34', out=4.2); return s.small()
def ring(size=256):
    p = Pen(size, 128, 4); s = Sheet(p); d = np.hypot(p.x - 64, p.y - 64); s.lay(C('#ffc83a'), np.where(d < 54, .10 + .26 * np.clip(d / 54, 0, 1) ** 5, 0)); s.lay(C('#ffcf4a'), np.exp(-((d - 55) / 4.5) ** 2) * .55); s.lay(C('#2a1030'), np.clip((3.9 - np.abs(d - 55)) * p.k / 2, 0, 1) * .9); t = np.clip(.5 - (p.x + p.y - 128) / 150, 0, 1)[..., None]; s.lay(C('#fff4c0') * t + C('#e8921c') * (1 - t), np.clip((2.4 - np.abs(d - 55)) * p.k / 2, 0, 1))
    for i in range(4): a = i * np.pi / 2; s.lay(C('#2a1030'), p.poly(star(64 + 55 * np.cos(a), 64 + 55 * np.sin(a), 8.8, 5.6, 2)).astype(np.float32)); s.lay(C('#fff0b0'), p.poly(star(64 + 55 * np.cos(a), 64 + 55 * np.sin(a), 6.2, 3.6, 2)).astype(np.float32))
    return s.small()
def rose(size=384):
    """the compass rose: north is a crystal, the others gold; a letter over north. Lit from the upper left, a dark line round all of it, for any ground"""
    p = Pen(size, 128, 4); s = Sheet(p); X, Y = 64, 71; k = p.k; r = np.hypot(p.x - X, p.y - Y); aa = lambda v: np.clip(v * k / 2 + .5, 0, 1); L = np.clip(.5 - (p.x - X + p.y - Y) / 110, 0, 1)[..., None]; ink = C('#1c0f36'); gold = C('#fff2bc') * L + C('#d98a22') * (1 - L)
    at = lambda t, d, w=0: (X + d * np.sin(t) + w * np.cos(t), Y - d * np.cos(t) + w * np.sin(t)); full = lambda t, R, w, b: [at(t, R), at(t, b, w), at(t, 0), at(t, b, -w)]; P = np.pi
    long_ = [(i * P / 2, 53 if i == 0 else 50) for i in (2, 1, 3, 0)]; short = [(P / 4 + i * P / 2, 35) for i in range(4)]
    leaves = [[(at(t, 41 + 0 * u)[0] + u * np.cos(q) - v * np.sin(q), at(t, 41)[1] + u * np.sin(q) + v * np.cos(q)) for u, v in ((0, 0), (3, -2.6), (7, -2.9), (13, 0), (7, 2.9), (3, 2.6))] for t, _ in short for q in (t - P / 2 - .62, t - P / 2, t - P / 2 + .62)]
    n = [(0, 0), (4.2, 0), (9.6, 8.6), (9.6, 2), (8, 2), (8, 0), (14, 0), (14, 2), (12.4, 2), (12.4, 13), (9.4, 13), (3.8, 4), (3.8, 11), (5.4, 11), (5.4, 13), (0, 13), (0, 11), (1.4, 11), (1.4, 2), (0, 2)]; N_ = p.poly([(X - 7 + x, 1.8 + y) for x, y in n])
    all_ = r < 44.6
    for t, R in long_: all_ = all_ | p.poly(full(t, R, 8.6, 9.5))
    for q in leaves: all_ = all_ | p.poly(q)
    all_ = all_ | N_; d = far(~all_) / k; s.lay(C('#170b30'), np.roll(s.blur(d < 1.5, 2.2), (int(1.6 * k), int(1.1 * k)), (0, 1)) * .55); s.lay(ink, aa(1.7 - d))
    for i, q in enumerate(leaves): m = p.poly(q); s.lay(ink, aa(1.0 - far(~m) / k)); s.lay(gold * (1.0 if i % 3 == 1 else .86), m)
    s.lay(gold, aa(2.0 - np.abs(r - 42.4))); s.lay(ink, aa(.55 - np.abs(r - 40.0))); s.lay(C('#4a56cc') * L + C('#20206a') * (1 - L), aa(39.6 - r)); s.lay(C('#8f7cf0'), aa(.35 - np.abs(r - 30.2)) * .9); s.lay(C('#ffffff'), np.exp(-(r / 17) ** 2) * .38)
    th = np.arctan2(p.x - X, -(p.y - Y)); u = np.abs((th / (P / 16) + .5) % 1 - .5) * (P / 16) * r; s.lay(C('#ffe9ae'), aa(.42 - u) * aa(38.0 - r) * aa(r - np.where(np.abs((th / (P / 8) + .5) % 1 - .5) < .25, 33.0, 35.4)))
    def point(t, R, w, b, light, dark):
        m = p.poly(full(t, R, w, b)); s.lay(ink, aa(1.25 - far(~m) / k)); left, right = p.poly([at(t, R), at(t, 0), at(t, b, -w)]), p.poly([at(t, R), at(t, b, w), at(t, 0)])      # its two slopes: the one that looks up and to the left is light
        up = np.cos(t) * -1 * .7071 + np.sin(t) * -1 * .7071; a, c = (light, dark) if up < .1 else (dark, light); f = np.clip(1 - r / R, 0, 1)[..., None]
        for q, col in ((left, a), (right, c)): s.lay(np.clip(C(col) * (1.04 - .20 * f), 0, 1), q)
        s.lay(C('#fffdf0'), aa(.28 - np.abs((p.x - X) * np.cos(t) + (p.y - Y) * np.sin(t))) * m * .75)
    for t, R in short: point(t, R, 6.4, 8.5, '#b9b4ff', '#5b4fc0')
    for t, R in long_: point(t, R, 8.6, 9.5, *(('#d2fdff', '#22a4d4') if R == 53 else ('#fff4c8', '#dc9328')))
    s.lay(ink, aa(8.4 - r)); s.lay(gold, aa(7.4 - r)); s.lay(ink, aa(5.4 - r)); s.lay(C('#c8fff6') * L + C('#149ab4') * (1 - L), aa(4.8 - r)); s.lay(C('#ffffff'), p.ell(X - 1.7, Y - 1.9, 1.6, 1.0, -40) * .9)
    s.lay(gold * .55 + C('#fff6d8') * .45, N_); return s.small()
def cloud(n=768):
    """the tile of cloud, in the form the map's shader reads: red how thick, green how the light lies on it. Heaps of round puffs, each heap small on large"""
    r = np.random.default_rng(29); h = np.zeros((n, n), np.float32); y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    def puff(cx, cy, R, z):
        a = int(R) + 2; iy = np.arange(int(cy) - a, int(cy) + a + 1); ix = np.arange(int(cx) - a, int(cx) + a + 1); d = 1 - ((ix[None] - cx) ** 2 + (iy[:, None] - cy) ** 2) / (R * R); t = np.sqrt(np.maximum(d, 0)) * R; g = np.ix_(iy % n, ix % n); h[g] = np.where(d > 0, np.maximum(h[g], z + t), h[g])
    for _ in range(30):
        cx, cy, R = r.random() * n, r.random() * n, 62 + 62 * r.random(); puff(cx, cy, R, 0)
        for _ in range(11): a, q = r.random() * 2 * np.pi, r.random() ** .5 * R * .95; k = R * (.26 + .26 * r.random()); puff(cx + q * np.cos(a) * 1.15, cy + q * np.sin(a) * .8, k, np.sqrt(max(R * R - q * q, 0)) * .72)
        for _ in range(12): a, q = r.random() * 2 * np.pi, (.55 + .55 * r.random()) * R; puff(cx + q * np.cos(a) * 1.15, cy + q * np.sin(a) * .8, R * (.12 + .12 * r.random()), np.sqrt(max(R * R - q * q, 0)) * .70)
    wx = noise(n, n, 26, 26, 3) * 17 + noise(n, n, 7, 7, 4) * 6; wy = noise(n, n, 26, 26, 5) * 17 + noise(n, n, 7, 7, 6) * 6; h = h[np.round(y + wy).astype(int) % n, np.round(x + wx).astype(int) % n]      # no puff is a ball
    f = np.fft.rfft2(h); u, v = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]; bl = lambda s: np.fft.irfft2(f * np.exp(-2 * (np.pi * s) ** 2 * (u * u + v * v)), (n, n)); g1, g2 = bl(2.6), bl(13)
    grad = lambda a: ((np.roll(a, -1, 1) - np.roll(a, 1, 1)) / 2, (np.roll(a, -1, 0) - np.roll(a, 1, 0)) / 2); (ax, ay), (bx, by) = grad(g1), grad(g2); L = .5 + .22 * np.tanh((ax * .6 + ay * .8) * .8) + .32 * np.tanh((bx * .6 + by * .8) * 1.4); L = L - .34 * np.clip((bl(26) - g1) / 40, 0, 1); T = np.clip((g1 - np.percentile(g1, 1)) / (np.percentile(g1, 99) - np.percentile(g1, 1)), 0, 1)
    return Image.fromarray((np.dstack([T, np.clip(L, 0, 1), np.zeros_like(T)]) * 255 + .5).astype(np.uint8), 'RGB')
def nine(im, W, H, m, k=2):
    """as the game lays it: the middle repeats a whole number of times"""
    n = im.width; mid = n - 2 * m; o = Image.new('RGBA', (W * k, H * k)); w, h = W * k, H * k; e = im.crop((0, 0, m, m)); o.paste(im.crop((0, 0, m, m)), (0, 0)); o.paste(im.crop((n - m, 0, n, m)), (w - m, 0)); o.paste(im.crop((0, n - m, m, n)), (0, h - m)); o.paste(im.crop((n - m, n - m, n, n)), (w - m, h - m))
    def run(box, L): c = max(1, round(L / mid)); a = [round(i * L / c) for i in range(c + 1)]; return c, a
    c, a = run(0, w - 2 * m)
    for i in range(c):
        for y0, Y in ((0, 0), (n - m, h - m)): o.paste(shrink(im.crop((m, y0, n - m, y0 + m)), (a[i + 1] - a[i], m)), (m + a[i], Y))
    c, a = run(0, h - 2 * m)
    for i in range(c):
        for x0, X in ((0, 0), (n - m, w - m)): o.paste(shrink(im.crop((x0, m, x0 + m, n - m)), (m, a[i + 1] - a[i])), (X, m + a[i]))
    return o
def make(where):
    os.makedirs(where, exist_ok=True); B = bands(); im = {}
    for n in LANDS:
        im['frame_' + n] = frame(n, B); im['ribbon_' + n] = ribbon(n, B); im['land_' + n] = sign('land_' + n, LAND[n])
        for k in ('top', 'foot'): im['%s_%s' % (k, n)] = painted('%s_%s' % (n, k), size=400, gain=1.12)
    for n in ('town', 'city', 'camp', 'stone', 'lair'): z = 128 if n in ('stone', 'lair') else 96; im[n] = sign(n, SHIELD[n], size=z, gain=.86 if n == 'lair' else 1.12); im[n + '_dark'] = sign(n, SHIELD['dark'], True, size=z, gain=1.7 if n == 'stone' else 1.12)
    im['me'] = me(); im['ring'] = ring(); im['compass'] = rose(); im['cloud'] = cloud(); size = 0
    for n, p in im.items(): f = os.path.join(where, n + '.png'); p.save(f, optimize=True); size += os.path.getsize(f)
    print(len(im), 'pictures', size // 1024, 'KB'); return im
if __name__ == '__main__': make(OUT if 'out' in sys.argv else os.path.join(ROOT, 'work', 'mapart', 'png'))
