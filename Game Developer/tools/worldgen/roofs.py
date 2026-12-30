"""The ten hubs on the map as they stand: every house a roof, walls, decks, water, trees, from game/world/places/<hub>.json (tools/places/ writes them). So the small map shows the streets one walks in.   Owner: Ross.
python tools/worldgen/roofs.py C:/folder      a picture of each hub alone, for our own eyes"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from nz import *
from plan import *

PL = os.path.join(os.path.dirname(LAND), "places")
K = 6                                                                         # drawn so many times too large, then drawn together
ROOF = dict(hearthglade=(226, 196, 140), millbrook=(232, 126, 128), lanternroot=(196, 84, 150), anvilrest=(120, 104, 160), aurenhal=(62, 168, 176), saffra=(70, 172, 198), stiltmere=(112, 128, 84), emberhall=(206, 128, 82), gullsrest=(72, 112, 168), lastlight=(134, 112, 208))
ROUND = ("tower", "spire", "minaret", "lighthouse", "mushroom", "dome_house", "roothouse", "pavilion", "treehouse", "glasshouse", "temple", "tent", "windmill", "bower", "shrine")
HOUSE = ROUND + ("house", "cottage", "inn", "hall", "barn", "smithy", "stables", "palace", "hut", "forge", "bazaar", "gate")
WALL = ("terrace_wall", "/wall", "hold_wall", "palisade", "barricade")
FLAT = ("deck", "walkway", "quay", "jetty", "bridge", "stairs", "platform", "pier")
WET = ("fountain", "canal", "basin")
TREE = ("blossom", "plane", "oak", "appletree", "pine", "fir", "palm", "willow", "elder", "moontree", "moonwood", "windpine", "cypress")
NOT = ("windmill_sails", "sails", "inner", "sign", "lamp")


def kind(m):
    n = m.split("/")[-1]
    if any(q in m for q in NOT): return None
    if m.startswith("nature/"): return "tree" if any(q in n for q in TREE) else None
    if not m.startswith("town/"): return None
    if n.startswith(("stall", "booth")): return "stall"
    for k, l in (("wall", WALL), ("wet", WET), ("flat", FLAT)):
        if any(q in m for q in l) and "wall_tower" not in n and "wall_foot" not in n: return k
    return "house" if any(q in n for q in HOUSE) else None


def draw(im, f_):
    """Into the picture im, f_ of whose points make a metre."""
    kit = json.load(open(os.path.join(PL, "kit.json"), encoding="utf-8")); kit = kit.get("kit", kit)
    for hub in HUBS:
        d = json.load(open(os.path.join(PL, hub + ".json"), encoding="utf-8")); r = float(d["r"]) + 45; cx, cz = spot(hub); x0 = int((cx - r + HALF) * f_); z0 = int((cz - r + HALF) * f_); n = int(2 * r * f_)
        t = Image.new("RGBA", (n * K, n * K), (0, 0, 0, 0)); p = ImageDraw.Draw(t); s = f_ * K; base = np.array(ROOF[hub], float)
        P = lambda x, z: ((x + HALF) * s - x0 * K, (z + HALF) * s - z0 * K)
        col = lambda c, a=255: tuple(int(q) for q in np.clip(c, 0, 255)) + (a,)
        todo = {k: [] for k in ("flat", "wet", "wall", "tree", "stall", "house")}
        for q in d["things"]:
            k = kind(q["m"]); b = kit.get(q["m"], {}).get("box")
            if k and b: todo[k].append((q, b))
        for k in todo:
            for q, b in sorted(todo[k], key=lambda w: float(w[0].get("Y", 0)) + w[1][1][1]):
                e = q.get("s", 1.0); sx = float(q.get("sx", e)); sz = float(q.get("sz", e)); a = float(q.get("yaw", 0)); c, w = np.cos(a), np.sin(a)
                T = lambda x, z, dx=0, dz=0: P(q["x"] + x * c + z * w + dx, q["z"] - x * w + z * c + dz)
                X0, X1, Z0, Z1 = b[0][0] * sx, b[1][0] * sx, b[0][2] * sz, b[1][2] * sz; g = .06 if k == "house" else 0      # the eaves
                X0, X1, Z0, Z1 = X0 + (X1 - X0) * g, X1 - (X1 - X0) * g, Z0 + (Z1 - Z0) * g, Z1 - (Z1 - Z0) * g; box = lambda dx=0, dz=0: [T(X0, Z0, dx, dz), T(X1, Z0, dx, dz), T(X1, Z1, dx, dz), T(X0, Z1, dx, dz)]
                m = T((X0 + X1) / 2, (Z0 + Z1) / 2); R = min(X1 - X0, Z1 - Z0) / 2 * s; n_ = q["m"].split("/")[-1]; ring = lambda c_, o, rr: p.ellipse([m[0] + o - rr, m[1] + o - rr, m[0] + o + rr, m[1] + o + rr], fill=c_)
                if k == "flat": p.polygon(box(), fill=(214, 184, 142, 255), outline=(126, 88, 74, 255), width=max(1, K // 3))
                elif k == "wet": p.polygon(box(), fill=(92, 190, 220, 255)) if "canal" in n_ else ring((92, 190, 220, 255), 0, R)
                elif k == "wall": zm = (Z0 + Z1) / 2; p.line([T(X0, zm), T(X1, zm)], fill=(134, 104, 128, 255), width=int(1.7 * s))
                elif k == "tree": g_ = {"blossom": (240, 158, 190), "plane": (96, 160, 92), "oak": (96, 164, 74), "apple": (120, 176, 78)}; c_ = np.array(next((v for i, v in g_.items() if i in n_), (70, 128, 112)), float); ring((50, 36, 80, 90), 1.2 * s, R * .62); ring(col(c_ * .78), 0, R * .66); ring(col(c_ * 1.06), -.12 * R, R * .48)
                elif k == "stall": p.polygon(box(), fill=(255, 208, 92, 255), outline=(120, 72, 60, 255), width=max(1, K // 3))
                else:
                    ink = (70, 46, 84, 255); lit = col(base * 1.16 + 14); dark = col(base * .70 + np.array([18, 8, 34])); sh = 1.6
                    if any(i in n_ for i in ROUND): ring((44, 30, 70, 110), sh * s, R); ring(ink, 0, R); ring(dark, 0, R - 1.1 * K / 2); ring(col(base), -.10 * R, R * .72); ring(lit, -.24 * R, R * .38)
                    else:
                        p.polygon(box(sh, sh), fill=(44, 30, 70, 110)); long = X1 - X0 >= Z1 - Z0; xm, zm = (X0 + X1) / 2, (Z0 + Z1) / 2
                        A = [T(X0, Z0), T(X1, Z0), T(X1, zm), T(X0, zm)] if long else [T(X0, Z0), T(xm, Z0), T(xm, Z1), T(X0, Z1)]; B = [T(X0, zm), T(X1, zm), T(X1, Z1), T(X0, Z1)] if long else [T(xm, Z0), T(X1, Z0), T(X1, Z1), T(xm, Z1)]
                        up = lambda l: sum(i[0] + i[1] for i in l); (A, B) = (A, B) if up(A) < up(B) else (B, A); p.polygon(A, fill=lit); p.polygon(B, fill=dark); p.polygon(box(), outline=ink, width=max(1, K // 2))
        t = t.resize((n, n), Image.BOX); im.alpha_composite(t, (max(0, x0), max(0, z0)))
    return im


if __name__ == "__main__":
    f_ = 2048 / SIZE; im = draw(Image.open(os.path.join(LAND, "map.png")).convert("RGBA"), f_)
    for h in HUBS: x, z = spot(h); c = [int((v + HALF) * f_) for v in (x, z)]; im.crop((c[0] - 130, c[1] - 130, c[0] + 130, c[1] + 130)).resize((780, 780), Image.LANCZOS).convert("RGB").save(os.path.join(sys.argv[1], h + ".png"))
