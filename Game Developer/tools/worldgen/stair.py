"""The Dawn Stair (Robin's additions, 6): one mesa of the Golden Sands that rises over all the others, with a way that winds round it to its level top. Made by itself after the rest of the land, so nothing else shifts.
bake.py calls it. What the whole bake would change elsewhere stays out by taking only its circle (`mine`) into the game:      python tools/worldgen/stair.py [dry]      (after `bake.py keep`; the marsh, the paint and the map are drawn anew
from out/L.pkl, and of them only what lies within the circle goes into game/world/land). Owner: Ross."""
import json, os, sys
import numpy as np
from nz import *
from plan import *

AT = (828.0, -384.0)        # its middle
TOP, FOOT = 98.0, 35.0      # how high
FLAT = 12.6                 # the level top, half across
TURNS = 2.25                # from the south foot by west, north and east to the western rim: one comes out facing the dawn
GAP = 15.0                  # metres from one round to the next
WIDE = 6.4                  # the way, with its edge
WALL = 4.2                  # rise over run: nobody climbs it (hero.gd STEEP 1.35)
REST = 9.0                  # a level piece in the east, on each round, to stand and look
OLD = (821.0, -391.0, 36.0) # the small mesa that stood there
FROM = [(957.5, -358.0), (934.0, -353.0), (902.0, -345.5), (868.0, -339.5)]      # the trail to it, from the road to Gullsrest
CHEST = (833.5, -391.5)     # on top, beside the way to the middle and out of the view to the east
ALL = 74.0                  # nothing further from its middle is touched, but for the trail


def wob(b): return 1 + .040 * np.sin(2 * np.pi * (2 * b) + .7) + .026 * np.sin(2 * np.pi * (3 * b) + 2.1) + .014 * np.sin(2 * np.pi * (5 * b) + 4.0)      # no lathe turned it


def rho(u): return FLAT + 1.5 + GAP * np.maximum(u, 0)


def line(every=3.0):
    """The way from its foot to the top: x, z, height, turns left; a point each `every` metres."""
    u = np.linspace(TURNS + .06, 0, 6000); b = .75 - u; r = rho(u) * wob(b); a = 2 * np.pi * b
    x = AT[0] + np.sin(a) * r; z = AT[1] - np.cos(a) * r; s = length(np.column_stack([x, z])); g = np.ones(len(s))
    for t in (.5, 1.5): k = np.argmin(np.abs(u - t)); g[np.abs(s - s[k]) < REST / 2] = .05
    y = np.concatenate([[0], np.cumsum((g[1:] + g[:-1]) / 2 * np.diff(s))]); y = FOOT + (TOP - FOOT) * y / y[-1]
    if not every: return u[::-1], y[::-1]
    q = np.arange(0, s[-1], every); return np.column_stack([np.interp(q, s, v) for v in (x, z, y, u)])


def heights(x, z, base):
    """The mesa over the ground `base`: the highest of its rounds, each a level way that ends in a wall."""
    dx, dz = x - AT[0], z - AT[1]; r = np.hypot(dx, dz); b = np.arctan2(dx, -dz) / (2 * np.pi); w = wob(b); q = r / w; U, Y = line(0)
    wall = WALL + noise(x, z, 17, 611) * .55 + noise(x, z, 7, 612) * .25; h = np.maximum(base, TOP - wall * np.maximum(q - FLAT, 0))
    for k in (-1, 0, 1, 2):
        u = (.75 - b) % 1 + k                                   # turns left to the top; -1: what lies just past the end, where the way's edge runs back into the top's
        out = rho(u) + WIDE / 2 if k >= 0 else FLAT + (1.5 + WIDE / 2) * ss(-.13, 0, u); on = (u > -.13) & (u < U[-1])
        y = np.interp(np.maximum(u, 0), U, Y) + .05 * np.clip(q - out + WIDE, 0, WIDE) * (k >= 0) - wall * np.maximum(q - out, 0); h = np.where(on, np.maximum(h, y), h)
    return h


def raise_(h):
    """The land with the mesa in it."""
    i0, i1 = int((AT[0] - 90 + HALF) / STEP), int((AT[0] + 90 + HALF) / STEP); j0, j1 = int((AT[1] - 90 + HALF) / STEP), int((AT[1] + 90 + HALF) / STEP); s = (slice(j0, j1), slice(i0, i1)); a = h[s].astype(float).copy(); x, z = X[s].astype(float), Z[s].astype(float)
    was = np.hypot(x - OLD[0], z - OLD[1]) < OLD[2]; a[was] = a[~was & (np.hypot(x - OLD[0], z - OLD[1]) < OLD[2] + 5)].mean()
    for _ in range(3000): p = np.pad(a, 1, mode="edge"); a = np.where(was, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4, a)
    a = np.where(was, a + noise(x, z, 30, 613) * 1.2 * ss(OLD[2], OLD[2] - 12, np.hypot(x - OLD[0], z - OLD[1])), a); n = 4; t = np.zeros_like(a)
    o = (np.arange(n) + .5) / n * STEP - STEP / 2
    for ox in o:
        for oz in o: t += heights(x + ox, z + oz, a)      # its edges cut across the grid: the mean of sixteen looks, or they come out as teeth
    t /= n * n; k = ss(72, 62, np.hypot(x - AT[0], z - AT[1])); out = h.copy(); out[s] = h[s] + (t - h[s]) * np.maximum(k, was); d = np.hypot(x - AT[0], z - AT[1])
    out[s] = np.where(d < FLAT * .985 - 1, TOP, out[s]); return (np.round(out * 128) / 128).astype(f32)


def build(L, say=print):
    """After land.build: the ground, the trail, and what the plants and the paint ask of it."""
    L.h = raise_(L.h); w = line(); w = np.vstack([curve(FROM + [tuple(w[0, :2])], 3.0)[:-1], w[:, :2]]); d = near_line([w], 60, 0)[0]; r = np.hypot(X - AT[0], Z - AT[1])
    L.trails.append(dict(name="dawn_stair", wide=WIDE - 1.4, p=np.column_stack([w, look(L.h, w[:, 0], w[:, 1])]))); L.dt = np.minimum(L.dt, np.where(r < 60, np.maximum(d - .9, 0), d)).astype(f32)
    L.bare = np.maximum(L.bare, ss(56, 50, r) * (L.h > FOOT + 1.5)).astype(f32); L.pave = np.maximum(L.pave, ss(FLAT + 1, FLAT - 1.5, r)).astype(f32)
    say("  the Dawn Stair: %.0f m of way, %.1f m up, its top %.1f" % (length(w)[-1], TOP - FOOT, float(at(L.h, *AT))))


def mine(more=0): return (np.hypot(X - AT[0], Z - AT[1]) < ALL + more) | (near_line([curve(FROM, 3.0)], 30, 0)[0] < 7 + more)


def main():
    """Only its own circle and its trail are taken over; every other point, plant and place of the game's land stays as it is."""
    import pickle, bake
    from PIL import Image
    out = os.path.join(HERE, "out"); new = os.path.join(out, "stair"); os.makedirs(new, exist_ok=True); L = pickle.load(open(os.path.join(out, "L.pkl"), "rb")); quiet = lambda *_: None; import marsh, paint
    marsh.wet(L, quiet); paint.paint(L, quiet); bake.LAND = new; bake.write(L); m = mine(); p = lambda f, n: os.path.join(f, n); to = LAND if "dry" not in sys.argv else p(out, "stair_dry"); os.makedirs(to, exist_ok=True)
    old = np.fromfile(p(LAND, "height.bin"), "<f4").reshape(N, N); had = float(at(old, *AT)) > TOP - 1; h = old if had else raise_(old)      # by itself, on the ground that lies there now
    print("heights: %d points, up to %.1f m; as in the bake to %.3f m" % ((h != old).sum(), np.abs(h - old).max(), np.abs(h - L.h)[m].max())); h.astype("<f4").tofile(p(to, "height.bin"))
    for n in ("ground.png", "ground2.png", "tint.png", "grass.png"):
        im = Image.open(p(LAND, n)); a = np.array(im); b = np.array(Image.open(p(new, n))); k = m & (a != b).any(-1); a[k] = b[k]; print("%-12s %5d points" % (n, k.sum())); Image.fromarray(a).save(p(to, n), compress_level=9)
    # what grows: out with what stood there, in with what the bake sowed there
    D, B = json.load(open(p(LAND, "plants.json"))), np.fromfile(p(LAND, "plants.bin"), "<f4").reshape(-1, 6); E, C = json.load(open(p(new, "plants.json"))), np.fromfile(p(new, "plants.bin"), "<f4").reshape(-1, 6); L.plants = {}; gone = come = 0
    for id_ in sorted(set(D["models"]) | set(E["models"])):
        def those(d, b): q = d["models"].get(id_); return (np.vstack([b[i:i + c] for i, c in q["blocks"].values()]), q) if q else (np.zeros((0, 6), f32), None)
        (a, k), (b, k2) = those(D, B), those(E, C); u = at(m, a[:, 0], a[:, 2]); v = at(m, b[:, 0], b[:, 2]); gone += u.sum(); come += v.sum(); a = np.vstack([a[~u], b[v]])
        if len(a): L.plants[id_] = (a, k or k2)
    plants_ = __import__("plants"); plants_.write(L, to); print("plants: %d out, %d in, %d in all" % (gone, come, sum(len(a) for a, _ in L.plants.values())))
    # the trail and the places on it, at the end of their lists: who counts by their order counts on as before
    R = json.load(open(p(LAND, "roads.json"))); r = [q for q in json.load(open(p(new, "roads.json")))["roads"] if q["id"] == "dawn_stair"]; R["roads"] = [q for q in R["roads"] if q["id"] != "dawn_stair"] + r; json.dump(R, open(p(to, "roads.json"), "w", newline="\n"), separators=(",", ":"))
    S = json.load(open(p(LAND, "spots.json")))["spots"]; r = [q for q in L.spots if q["kind"] == "sunken" or q["id"] == "chest_goldsands_7"]; S = [q for q in S if q["id"] not in {k["id"] for k in r}] + r; open(p(to, "spots.json"), "w", newline="\n").write('{"_":"tools/worldgen/README.md","spots":[\n' + ",\n".join(json.dumps(q, separators=(",", ":")) for q in S) + "\n]}\n")
    # the map: inside the circle and along the trail
    import picture; near_ = {k: (a[np.hypot(a[:, 0] - AT[0], a[:, 2] - AT[1]) > ALL + 30], q) for k, (a, q) in L.plants.items()}; L.plants = near_; picture.draw(L, p(new, "map.png"), quiet)      # no palm half in and half out
    o = Image.open(p(LAND, "map.png")); O = np.array(o); was = np.array(o.convert("RGB")).astype(f32); n = np.array(Image.open(p(new, "map.png")).convert("RGB")).astype(f32); ax = (np.arange(O.shape[0]) + .5) * SIZE / O.shape[0] - HALF; x, z = np.meshgrid(ax, ax)
    r = np.hypot(x - AT[0], z - AT[1]); k = np.maximum(ss(ALL + 8, 54, r), ss(7, 4, look(near_line([curve(FROM, 3.0)], 30, 0)[0], x, z)))[..., None]; k = k * (r < ALL + 60)[..., None]; k = np.where(np.abs(was - n).max(-1, keepdims=True) < 5, 0, k); k[(r > 54) & (was[..., 1] > was[..., 0] + 12)] = 0      # soft at its edge, never over a tree
    c = Image.fromarray(np.clip(was + (n - was) * k, 0, 255).astype(np.uint8)).quantize(palette=o, dither=Image.Dither.NONE); k = k[..., 0] > .02; O[k] = np.array(c)[k]
    q = Image.fromarray(O, "P"); q.putpalette(o.getpalette()); q.save(p(to, "map.png"), optimize=True); print("map.png      %5d points" % k.sum())


if __name__ == "__main__": main()
