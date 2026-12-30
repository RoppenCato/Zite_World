"""Under the water: the bed down there, going under, coming up, a breath, the sunken chest; and the elixir (Melvin, SD, 2026-12-30). Down there everything is dull and near; what is of the Zite rings through all the same.
    python sfx/zw/water.py [names]"""
from kit import *
from glass import run_, dust, celesta
from airs import Bed, _drip, shine
from weather import held
import airs as A
import zite as _Z
A.SEC = 42.0; A.N = int(42 * SR)
def dull(x, hz=900): return lowpass(x, hz, 2)
def rising(r, sec, many, lo=260, hi=900):
    """Bubbles that rise: each a small round tone that bends upward, higher and thinner the later they come."""
    y = np.zeros(int((sec + .3) * SR))
    for k in range(many): u = (k + r.uniform(0, .9)) / many; x = _drip(lo * (hi / lo) ** (u * .8 + r.uniform(0, .25)), r) * r.uniform(.35, 1) * (1 - .5 * u); i = int(u * sec * SR); y[i:i + len(x)] += x[:len(y) - i]
    return norm(y, 0)


@snd("water_under", 1, -33, loop=1, bus="World", q=2.2, what="Under the water: a dull weight, slow bubbles, now and then a far tone of the Zite. Bed")
def f(i, r):
    b = Bed(r); b.go(["own:wat_under_1", "own:wat_under_4", "own:wat_under_3"], -4, 85, 1100, .9, .8, 1.5); b.go(["hullwater_1", "hullwater_3"], -5, 120, 620, .7, .8, 2, .7); b.tone(["D2", "A2"], -11, 200)
    for k in range(9): s = r.uniform(.5, 1.6); y = rising(r, s, int(3 + s * 6)); b.add(y * lin(-20 - loud50(y)), (k + r.uniform(0, .8)) * A.SEC / 9, -6 + r.uniform(-6, 0), r.uniform(-.8, .8), r.uniform(.05, .4))
    b.some(shine(["D5", "A5", "E5", "D6"], 2.4), 7, -11, (.6, .85), 4); return held(b.out(), 6)
@snd("water_dive", 3, -23.5, far=22, spread=.04, what="He goes under: the plunge, and the world above is gone")
def f(i, r):
    x = ref("own:wat_dive_%d" % (1, 3, 4)[i], a=0, b=1.5, lo=45); t = T(len(x) / SR); k = np.exp(-t / .16); return mix((x * k + dull(x, 700) * (1 - k), 0, 0), (strike(ref("splash_%d" % (i + 1), lo=250), .16), 0, -5), (rising(r, 1.0, 11), .28, -9), sec=1.7)
@snd("water_rise", 3, -24, far=22, spread=.04, what="He comes up: his head breaks the surface, water runs off him")
def f(i, r): return mix((rising(r, .16, 4, 400, 1100), 0, -10), (strike(ref("splash_%d" % (2 + i), r=1.15, lo=200), .22), .12, 0), (env(ref("own:wat_gasp_5", a=2.5 + .3 * i, b=3.6 + .3 * i, lo=500, hi=8000), (0, -14), (.12, 0), (1.05, -26)), .14, -5), *[(_drip(r.uniform(900, 2000), r), .5 + .13 * k + r.uniform(0, .07), -14 - k) for k in range(5)], sec=1.4)
@snd("water_breath", 3, -25, far=14, spread=.05, what="The first breath after a long dive: in, quick and deep, and out")
def f(i, r): return mix((env(turned(ref("breath_%d" % (1 + i), r=1.15, lo=330)), (0, -20), (.34, 0), (.5, -8)), 0, 0), (ref("breath_%d" % (2 + i), r=.95, lo=220), .62, -7), (band(noise(.42, r, .4), 1400, 5200) * np.linspace(0, 1, int(.42 * SR)) ** 2, .02, -13), sec=1.35)
@snd("water_low", 3, -28, far=8, spread=.0, what="His breath grows short: the heart, and bubbles that get away from him")
def f(i, r): h = lowpass(skin("bdrumsoft", 0), 160)[:int(.5 * SR)]; return mix((strike(h, .1), 0, 0), (strike(h, .09), .26, -4), (rising(r, .7, 7 + 2 * i, 330, 1000), .1, -5), sec=1.0)
# Two for hero.gd: a stroke down there (played at .4 of its loudness), and the moment in which no breath is left
@snd("swim_under", 8, -25, spread=.08, what="A stroke under water: a slow push, no splash")
def f(i, r): s = r.uniform(.62, .8); return mix((lowpass(whoosh(s, r, (0, 120), (s * .4, r.uniform(420, 620)), (s, 160), wide=1.4, pink=.8, up=.4), 900), 0, 0), (env(ref("hullwater_%d" % (1, 3)[i % 2], a=.4 * i, b=.4 * i + s, lo=90, hi=750), (0, -20), (s * .4, 0), (s, -24)), 0, -5), (rising(r, .2, 2, 300, 700), s * .5, -19), sec=s)
@snd("breath_out", 3, -25, spread=.03, what="No breath left: it all goes out of him in one burst of bubbles, and the heart once")
def f(i, r): return mix((lowpass(rising(r, .9, 26, 190, 900), 2600), 0, 0), (dull(env(ref("breath_%d" % (2 + i), r=.7, lo=150), (0, 0), (.6, -20)), 700), 0, -6), (strike(lowpass(skin("bdrumsoft", 0), 160)[:int(.5 * SR)], .1), .05, -3), sec=1.25)
@snd("chest_sunken", 2, -21.5, far=20, what="A sunken chest: a dull lock, the lid pushes through the water, bubbles, and its light rings as if there were no water at all")
def f(i, r): return hall(mix((dull(ref("lock_open_01", r=.85), 1500), 0, -1), (dull(ref("creak%d" % (1 + i), r=.7, a=0, b=.9), 1100), .2, 0), (rising(r, 1.3, 22, 230, 1000), .42, -2), (dull(strike(ref("impactSoft_heavy_00%d" % i, r=.7), .2)), .4, -3), (run_(["D5", "A5", "E6", "F#6"], .11, 1.7, None, r), .62, -3), (run_(["D4", "A4"], .11, 1.8, "harp", r), .62, -4), (dust(1.1, r, 12), .8, -11)), 1.6, -11, 4500)


def gulp(k, r): return mix((lowpass(ref("own:wat_drink_2", a=(.50, 1.09, 1.74)[k % 3], b=(.73, 1.31, 1.98)[k % 3], lo=180), 3800), 0, -3), (_drip(300 + 40 * k, r), .06, 0), (_drip(420 + 50 * k, r), .13, -5))
def cork(r): t = T(.09); return mix((np.sin(2 * np.pi * np.cumsum(420 + 700 * (1 - np.exp(-t / .012))) / SR) * np.exp(-t / .016), .004, 0), (noise(.03, r, .2) * np.exp(-T(.03) / .004), 0, -7))
@snd("elixir_drink", 3, -23, far=12, what="An elixir: the cork, three swallows, and then it goes through him, warm, from the feet up")
def f(i, r):
    n = [("D4", "A4", "D5", "F#5", "A5"), ("D4", "F#4", "A4", "E5", "F#5"), ("A3", "D4", "A4", "D5", "F#5")][i]; w = mix(*[(note("choirwa", q, .55, 1.3), 0, 0) for q in ("D4", "A4")], (note("violas", "D4", .6, 1.3), 0, -3))
    return hall(mix((cork(r), 0, -1), *[(gulp(k, r), .24 + .23 * k, -1.5 * k) for k in range(3)], (env(w, (0, -26), (.5, 0), (1.3, -14)), .92, -6), (run_(list(n), .085, 1.5, "harp", r), 1.0, -2), (celesta(up_(n[-1]), 1.2, .6, r), 1.42, -8), (whoosh(.8, r, (0, 250), (.7, 1500), (.8, 1600), wide=1.3, pink=.6, up=.75), .85, -12), (dust(.8, r, 9), 1.2, -14)), .9, -13)
up_ = lambda n: n[:-1] + str(int(n[-1]) + 1)


if __name__ == "__main__": import kit; kit.FLAT = True; kit.run()
