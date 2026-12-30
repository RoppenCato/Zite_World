"""The painted maps: one of each zone, the city, the whole land, as a storybook draws them, from the land's own data, true to the metre. Owner: Ross.
python tools/worldgen/sheets.py; python tools/worldgen/stamps.py; (photograph them: game/tests/stamps.gd); then
python tools/worldgen/maps.py [sunblossom frostfang world ...] [quick]       writes game/world/land/maps/<id>.webp, each about a minute; quick: half as fine, into out/maps/ alone
A page is laid like this: washes of the zone's colours, light and shade of the land, water with inked shores, ways as cream ribbons, then every sign from the back to the front, then paper where the zone ends.
Lengths of what is drawn are in points of the finished picture, places in metres."""
import json, os, re, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from nz import *
from plan import AREAS, CHASMS, DATA, HIGH, HUBS, LAND, ZONES, ZI
import brush, roofs, stamps
from brush import rgba, toward
from sheets import BOX, W, H, TO

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "maps"); PAD = 460
A = lambda *c: np.array(c, f32)

# The colours of each zone. grass, its shade and its depth; rock lit, mid, dark; ink; paper; water shallow, deep; road; haze: what the shade of the land is mixed with; snow: how far down the peaks it lies
PAL = dict(
    sunblossom=dict(g1=(214, 230, 128), g2=(162, 204, 96), g3=(104, 164, 88), r1=(206, 200, 160), r2=(164, 162, 134), r3=(110, 110, 118), ink=(74, 58, 54), paper=(247, 234, 200), w1=(160, 226, 216), w2=(70, 158, 198), road=(255, 238, 194), haze=(66, 92, 120), sand=(246, 226, 168), snow=0),
    moonwhisper=dict(g1=(158, 206, 200), g2=(100, 160, 172), g3=(72, 106, 154), r1=(156, 150, 190), r2=(112, 104, 158), r3=(66, 60, 114), ink=(44, 34, 74), paper=(226, 218, 236), w1=(156, 240, 230), w2=(58, 150, 190), road=(236, 222, 214), haze=(56, 46, 112), sand=(206, 200, 200), snow=0),
    dragonspine=dict(g1=(196, 206, 146), g2=(140, 170, 122), g3=(100, 130, 118), r1=(224, 192, 194), r2=(178, 144, 178), r3=(112, 90, 150), ink=(62, 42, 84), paper=(240, 226, 228), w1=(160, 226, 226), w2=(70, 150, 196), road=(252, 232, 200), haze=(92, 72, 140), sand=(226, 206, 180), snow=.42),
    crownlands=dict(g1=(226, 234, 150), g2=(178, 212, 118), g3=(126, 174, 104), r1=(222, 212, 184), r2=(180, 168, 156), r3=(124, 112, 130), ink=(86, 60, 60), paper=(252, 238, 218), w1=(140, 222, 226), w2=(48, 138, 196), road=(255, 242, 206), haze=(96, 96, 140), sand=(250, 232, 186), snow=0),
    goldsands=dict(g1=(255, 228, 160), g2=(248, 202, 126), g3=(224, 152, 96), r1=(244, 188, 132), r2=(210, 140, 106), r3=(146, 84, 92), ink=(110, 58, 50), paper=(252, 236, 204), w1=(142, 230, 214), w2=(40, 150, 178), road=(255, 244, 212), haze=(170, 92, 96), sand=(255, 230, 166), snow=0),
    mistveil=dict(g1=(190, 196, 118), g2=(134, 154, 92), g3=(82, 112, 88), r1=(176, 172, 138), r2=(130, 128, 108), r3=(80, 82, 84), ink=(46, 46, 44), paper=(232, 230, 204), w1=(126, 172, 146), w2=(34, 78, 88), road=(240, 224, 178), haze=(48, 72, 84), sand=(196, 186, 140), snow=0),
    frostfang=dict(g1=(250, 251, 255), g2=(216, 231, 250), g3=(164, 190, 232), r1=(214, 228, 248), r2=(160, 186, 228), r3=(94, 118, 188), ink=(44, 54, 108), paper=(232, 236, 248), w1=(186, 236, 250), w2=(74, 142, 208), road=(250, 236, 226), haze=(96, 112, 190), sand=(226, 230, 244), snow=.62),
    stormcoast=dict(g1=(184, 212, 146), g2=(122, 172, 128), g3=(78, 126, 120), r1=(188, 194, 190), r2=(134, 146, 156), r3=(80, 90, 112), ink=(40, 48, 66), paper=(226, 232, 230), w1=(158, 224, 214), w2=(44, 112, 154), road=(248, 234, 198), haze=(56, 80, 112), sand=(240, 224, 180), snow=0),
    evernight=dict(g1=(206, 164, 232), g2=(152, 114, 204), g3=(96, 72, 164), r1=(188, 176, 238), r2=(112, 94, 182), r3=(48, 36, 104), ink=(32, 20, 66), paper=(212, 200, 230), w1=(140, 232, 240), w2=(60, 120, 200), road=(250, 224, 190), haze=(38, 24, 88), sand=(180, 160, 206), snow=0))
SUN = dict(frostfang=(255, 222, 230), evernight=(196, 176, 255), moonwhisper=(206, 240, 236), dragonspine=(255, 238, 226), stormcoast=(246, 250, 226))
BLOOM = dict(sunblossom=((255, 250, 236), (255, 214, 92), (246, 134, 170), (255, 250, 236)), crownlands=((255, 206, 220), (255, 250, 240), (255, 222, 130)), moonwhisper=((150, 246, 255), (224, 170, 255)), dragonspine=((206, 150, 220), (255, 240, 246)), frostfang=((160, 206, 255),), stormcoast=((246, 176, 206), (255, 250, 246)), evernight=((216, 160, 255), (150, 220, 255)), mistveil=((220, 240, 140), (200, 170, 240)))
SHINE = dict(moonwood=(110, 190, 255), shard=(200, 120, 255), floating_rock=(150, 130, 255), glowcap=(110, 255, 236), moontree=(90, 190, 230), crystal=(255, 150, 230), icespire=(170, 230, 255), castle=(255, 206, 120))
KEYS = ("g1", "g2", "g3", "r1", "r2", "r3", "ink", "paper", "w1", "w2", "road", "haze", "sand")
TALL = dict(sunblossom=21, moonwhisper=24, dragonspine=23, crownlands=21, goldsands=22, mistveil=22, frostfang=22, stormcoast=22, evernight=24)      # a tree, in points
SMALL = ("dwarfpine", "cactus", "glowcap", "deadfir", "deadtree", "twisted", "appletree", "iceshard", "shard", "crystal_a", "crystal_b", "crystal_c", "crystal_d")
WOOD = ("oak", "birch", "blossom_", "poplar", "appletree", "moontree", "elder", "twisted", "glowcap", "pine_", "cypress", "plane", "palm", "acacia", "cactus", "willow", "mangrove", "deadtree", "fir_", "icetree", "moonwood", "windpine")
SOLO = ("crystal_giant", "spire_", "mesa_", "rockarch", "icespire", "seastack", "standing_stone", "obelisk", "ruin_statue", "floating_rock", "dragonbone", "whalebone", "ribs_a", "iceshard_d", "crystal_c", "crystal_d", "shard_a")
BIG = dict(crystal_giant=52, spire_=58, mesa_=70, rockarch=46, icespire=54, seastack=40, standing_stone=24, obelisk=40, ruin_statue=30, floating_rock=44, dragonbone=34, whalebone=30, ribs_a=28, iceshard_d=30, crystal_c=26, crystal_d=26, shard_a=26)


def world():
    """The land, a little larger on every side: where the page reaches past its edge the last row goes on."""
    L = {}; rd = lambda f: np.pad(np.fromfile(os.path.join(LAND, f), "<f4").reshape(N, N).astype(f32), PAD, mode="edge"); im = lambda f: np.asarray(Image.open(os.path.join(LAND, f)))
    L["h"], L["face"] = rd("height.bin"), rd("water.bin"); g = np.dstack([im("ground.png"), im("ground2.png")]).astype(f32) / 255; L["g"] = np.pad(g, ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge"); L["tint"] = np.pad(im("tint.png")[..., :3].astype(f32), ((PAD, PAD), (PAD, PAD), (0, 0)), mode="edge"); L["zone"] = np.pad(im("zone.png"), PAD, mode="edge")
    j = json.load(open(os.path.join(LAND, "roads.json"))); L["roads"], L["rivers"], L["bridges"] = j["roads"], j["rivers"], j["bridges"]
    p = json.load(open(os.path.join(LAND, "plants.json")))["models"]; raw = np.fromfile(os.path.join(LAND, "plants.bin"), "<f4").reshape(-1, 6); L["plants"] = {}
    for m, v in p.items():
        a = [raw[q[0]:q[0] + q[1]] for q in v["blocks"].values()]; L["plants"][m] = np.vstack(a)[:, [0, 2, 3, 4]]
    ax = np.arange(N + 2 * PAD, dtype=f32) * STEP - HALF - PAD * STEP; L["ax"] = ax; L["out"] = np.maximum(np.abs(ax)[None, :], np.abs(ax)[:, None]) - HALF      # metres past the world's edge, inside it less than 0
    L["sea"] = (L["face"] == 0) & (L["h"] < 0); o = L["out"] > 0; e = L["sea"].copy(); core = L["sea"][PAD:PAD + N, PAD:PAD + N]                                # beyond the edge: open sea where the coast is near, else as it was
    row = lambda a: np.convolve(np.pad(a.astype(f32), 40, mode="edge"), np.ones(81) / 81, "valid") > .35; i = np.clip(np.arange(len(ax)) - PAD, 0, N - 1); side = {"n": row(core[0])[i], "s": row(core[-1])[i], "w": row(core[:, 0])[i], "e": row(core[:, -1])[i]}; e = np.where((ax < -HALF)[:, None], side["n"][None, :], np.where((ax > HALF)[:, None], side["s"][None, :], np.where((ax < -HALF)[None, :], side["w"][:, None], side["e"][:, None])))
    L["sea"] = np.where(o, e, L["sea"]); L["h"] = np.where(o, np.where(e, np.minimum(L["h"], -9), np.maximum(L["h"], 3)), L["h"]); L["face"] = np.where(o, np.where(e, 0, -1000), L["face"]).astype(f32); L["g"][o & e] = 0; L["g"][o & ~e, 4:] *= A(1, 1, 1, 0); q = AREAS["mirror_lake"]; L["ice"] = (np.abs(L["h"] - HIGH["mirror_lake"]) < .5) & (np.hypot(ax[None, :] - q["x"], ax[:, None] - q["z"]) < q["r"] * 1.05); L["west"] = np.broadcast_to(np.maximum(-HALF - ax, 0)[None, :], L["h"].shape); return L


class Page:
    def __init__(s, name, L, fine=2):
        s.name, s.L, s.k = name, L, fine; s.box = BOX[name]; s.w, s.h = W * fine // 2, H * fine // 2; s.f = s.k / 2                        # f: canvas points to one of the finished picture (fine 2: the picture itself, then 1.0)
        s.m = s.w / (s.box[2] - s.box[0]); s.rng = np.random.default_rng(ZI.get(name, 40) * 101 + 7); s.t0 = time.time(); s.signs = []; s.halo = []; s.zone = ZI.get(name)
        s.x, s.z = np.meshgrid((np.arange(s.w, dtype=f32) + .5) / s.m + s.box[0], (np.arange(s.h, dtype=f32) + .5) / s.m + s.box[1]); s.pal = PAL.get(name, PAL["crownlands"])

    def say(s, t): print("%-11s %5.1f s  %s" % (s.name, time.time() - s.t0, t), flush=True)
    def on(s, x, z): return (x - s.box[0]) * s.m, (z - s.box[1]) * s.m

    def lay(s, a, how=Image.BICUBIC):
        """A piece of a field of the land (2 m a step), as large as the page."""
        c = [(q + HALF) / STEP + PAD + .5 for q in s.box]; return np.asarray(Image.fromarray(np.asarray(a, f32)).resize((s.w, s.h), how, box=(c[0], c[1], c[2], c[3])), f32)

    def noise(s, wide, seed, octaves=1):
        """Soft noise, `wide` points from hill to hill, made as coarse as may be."""
        wide = wide * s.f; q = max(1, int(wide / 10)); w, h = s.w // q + 2, s.h // q + 2; x, z = np.meshgrid(np.arange(w, dtype=f32), np.arange(h, dtype=f32)); n = fbm(x, z, wide / q, octaves, seed + (s.zone or 0) * 13) if octaves > 1 else noise(x, z, wide / q, seed + (s.zone or 0) * 13)
        return n[:s.h, :s.w] if q == 1 else np.asarray(Image.fromarray(n).resize((s.w, s.h), Image.BICUBIC, box=(0, 0, s.w / q, s.h / q)), f32)

    def soft(s, a, points): return blur(a, points * s.f, 1.0)
    def off(s, mask, most): return away(mask, most * s.f, 1.0) / s.f              # points to the nearest of the mask

    # ------------------------------------------------------------ the ground
    def ground(s):
        L = s.L; h = L["h"]; s.brush = s.strokes()
        zs = [np.asarray(blur((L["zone"] == i).astype(f32), 9)) for i in range(len(ZONES))]; s.own = s.lay(zs[s.zone]) if s.zone is not None else None; ws = [s.lay(q) for q in zs]; tot = sum(ws); s.c = {k: sum(w[..., None] * A(*PAL[z][k]) for w, z in zip(ws, ZONES)) / tot[..., None] for k in KEYS}; s.ws = ws; del zs
        o = s.lay(blur(L["sea"].astype(f32), 14))[..., None] if s.zone is None else 1.0
        for k, v in (("w1", (150, 224, 214)), ("w2", (52, 128, 178))): s.c[k] = mix(s.c[k], A(*(v if s.zone is None else s.pal[k])), o)      # one sea on one page
        C = s.c; n1, n2, n3 = s.noise(190, 1, 4), s.noise(75, 2, 3), s.noise(26, 3, 3); c = mix(C["g2"], C["g1"], ss(-.25, .45, n1 + s.brush * .16 + n3 * .12)[..., None]); c = mix(c, C["g3"], (ss(.05, .5, n2 + s.brush * .18) * .55)[..., None])
        tint = np.dstack([s.lay(blur(L["tint"][..., i], 9)) for i in range(3)]); c = mix(c, tint * 1.06 + 10, .26); g = [s.lay(blur(L["g"][..., i], 4)) for i in range(8)]; edge = n3 * .16 + s.brush * .06
        def wash(c, m, col, lo=.34, hi=.50, a=.9, rim=.16):                      # a wash of colour with the darker edge that water leaves
            m = m + edge; c = mix(c, col, (ss(lo, hi, m) * a)[..., None]); return c * (1 - np.exp(-((m - lo - .03) / .035) ** 2) * rim)[..., None]
        c = wash(c, g[2], mix(C["r2"], C["r1"], ss(-.3, .4, n2)[..., None])); c = wash(c, g[3], C["sand"]); c = mix(c, mix(A(255, 255, 255), A(214, 226, 250), ss(-.1, .5, n2)[..., None]), (ss(.12, .55, g[4] + s.brush * .05) * .85)[..., None]); c = wash(c, g[5], mix(C["g3"], C["r3"], .35), a=.55, rim=.10); c = wash(c, g[1] * .8 + g[6], mix(C["road"], C["r1"], .4), a=.55, rim=.05)
        # light from the upper left, in three steps as a brush lays them
        hb = blur(h, 7); gz, gx = np.gradient(hb, STEP); sh = s.lay((gx + gz) * .5) * 2.2; s.sh = sh; q = sh + s.brush * .10 + n3 * .05; sun = sum(w[..., None] * A(*SUN.get(z, (255, 248, 218))) for w, z in zip(s.ws, ZONES)) / sum(s.ws)[..., None]; c = mix(c, sun, ((ss(.10, .20, q) * .5 + ss(.42, .55, q) * .5) * .42)[..., None]); q = -q; c = mix(c, C["haze"], ((ss(.12, .22, q) * .45 + ss(.45, .60, q) * .55) * .50)[..., None])
        ao = s.lay(ss(3, 30, blur(h, 40) - blur(h, 6))); c = mix(c, C["haze"], (ao * .20)[..., None]); s.img = c * (1 + s.brush * .055)[..., None]; s.g = g; s.say("washes")

    def strokes(s):
        """The brush: noise drawn out along the land's own lines, -1 .. 1."""
        q = 2; h = s.lay(blur(s.L["h"], 22))[::q, ::q]; gz, gx = np.gradient(h); a = np.arctan2(gz, gx) + np.pi / 2; k = np.hypot(gx, gz); f = ss(.0, .10, k); dx = mix(.86, np.cos(a), f); dz = mix(.50, np.sin(a), f); l = np.hypot(dx, dz) + 1e-3; dx, dz = dx / l, dz / l; H_, W_ = h.shape
        n = s.rng.random((H_, W_), f32) * 2 - 1; n = blur(n, 1.0, 1.0) * 3; o = np.zeros_like(n); y0, x0 = np.mgrid[0:H_, 0:W_].astype(f32)
        for sign in (1, -1):
            x, y = x0.copy(), y0.copy()
            for i in range(int(15 * s.f)): xi, yi = np.clip(x, 0, W_ - 1).astype(np.int32), np.clip(y, 0, H_ - 1).astype(np.int32); o += n[yi, xi]; x += dx[yi, xi] * sign; y += dz[yi, xi] * sign
        o /= o.std() * 2.2; return np.asarray(Image.fromarray(np.clip(o, -1, 1)).resize((s.w, s.h), Image.BICUBIC), f32)

    # ------------------------------------------------------------ water, crags, ways
    def water(s):
        L = s.L; f = s.f; d = np.where(L["face"] > -900, L["face"] - L["h"], -1); wet = blur((d > 0).astype(f32), 2.6); big = blur((d > .0).astype(f32), 30); wet = wet * ss(.02, .10, big); m = s.lay(wet) > .5; s.sea = s.lay(blur(L["sea"].astype(f32), 6)) > .5
        r = Image.new("L", (s.w, s.h), 0); q = ImageDraw.Draw(r)
        for v in L["rivers"]:
            p = [(*s.on(a[0], a[2]), max(a[3] * s.m * 1.05, (2.6 if s.zone is not None else 1.7) * f)) for a in v["pts"]]
            for a, b in zip(p, p[1:]): q.line([a[:2], b[:2]], fill=255, width=int(round(a[2] + b[2]))); q.ellipse([b[0] - b[2], b[1] - b[2], b[0] + b[2], b[1] + b[2]], fill=255)
        riv = np.asarray(r) > 127; m = m | riv; m = s.soft(m.astype(f32), 1.4) > .5; s.wet = m; inn = s.off(~m, 90); outw = s.off(m, 40); wob = s.noise(34, 11, 2) * 2.4; C = s.c
        w = mix(C["w1"], C["w2"], (ss(2, 24, inn + wob) * .62 + ss(26, 84, inn + wob * 3) * .38)[..., None]); w = w * (1 + s.brush * .05 + s.noise(120, 12, 3) * .07)[..., None]
        for r_, a, wd in ((6.5, .62, 1.0), (14, .42, .9), (24, .26, .9)): br = ss(-.35, .05, s.noise(46, 20 + int(r_), 2)); w = mix(w, A(246, 254, 248), (np.exp(-((inn + wob * .8 - r_) / wd) ** 2) * a * br)[..., None])
        shore = np.exp(-(outw / 9) ** 2) * ~m * (s.sea_near()); s.img = mix(s.img, C["sand"], (shore * .75)[..., None]); s.img = mix(s.img, C["haze"], (np.exp(-(outw / 5) ** 2) * ~m * .20)[..., None]); aa = np.clip(s.soft(m.astype(f32), .6), 0, 1); s.img = mix(s.img, w, aa[..., None])
        thick = 1.05 + s.noise(60, 13, 2) * .55; line = np.where(m, inn, outw); s.img = mix(s.img, mix(C["ink"], C["w2"], .15), (np.clip(1.25 - line / np.maximum(thick, .5), 0, 1) * .80)[..., None]); s.inn = inn
        # small waves out on the sea and the wide lakes
        lay = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0)); q = ImageDraw.Draw(lay); used = {}
        for x, y in s.rng.random((9000, 2)) * [s.w, s.h]:
            if inn[int(y), int(x)] < 30 or (int(x // (58 * f)), int(y // (30 * f))) in used: continue
            used[(int(x // (58 * f)), int(y // (30 * f)))] = 1; r_ = s.rng.uniform(4, 6.5) * f; n = int(s.rng.integers(2, 4)); col = rgba(toward(C["w2"][int(y), int(x)], (250, 255, 252), .62 if s.rng.random() < .7 else -.35), 190)
            for i in range(n): q.arc([x + i * r_ * 1.7, y - r_ * .6, x + i * r_ * 1.7 + r_ * 1.8, y + r_ * .7], 195, 345, fill=col, width=max(1, round(1.2 * f)))
        s.over(lay)
        m = s.lay(blur(L["ice"].astype(f32), 5)) > .5                                # the Mirror Lake: ice one sees into, with cracks and an edge
        if m.any():
            i = s.off(~m, 40); o = s.off(m, 8); c = mix(A(214, 246, 255), A(112, 190, 232), ss(2, 34, i + wob * 1.5)[..., None]); n = s.noise(58, 17, 2); crack = np.exp(-(n / .022) ** 2) * ss(5, 12, i) * .8; streak = ss(.25, .5, s.noise(30, 18, 2) + s.brush * .3) * .35; c = mix(c, A(255, 255, 255), np.clip(crack + streak + np.exp(-((i - 4.5) / 1.0) ** 2) * .7, 0, 1)[..., None]); s.img = mix(s.img, c, (m * .92)[..., None]); s.img = mix(s.img, C["ink"], (np.clip(1.3 - np.where(m, i, o), 0, 1) * .6)[..., None])
        s.say("water")

    def sea_near(s): return ss(60, 10, s.off(s.sea & s.wet, 62)) if s.sea.any() else np.zeros((s.h, s.w), f32)

    def over(s, lay, a=1.0):
        q = np.asarray(lay, f32); s.img = mix(s.img, q[..., :3], q[..., 3:] / 255 * a)

    def crags(s):
        """Steep faces as rows of short strokes down the slope, dark, with a light lip above."""
        f = s.f; s.land = s.lay((s.L["out"] <= -3).astype(f32)); h = s.lay(blur(s.L["h"], 4)); gz, gx = np.gradient(h, 1 / s.m); st = np.hypot(gx, gz); lay = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0)); q = ImageDraw.Draw(lay); g = 5.2 * f; C = s.c
        for j in range(int(s.h / g)):
            for i in range(int(s.w / g)):
                x, y = (i + s.rng.uniform(.1, .9)) * g, (j + s.rng.uniform(.1, .9)) * g; a, b = min(int(y), s.h - 1), min(int(x), s.w - 1); v = st[a, b]
                if v < .72 or s.wet[a, b] or s.land[a, b] < .5: continue
                dx, dy = -gx[a, b] / v, -gz[a, b] / v; l = min(6 + v * 4, 13) * f * s.rng.uniform(.7, 1.2); l *= .45 if s.wet[int(np.clip(y + dy * l, 0, s.h - 1)), int(np.clip(x + dx * l, 0, s.w - 1))] else 1; lit = -(gx[a, b] + gz[a, b]) < 0; ink = C["ink"][a, b]; q.line([(x, y), (x + dx * l * .5 + s.rng.uniform(-1, 1) * f, y + dy * l * .5), (x + dx * l, y + dy * l)], fill=rgba(toward(ink, C["r2"][a, b], .45 if lit else .15), min(210, 60 + v * 90)), width=max(1, round((1.1 if lit else 1.6) * f)))
        s.over(lay, .8)

    def ways(s):
        f = s.f; all_ = s.zone is not None; tr = [r for r in s.L["roads"] if r["kind"] != "road"] if all_ else []; ro = [r for r in s.L["roads"] if r["kind"] == "road"]; k = 2; s.way = np.zeros((s.h, s.w), bool)
        def ribbon(rs, wide, ink, a_ink, a):
            two = []
            for grow in (ink * 2, 0):
                im = Image.new("L", (s.w * k, s.h * k), 0); q = ImageDraw.Draw(im)
                for r in rs:
                    p = [s.on(a_[0], a_[2]) for a_ in r["pts"]]; p = [(x * k, y * k) for x, y in smooth(p)]; wd = (wide + grow) * f * k; q.line(p, fill=255, width=int(round(wd)), joint="curve")
                    for x, y in (p[0], p[-1]): q.ellipse([x - wd / 2, y - wd / 2, x + wd / 2, y + wd / 2], fill=255)
                two.append(np.asarray(im.resize((s.w, s.h), Image.BOX), f32) / 255)
            o, i = two; dry = 1 - s.soft((s.wet & (s.inn > 1)).astype(f32), 1) * .75; s.img = mix(s.img, s.c["ink"], (np.clip(o - i, 0, 1) * a_ink * dry)[..., None]); col = s.c["road"] * (1 + s.brush * .05)[..., None]; s.img = mix(s.img, col, (i * a * dry)[..., None]); s.way |= o > .3
        if tr: ribbon(tr, 3.6, 1.0, .55, .88)
        ribbon(ro, 6.6 if all_ else 5.2, 1.4, .80, 1.0); s.wayoff = s.off(s.way, 90); s.say("ways")

    def rifts(s):
        """The chasms of Evernight: dark clefts, the far wall seen, the edge alight. No way is crossed by one, and nothing stands on them."""
        if s.ws[ZI["evernight"]].max() < .1: return
        k = 2; f = s.f; im = Image.new("L", (s.w * k, s.h * k), 0); q = ImageDraw.Draw(im); wide = max(1.0, 1.1 / s.m * f)                    # on the world page a little broader than true, to be seen
        for pts, hw, deep in CHASMS:
            p = curve(np.array(pts, float), 4); t = np.linspace(0, 1, len(p)); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / np.hypot(d[:, 0], d[:, 1])[:, None]; b = [hw * 1.15 * wide * np.sin(np.pi * np.clip(t, .015, .985)) ** .55 * s.rng.uniform(.72, 1.28, len(p)) for _ in (0, 1)]
            q.polygon([tuple(v * k for v in s.on(*u)) for u in np.vstack([p + n * b[0][:, None], (p - n * b[1][:, None])[::-1]])], fill=255)
        m = np.asarray(im.resize((s.w, s.h), Image.BOX), f32) / 255 * (s.wayoff > 9)
        if m.max() < .5: return
        down = lambda a, n: np.roll(a, max(1, int(round(n * f))), 0); near = s.soft(m, 2.2); s.img = mix(s.img, A(236, 150, 255), np.clip(s.soft(m, 11) * .75 + near * .8, 0, .92)[..., None]); inn = s.off(m < .5, 30)
        c = mix(A(92, 44, 150), A(22, 10, 52), ss(1, 7, inn)[..., None]); wall = np.clip(m - down(m, 5), 0, 1) * (.8 + .4 * s.brush); c = mix(c, A(176, 104, 226), np.clip(wall, 0, 1)[..., None]); s.img = mix(s.img, c, m[..., None]); lip = np.exp(-((s.off(m > .5, 12) - 1.0) / .9) ** 2) * (m < .5); s.img = mix(s.img, A(255, 226, 255), (lip * .85)[..., None]); s.wayoff = np.minimum(s.wayoff, s.off(m > .3, 90)); s.say("rifts")

    # ------------------------------------------------------------ what stands there
    def put(s, x, y, sign, z=None): s.signs.append((y if z is None else z, x, y, sign))

    def places(s):
        """How near one is to towns, hunting grounds and lairs, as fields: 0 in the middle, 1 at the edge."""
        far = np.full((s.h, s.w), 9.0, f32); s.town, s.camp, s.lair = far.copy(), far.copy(), far.copy()
        for h in HUBS.values(): np.minimum(s.town, np.hypot(s.x - h["x"], s.z - h["z"]) / (h["r"] + 8), out=s.town)
        for a in DATA["areas"]:
            q = np.hypot(s.x - a["x"], s.z - a["z"]) / a["r"]; np.minimum(s.lair if "boss" in a else s.camp, q, out=s.lair if "boss" in a else s.camp)

    def mountains(s):
        """Peaks and hills where the land has them: the highest first, each with room; none over a way, a town, a camp."""
        f = s.f; L = s.L; h = blur(L["h"], 8); q = 24; low = h[::4, ::4]; n = 20
        for _ in range(2):                                                         # the floor of the valleys round about
            low = np.minimum.reduce([np.roll(np.roll(low, i, 0), j, 1) for i in (-n, -n // 2, 0, n // 2, n) for j in (-n, -n // 2, 0, n // 2, n)]); n = 6
        low = np.asarray(Image.fromarray(low).resize(h.shape[::-1], Image.BICUBIC), f32); up = s.lay(h - blur(low, 40)); gz, gx = np.gradient(blur(L["h"], 12), STEP); steep = s.lay(blur(np.hypot(gx, gz), 14)); s.up = up; done = []; big = s.zone is None
        mask = s.own if s.own is not None else np.ones((s.h, s.w), f32); land = s.lay((L["out"] <= 6).astype(f32)); g = 11 * f; pts = []
        for j in range(int(s.h / g)):
            for i in range(int(s.w / g)):
                x, y = (i + s.rng.uniform(.05, .95)) * g, (j + s.rng.uniform(.05, .95)) * g; a, b = min(int(y), s.h - 1), min(int(x), s.w - 1); v = up[a, b]
                if v > (13 if s.zone is not None else 26) and steep[a, b] > .16 and land[a, b] > .5 and not s.wet[a, b]: pts.append((v * (1 + s.rng.uniform(-.12, .12)), x, y, ZONES[int(np.argmax([w[a, b] for w in s.ws]))]))
        for v, x, y, zn in sorted(pts, reverse=True):
            p = PAL[zn]; tall = zn in ("dragonspine", "frostfang"); k = .62 if big else 1.0
            if zn == "goldsands" and v < 60: continue                              # the desert has its dunes
            if zn == "mistveil" and v < 26 or tall and v < 34 or s.rng.random() < .22: continue
            size = np.clip(60 + v * (.80 if tall else .70), 52, 178 if tall else 128) * k * s.rng.uniform(.62, 1.25); soft = not tall and v < (62 if zn == "sunblossom" else 46) and zn in ("sunblossom", "crownlands", "stormcoast", "moonwhisper", "evernight", "mistveil")
            while size > (50 if soft else 76 if tall else 58) * k:
                foot = y + size * .28 * f; hw = size * (1.15 if soft else .60) * f; hi = size * (.55 if soft else 1.0) * f
                if s.free(x, foot, hw, hi) and all((x - a) ** 2 / ((size + b_) * (.56 if tall else .47) * f * (1.5 if soft else 1)) ** 2 + (foot - b) ** 2 / ((size + b_) * (.31 if tall else .24) * f * (1.3 if soft else 1)) ** 2 > 1 for a, b, b_ in done): break
                size *= .82
            else: continue
            done.append((x, foot, size)); c = {k_: s.rng.uniform(-6, 6, 3) * .5 + np.array(p[k_], float) for k_ in ("r1", "r2", "r3")}
            if soft: sign = brush.hill(size * .50 * f, s.rng, np.array(p["g1"], float) * 1.02 + 3, np.array(p["g2"], float), toward(p["g3"], p["haze"], .22), p["ink"], 1.25 * f)
            else:
                sign = brush.peak(size * f, s.rng, dict(lit=c["r1"], mid=c["r2"], dark=c["r3"], ink=p["ink"], snow=(255, 253, 250), shade=(196, 204, 242) if zn != "evernight" else (170, 160, 226)), p["snow"] * np.clip(size / (110 * k), .55, 1.15) if p["snow"] else (.20 if zn == "evernight" and v > 70 else 0), 1.0, 1.35 * f, toward(p["g2"], p["g3"], .35) if not zn == "frostfang" else p["g3"])
            s.put(x, foot, sign)
        s.hills = done; s.say("%d mountains and hills" % len(done))

    def free(s, x, foot, hw, hi):
        """May something so broad and so high stand here? It covers no way, no town, no lair, little of a camp, no water."""
        for t in (0, .12, .24, .36, .48, .62, .78, .95):
            y = foot - hi * t; w = hw * (1 - t) * .82
            for u in np.linspace(-1, 1, max(3, int(w / (4.5 * s.f)))):                                # close enough that no trail slips through
                a, b = int(y), int(x + w * u)
                if not (0 <= a < s.h and 0 <= b < s.w): continue
                if s.wayoff[a, b] < 5 or s.town[a, b] < 1.12 or s.lair[a, b] < 1.15 or s.camp[a, b] < .62 or s.wet[a, b]: return False
        return True

    def dunes(s):
        f = s.f; g = 30 * f; n = 0; w = s.ws[ZI["goldsands"]]
        for j in range(int(s.h / g) + 1):
            for i in range(int(s.w / (g * 2.2)) + 1):
                x, y = (i + s.rng.uniform(.0, 1) + (j % 2) * .5) * g * 2.2, (j + s.rng.uniform(.1, .9)) * g; a, b = min(int(y), s.h - 1), min(int(x), s.w - 1); b_ = s.rng.uniform(62, 128) * (.6 if s.zone is None else 1)
                if w[a, b] < .6 or s.rng.random() < .30 or not s.free(x, y, b_ * .5 * f, b_ * .3 * f) or s.camp[a, b] < .9: continue
                p = PAL["goldsands"]; s.put(x, y, brush.dune(b_ * f, s.rng, toward(p["g1"], (255, 255, 236), .3), toward(p["g2"], p["g3"], .35), toward(p["g3"], p["haze"], .30), p["ink"], 1.2 * f)); n += 1
        s.say("%d dunes" % n)

    def woods(s):
        """Trees where trees stand, of their own kind, fewer and larger; the groves lit at the upper left and deep at the lower right."""
        f = s.f; big = s.zone is None; pts = []; count = np.zeros((s.h // 8 + 1, s.w // 8 + 1), f32)
        for m, p in s.L["plants"].items():
            n = m.split("/")[2]; solo = any(n.startswith(q) for q in SOLO)
            if not (solo or any(n.startswith(q) for q in WOOD)) or m + "@0" not in brush.shots(): continue
            x, y = s.on(p[:, 0], p[:, 1]); ok = (x > 2) & (x < s.w - 2) & (y > 2) & (y < s.h - 2); x, y = x[ok], y[ok]
            if not solo: np.add.at(count, ((y / 8).astype(int), (x / 8).astype(int)), 1)
            pts += [(a, b, m, solo) for a, b in zip(x, y)]
        d = blur(count, 16 * f / 8, 1.0); d /= np.percentile(d[d > .02], 80) + 1e-6; lean = np.roll(np.roll(d, 2, 0), 2, 1) - np.roll(np.roll(d, -2, 0), -2, 1); s.rng.shuffle(pts); pts.sort(key=lambda q: not q[3]); used = {}; n = 0; gx, gy = (13.5, 10.5) if not big else (19, 14); solos = []
        for x, y, m, solo in pts:
            x, y = float(x), float(y); a, b = int(y), int(x); zn, nm = m.split("/")[1:]; t = TALL[zn] * (.88 if big else 1)
            if solo:
                t = next(v for k_, v in BIG.items() if nm.startswith(k_)) * (.7 if big else 1)
                if big and t < 26 or any((x - q) ** 2 + ((y - r) * 1.3) ** 2 < ((t + v) * .85 * f) ** 2 for q, r, v in solos) or s.town[a, b] < 1.2 or s.lair[a, b] < 1.1 or s.wayoff[a, b] < max(7, t * .5) or s.wayoff[max(0, int(y - t * .5 * f)), b] < t * .45 or s.camp[a, b] < .8 and s.rng.random() < .7: continue
                if nm.startswith("seastack") is False and s.wet[a, b]: continue
                solos.append((x, y, t)); s.shine(nm, x, y - t * .4 * f, 1.6); s.put(x, y, brush.shot("%s@%d" % (m, s.rng.integers(4)), t * f * s.rng.uniform(.88, 1.15), PAL[zn]["ink"], 1.1 * f)); n += 1; continue
            thick = d[min(a // 8, d.shape[0] - 1), min(b // 8, d.shape[1] - 1)]; cell = (int((x + (int(y / (gy * f)) % 2) * gx * f * .5) / (gx * f)), int(y / (gy * f)))
            if cell in used or thick < .16 and s.rng.random() < .55 or zn == "sunblossom" and nm.startswith("blossom") and s.rng.random() < .62: continue
            if big and zn == "mistveil" and (s.rng.random() < .55 or s.wet[min(s.h - 1, a + 8), b] or s.wet[max(0, a - 14), b]): continue      # the marsh is its pools
            if s.wayoff[a, b] < 4.5 or s.wayoff[max(0, int(y - t * .5 * f)), b] < 2.0 or s.wet[a, b] or s.town[a, b] < 1.0 or s.lair[a, b] < .95: continue
            if s.camp[a, b] < .88 and (s.camp[a, b] < .5 or s.rng.random() < .72): continue
            used[cell] = 1; l = lean[min(a // 8, d.shape[0] - 1), min(b // 8, d.shape[1] - 1)]; tone = float(np.clip(1.0 - l * .55 + s.rng.uniform(-.06, .06), .74, 1.20)); tone = round(tone * 12) / 12; hgt = t * (.62 if any(nm.startswith(q) for q in SMALL) else 1.28 if nm.startswith("poplar") else 1.0) * (1.0 + s.rng.integers(-2, 3) * .06)
            s.shine(nm, x, y - hgt * .6 * f, .55); s.put(x, y, brush.shot("%s@%d" % (m, s.rng.integers(4)), hgt * f, PAL[zn]["ink"], .95 * f, warm=max(0, tone - 1) * 1.6, dark=tone)); n += 1
        # the ground under a grove is deep
        q = np.asarray(Image.fromarray(d).resize((s.w, s.h), Image.BICUBIC, box=(0, 0, s.w / 8, s.h / 8)), f32); q = np.roll(np.roll(q, int(4 * f), 0), int(4 * f), 1); dark = ss(.22, .62, q + s.noise(24, 31, 2) * .12) * (s.wayoff > 3) * ~s.wet; s.under = dark; s.say("%d trees and stones" % n)

    def towns(s):
        """The houses of each town as they stand, larger than they are."""
        f = s.f; k = json.load(open(os.path.join(stamps.PL, "kit.json"), encoding="utf-8")); kit = k.get("kit", k); n = 0
        for h, q in HUBS.items():
            x0, y0 = s.on(q["x"], q["z"])
            if not (-80 < x0 < s.w + 80 and -80 < y0 < s.h + 80) or h == "aurenhal": continue
            grow, apart = 2.5 if s.zone is not None else 3.6, 1.34 if s.zone is not None else 1.9; done = []; T = [t for t in stamps.layout(h)["things"] if stamps.built(t, kit) and stamps.key(t) in brush.shots()]; size = lambda t: (kit[t["m"]]["box"][1][0] - kit[t["m"]]["box"][0][0]) * (kit[t["m"]]["box"][1][1]) * t.get("s", 1) ** 2
            for t in sorted(T, key=size, reverse=True):
                b = kit[t["m"]]["box"]; e = t.get("s", 1); wide = max(b[1][0] - b[0][0], b[1][2] - b[0][2]) * e; x, y = x0 + (t["x"] - q["x"]) * s.m * apart, y0 + (t["z"] - q["z"]) * s.m * apart; pw = np.clip(wide * s.m * grow, 9 * f, 74 * f)
                if any(abs(x - a) < (pw + w) * .40 and abs(y - b_) < (pw + w) * .30 for a, b_, w in done): continue
                if len(done) > (15 if s.zone is not None else 4) or pw < 10 * f: continue
                done.append((x, y, pw)); sh = brush.shots()[stamps.key(t)]; r = pw / (wide * sh["m"]); im = brush._raw.get(stamps.key(t)) or Image.open(os.path.join(brush.SHOTS, "%d.png" % sh["n"])); s.put(x, y + pw * .2, brush.shot(stamps.key(t), None, PAL[q["zone"]]["ink"], 1.2 * f, sat=1.2, wide=im.width * r)); n += 1
        s.say("%d houses" % n)

    def city(s):
        """Aurenhal from its one photograph, drawn out so that its plan lies true, its towers taller for it."""
        q = brush.shots().get("group/aurenhal")
        if not q or not -300 < s.on(0, 0)[0] < s.w + 300 or not -300 < s.on(0, 0)[1] < s.h + 300: return
        r = Image.open(os.path.join(brush.SHOTS, "%d.png" % q["n"])).convert("RGBA"); fx = s.m / q["m"]; fy = fx / np.sin(np.radians(stamps.CITY_PITCH)); a = np.asarray(r, f32); a = np.dstack([a[..., :3] * (a[..., 3:] / 255), a[..., 3]]); w, h = int(r.width * fx), int(r.height * fy)
        a = np.dstack([np.asarray(Image.fromarray(a[..., i]).resize((w, h), Image.LANCZOS)) for i in range(4)]); t = brush.shots().get("group/aurenhal_things")
        if t:                                                                      # the shadows of all that stands there, to the lower right
            b = Image.open(os.path.join(brush.SHOTS, "%d.png" % t["n"])).getchannel("A"); gx, gy = s.m / t["m"], s.m / t["m"] / np.sin(np.radians(stamps.CITY_PITCH)); b = b.resize((int(b.width * gx), int(b.height * gy)), Image.BOX); m = Image.new("L", (w, h), 0); m.paste(b, (int(q["foot"][0] * fx - t["foot"][0] * gx), int(q["foot"][1] * fy - t["foot"][1] * gy))); m = np.asarray(m, f32) / 255; o = np.zeros_like(m)
            for k in range(1, 6): d = max(1, int(round(k * 1.0 * s.m))); o = np.maximum(o, np.roll(np.roll(m, int(d * .55), 0), d, 1))
            o = blur(o * (1 - m), 1.2 * s.f, 1.0)[..., None]; a[..., :3] = mix(a[..., :3], A(92, 78, 128) * a[..., 3:] / 255, o * .50)
        c = a[..., :3] / np.maximum(a[..., 3:] / 255, .02); g = c.mean(-1, keepdims=True); c = (g + (c - g) * 1.12) * 1.04 + 4; im = Image.fromarray(np.clip(np.dstack([c, a[..., 3:]]), 0, 255).astype(np.uint8), "RGBA"); im, p = brush.inked(im, PAL["crownlands"]["ink"], 1.1 * s.f); x, y = s.on(0, 0); s.put(x, y, (im, q["foot"][0] * fx + p, q["foot"][1] * fy + p), z=-2)

    def flowers(s):
        """Meadows in bloom: dabs of colour where flowers grow."""
        a = np.asarray(Image.open(os.path.join(LAND, "grass.png")))[..., 3].astype(f32) / 255; a = s.lay(blur(np.pad(a, PAD), 5)); f = s.f; lay = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0)); q = ImageDraw.Draw(lay); n = s.noise(44, 81, 2)
        for x, y in s.rng.random((15000, 2)) * [s.w, s.h]:
            i, j = int(y), int(x); zn = ZONES[int(np.argmax([w[i, j] for w in s.ws]))]
            if zn not in BLOOM or a[i, j] + n[i, j] * .25 * 1.0 + n[i, j] * .55 < .42 + s.rng.random() * .40 or s.wayoff[i, j] < 3 or s.wet[i, j] or s.under[i, j] > .4: continue
            c = BLOOM[zn][int((n[i, j] * 2.2 + s.rng.normal() * .35 + 5) * 1.3) % len(BLOOM[zn])]; r = s.rng.uniform(.8, 1.7) * f; q.ellipse([x - r + .5 * f, y - r * .8 + .7 * f, x + r + .5 * f, y + r * .8 + .7 * f], fill=rgba(s.c["haze"][i, j], 90)); q.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=rgba(c, 235))
        s.over(lay)

    def shine(s, n, x, y, r):
        c = next((c for k, c in SHINE.items() if n.startswith(k)), None)
        if c: s.halo.append((x, y, r * (.7 if s.zone is None else 1), c))

    def marks(s):
        """The few great things one steers by."""
        f = s.f
        for key, x, z, high, zn in MARKS:
            x_, y = s.on(x, z)
            if s.zone is not None and zn != s.name and not (0 < x_ < s.w and 0 < y < s.h) or key not in brush.shots() or s.name == "aurenhal": continue
            if "castle" in key: [s.shine("castle", x_ + d * f, y - high * .45 * f, 2.6) for d in (-34, -12, 12, 34)]
            s.put(x_, y, brush.shot(key, high * f * (.72 if s.zone is None else 1), PAL[zn]["ink"], 1.35 * f, sat=1.15))

    def bridges(s):
        f = s.f
        for b in s.L["bridges"]:
            if b["kind"] == "ford": continue
            x, y = s.on(b["x"], b["z"]); l = max(b["half"] * 2 * s.m + 8 * f, 19 * f) * (.7 if s.zone is None else 1); w = 9.5 * f * (.7 if s.zone is None else 1); a = np.radians(b["yaw"]); ux, uy = np.sin(a), np.cos(a); vx, vy = uy, -ux; k = 4; r = int(l) + 8; im = Image.new("RGBA", (r * 2 * k, r * 2 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda p, q: ((r + ux * p + vx * q) * k, (r + uy * p + vy * q) * k); ink = PAL["crownlands"]["ink"]
            q = [P(-l / 2, -w / 2), P(l / 2, -w / 2), P(l / 2, w / 2), P(-l / 2, w / 2)]; d.polygon([(a_ + 2 * f * k, b_ + 3 * f * k) for a_, b_ in q], fill=(30, 40, 80, 90)); d.polygon(q, fill=(236, 214, 178, 255))
            for i in np.arange(-l / 2 + 2.6 * f, l / 2, 2.9 * f): d.line([P(i, -w / 2), P(i, w / 2)], fill=rgba(ink, 110), width=int(.7 * f * k))
            for e in (-w / 2, w / 2): d.line([P(-l / 2 - 1.5 * f, e), P(l / 2 + 1.5 * f, e)], fill=rgba(ink), width=int(1.9 * f * k)); d.line([P(-l / 2, e), P(l / 2, e)], fill=(255, 246, 222, 255), width=int(.8 * f * k))
            s.put(x, y, (im.resize((r * 2, r * 2), Image.LANCZOS), r, r), z=-1)

    # ------------------------------------------------------------ all together
    def paper(s, tint):
        n = s.noise(260, 51, 4); g = s.noise(3, 52); c = A(*tint) * (1 + n * .045 + g * .016 + s.brush * .012)[..., None]; e = np.minimum(np.minimum(s.x - s.box[0], s.box[2] - s.x), np.minimum(s.z - s.box[1], s.box[3] - s.z)) * s.m / s.f + s.noise(90, 53, 3) * 16; return mix(c, A(176, 138, 104), (ss(64, -10, e) * .30)[..., None])

    def fade(s):
        """1 where the page is painted, 0 where it is paper: the neighbours go within some 80 m."""
        L = s.L; n = s.noise(70, 61, 3) * 22 + s.noise(16, 62, 2) * 7 + s.brush * 6
        if s.name == "aurenhal": r = np.hypot(s.x, s.z); return ss(352, 318, r + n * .4)
        sea = L["sea"].astype(f32); sea = mix(blur(sea, 10), blur(sea, 70), ss(-30, 20, L["out"]))      # past the world's edge no hard line between sea and paper
        if s.zone is None: return np.maximum(ss(44, 4, s.lay(L["out"]) + n + 14), s.lay(ss(.4, .6, sea)) * s.rimmed(n) * ss(60, 0, s.lay(L["west"]) + n))
        near = L["zone"] == s.zone; far = blur(away(near, 260), 6); o = s.lay(far); out = s.lay(L["out"]); a = ss(74, 8, o + n); land = 1 - s.lay(ss(.4, .6, sea)); a = a * (1 - land * (1 - ss(26, 2, out + n * .5))); own_sea = s.lay(ss(.4, .6, sea)); return np.clip(a, 0, 1) * mix(1.0, s.rimmed(n), own_sea * ss(4, 40, out + o)) * ss(60, 0, s.lay(L["west"]) + n * own_sea)

    def clouds(s, a, tint):
        """A few banks of cloud where the painted land ends, larger ones to the front; none over a way."""
        f = s.f; o = []; used = []; far = s.off(a > .5, 60)
        for x, y in s.rng.random((4000, 2)) * [s.w, s.h]:
            i, j = int(y), int(x); w = s.rng.uniform(80, 190) * (.8 if s.zone is None else 1)
            if not 6 < far[i, j] < 40 or s.sea[i, j] or s.wayoff[i, j] < w * .62 or any((x - q) ** 2 + ((y - r) * 1.5) ** 2 < ((w + v) * .95 * f) ** 2 for q, r, v in used) or x < w * .5 * f or x > s.w - w * .5 * f: continue
            used.append((x, y, w)); h = s.pal["haze"] if s.zone is not None else (110, 110, 160); o.append((x, y + w * .12 * f, brush.cloud(w * f, s.rng, toward(tint, (255, 255, 255), .82), toward(tint, h, .26), toward(h, tint, .25), 240)))
        return sorted(o, key=lambda q: q[1])

    def rimmed(s, n):
        e = np.minimum(np.minimum(s.x - s.box[0], s.box[2] - s.x), np.minimum(s.z - s.box[1], s.box[3] - s.z)) * s.m / s.f; return ss(10, 58, e + n)

    def glow(s):
        """What shines by itself: the edges of Evernight's chasms, the veins and pools of the woods."""
        g = s.lay(blur(s.L["g"][..., 7], 3)); f = s.f
        for z, col, a in (("moonwhisper", (120, 255, 226), .8), ("mistveil", (170, 255, 150), .5)):
            m = g * s.ws[ZI[z]] * ~s.sea
            if m.max() < .1: continue
            q = np.clip(s.soft(ss(.18, .6, m), 1.2) * .55 + s.soft(ss(.18, .6, m), 9) * 1.1, 0, 1)[..., None] * a; s.img = s.img + (255 - s.img) * q * (A(*col) / 255)

    def light(s, a=1.0):
        """Pools of light round what shines: trees and crystals of the night, the castle's windows."""
        if not s.halo: return
        q = 4; o = np.zeros((s.h // q + 1, s.w // q + 1, 3), f32)
        for x, y, r, c in s.halo:
            i, j = int(y / q), int(x / q)
            if 0 <= i < o.shape[0] and 0 <= j < o.shape[1]: o[i, j] += np.array(c, f32) / 255 * r
        o = np.dstack([blur(o[..., k], 6 * s.f / q, 1.0) * .8 + blur(o[..., k], 17 * s.f / q, 1.0) * 2.4 for k in range(3)]); o = np.dstack([np.asarray(Image.fromarray(o[..., k]).resize((s.w, s.h), Image.BICUBIC, box=(0, 0, s.w / q, s.h / q))) for k in range(3)]) * (6 * s.f / q) ** 2 * .16 * a; return np.clip(o, 0, .85)

    def done(s):
        a = s.fade(); tint = s.pal["paper"] if s.name != "world" else (246, 232, 204); paper = s.paper(tint); pale = mix(s.img, s.img * .45 + 255 * .55, (ss(.95, .35, a) * .8)[..., None]); base = mix(paper, pale, a[..., None]); s.fades = a; im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        shade = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for z, x, y, (st, fx, fy) in sorted(s.signs, key=lambda q: q[0]):
            i, j = int(np.clip(x, 0, s.w - 1)), int(np.clip(y, 0, s.h - 1)); v = a[j, i] if 0 <= x < s.w and 0 <= y < s.h else 0
            if v < .34: continue
            if z >= 0 and st.width < 260 * s.f: w = st.width * .5; e = Image.new("L", (int(w * 1.9) + 4, int(w * .7) + 4), 0); ImageDraw.Draw(e).ellipse([2, 2, e.width - 3, e.height - 3], fill=int(70 * ss(.72, 1.0, float(v)))); im.paste(rgba(s.c["haze"][j, i]), (int(x - w * .72), int(y - w * .30)), e.filter(ImageFilter.GaussianBlur(max(1, 1.6 * s.f))))
            if v < .97: st = st.copy(); st.putalpha(st.getchannel("A").point(lambda q: int(q * float(ss(.34, .85, v)))))
            p, q = int(round(x - fx)), int(round(y - fy)); cx, cy = max(0, -p), max(0, -q)
            if cx < st.width and cy < st.height and p < s.w and q < s.h: im.alpha_composite(st, (max(0, p), max(0, q)), (cx, cy))
        o = s.light(.42); q = np.asarray(im.convert("RGB"), f32); w = s.ws[ZI["mistveil"]]
        if o is not None: q = q + (255 - q) * o * a[..., None]
        if w.max() > .1: n = s.noise(210, 72, 3) + s.noise(60, 73, 2) * .4 + s.brush * .12; q = mix(q, A(232, 236, 196), (ss(.10, .75, n) * w * a * .42 * ~s.sea)[..., None])      # the marsh under its mist
        im = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        for x, y, (st, fx, fy) in s.clouds(a, tint): im.alpha_composite(st, (max(0, int(x - fx)), max(0, int(y - fy))), (max(0, -int(x - fx)), max(0, -int(y - fy))))
        c = np.asarray(im.convert("RGB"), f32); g = s.noise(2.6, 71); c = c * (1 + g * .022)[..., None]; q = ((s.x - s.box[0]) / (s.box[2] - s.box[0]) + (s.z - s.box[1]) / (s.box[3] - s.box[1]))[..., None]; c = c * (1.035 - .06 * q) + A(5, 3, -3) * (1 - q); s.pic = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB"); s.say("done")

    def paint(s):
        s.ground(); s.places(); s.water(); s.crags(); s.ways(); s.rifts(); s.mountains(); s.dunes(); s.woods(); s.img = mix(s.img, s.c["haze"], (s.under * .38)[..., None]); s.glow(); o = s.light(); s.img = s.img if o is None else s.img + (255 - s.img) * o; s.flowers(); s.city(); s.towns(); s.marks(); s.bridges(); s.done(); return s.pic


# the great things: photograph, metres, height in points, zone
MARKS = [("one/windmill", 15, 1017, 52, "sunblossom"), ("group/evernight_castle", 0, -1240, 128, "evernight"), ("group/castle_rime", -1170, -1160, 104, "frostfang"), ("group/necropolis", 1172, -215, 84, "goldsands"), ("group/abbey", 210, -805, 46, "evernight"), ("group/giants", -1268, -765, 40, "frostfang"),
         ("group/pirates", 1098, -1196, 60, "stormcoast"), ("one/lighthouse", 888, -785, 66, "stormcoast"), ("group/lighthouse", 888, -785, 66, "stormcoast"), ("one/galleon", 1300, -1470, 58, "stormcoast"), ("one/ship", 640, -1300, 44, "stormcoast"), ("one/storm_nest", -1311, -160, 26, "dragonspine")]


def smooth(p, n=3):
    """A way's corners rounded, as a pen draws it."""
    p = np.array(p, float)
    for _ in range(n): q = p.copy(); q[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4; p = q
    return [tuple(q) for q in p]


def carry(f):
    """How the engine keeps a page: lossy, so that the package stays small, and with smaller copies of itself, for a screen where it is drawn at half its size. Written once; the engine fills in the rest."""
    f += ".import"; t = open(f, encoding="utf-8").read() if os.path.exists(f) else '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\n'
    for k, v in (("compress/mode", "1"), ("compress/lossy_quality", "0.86"), ("mipmaps/generate", "true"), ("detect_3d/compress_to", "0")): t = re.sub(r"(?m)^%s=.*$" % k, "%s=%s" % (k, v), t) if re.search(r"(?m)^%s=" % k, t) else t.rstrip("\n") + "\n%s=%s\n" % (k, v)
    open(f, "w", encoding="utf-8", newline="\n").write(t)


def main():
    say = [a for a in sys.argv[1:] if a not in ("quick",)]; quick = "quick" in sys.argv; L = world(); os.makedirs(OUT, exist_ok=True)
    for n in say or list(BOX):
        im = Page(n, L, 1 if quick else 2).paint(); im.save(os.path.join(OUT, n + ".png"))
        if not quick: f = os.path.join(TO, n + ".webp"); im.save(f, quality=84, method=6); carry(f); print("%-11s %d kB" % (n, os.path.getsize(f) // 1024))


if __name__ == "__main__": main()
