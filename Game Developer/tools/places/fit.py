"""Do Percy, AD's models fit the solids everything was laid out with?      python tools/places/fit.py C:/sheet.png [word] [folder of his models]
Each model from above, light where it is high; what stands in a walker's way (0.4 to 1.7 m) dark red, my solids of that height blue, floors green. Front is down. Prints how much of each does not agree."""
import json, math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.normpath(os.path.join(HERE, "..", "..", "game")); K = json.load(open(GAME + "/world/places/kit.json"))
from compare import quat
KIND = {5120: ("i1", 1), 5121: ("u1", 1), 5122: ("<i2", 2), 5123: ("<u2", 2), 5125: ("<u4", 4), 5126: ("<f4", 4)}; WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def tris(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; out = []
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t, s = KIND[a["componentType"]]; w = WIDE[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); st = v.get("byteStride", s * w)
        r = np.ndarray((a["count"], w), t, B, o, (st, s)).astype(float) if a["count"] else np.zeros((0, w))
        return r / np.iinfo(np.dtype(t)).max if a.get("normalized") else r
    def go(i, T):
        q = j["nodes"][i]; M = np.eye(4)
        if "matrix" in q: M = np.array(q["matrix"], float).reshape(4, 4).T
        else: M[:3, :3] = quat(q.get("rotation", [0, 0, 0, 1])) * np.array(q.get("scale", [1, 1, 1])); M[:3, 3] = q.get("translation", [0, 0, 0])
        T = T @ M
        if "mesh" in q:
            for p in j["meshes"][q["mesh"]]["primitives"]: V = acc(p["attributes"]["POSITION"]) @ T[:3, :3].T + T[:3, 3]; I = acc(p["indices"]).astype(int).ravel() if "indices" in p else np.arange(len(V)); out.append(V[I].reshape(-1, 3, 3))
        for c in q.get("children", []): go(c, T)
    for i in j["scenes"][j.get("scene", 0)]["nodes"]: go(i, np.eye(4))
    return np.concatenate(out)


def points(t, step=.08):
    a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; n = np.clip((a / step ** 2).astype(int) + 2, 2, 60000); i = np.repeat(np.arange(len(t)), n); g = np.random.default_rng(1); u, v = g.random((2, len(i))); f = u + v > 1; u[f] = 1 - u[f]; v[f] = 1 - v[f]
    return t[i, 0] + (t[i, 1] - t[i, 0]) * u[:, None] + (t[i, 2] - t[i, 0]) * v[:, None]


def turned(P, fit):
    if not fit: return P
    a = math.radians(fit[0]); c, s = math.cos(a), math.sin(a); q = P * fit[4] * np.array([1, 1, fit[5] if len(fit) > 5 else 1]); return np.stack([q[:, 0] * c + q[:, 2] * s + fit[1], q[:, 1] + fit[2], -q[:, 0] * s + q[:, 2] * c + fit[3]], 1)


def raster(solids, X, Z):
    lo, hi = np.full(X.shape, 99.), np.full(X.shape, -99.)
    for q in solids:
        if q[0] == "r": m = np.hypot(X - q[1], Z - q[2]) < q[3]; a, b = q[4], q[5]
        else:
            w = math.radians(q[3]); dx, dz = X - q[1], Z - q[2]; u = dx * math.cos(w) - dz * math.sin(w); v = dx * math.sin(w) + dz * math.cos(w); m = (abs(u) < q[4]) & (abs(v) < q[5]); a, b = min(q[6], q[7]), max(q[6], q[7])
            if q[0] == "s": a -= .4
        yield m, a, b


def filled(h):
    o = np.zeros((h.shape[0] + 2,) * 2, bool); o[0] = o[-1] = o[:, 0] = o[:, -1] = True; free = np.ones_like(o); free[1:-1, 1:-1] = ~h
    while True:
        w = o.copy(); w[1:] |= o[:-1]; w[:-1] |= o[1:]; w[:, 1:] |= o[:, :-1]; w[:, :-1] |= o[:, 1:]; w &= free
        if (w == o).all(): return ~o[1:-1, 1:-1]
        o = w


def one(m, f, px=300):
    his = K[m].get("his", {}); P = turned(points(tris(f)), his.get("fit")); b = np.array(K[m]["box"]); r = max(abs(b[:, [0, 2]]).max(), np.quantile(abs(P[:, [0, 2]]), .999)) * 1.08; n = 150; st = 2 * r / n; i = np.clip(((P[:, [0, 2]] + r) / st).astype(int), 0, n - 1)
    top = np.full((n, n), P[:, 1].min()); np.maximum.at(top, (i[:, 1], i[:, 0]), P[:, 1]); w = (P[:, 1] > .4) & (P[:, 1] < 1.7); see = np.zeros((n, n), int); np.add.at(see, (i[w, 1], i[w, 0]), 1); see = see > 0
    c = -r + (np.arange(n) + .5) * st; X, Z = np.meshgrid(c, c); mine = np.zeros((n, n), bool); floor = np.zeros((n, n), bool)
    for q, a, h in raster(his.get("solids", K[m].get("solids", [])), X, Z): mine |= q & (a < 1.6) & (h > .5); floor |= q & ((h <= .5) | (a >= 1.6))
    g = 70 + 110 * (top - top.min()) / max(np.ptp(top), .1); im = np.stack([g, g, g], 2); im[floor] = im[floor] * .7 + np.array([30, 110, 40]) * .5; im[mine] = im[mine] * .5 + np.array([40, 90, 230]) * .5; im[see] = im[see] * .35 + np.array([230, 30, 30]) * .65
    bare = (see & ~mine).sum() * st * st; air = 0.
    if mine.any():
        air = (mine & ~filled(see)).sum() * st * st
    p = Image.fromarray(im.clip(0, 255).astype("uint8")).resize((px, px), 0); d = ImageDraw.Draw(p); d.text((3, 2), m.split("/", 1)[1], fill="#fff"); d.text((3, px - 13), "%.1f m wide   seen, not solid %.1f   solid, not seen %.1f" % (2 * r, bare, air), fill="#ff8"); return p, bare, air


if __name__ == "__main__":
    out, word = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "town/"; L = []; R = (sys.argv[3] if len(sys.argv) > 3 else GAME + "/models") + "/"
    for m in sorted(K):
        if any(w in m for w in word.split(",")) and os.path.exists(R + m + ".glb"): p, a, b = one(m, R + m + ".glb"); L.append(p); print("%-36s seen, not solid %6.1f   solid, not seen %6.1f" % (m, a, b)) if a > 1 or b > 1 else None
    n = 7; S = Image.new("RGB", (302 * n, 302 * ((len(L) + n - 1) // n))); [S.paste(p, (302 * (k % n), 302 * (k // n))) for k, p in enumerate(L)]; S.save(out); print(len(L), S.size)
