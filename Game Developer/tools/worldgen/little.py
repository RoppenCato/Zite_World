"""The little drawings on the storybook map: the city under its crystal, mills, castles, a lighthouse, ships. Each is drawn four times too large and drawn together, with a lit left side and a soft shadow. No words. Owner: Ross."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

K = 4


class Pen:
    """A sheet w x h in map points, its foot in the middle of the lower edge; y counts upwards."""
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new("RGBA", (int(w * K), int(h * K)), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def at(s, x, y): return ((s.w / 2 + x) * K, (s.h - 3 - y) * K)
    def poly(s, pts, col, line=(58, 40, 66, 255)): q = [s.at(*p) for p in pts]; s.d.polygon(q, fill=col); line and s.d.line(q + [q[0]], fill=line, width=max(1, int(K * .55)), joint="curve")
    def shadow(s, r, y=0): a, b = s.at(-r * .8, y + r * .20), s.at(r * 1.25, y - r * .22); s.d.ellipse([a, b], fill=(30, 22, 56, 90))
    def box(s, x, y, w, h, col): s.poly([(x - w / 2, y), (x - w / 2, y + h), (x + w / 2, y + h), (x + w / 2, y)], col); s.poly([(x + w * .12, y + .2), (x + w * .12, y + h - .2), (x + w / 2 - .2, y + h - .2), (x + w / 2 - .2, y + .2)], dark(col), None)
    def roof(s, x, y, w, h, col): s.poly([(x - w / 2, y), (x, y + h), (x + w / 2, y)], col); s.poly([(x + w * .08, y + .2), (x, y + h - .5), (x + w / 2 - .5, y + .2)], dark(col), None)
    def tower(s, x, y, w, h, col, top, rh=None): s.box(x, y, w, h, col); s.roof(x, y + h, w * 1.5, rh or w * 1.7, top)
    def dot(s, x, y, r, col): a, b = s.at(x - r, y + r), s.at(x + r, y - r); s.d.ellipse([a, b], fill=col)
    def line(s, pts, col, w=1.0): s.d.line([s.at(*p) for p in pts], fill=col, width=max(1, int(w * K)), joint="curve")
    def done(s): return s.im.resize((int(s.w), int(s.h)), Image.LANCZOS)


def dark(c): return (int(c[0] * .74), int(c[1] * .70), int(c[2] * .84), 255)


WHITE, TURQ, GOLD, STONE, BROWN, RED, ICE, NIGHT, SAND = (250, 244, 232, 255), (52, 186, 184, 255), (244, 196, 84, 255), (176, 164, 178, 255), (170, 116, 74, 255), (220, 98, 84, 255), (182, 220, 246, 255), (92, 72, 140, 255), (236, 188, 116, 255)


def city():
    p = Pen(120, 150); p.shadow(44, 4)
    for x, y, w, h in ((-40, 16, 8, 20), (40, 16, 8, 20), (-24, 26, 8, 24), (25, 27, 8, 25), (-9, 33, 8, 27), (10, 33, 8, 27)): p.tower(x, y, w, h, WHITE, TURQ)
    for x, y in ((-32, 13), (-19, 12), (18, 12), (32, 14), (-26, 20), (27, 21), (-12, 19), (12, 20)): p.box(x, y, 9, 7, WHITE); p.roof(x, y + 7, 12, 6, TURQ if x % 3 else RED)
    p.poly([(-46, 6), (-46, 14), (46, 14), (46, 6)], WHITE)
    for x in range(-44, 46, 8): p.poly([(x, 14), (x, 16.5), (x + 4, 16.5), (x + 4, 14)], WHITE, None)
    for x in (-46, -20, 20, 46): p.tower(x, 5, 7, 15, WHITE, TURQ, 9)
    p.poly([(-5, 5), (-5, 12), (0, 16), (5, 12), (5, 5)], (110, 74, 84, 255)); g = Pen(120, 150)          # the crystal that hangs above it
    g.poly([(0, 58), (-13, 96), (-6, 132), (0, 144), (7, 130), (13, 96)], (150, 120, 250, 255), None); g = g.im.filter(ImageFilter.GaussianBlur(9)); g.alpha_composite(p.im); p.im = g; p.d = ImageDraw.Draw(p.im)
    p.poly([(0, 66), (-10, 98), (-4, 128), (0, 138)], (120, 240, 232, 255), None); p.poly([(0, 66), (10, 98), (5, 128), (0, 138)], (112, 92, 226, 255), None); p.poly([(0, 66), (-3, 98), (0, 138), (4, 98)], (222, 250, 255, 255), None); p.line([(0, 66), (-10, 98), (-4, 128), (0, 138), (5, 128), (10, 98), (0, 66)], (74, 50, 130, 255), .7)
    p.line([(-19, 92), (-10, 88), (0, 86.6), (10, 88), (19, 92)], GOLD, 1.1); return p.done()


def house(n=3, wall=WHITE, top=RED, tall=0):
    p = Pen(46, 40); p.shadow(15, 2)
    for x, y, w in [(-11, 8, 10), (10, 9, 10), (0, 3, 13)][-n:]: p.box(x, y, w, w * .62, wall); p.roof(x, y + w * .62, w * 1.35, w * .72, top)
    if tall: p.tower(15, 5, 5, tall, wall, top)
    return p.done()


def mill():
    p = Pen(44, 52); p.shadow(11, 2); p.poly([(-6, 3), (-4, 22), (4, 22), (6, 3)], WHITE); p.poly([(1.4, 3.4), (1, 21.6), (3.6, 21.6), (5.6, 3.4)], dark(WHITE), None); p.roof(0, 22, 12, 8, RED)
    for a in range(4): r = np.radians(a * 90 + 24); c, s = np.cos(r), np.sin(r); p.poly([(0, 23), (c * 15 - s * 2.6, 23 + s * 15 + c * 2.6), (c * 15 + s * 1, 23 + s * 15 - c * 1)], (255, 250, 236, 255))
    p.dot(0, 23, 1.6, BROWN); return p.done()


def castle(wall, top, light=GOLD, big=1.0):
    p = Pen(76, 82); p.shadow(26, 3)
    for x, y, w, h in ((-20, 9, 7, 27), (20, 9, 7, 24), (-10, 12, 8, 36), (11, 12, 8, 32), (0, 12, 11, 44)): p.tower(x, y, w, h, wall, top, w * 2.1); p.poly([(x - 1, y + h * .7), (x - 1, y + h * .7 + 3), (x + 1, y + h * .7 + 3), (x + 1, y + h * .7)], light, None)
    p.box(0, 4, 50, 12, wall); p.poly([(-4, 4), (-4, 10), (0, 13), (4, 10), (4, 4)], light); return p.done()


def lighthouse(): p = Pen(40, 62); p.shadow(9, 2); p.poly([(-5, 3), (-3, 38), (3, 38), (5, 3)], WHITE); p.poly([(-4.4, 14), (-3.9, 21), (3.9, 21), (4.4, 14)], RED, None); p.poly([(-3.5, 28), (-3.1, 34), (3.1, 34), (3.5, 28)], RED, None); p.dot(0, 42, 6.5, (255, 232, 140, 120)); p.box(0, 38, 6, 6, GOLD); p.roof(0, 44, 9, 6, RED); return p.done()
def pyramid(): p = Pen(72, 50); p.shadow(24, 2); p.poly([(-24, 3), (0, 36), (24, 3)], SAND); p.poly([(5, 3.4), (0, 35), (23, 3.4)], dark(SAND), None); [p.line([(-24 + i * 6 + .5, 3 + i * 8.2), (24 - i * 6 - .5, 3 + i * 8.2)], (150, 98, 84, 200), .5) for i in (1, 2, 3)]; p.roof(0, 29, 9, 8, GOLD); return p.done()


def ship(sail=(250, 240, 214, 255), broken=False):
    p = Pen(50, 50); p.poly([(-15, 10), (-11, 3), (10, 3), (16, 12), (8, 10)], BROWN)
    p.line([(-3, 9), (-3, 37)], (96, 62, 60, 255), 1.1)
    if broken: p.line([(7, 9), (15, 25)], (96, 62, 60, 255), 1.1); p.poly([(-3, 34), (-12, 26), (-7, 24), (-10, 18), (-3, 20)], (70, 62, 86, 255))
    else: p.line([(7, 9), (7, 30)], (96, 62, 60, 255), 1.0); p.poly([(-3, 36), (-14, 25), (-12, 14), (-3, 15), (1, 25)], sail); p.poly([(7, 29), (0, 21), (2, 13), (7, 14), (10, 21)], sail); p.poly([(-3, 37), (3, 39), (-3, 41)], RED, None)
    for x in (-14, -4, 6): p.line([(x - 4, 2.4), (x, 3.6), (x + 5, 2.2)], (236, 250, 246, 255), .8)
    return p.done()


def peak(size, rng, snow, rock):
    """A mountain in ink and wash: light on the left, violet on the right."""
    w, h = size * 1.5, size; p = Pen(w * 1.25 + 8, h * 1.12 + 8); t = rng.uniform(-.10, .12) * w; L_ = [(-w / 2, 2), (-w * .30 + rng.uniform(-1, 1), h * .36), (-w * .17, h * .52 + rng.uniform(-1, 1)), (t, h)]; R_ = [(t, h), (w * .17 + rng.uniform(-1, 1), h * .60), (w * .29, h * .33 + rng.uniform(-1, 1)), (w / 2, 2)]; mid = [(t, h), (t + w * .05, h * .62), (t - w * .03, h * .40), (t + w * .07, h * .16), (t, 2)]
    lit = tuple(np.clip(np.array(rock) * 1.10 + 12, 0, 255).astype(int)) + (255,); sh = tuple((np.array(rock) * .58 + np.array([40, 24, 80]) * .42).astype(int)) + (255,)
    p.poly(L_ + mid[1:], lit, None); p.poly(R_ + mid[::-1][:-1], sh, None)
    if snow: p.poly([(t, h), (t - w * .14, h * .66), (t - w * .07, h * .70), (t - w * .03, h * .58), (t + w * .04, h * .70)], (252, 252, 255, 255), None); p.poly([(t, h), (t + w * .04, h * .70), (t + w * .08, h * .62), (t + w * .14, h * .66)], (190, 194, 236, 255), None)
    p.line(L_ + R_[1:], (64, 44, 86, 235), .7); return p.done()


# place on the map (metres), the drawing, how large
def places():
    return [("aurenhal", 0, 78, city(), 1.0), ("hearthglade", -60, 1300, house(3, (226, 190, 130, 255), (104, 170, 90, 255)), 1.0), ("millbrook", 62, 925, house(3, WHITE, (236, 128, 134, 255)), 1.0), ("mill_a", 8, 1010, mill(), .95), ("mill_b", 128, 1046, mill(), .8), ("lanternroot", -830, 915, house(3, (150, 118, 110, 255), (188, 92, 186, 255)), 1.0),
            ("anvilrest", -884, 6, house(3, STONE, (112, 96, 150, 255), 18), 1.05), ("saffra", 884, 26, house(3, (252, 232, 196, 255), (64, 170, 196, 255), 17), 1.0), ("stiltmere", 880, 955, house(3, (150, 126, 92, 255), (96, 116, 76, 255)), 1.0), ("emberhall", -840, -815, house(3, (164, 108, 72, 255), (226, 236, 250, 255)), 1.15), ("gullsrest", 838, -826, house(2, WHITE, (72, 108, 160, 255)), 1.0), ("lighthouse", 878, -856, lighthouse(), .85),
            ("lastlight", 0, -628, house(2, (206, 198, 226, 255), (120, 100, 200, 255)), 1.0), ("necropolis", 1180, -190, pyramid(), 1.0), ("castle_rime", -1170, -1168, castle(ICE, (104, 150, 220, 255), (255, 250, 220, 255)), .95), ("evernight_castle", 0, -1244, castle(NIGHT, (58, 40, 104, 255)), 1.15), ("wreck", 1206, -1362, ship(broken=True), 1.0), ("ship_a", 690, -1300, ship(), 1.0), ("ship_b", 250, 1500, ship(), .8)]
