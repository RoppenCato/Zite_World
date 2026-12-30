"""Pictures of the land for our own eyes: from above, and from the side as a walker on a hill would see it. Owner: Ross.
from view import *; top(L, "a.png"); eye(L, "b.png", x, z, yaw, pitch, up)"""
import numpy as np
from PIL import Image
from nz import *


def shade(h, zf=1.0, az=315, alt=42):
    gz, gx = np.gradient(h * zf, STEP); l = np.sqrt(gx * gx + gz * gz + 1); a = np.radians(az); e = np.radians(alt)
    return np.clip((-gx * np.sin(a) * np.cos(e) + gz * np.cos(a) * np.cos(e) + np.sin(e)) / l, 0, 1)      # az as a compass: 315 the north-west


def colour(L, tint=None):
    s = shade(L.h); d = L.face - L.h
    if tint is None:
        pal = np.array([[118, 172, 78], [84, 110, 120], [150, 140, 160], [140, 180, 90], [226, 180, 110], [104, 120, 80], [226, 234, 244], [110, 150, 100], [104, 84, 140]], f32)
        t = pal[L.zone]
    else: t = tint[..., :3].astype(f32)
    c = t * (0.35 + 0.95 * s[..., None])
    k = ss(0, 4, d)[..., None]; wc = np.array([70, 170, 190], f32) * (1 - k) + np.array([24, 70, 130], f32) * k
    c = np.where((d > 0)[..., None], c * .25 + wc * .75, c)
    return np.clip(c, 0, 255)


def top(L, path, tint=None, box=None, size=None, ways=True):
    c = colour(L, tint)
    if ways:
        for d, w, k in ((L.dt, 2.2, (150, 110, 70)), (L.dr, 3.6, (120, 80, 50))): m = ss(w + 1.5, w - 1, d)[..., None] * .65; c = c * (1 - m) + np.array(k, f32) * m
    im = Image.fromarray(c.astype(np.uint8))
    if box:
        x0, z0, x1, z1 = [int((q + HALF) / STEP) for q in box]; im = im.crop((x0, z0, x1, z1))
    if size: im = im.resize((size, int(size * im.size[1] / im.size[0])), Image.LANCZOS)
    im.save(path); return im


def eye(L, path, x, z, yaw, pitch=-6, up_=12, wide=62, size=(1200, 620), tint=None, sky=(150, 190, 235), far=1700, plants=None):
    """yaw as a compass: 0 looks north, 90 east. A ray for each column, marched over the heights."""
    c = colour(L, tint); w, h = size; H = np.maximum(L.h, np.where(L.face > -900, L.face, -1000)); ey = float(look(H, np.array([x]), np.array([z]))[0]) + up_
    t = np.linspace(0, 1, 760) ** 2.2 * far + 2; img = np.empty((h, w, 3), f32); g = np.linspace(0, 1, h)[:, None]; sk = np.array(sky, f32)
    img[:] = (sk * (0.72 + .5 * g))[:, None]; f = (w / 2) / np.tan(np.radians(wide / 2)); hor = h / 2 + f * np.tan(np.radians(pitch))
    col = (np.arange(w) - w / 2) / f; ya = np.radians(yaw); dx = np.sin(ya) + col * np.cos(ya); dz = -np.cos(ya) + col * np.sin(ya)
    px = x + t[:, None] * dx[None]; pz = z + t[:, None] * dz[None]; ok = (np.abs(px) < HALF - 2) & (np.abs(pz) < HALF - 2)
    hh = look(H, px, pz); y = hor - (hh - ey) / t[:, None] * f; y = np.where(ok, y, h + 5)
    cc = at(c, px, pz); fog = np.clip(t / far, 0, 1)[:, None, None] ** 1.3 * .75; cc = cc * (1 - fog) + sk * .95 * fog
    top_ = np.full(w, float(h)); ys = np.arange(h)[:, None]
    for i in range(len(t)):
        m = (ys < top_[None]) & (ys >= y[i][None])
        if m.any(): r, q = np.nonzero(m); img[r, q] = cc[i][q]
        top_ = np.minimum(top_, y[i])
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(path)


def album(L, folder, say=print):
    """A picture of the whole, of each zone, and what walkers see."""
    import os
    from plan import DATA
    os.makedirs(folder, exist_ok=True); top(L, os.path.join(folder, "world.png"), L.tint, ways=False)
    for z in DATA["zones"]:
        r = max(z["w"], z["h"]) / 2 + 60; top(L, os.path.join(folder, "zone_%s.png" % z["id"]), L.tint, (max(-HALF, z["x"] - r), max(-HALF, z["z"] - r), min(HALF, z["x"] + r), min(HALF, z["z"] + r)), 1100, ways=False)
    eyes = dict(sun_camp=(-60, 1330, 5), sun_tors=(-150, 960, 235), sun_pass=(-10, 590, 3), moon=(-850, 860, 215), dragon_road=(-926, 330, 350), dragon_troll=(-1090, 40, 275), crystal=(-880, -150, 260), crown=(-20, 470, 0), sands=(650, -20, 95), canyon=(1190, 150, 70), marsh=(700, 1010, 90), frost=(-840, -700, 330), rime=(-1100, -1000, 330),
                coast=(850, -800, 40), cliffs=(840, -1060, 80), night=(0, -690, 0), castle=(-60, -1100, 25))
    for n, (x, z, yaw) in eyes.items(): eye(L, os.path.join(folder, "eye_%s.png" % n), x, z, yaw, tint=L.tint, up_=7, sky=(70, 60, 130) if n in ("night", "castle") else (150, 190, 235))
    ims = [Image.open(os.path.join(folder, "eye_%s.png" % n)).resize((800, 413)) for n in eyes]; w = Image.new("RGB", (1600, 413 * ((len(ims) + 1) // 2)))
    for i, im in enumerate(ims): w.paste(im, ((i % 2) * 800, (i // 2) * 413))
    w.save(os.path.join(folder, "eyes.png")); say("  pictures in %s" % folder)
