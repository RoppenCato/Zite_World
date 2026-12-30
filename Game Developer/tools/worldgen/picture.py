"""map.png: the land as a storybook map: washes of colour, soft hills, little trees and peaks, the sea in rings along the shore, a paper's worn edge. No words: the board writes them. Owner: Ross."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from nz import *
from plan import *
import little, roofs

S = 2048


def big(a):
    im = Image.fromarray(a.astype(f32)); return np.asarray(im.resize((S, S), Image.BICUBIC), f32)


def tree(kind, size, rng, col):
    """A little tree with a lit side and a shadow, drawn four times too large and drawn together."""
    k = 4; w = int(size * k * 1.7); h = int(size * k * 2.0); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = w / 2; by = h * .86; c = np.array(col, float); dark = tuple((c * .55 + np.array([14, 10, 40]) * .45).astype(int)) + (255,); mid = tuple(c.astype(int)) + (255,); lit = tuple(np.clip(c * 1.12 + np.array([42, 34, 8]), 0, 255).astype(int)) + (255,)
    d.ellipse([cx - w * .30, by - h * .05, cx + w * .40, by + h * .09], fill=(20, 24, 50, 80))
    if kind == "pine":
        for i, (y, r) in enumerate(((.80, .27), (.60, .22), (.40, .16))):
            y0 = h * y; d.polygon([(cx - w * r, y0), (cx, y0 - h * .36), (cx + w * r, y0)], fill=dark); d.polygon([(cx - w * r * .92, y0 - h * .012), (cx - w * .01, y0 - h * .345), (cx + w * r * .25, y0 - h * .012)], fill=mid); d.polygon([(cx - w * r * .8, y0 - h * .02), (cx - w * .02, y0 - h * .32), (cx - w * r * .15, y0 - h * .02)], fill=lit)
    elif kind == "palm":
        d.line([(cx, by), (cx + w * .05, h * .40)], fill=(150, 104, 66, 255), width=max(2, int(k * .9)))
        for a in range(0, 360, 51): r = np.radians(a); d.line([(cx + w * .05, h * .40), (cx + w * .05 + np.cos(r) * w * .28, h * .40 + np.sin(r) * h * .13 + h * .04)], fill=mid if a % 2 else lit, width=int(k * 1.2))
    else:
        d.rectangle([cx - w * .035, h * .6, cx + w * .035, by], fill=(104, 74, 66, 255)); d.ellipse([cx - w * .31, h * .20, cx + w * .31, h * .74], fill=dark); d.ellipse([cx - w * .30, h * .17, cx + w * .24, h * .66], fill=mid); d.ellipse([cx - w * .22, h * .20, cx + w * .06, h * .44], fill=lit)
    return im.resize((max(1, w // k), max(1, h // k)), Image.LANCZOS)


def draw(L, path, say=print):
    rng = np.random.default_rng(9); h = L.h; H = np.maximum(h, np.where(L.face > -900, L.face, -1000)); d = L.face - h
    t = np.stack([blur(L.tint[..., i], 5) for i in range(3)], -1); hb = blur(h, 3.5); gz, gx = np.gradient(hb, STEP); l = np.sqrt(gx * gx * 1.6 + gz * gz * 1.6 + 1); sh = (-gx * -.62 * 1.26 - gz * -.55 * 1.26 + .56) / l
    sh = np.clip((-gx * .60 - gz * .60) * -1.0 / l + .62 / l, 0, 1.2)                             # light from the upper left
    lit = ss(.55, .95, sh); dark = ss(.60, .12, sh); c = t * 1.03 + 10; c = mix(c, np.array([255, 246, 214], f32), (lit * .38)[..., None]); c = mix(c, np.array([58, 44, 104], f32), (dark * .60)[..., None])
    ao = ss(0, 26, blur(h, 34) - blur(h, 6)); c = mix(c, np.array([70, 60, 120], f32), (ao * .22)[..., None])
    sea = (L.face == 0) & (h < 0) & (L.coast < 6); far = away(~sea, 300)
    s0 = np.array([150, 222, 214], f32); s1 = np.array([64, 156, 190], f32); s2 = np.array([38, 92, 152], f32); k1 = ss(0, 60, far)[..., None]; k2 = ss(50, 230, far)[..., None]; w = mix(mix(s0, s1, k1), s2, k2); wn = noise(X, Z, 60, 401) * 3
    for r, a in ((10, .55), (23, .34), (40, .22), (62, .13)): w = mix(w, np.array([232, 250, 240], f32), (np.exp(-((far + wn - r) / 1.9) ** 2) * a)[..., None])
    w = w * (1 + .05 * fbm(X, Z, 130, 3, 402))[..., None]; c = np.where(sea[..., None], w, c)
    inl = (d > 0) & ~sea; k = ss(0, 4, d)[..., None]; c = np.where(inl[..., None], mix(np.array([128, 214, 218], f32), np.array([46, 130, 180], f32), k), c); rim = away(d > 0, 8) ; c = mix(c, np.array([40, 60, 96], f32), (ss(4.5, .5, rim) * (d <= 0) * .42)[..., None])
    # roads
    for dd, wide, a in ((L.dt, 2.2, .62), (L.dr, 4.2, .92)): dry = d <= .1; c = mix(c, np.array([112, 74, 60], f32), (ss(wide + 3.2, wide + .6, dd) * dry * a * .55)[..., None]); c = mix(c, np.array([255, 232, 182], f32), (ss(wide + .9, wide - .7, dd) * dry * a)[..., None])
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((S, S), Image.LANCZOS).convert("RGBA")
    # trees as little shapes: fewer and larger than they are
    kinds = dict(sunblossom=("round", (86, 158, 66)), moonwhisper=("round", (44, 118, 126)), dragonspine=("pine", (74, 124, 96)), crownlands=("round", (238, 160, 192)), goldsands=("palm", (104, 164, 78)), mistveil=("round", (108, 126, 62)), frostfang=("pine", (150, 180, 214)), stormcoast=("pine", (66, 124, 98)), evernight=("round", (86, 92, 196)))
    stamps = {z: [tree(k_, sz, rng, np.clip(np.array(co) * (1 + rng.uniform(-.12, .12)) + rng.uniform(-10, 10, 3), 0, 255)) for sz in (8, 9.5, 11, 12.5) for _ in range(4)] for z, (k_, co) in kinds.items()}
    pl = [L.plants[q][0] for q in L.plants if any(t_ in q for t_ in ("oak", "birch", "blossom_", "elder", "moontree", "pine_", "plane", "palm", "willow", "mangrove", "fir_", "moonwood", "poplar"))]; pts = np.vstack(pl)[:, [0, 2]]; pts = pts[rng.permutation(len(pts))]; used = set(); take = []
    for x, z in pts:
        kx, kz = int((x + HALF) / 15), int((z + HALF) / 12)
        if (kx, kz) in used: continue
        used.add((kx, kz)); take.append((z, x))
    f_ = S / SIZE
    # peaks, where the land has them, drawn as a storybook draws them
    hb = blur(h, 9); g = hb[::9, ::9]; q = np.pad(g, 1, mode="edge"); peak = (g >= np.maximum.reduce([q[i:i + g.shape[0], j:j + g.shape[1]] for i in range(3) for j in range(3)])) & (L.mount[::9, ::9] > 34) & (L.coast[::9, ::9] > 30); tops = []
    rocks = dict(sunblossom=(170, 176, 130), moonwhisper=(104, 108, 150), dragonspine=(178, 146, 178), crownlands=(182, 178, 150), goldsands=None, mistveil=(130, 132, 104), frostfang=(170, 188, 226), stormcoast=(130, 146, 152), evernight=(112, 92, 158))
    for j, i in np.argwhere(peak):
        x, z = AX[i * 9], AX[j * 9]; zn = ZONES[int(at(L.zone, x, z))]; m = float(at(L.mount, x, z))
        if rocks[zn] is None or min(at(L.dr, x, z), at(L.dt, x, z)) < 34 or min(abs(x), abs(z)) > 1488: continue
        tops.append((z, x, zn, m, float(at(h, x, z))))
    todo = [(z, x, None) for z, x in take]
    for z, x, zn, m, y in tops: todo.append((z + 16, x, little.peak(np.clip(15 + m * .17, 17, 46) * rng.uniform(.88, 1.12), rng, zn == "frostfang" or zn == "dragonspine" and y > 190 or zn == "evernight" and y > 260, rocks[zn])))
    for _, x, z, d_, k in little.places(): todo.append((z, x, d_ if k == 1 else d_.resize((int(d_.size[0] * k), int(d_.size[1] * k)), Image.LANCZOS)))
    free = [(x, z, d_.size[0] * .5 / f_, d_.size[1] / f_) for _, x, z, d_, k in little.places()]
    glades = [(*spot(q), PLACE[q]["r"]) for q in HUBS]
    roofs.draw(im, f_)                                                        # the hubs as they are built
    for z, x, st in sorted(todo, key=lambda q: q[0]):
        if st is None:
            if any(abs(x - a) < w * .8 and b - t * .8 < z < b + 14 for a, b, w, t in free): continue        # no tree before a house
            if min(float(min(at(L.dr, x, z - q) - 6, at(L.dt, x, z - q) - 4)) for q in (0, 6, 12, 18)) < 0: continue      # nor on a way: on the small map he goes by it
            if any((x - a) ** 2 + (z - 6 - b) ** 2 < (r_ * .8) ** 2 for a, b, r_ in glades): continue        # a camp is a clearing
            st = stamps[ZONES[int(at(L.zone, x, z))]][rng.integers(16)]; foot = .86
        else: foot = 1.0
        im.alpha_composite(st, (int(np.clip((x + HALF) * f_ - st.size[0] / 2, 0, S - st.size[0])), int(np.clip((z + HALF) * f_ - st.size[1] * foot, 0, S - st.size[1]))))
    c = np.asarray(im.convert("RGB"), f32)
    # paper: its grain, a warm wash, a worn edge
    a = np.linspace(0, SIZE, S, dtype=f32); px, pz = np.meshgrid(a, a); g1 = fbm(px, pz, 300, 3, 411); g2 = noise(px, pz, 5, 414); g3 = fbm(px, pz, 40, 3, 415)
    c = c * (1 + g2 * .035 + g3 * .05)[..., None]; c = mix(c, np.array([250, 226, 176], f32), (.10 + .05 * g1)[..., None]); e = np.minimum(np.minimum(px, SIZE - px), np.minimum(pz, SIZE - pz)) + fbm(px, pz, 120, 4, 418) * 46
    paper = np.array([238, 214, 166], f32) * (1 + g3 * .10 + g1 * .08 + g2 * .03)[..., None]; c = mix(paper, c, ss(16, 74, e)[..., None]); c = mix(c, np.array([140, 96, 60], f32), (np.exp(-((e - 20) / 11) ** 2) * .30)[..., None])
    ed = np.minimum(np.minimum(px, SIZE - px), np.minimum(pz, SIZE - pz)); c = mix(c, np.array([128, 84, 50], f32), (ss(30, 0, ed) * .45)[..., None])
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)      # 256 colours: under 2 MB, every bake that is committed stays in the repo; say("  the map")
