"""What tests/clouds.gd has photographed, in numbers: how well the ground, the painted shapes, what lies there, the hero and whom he fights are seen through the clouds. Owner: Stan.
    python tools/fx/clouds.py C:/folder [C:/older] [sheet.jpg] [only=honeymaw,blow]      with an older folder: beside it, and one sheet of both
In per cent of what one would see without any cloud: 100 all of it, 0 nothing. rim: of the shape's edge, its contrast against the ground, with how strong that is (dE; 2 is just seen, 10 at a glance)."""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LEAST = dict(ground=35, rim=60, lie=35, hero=55, foe=50)      # under this it is told as a fault


def im(f): return np.asarray(Image.open(f).convert("RGB")).astype(np.float32) / 255.


def lab(a):
    a = np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92) @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]], np.float32) / np.array([.9505, 1., 1.089], np.float32)
    f = np.where(a > .008856, np.cbrt(a), 7.787 * a + 16 / 116.); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def shape(p, off):
    """how strong the edge of what is painted there is, and how strong it would be"""
    if not os.path.exists(p + "_m" + off + ".png"): return None
    m, n = (np.sqrt(((lab(im(p + "_%s1.png" % c)) - lab(im(p + "_%s%s.png" % (c, off)))) ** 2).sum(-1)) for c in "mn")
    t = np.percentile(n[n > 4], 97) if (n > 4).sum() > 400 else 0
    if t < 6: return None
    e = n > .62 * t; return 100. * min(1.3, m[e].mean() / n[e].mean()), m[e].mean()


def seen(p):
    P = [im(p + "_p%d.png" % k) for k in range(4)]; rg = lambda a: a[..., 0] - a[..., 1]
    d, d0 = rg(P[0]) - rg(P[1]), rg(P[2]) - rg(P[3]); b, b0 = P[0][..., 2] - P[1][..., 2], P[2][..., 2] - P[3][..., 2]
    T = np.clip(d * np.sign(d0) / np.maximum(abs(d0), .01), 0, 1); G = np.clip(b / np.maximum(b0, .01), 0, 1); out = {}
    for k, w in (("hero", d0 > .8), ("foe", d0 < -.8)): out[k] = 100. * T[w].mean() if w.sum() > 150 else None
    g = (abs(d0) < .15) & (b0 > .4); g[: g.shape[0] // 3] = False
    if g.sum() > 4000:      # the ground: on the mean, and where it is seen worst, in pieces as large as a foot
        h, w = (s // 15 * 15 for s in g.shape); c = lambda a: a[:h, :w].reshape(h // 15, 15, w // 15, 15).sum((1, 3)); n = c(g * 1.); q = c(np.where(g, G, 0)) / np.maximum(n, 1); q = np.sort(q[n > 90])
        out["ground"] = 100. * G[g].mean(); out["worst"] = 100. * q[: max(1, len(q) // 5)].mean()
    return out


def table(d, only):
    T = {}
    for f in sorted(glob.glob(d + "/*_p3.png"), key=os.path.getmtime):
        n = os.path.basename(f)[:-7]
        if only and not any(o in n for o in only): continue
        r = seen(d + "/" + n); s, l = shape(d + "/" + n, "0"), shape(d + "/" + n, "l")
        if s: r["rim"], r["dE"] = s
        if l: r["lie"], r["lE"] = l
        T[n] = r
    return T


def words(r):
    v = lambda k: "%3.0f" % r[k] if r.get(k) is not None else "  -"
    return "ground %s (worst %s)  rim %s (dE %s)  lies %s (dE %s)  he %s  foe %s" % tuple(v(k) for k in ("ground", "worst", "rim", "dE", "lie", "lE", "hero", "foe"))


def bad(r): return [k for k, v in LEAST.items() if r.get("worst" if k == "ground" else k) is not None and r["worst" if k == "ground" else k] < v]


if __name__ == "__main__":
    A = [a for a in sys.argv[1:] if not a.endswith(".jpg") and "=" not in a]; O = [a[5:].split(",") for a in sys.argv if a.startswith("only=")]; T = [table(d, O and O[0]) for d in A]
    for n in T[0]: print("%-44s" % n, "   |   ".join(words(t[n]) + ("  !! " + " ".join(bad(t[n])) if bad(t[n]) else "") for t in T if n in t))
    for d, t in zip(A, T):
        m = lambda k: np.mean([v[k] for v in t.values() if v.get(k) is not None] or [0]); print(d, "  on the mean: " + "  ".join("%s %.0f" % (k, m(k)) for k in ("ground", "worst", "rim", "lie", "hero", "foe")), "  with a fault: %d of %d" % (sum(1 for v in t.values() if bad(v)), len(t)))
    J = [a for a in sys.argv if a.endswith(".jpg")]
    if J:
        w, h, k = 640, 360, len(A); L = [n for n in T[0] if all(n in t for t in T)]; c = max(1, 4 // k // (1 if k > 1 else 1)); o = Image.new("RGB", (w * k * c, h * ((len(L) + c - 1) // c))); g = ImageDraw.Draw(o); f = ImageFont.truetype("arial.ttf", 15)
        for i, n in enumerate(L):
            for j in range(k):      # the older one to the left
                d, t = A[k - 1 - j], T[k - 1 - j][n]; x, y = (i % c * k + j) * w, i // c * h; o.paste(Image.open("%s/%s.png" % (d, n)).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
                g.text((x + 6, y + 4), "%s%s" % (n, "" if k < 2 else "  before" if j == 0 else "  after"), font=f, fill="white", stroke_width=3, stroke_fill="black"); g.text((x + 6, y + 22), words(t), font=f, fill="#ffd0d0" if bad(t) else "white", stroke_width=3, stroke_fill="black")
        o.save(J[0], quality=88)
