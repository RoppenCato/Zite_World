"""The water's face goes on for 6 m under its shore, so that the drawn water ends in the ground and not in a line. Where the ground beyond the bank dips lower than the water, that face came shards of water on dry
grass (seen from the player's eye by the pond at 267, 911). trim() takes away the points of the face that make them. land.py calls it at every bake; by itself, `python tools/worldgen/shore.py`, it counts them in the land as it
is baked, and with `mend` it writes water.bin anew. Owner: Ross."""
import os, sys
import numpy as np

HALF, STEP, FAR = 1536.0, 2.0, 2.9      # half the land, metres between points, a shard lies farther than this from any wet point


def look(face, h):
    """What shaders/water.gdshader shows, on a net of one metre round every shore: x, z, which four points of the face let it be seen there, and how deep it is."""
    n = face.shape[0]; has = face > -900; wet = has & (face > h)
    lv = []; m = (n - 1) // 2; f = np.maximum.reduce([face[:-1:2, :-1:2], face[:-1:2, 1::2], face[1::2, :-1:2], face[1::2, 1::2]])[:m, :m]; g = (f > -900).astype("f4"); r = np.where(f > -900, f, 0).astype("f4")
    while True:
        lv.append((r, g)); m = r.shape[0] // 2
        if m < 2 or len(lv) == 9: break
        r, g = [(a[:2 * m:2, :2 * m:2] + a[1:2 * m:2, :2 * m:2] + a[:2 * m:2, 1:2 * m:2] + a[1:2 * m:2, 1:2 * m:2]) / 4 for a in (r, g)]
    a, b = np.nonzero(has); ok = np.zeros((n * 2, n * 2), bool)
    # a net of a metre, only where some point of the face lies within 3 points and the place itself is not in the midst of water
    dry = has & ~wet; a, b = np.nonzero(dry)
    for i in range(-6, 8):
        for j in range(-6, 8): ok[np.clip(a * 2 + i, 0, 2 * n - 3), np.clip(b * 2 + j, 0, 2 * n - 3)] = True
    v, u = np.nonzero(ok); x = u * 1.0 - HALF; z = v * 1.0 - HALF; four = []; seen = np.zeros(x.size, bool)
    for dz, dx in ((1.6, 1.6), (-1.6, -1.6), (-1.6, 1.6), (1.6, -1.6)):
        p = np.clip(np.floor((z + HALF) / STEP + .5 + dz).astype(int), 0, n - 1); q = np.clip(np.floor((x + HALF) / STEP + .5 + dx).astype(int), 0, n - 1); four.append(p * n + q); seen |= has[p, q]
    x, z, four = x[seen], z[seen], np.array(four)[:, seen]; y = np.zeros(x.size); left = np.ones(x.size, bool)
    for r, g in lv:
        m = r.shape[0]; s, t = [(c + HALF) / (2 * HALF) * m - .5 for c in (x, z)]; i, j = np.floor(s).astype(int), np.floor(t).astype(int); s, t = s - i, t - j; o = lambda k: np.clip(k, 0, m - 1)
        R, W = [e[o(j), o(i)] * (1 - s) * (1 - t) + e[o(j), o(i + 1)] * s * (1 - t) + e[o(j + 1), o(i)] * (1 - s) * t + e[o(j + 1), o(i + 1)] * s * t for e in (r, g)]
        now = left & (W > .02); y[now] = R[now] / W[now]; left &= ~now
    s, t = (x + HALF) / STEP, (z + HALF) / STEP; i, j = np.clip(s.astype(int), 0, n - 2), np.clip(t.astype(int), 0, n - 2); s, t = s - i, t - j
    ground = np.where(s + t < 1, h[j, i] + (h[j, i + 1] - h[j, i]) * s + (h[j + 1, i] - h[j, i]) * t, h[j + 1, i + 1] + (h[j + 1, i] - h[j + 1, i + 1]) * (1 - s) + (h[j, i + 1] - h[j + 1, i + 1]) * (1 - t))
    # how far the nearest wet point is
    near = np.full(x.size, 99.0); a, b = np.rint((z + HALF) / STEP).astype(int), np.rint((x + HALF) / STEP).astype(int)
    for i in range(-3, 4):
        for j in range(-3, 4):
            p, q = np.clip(a + i, 0, n - 1), np.clip(b + j, 0, n - 1); near = np.where(wet[p, q], np.minimum(near, np.hypot(q * STEP - HALF - x, p * STEP - HALF - z)), near)
    return x, z, four, y - ground, near, wet


def islands(q, face):
    """Which of the places seen are water that hangs together with no true water: those are the shards. What hangs together with it stays, else it would end in a straight cut."""
    x, z, four, deep, near, wet = q; N = int(2 * HALF) + 3; net = np.zeros((N, N), bool); a, b = (z + HALF).astype(int), (x + HALF).astype(int); see = deep > 0; net[a[see], b[see]] = True
    got = np.zeros((N, N), bool); t = see & (near <= FAR); got[a[t], b[t]] = True; edge = list(zip(a[t], b[t]))
    while edge:
        new = []
        for i, j in edge:
            for v in range(max(0, i - 1), i + 2):
                for u in range(max(0, j - 1), j + 2):
                    if net[v, u] and not got[v, u]: got[v, u] = True; new.append((v, u))
        edge = new
    return see & ~got[a, b]


def trim(face, h, say=print):
    """The face without what comes out of dry ground. No wet point is touched, and nothing that belongs to true water goes unseen."""
    q = look(face, h); x, z, four, deep, near, wet = q; isle = islands(q, face); true_ = (deep > 0) & ~isle; has = face.ravel() > -900
    away = np.zeros(has.size, bool); away[four[:, isle].ravel()] = True; away &= ~wet.ravel()
    for _ in range(12):      # whatever hides true water comes back
        lost = true_ & ~(has & ~away)[four].any(0)
        if not lost.any(): break
        away[four[:, lost].ravel()] = False
    f = face.copy().ravel(); f[away & has] = -1000; face = f.reshape(face.shape); q = look(face, h)
    say("  shards of water on dry land: %d m2, now %d" % ((isle & (deep > .03)).sum(), (islands(q, face) & (q[3] > .03)).sum())); return face


if __name__ == "__main__":
    at = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "game", "world", "land"); r = lambda q: np.fromfile(os.path.join(at, q), "<f4").reshape(1537, 1537); h, w = r("height.bin"), r("water.bin")
    q = look(w, h); s = islands(q, w) & (q[3] > .03); x, z, d = q[0][s], q[1][s], q[3][s]; print(x.size, "m2 of shards; the deepest:", [(int(x[i]), int(z[i]), round(float(d[i]), 2)) for i in np.argsort(-d)[:8]])
    k = {}
    for a, b in zip((x // 24).astype(int), (z // 24).astype(int)): k[(a, b)] = k.get((a, b), 0) + 1
    print("places:", len(k), "; the greatest:", [(a * 24 + 12, b * 24 + 12, c) for (a, b), c in sorted(k.items(), key=lambda e: -e[1])[:12]]); print("by the pond of 267, 911:", int(((abs(x - 267) < 16) & (abs(z - 911) < 16)).sum()))
    if "mend" in sys.argv: trim(w, h).astype("<f4").tofile(os.path.join(at, "water.bin"))
