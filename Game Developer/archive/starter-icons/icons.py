"""Pictures of things and powers, drawn from simple shapes that are swelled, lit and inked:   python tools/ui/icons.py [name,name]  [sheet=C:/sheet.png]
A new one is a function in ICONS: s(colour, shape, ..., high=how thick) lays a shape. 160 by 160 pixels, into game/ui/icon/. Pictures of a game's own models are better: render the model from the side and put it through `ink`.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "../../game/ui/icon/")
N = 480          # drawn three times as large


class Pic:
    def __init__(self):
        self.im = Image.new("RGBA", (N, N))

    def s(self, colour, *shape, high=1.0, soft=14, gloss=0.35, glow=0.0):
        """Shapes in a square of 100: ("c",x,y,r) a disc, ("e",x,y,rx,ry), ("p",x,y,x,y,...) a polygon, ("l",wide,x,y,...) a line, ("-", shape) cut out."""
        m = Image.new("L", (N, N))
        d = ImageDraw.Draw(m)
        k = N / 100
        for q in shape:
            v = 255
            if q[0] == "-":
                q, v = q[1], 0
            a = [t * k for t in q[1:]]
            if q[0] == "c":
                d.ellipse([a[0] - a[2], a[1] - a[2], a[0] + a[2], a[1] + a[2]], fill=v)
            elif q[0] == "e":
                d.ellipse([a[0] - a[2], a[1] - a[3], a[0] + a[2], a[1] + a[3]], fill=v)
            elif q[0] == "p":
                d.polygon(a, fill=v)
            elif q[0] == "l":
                d.line(a[1:], fill=v, width=int(a[0]), joint="curve")
                for i in (1, len(a) - 2):
                    d.ellipse([a[i] - a[0] / 2, a[i + 1] - a[0] / 2, a[i] + a[0] / 2, a[i + 1] + a[0] / 2], fill=v)
        mask = np.asarray(m, float) / 255
        h = np.asarray(m.filter(ImageFilter.GaussianBlur(soft)), float) / 255 * mask * soft * 3.2 * high
        for _ in range(3):      # smoothed a little, three passes of a box
            h = (np.roll(h, 2, 0) + np.roll(h, -2, 0) + h + np.roll(h, 2, 1) + np.roll(h, -2, 1)) / 5
        gy, gx = np.gradient(h)
        n = np.sqrt(gx * gx + gy * gy + 1)
        l = np.clip((gx * 0.46 + gy * 0.62 + 0.62) / n, 0, 1)
        c = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float)[None, None] / 255
        v = c * (0.34 + 0.86 * l)[..., None] * np.array([1.0, 1.0, 1.0]) + np.array([0.05, 0.02, 0.10]) * (1 - l)[..., None]
        v += gloss * (np.clip((gx * 0.30 + gy * 0.42 + 0.86) / n, 0, 1) ** 26)[..., None]
        v = np.where(glow > 0, c + (1 - c) * (np.clip(h / max(h.max(), 0.001), 0, 1) ** 1.6 * glow)[..., None], v)
        a = np.dstack([np.clip(v, 0, 1) * 255, mask * 255]).astype(np.uint8)
        ink = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2))
        dark = Image.new("RGBA", (N, N), (30, 20, 16, 255))
        dark.putalpha(ink.point(lambda t: int(t * 0.92)))
        self.im.alpha_composite(dark)
        self.im.alpha_composite(Image.fromarray(a, "RGBA"))

    def done(self):
        return ink(self.im)


def ink(im):
    """Its dark outline, a pale rim outside it so that it stands out on a dark place, and its final size."""
    a = im.getchannel("A")
    out = Image.new("RGBA", im.size)
    for wide, colour in ((15, (214, 190, 150, 150)), (7, (30, 20, 16, 255))):
        q = Image.new("RGBA", im.size, colour[:3] + (255,))
        q.putalpha(a.filter(ImageFilter.MaxFilter(wide)).filter(ImageFilter.GaussianBlur(1.5)).point(lambda t, k=colour[3]: t * k // 255))
        out.alpha_composite(q)
    out.alpha_composite(im)
    return out.resize((160, 160), Image.LANCZOS)


def star(x, y, r, r2, n, turn=0.0):
    p = []
    for i in range(n * 2):
        q = r if i % 2 == 0 else r2
        p += [x + math.sin(turn + i * math.pi / n) * q, y - math.cos(turn + i * math.pi / n) * q]
    return ("p", *p)


def bottle(colour):
    def f(p):
        p.s("#b9cdd0", ("c", 50, 62, 29), ("p", 41, 20, 59, 20, 59, 42, 41, 42), high=0.8)
        p.s(colour, ("c", 50, 63, 24), ("-", ("p", 0, 0, 100, 0, 100, 51, 0, 51)), high=1.1, gloss=0.6)
        p.s("#8a5a34", ("p", 42, 9, 58, 9, 56, 24, 44, 24), high=0.8)
        p.s("#c9a45c", ("p", 38, 34, 62, 34, 62, 40, 38, 40), soft=6)
        p.s("#ffffff", ("e", 40, 55, 4, 8), soft=4, high=0.2)
    return f


def coins(p):
    for x, y in ((34, 74), (62, 78), (48, 66), (68, 62), (36, 56), (54, 48)):
        p.s("#b4781e", ("e", x, y + 5, 19, 10), soft=5)
        p.s("#f2c14a", ("e", x, y, 19, 10), soft=6, gloss=0.5)
        p.s("#d99a2c", ("e", x, y, 11, 5.5), soft=4, high=0.6)


def gem(p):
    p.s("#3aa7d8", ("p", 50, 90, 14, 40, 30, 18, 70, 18, 86, 40), soft=20, high=0.7)
    p.s("#8fdcf2", ("p", 32, 40, 40, 22, 60, 22, 68, 40), soft=8, high=0.5)
    p.s("#5cc3e8", ("p", 32, 42, 68, 42, 50, 84), soft=12, high=0.6)


def ring(p):
    p.s("#e8b648", ("c", 50, 60, 32), ("-", ("c", 50, 60, 21)), soft=7, gloss=0.6)
    p.s("#c33a3a", ("p", 50, 8, 64, 20, 58, 36, 42, 36, 36, 20), soft=9, gloss=0.6)


def key(p):
    p.s("#c89a44", ("c", 30, 30, 20), ("-", ("c", 30, 30, 10)), ("l", 9, 42, 42, 84, 84), ("l", 8, 70, 70, 80, 60), ("l", 8, 80, 80, 90, 70), soft=6, gloss=0.6)


def book(p):
    p.s("#7a2f2a", ("p", 16, 24, 74, 12, 86, 74, 28, 88), soft=8)
    p.s("#e8dcc0", ("p", 30, 84, 85, 71, 86, 78, 31, 91), soft=4)
    p.s("#d8a840", star(51, 49, 16, 7, 4, 0.2), soft=5)


def scroll(p):
    p.s("#e6d3a4", ("p", 24, 20, 72, 14, 78, 80, 30, 86), soft=16, high=0.4)
    for y in (32, 42, 52, 62):
        p.s("#8a6a48", ("l", 2.4, 34, y + 1, 66, y - 3), soft=2, high=0.2)
    p.s("#cdb482", ("l", 13, 20, 20, 76, 13), ("l", 13, 26, 87, 82, 80), soft=6)


def fire(p):
    p.s("#d8431c", ("p", 50, 4, 62, 26, 78, 40, 84, 62, 74, 84, 50, 94, 26, 84, 16, 62, 24, 40, 34, 48, 40, 26), soft=14, high=0.5)
    p.s("#f59a26", ("p", 52, 30, 60, 46, 70, 58, 70, 74, 50, 88, 32, 76, 32, 58, 42, 62), soft=10, high=0.4)
    p.s("#ffe98a", ("p", 50, 54, 58, 68, 56, 80, 48, 84, 40, 76, 42, 66), soft=8, high=0.3)


def ice(p):
    for a in range(6):
        t = a * math.pi / 3
        q = lambda r, o=0.0: (50 + math.sin(t + o) * r, 50 - math.cos(t + o) * r)
        p.s("#7cc8ee", ("l", 8, 50, 50, *q(42)), ("l", 6, *q(24), *q(36, 0.36)), ("l", 6, *q(24), *q(36, -0.36)), soft=6, gloss=0.6)
    p.s("#d8f3ff", star(50, 50, 16, 9, 6), soft=6)


def bolt(p):
    p.s("#f4c832", ("p", 60, 4, 22, 54, 46, 54, 34, 96, 80, 40, 54, 40), soft=9, gloss=0.6)


def heal(p):
    p.s("#58b86a", ("p", 38, 12, 62, 12, 62, 38, 88, 38, 88, 62, 62, 62, 62, 88, 38, 88, 38, 62, 12, 62, 12, 38, 38, 38), soft=10)


def slash(p):
    p.s("#e6ecf0", ("c", 38, 40, 52), ("-", ("c", 28, 28, 53)), soft=8, high=0.5, gloss=0.6)
    p.s("#c8462e", star(66, 68, 20, 6, 5, 0.4), soft=6)


def guard(p):
    p.s("#c9a45c", ("p", 50, 8, 86, 20, 82, 60, 50, 94, 18, 60, 14, 20), soft=10)
    p.s("#3f6ea8", ("p", 50, 17, 78, 27, 75, 57, 50, 83, 25, 57, 22, 27), soft=12, high=0.8)
    p.s("#e8d9a8", ("p", 46, 26, 54, 26, 54, 44, 70, 44, 70, 52, 54, 52, 54, 74, 46, 74, 46, 52, 30, 52, 30, 44, 46, 44), soft=4)


def level(p):
    p.s("#f2c14a", star(50, 52, 46, 20, 5), soft=14, gloss=0.6)


def ore(p):
    p.s("#6d6f78", ("p", 12, 66, 26, 34, 52, 22, 78, 34, 90, 64, 72, 86, 30, 86), soft=16)
    for x, y, r in ((38, 48, 8), (60, 62, 9), (62, 40, 6), (36, 70, 6)):
        p.s("#b8c4d4", star(x, y, r, r * 0.6, 4, 0.3), soft=4, gloss=0.7)


ICONS = {"potion_red": bottle("#c8242c"), "potion_blue": bottle("#2f63d0"), "potion_green": bottle("#3d9a3c"), "coin": coins, "gem": gem, "ring": ring, "key": key, "book": book, "scroll": scroll, "ore": ore,
         "power_fire": fire, "power_ice": ice, "power_bolt": bolt, "power_heal": heal, "power_slash": slash, "power_guard": guard, "power_star": level}

if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if "=" not in a]
    done = []
    for n, f in ICONS.items():
        if only and n not in ",".join(only).split(","):
            continue
        p = Pic()
        f(p)
        p.done().save(OUT + n + ".png", optimize=True)
        done.append(n)
    for a in sys.argv[1:]:
        if a.startswith("sheet="):
            L = sorted(q for q in os.listdir(OUT) if q.endswith(".png"))
            o = Image.new("RGB", (170 * 10, 170 * -(-len(L) // 10)), (48, 42, 38))
            for i, q in enumerate(L):
                im = Image.open(OUT + q).convert("RGBA")
                o.paste(im, (i % 10 * 170 + 5, i // 10 * 170 + 5), im)
            o.save(a[6:])
    print(len(done), "drawn")
