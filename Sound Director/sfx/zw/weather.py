"""Weather: a bed for each kind (stereo, 42 seconds, no seam), played with a strength from 0 to 1, and thunder near and far. Each lies under the voice of a foe: that a storm is great is told by the thunder, not by the rain.
What falls in one land only is tuned to that land's song.
    python sfx/zw/weather.py [names]        (Melvin, SD, 2026-12-30)"""
from kit import *
import airs as A
from airs import Bed, drip, far_, shine
A.SEC = 42.0; A.N = int(42 * SR); SEC = A.SEC
W_ = {"loop": 1, "bus": "World", "q": 2.2}


def gusts(b, r, many, db_, lo=300, hi=1600, sec=(3.0, 5.5), wide=1.3, pink=.6):
    """Wind that goes past, from one side to the other."""
    for i in range(many):
        s = r.uniform(*sec); y = whoosh(s, r, (0, lo), (s * r.uniform(.4, .6), hi * r.uniform(.7, 1.2)), (s, lo), wide=wide, pink=pink, up=.5); y = y * lin(-20 - loud50(y)); at = (i + r.uniform(.1, .8)) * SEC / many; side = r.choice([-1, 1]); u = np.linspace(-1, 1, len(y)) * side
        for part, pan in ((y * np.clip(1 - np.abs(u + .7), 0, 1), -.7), (y * np.clip(1 - np.abs(u), 0, 1), 0), (y * np.clip(1 - np.abs(u - .7), 0, 1), .7)): b.add(part, at, db_ + r.uniform(-4, 0), pan)
def held(x, most):
    """No moment more than so many dB over what is usual: a knock in the rain is known again after 42 seconds, and then the bed is heard to go round."""
    m = x if x.ndim == 1 else x.mean(1); e = db(frames(weighted(np.concatenate([m[-SR:], m, m[:SR]])), .06, .01) + 1e-9)[97:]; d = np.minimum(0, most - (e - np.median(e))); d = np.array([d[max(0, k - 6):k + 7].min() for k in range(len(d))]); d = np.convolve(d, np.hanning(13) / np.hanning(13).sum(), "same")
    g = lin(np.interp(np.arange(len(m)) / SR, np.arange(len(d)) * .01, d)); return x * (g if x.ndim == 1 else g[:, None])
def bits(b, r, make, many, db_, far=(.1, .6), var=8): b.some(make, many, db_, far, var)


@snd("weather_rain", 1, -34, what="Rain, at full: on leaves and earth, a drop now and then close by. Bed, strength 0 to 1", **W_)
def f(i, r):
    b = Bed(r); b.go(["rainleaf_1", "rainleaf_2", "rainleaf_3"], -4, 300, 8500, .3, .9, 1.5); b.go(["lib:weather/rain"], -3, 200, 7000, .3, .8, 1.5); bits(b, r, drip(r, 900, 2400), 22, -9, (.05, .3)); return b.out()
@snd("weather_storm", 1, -33.5, what="Storm, at full: hard rain in gusts, wind that throws itself about. Bed, strength 0 to 1; the thunder comes by itself", **W_)
def f(i, r):
    b = Bed(r); b.go(["lib:weather/rain_hard"], -2, 150, 6500, .2, .9, 3); b.go(["rainleaf_2", "rainleaf_1"], -8, 400, 8000, .3, .9, 4); b.go(["lib:weather/wind_rising", "snowwind_4"], -5, 70, 1800, .3, .9, 4); gusts(b, r, 7, -5, 220, 1100); return held(b.out(), 3.5)
@snd("weather_snow", 1, -37, what="Snowfall, at full a storm of it: the wind low and soft, and everything else hushed. Bed, strength 0 to 1", **W_)
def f(i, r):
    b = Bed(r); b.go(["lib:weather/snowfield", "own:snow_storm_1"], -2, 90, 2200, .4, .9, 3); b.go(["snowwind_1", "snowwind_6"], -8, 90, 1500, .6, .8, 3); gusts(b, r, 5, -8, 260, 900, (4, 7)); b.go(["own:snow_storm_3"], -17, 2500, 7000, .5, .9, 3); return b.out()
@snd("weather_sand", 1, -32.5, what="Sandstorm, at full: a dry roar, sand that hisses over stone. Bed, strength 0 to 1", **W_)
def f(i, r):
    b = Bed(r); b.go(["own:sand_storm_1", "own:sand_storm_4", "own:sand_storm_2"], -2, 130, 7500, .5, .9, 3); b.go(["own:sand_storm_3", "snowwind_4"], -5, 80, 1400, .5, .8, 4); gusts(b, r, 7, -5, 500, 2600, (2.5, 4.5), 1.1, .4); return b.out()
@snd("weather_mist", 1, -39, what="Mist, at full: the world grows small; a breath of still air, drops from what one cannot see. Bed, strength 0 to 1", **W_)
def f(i, r):
    b = Bed(r); b.go(["lib:weather/snowfield"], -4, 60, 700, .7, .7, 2, .8); b.tone(["D3", "A3", "E4"], -10, 300); bits(b, r, drip(r, 500, 1300), 16, -5, (.45, .8)); return b.out()
@snd("weather_petals", 1, -36.5, what="Petal wind of Sunblossom, at full: a warm wind through the meadow with a glint in it, in the key of the valley's song. Bed, strength 0 to 1", **W_)
def f(i, r):
    b = Bed(r); b.go(["leaves_1", "leaves_3"], -5, 300, 6000, .4, .9, 3); gusts(b, r, 9, -1, 500, 2300, (3, 5), 1.0, .4)
    for k in range(7): L = [["G5", "B5", "D6", "G6"], ["E6", "D6", "B5", "G5"], ["A5", "D6", "E6", "G6"]][k % 3]; b.add(mix(*[(note("harp", n, .5, 2.0), .11 * j + r.uniform(0, .03), -2 * abs(j - 1.5)) for j, n in enumerate(L)]) * lin(-20), (k + r.uniform(.2, .7)) * SEC / 7, -7 + r.uniform(-3, 0), r.uniform(-.8, .8), r.uniform(.35, .6))
    return b.out()
@snd("weather_spores", 1, -37.5, what="Spore light of Moonwhisper, at full: hundreds of small lights that wake and go out, each a grain of glass, over a low hum. Bed, strength 0 to 1", **W_)
def f(i, r):
    b = Bed(r); b.tone(["E3", "B3", "E4"], -12, 400); b.some(shine(["E6", "G6", "B6", "D6", "F#6", "E7", "B5"], .5), 46, -4, (.2, .65), 9)
    for k in range(5): y = whoosh(5.0, r, (0, 300), (2.5, 800), (5, 300), wide=1.4, pink=.8, up=.5); b.add(y * lin(-20 - loud50(y)), k * SEC / 5 + r.uniform(0, 3), -8, r.uniform(-.6, .6), .3)
    return b.out()
def star(r, top, sec=3.4):
    """One falling star: a thread of glass that sinks slowly and goes out."""
    t = T(sec); u = t / sec; f = HZ(top) * 2 ** (-(u ** 1.5) * 7 / 12); ph = 2 * np.pi * np.cumsum(f) / SR; e = np.minimum(1, t / .5) * (1 - u) ** 1.6; y = (np.sin(ph) + .25 * np.sin(2.76 * ph + 1) * (1 - u) + .4 * np.sin(1.003 * ph)) * e; return norm(y, 0)
HZ = lambda n: BD.hz(BD.midi(n))
@snd("weather_stars", 1, -37.5, what="Falling stars of Evernight, at full: far threads of light that sink and go out, one after another, in the dark key of that land. Bed, strength 0 to 1", **W_)
def f(i, r):
    b = Bed(r); b.tone(["Bb2", "F3", "Db4"], -15, 300)
    for k in range(13): y = star(r, ["F6", "Db7", "Bb6", "Ab6", "F7", "Gb6"][k % 6], r.uniform(2.6, 4.4)); b.add(y * lin(-20 - loud50(y)), (k + r.uniform(.1, .8)) * SEC / 13, -5 + r.uniform(-7, 0), r.uniform(-.9, .9), r.uniform(.4, .75))
    b.some(shine(["Bb6", "F7", "Db7", "Ab6"], 1.2), 12, -10, (.5, .8), 6); return b.out()
@snd("weather_diamond", 1, -38, what="Diamond dust of Frostfang, at full: ice that glitters in still cold air, too small to be bells. Bed, strength 0 to 1", **W_)
def f(i, r):
    b = Bed(r); b.go(["lib:weather/snowfield"], -19, 90, 900, .6, .8, 2)
    for k in range(12): y = twinkle(r.uniform(1.2, 2.6), r, ["F#7", "A7", "C#8", "E8", "C#7", "B7"], int(r.integers(9, 22)), when=lambda u: u ** r.uniform(.7, 1.4), fall=.09); b.add(y * lin(-20 - loud50(y)), (k + r.uniform(0, .8)) * SEC / 12, r.uniform(-9, 0), r.uniform(-.9, .9), r.uniform(.05, .4))
    b.some(lambda i: ref("icesing_1", a=2.6 + i * .5, b=4.4 + i * .5, lo=900), 3, -10, (.5, .7), 3); return b.out()


CLOSE = ("lib:weather/lightning:0", "lib:weather/lightning:1", "lib:weather/lightning:2", "lib:weather/lightning:3")
@snd("thunder_near", 4, -17, far=200, spread=.05, bus="World", q=2.5, what="Thunder near by: the crack, then the sky falls downstairs")
def f(i, r):
    k = (3, 5, 7, 8)[i]; x = raw("thunderclose_%d" % k); p = int(frames(x, .05, .01).argmax() * .01 * SR); y = x[max(0, p - int(.012 * SR)):p + int(5.5 * SR)]; y = highpass(norm(y, 0), 38)
    c = raw(CLOSE[i])[:int(1.3 * SR)]; return env(mix((strike(highpass(norm(c, 0), 350), .22), 0, 2), (y, .006, 0), sec=5.4), (0, 0), (3.2, -3), (5.4, -34))
@snd("thunder_far", 4, -26, far=400, spread=.06, bus="World", q=2, what="Thunder far off: it walks along behind the hills")
def f(i, r):
    x = raw("thunderfar_%d" % (1 + i)); p = int(frames(x, .1, .02).argmax() * .02 * SR); y = x[max(0, p - int(.35 * SR)):p + int(7 * SR)]; return env(highpass(lowpass(norm(y, 0), 900), 36), (0, -12), (.3, 0), (4, -4), (min(7.2, len(y) / SR), -36))


if __name__ == "__main__": import kit; kit.FLAT = True; kit.run()
