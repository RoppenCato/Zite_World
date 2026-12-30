"""What tests/crystals.gd has photographed, in numbers: how much of the picture is burnt white, and how much of the hero and of whom he fights is seen past the crystals. Owner: Stan.
    python tools/fx/crystals.py C:/folder [C:/older] [sheet.jpg]      with an older folder: beside it, and one sheet of both"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

VIEWS = "a0 a1 a2 a3 b0 b1 b2 b3 night eyrie vault hollow".split()
BURNT, SEEN = 245, .60      # all three colours over it; so much of him must be seen


def im(d, n): return np.asarray(Image.open("%s/%s.png" % (d, n)).convert("RGB")).astype(int)


def burnt(a): return 100. * (a.min(2) >= BURNT).mean()


def seen(d, n):
    """-> the hero's share and the foe's: where the two paints differ, with the crystals and without; None if he is not in the picture at all"""
    P = [im(d, "%s_%d" % (n, k)) for k in range(4)]; out = []
    for sign in (1, -1):
        A = [((p[..., 0] - p[..., 1]) - (q[..., 0] - q[..., 1])) * sign for p, q in ((P[0], P[1]), (P[2], P[3]))]      # magenta first is the hero
        m = [np.clip(a / 510., 0, 1) for a in A]; m = [np.where(a > .12, a, 0).sum() for a in m]; out.append(None if m[1] < 150 else min(1., m[0] / m[1]))
    return out


def table(d):
    T = {}
    for n in VIEWS:
        if os.path.exists("%s/%s_none.png" % (d, n)): T[n] = (burnt(im(d, n)), burnt(im(d, n + "_none")), *seen(d, n))
    return T


if __name__ == "__main__":
    D = [a for a in sys.argv[1:] if not a.endswith(".jpg")]; T = [table(d) for d in D]; say = lambda s: "  -  " if s is None else "%3.0f %%" % (100 * s)
    for n in VIEWS:
        if n in T[0]: print("%-7s" % n, "   |   ".join("burnt %5.2f %% (without crystals %5.2f)  hero %s  foe %s" % (t[n][0], t[n][1], say(t[n][2]), say(t[n][3])) for t in T if n in t))
    for d, t in zip(D, T): print(d, "burnt on the mean %.2f %%, both seen in %d of %d" % (sum(v[0] for v in t.values()) / len(t), sum((v[2] or 0) >= SEEN and (v[3] or 0) >= SEEN for v in t.values()), len(t)))
    for f in sorted(glob.glob(D[0] + "/*_no_*.png")): n = os.path.basename(f)[:-4]; print("   %-16s burnt %5.2f %%" % (n, burnt(im(D[0], n))))
    if sys.argv[-1].endswith(".jpg"):
        w, h, k = 480, 270, len(D); L = [n for n in VIEWS if n in T[0]]; c = max(1, 4 // k); o = Image.new("RGB", (w * k * c, h * ((len(L) + c - 1) // c))); g = ImageDraw.Draw(o); f = ImageFont.truetype("arial.ttf", 17)
        for i, n in enumerate(L):
            for j, d in enumerate(D):
                x, y = (i % c * k + j) * w, i // c * h; o.paste(Image.open("%s/%s.png" % (d, n)).convert("RGB").resize((w, h), Image.LANCZOS), (x, y)); t = T[j][n]
                g.text((x + 6, y + 5), "%s%s   burnt %.1f %%   hero %s   foe %s" % (n, ("" if k < 2 else " after" if j == 0 else " before"), t[0], say(t[2]), say(t[3])), font=f, fill="white", stroke_width=3, stroke_fill="black")
        o.save(sys.argv[-1], quality=90)
