"""The air of each zone: a bed by day and one by night that go round (stereo, about a minute, no seam), and single sounds from about him. Recordings first; the wonder (glass, hums) lies far under them.
    python sfx/zw/airs.py ["air_sun*"]     (Melvin, SD, 2026-12-30)"""
from kit import *
import kit as K
WAVES = sorted(k for k in K._where() if k.startswith("wave_0"))
SEC = 64.0; N = int(SEC * SR)
E_ = {"loop": 1, "bus": "World", "q": 3}


def even(x, k):
    """Evens a long recording out, slowly (kit's steady does it by hand, which takes minutes here)."""
    h = int(.1 * SR); m = len(x) // h; e = np.sqrt((x[:m * h].reshape(m, h) ** 2).mean(1)); e = np.convolve(np.pad(e, 2, "edge"), np.hanning(7)[1:-1] / np.hanning(7).sum(), "valid") + 1e-4 * np.abs(x).max(); return norm(x * (np.interp(np.arange(len(x)) / h - .5, np.arange(len(e)), e) / np.median(e)) ** -k, 0)


class Bed:
    """A circle of 64 seconds in stereo. Nothing in it has a beginning."""
    def __init__(b, r): b.x = np.zeros((N, 2)); b.r = r
    def add(b, y, at, db_, pan=0.0, far=0.0):
        """One sound at a place: pan -1 to 1, far 0 (near) to 1 (over the hill: duller, more of the hall)."""
        if far: y = lowpass(y, 14000 * (1 - far) ** 1.6 + 900); y = hall(y, 1.4 + far, -13 + 11 * far, 3800, .03, 7)
        a = (pan + 1) * np.pi / 4; i = int(at * SR) % N; k = 0; y = y * lin(db_)
        while k < len(y): m = min(len(y) - k, N - i); b.x[i:i + m, 0] += y[k:k + m] * np.cos(a) * 1.41; b.x[i:i + m, 1] += y[k:k + m] * np.sin(a) * 1.41; k += m; i = 0
    def go(b, names, db_, lo=0, hi=0, flat=.5, wide=.8, breathe=2.5, r_=1.0):
        """Recordings laid end over end all the way round, other ones left than right; breathe: how many dB it comes and goes."""
        for c in (0, 1):
            y = np.zeros(N + 12 * SR); at = 0; k = int(b.r.integers(len(names))) + c
            while at < N + 2 * SR:
                q = even(rate(raw(names[k % len(names)]), r_), flat); q = q[int(.1 * SR):-int(.1 * SR)]
                if hi: q = lowpass(q, hi)
                if lo: q = highpass(q, lo)
                f = min(int(2.0 * SR), len(q) // 3); w = np.ones(len(q)); w[:f] = np.sin(np.linspace(0, np.pi / 2, f)); w[-f:] = np.cos(np.linspace(0, np.pi / 2, f)); q = q * w / np.sqrt((weighted(q) ** 2).mean()) * lin(-20); m = min(len(q), len(y) - at); y[at:at + m] += q[:m]; at += len(q) - f; k += 1
            y = y[SR:]; y = loop(y[:N + 2 * SR], 2.0); t = np.arange(N) / SR; y = y[:N] * lin(breathe * (np.sin(2 * np.pi * 3 * t / SEC + b.r.uniform(0, 6)) + .6 * np.sin(2 * np.pi * 7 * t / SEC + b.r.uniform(0, 6))) / 1.6)
            a = (0.5 - wide / 2) * np.pi / 2; L, R = (np.cos(a), np.sin(a)) if c == 0 else (np.sin(a), np.cos(a)); b.x[:, 0] += y * L * lin(db_); b.x[:, 1] += y * R * lin(db_)
    def some(b, make, many, db_, far=(.2, .7), var=4):
        """Single ones, strewn evenly enough that no two stand on each other: make(i) gives the sound."""
        for i in range(many):
            y = norm(make(i), 0); L = loud50(y); b.add(y * lin(-20 - L), (i + b.r.uniform(.1, .9)) * SEC / many, db_ + b.r.uniform(-var, 0), b.r.uniform(-.85, .85), b.r.uniform(*far))
    def tone(b, notes, db_, bright=700, beat=.1):
        """A hum that stands: every note goes round whole times, so that there is no seam."""
        t = np.arange(N) / SR
        for n in notes:
            for c in (0, 1):
                f = round(BD.hz(BD.midi(n)) * SEC) / SEC
                for q, g in ((1, 0), (2, -14), (3, -22)):
                    if f * q < bright * 4: k = b.r.integers(4, 11); b.x[:, c] += np.sin(2 * np.pi * (round(f * q * SEC) + (c * 2 - 1) * int(b.r.integers(1, 4))) / SEC * t + b.r.uniform(0, 6)) * lin(g + db_ - 20 - (6 if f * q > bright else 0)) * (.6 + .4 * np.sin(2 * np.pi * k * t / SEC + b.r.uniform(0, 6)))
    def out(b): return b.x - b.x.mean(0)


def bird(*names):
    """A whole phrase of a bird: the library's cut ones as they are."""
    return lambda i: raw("lib:" + names[i % len(names)])
def many(kind, n, start=0): return ["birds/%s:%d" % (kind, k) for k in range(start, n)]
SKY, ROB, WAR, BLA, WAG, SWA, PIG, BEE, GRA, JAC, RAV, PTA, TER, GUL = (many(*q) for q in (("skylark", 4), ("robin", 5), ("warbler", 6), ("blackbird", 6), ("wagtail", 5), ("swallow", 5), ("pigeon", 5), ("bee", 4), ("grasshopper", 5), ("jackdaw", 5), ("raven", 4), ("ptarmigan", 4), ("tern", 4), ("gull", 4)))
def hoot(f, sec, r, shake=0.0):
    """One hoot: nearly a pure tone that swells, sinks a little and has breath in it; the long one trembles, as a tawny owl's does."""
    t = T(sec); u = t / sec; p = f * (1 + .05 * np.sin(np.pi * u) - .05 * u) * (1 + .018 * shake * np.sin(2 * np.pi * 13 * t)); ph = 2 * np.pi * np.cumsum(p) / SR; e = np.sin(np.pi * u ** .8) ** .7 * (1 - .55 * shake * (.5 + .5 * np.sin(2 * np.pi * 13 * t)) * (u < .8))
    n = band(noise(sec, r, .4), f * .7, f * 2.2, 2); return (np.sin(ph) + .13 * np.sin(2 * ph + .4) + .05 * np.sin(3 * ph) + .05 * norm(n, 0)) * e
def owl_(i):
    """Four owls: the tawny's long call, its answer, an eagle owl's two low notes, a small owl's row of short ones."""
    r = np.random.default_rng(900 + i); k = i % 4; f = (760, 700, 370, 560)[k] * r.uniform(.96, 1.04)
    if k == 0: return mix((hoot(f, .75, r), 0, 0), (hoot(f * .97, .12, r), 2.0, -9), (hoot(f, 1.25, r, 1), 2.35, 0))
    if k == 1: return mix((hoot(f, .55, r), 0, 0), (hoot(f, 1.0, r, .8), 1.3, -1))
    if k == 2: return mix((hoot(f, .42, r), 0, 0), (hoot(f * .9, .6, r), .52, -2))
    return mix(*[(hoot(f * (1 - .01 * q), .22, r), .36 * q + .02 * q * q, -8 + 2 * min(q, 4)) for q in range(6)])
howl_ = lambda i: raw("lib:beasts/wolf_howl:%d" % (i % 4))
drip = lambda r, lo=700, hi=1900: (lambda i: _drip(float(np.random.default_rng(i * 7 + 3).uniform(lo, hi)), np.random.default_rng(i)))
def _drip(f, r): t = T(.22); return np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * (1 - np.exp(-t / .03)))) / SR) * np.exp(-t / .035) * np.minimum(1, t / .001)
def shine(notes, fall=1.6):
    """One small note of glass, as the wood and the stones give."""
    return lambda i: glass(notes[i % len(notes)], 3.0, np.random.default_rng(i + 40), fall)
far_ = lambda x, f=.6, sec=2.2, wet=-3: hall(lowpass(x, 14000 * (1 - f) ** 1.6 + 900), sec, wet, 3600, .035, 7)


# ---------------------------------------------------------------- the beds

@snd("air_sunblossom", 1, -33, what="Sunblossom by day: larks high up, small birds, bees in the flowers, a brook over the rise", **E_)
def f(i, r):
    b = Bed(r); b.go(["leaves_1", "leaves_2", "leaves_3"], -8, 200, 5000, .6); b.go(["brook_1", "brook_2"], -14, 250, 4500, .5, .4); b.some(bird(*SKY), 7, 0, (.25, .6)); b.some(bird(*ROB), 8, -2, (.1, .5)); b.some(bird(*WAR), 9, -2, (.2, .6)); b.some(bird(*BLA), 6, -1, (.3, .7)); b.some(bird(*BEE), 6, -7, (0, .2)); b.some(bird(*GRA), 8, -9, (.1, .4)); return b.out()
@snd("air_sunblossom_night", 1, -35, what="Sunblossom by night: crickets, an owl, frogs by the brook", **E_)
def f(i, r):
    b = Bed(r); b.go(["crickets_1", "crickets_2", "crickets_3"], -4, 900, 9000, .85, .8, 1.5); b.go(["brook_1", "brook_2"], -13, 250, 4000, .5, .4); b.go(["frogs_1", "frogs_2", "frogs_3"], -15, 200, 3000, .3, .5); b.go(["leaves_1", "leaves_3"], -15, 200, 3500, .6); b.some(owl_, 5, -4, (.5, .85)); return b.out()
@snd("air_moonwhisper", 1, -33.5, what="Moonwhisper: it is always dusk. The wood hums low, water drips in the glowing pools, small glass answers, owls", **E_)
def f(i, r):
    b = Bed(r); b.go(["leaves_2", "leaves_3"], -11, 150, 3200, .6); b.go(["crickets_2", "crickets_1"], -14, 1500, 8000, .7); b.tone(["E3", "B3", "F#4", "G4"], -8, 500); b.some(drip(r), 26, -8, (.35, .7), 7); b.some(shine(["E6", "B5", "F#6", "A6", "G6", "B6", "D6", "E7"]), 14, -9, (.4, .75), 6); b.some(owl_, 5, -3, (.45, .8)); b.some(lambda i: raw("treecreak_%d" % (1 + i % 4)), 3, -9, (.5, .8)); return b.out()
@snd("air_dragonspine", 1, -32, what="Dragonspine by day: wind in the pines and over stone, ravens and daws at the cliffs, a stream", **E_)
def f(i, r):
    b = Bed(r); b.go(["windpine_1", "windpine_2", "windpine_3"], -2, 90, 5000, .45, .9, 4); b.go(["brook_3", "brook_2"], -16, 300, 5000, .5, .3); b.some(bird(*JAC), 7, -4, (.4, .75)); b.some(bird(*RAV), 5, -3, (.4, .8)); b.some(bird(*PTA), 3, -6, (.4, .7)); return b.out()
@snd("air_dragonspine_night", 1, -33.5, what="Dragonspine by night: the wind lower, a wolf over the ridge, stone that ticks as it cools", **E_)
def f(i, r):
    b = Bed(r); b.go(["windpine_1", "windpine_3"], -2, 70, 2600, .45, .9, 4, .84); b.some(howl_, 3, -5, (.75, .9)); b.some(owl_, 3, -6, (.6, .85)); b.some(drip(r, 1500, 3200), 12, -14, (.4, .7), 6); b.tone(["C3", "G3"], -16, 300); return b.out()
@snd("air_crownlands", 1, -33.5, what="The Crownlands by day: swallows, pigeons, wagtails by the lake, the city's bells far off", **E_)
def f(i, r):
    b = Bed(r); b.go(["leaves_1", "leaves_3"], -9, 200, 4800, .6); b.go(["loop_water"], -14, 200, 4000, .5, .5); b.some(bird(*SWA), 10, -3, (.2, .6)); b.some(bird(*PIG), 7, -3, (.2, .5)); b.some(bird(*WAG), 7, -4, (.2, .5)); b.some(bird(*BLA), 5, -3, (.35, .65)); b.some(lambda i: raw("bellbig_%d" % (1 + i % 5)), 2, -9, (.8, .9), 1); return b.out()
@snd("air_crownlands_night", 1, -35, what="The Crownlands by night: crickets in the gardens, water, a lone bell", **E_)
def f(i, r):
    b = Bed(r); b.go(["crickets_1", "crickets_3"], -5, 1000, 8500, .6); b.go(["loop_water"], -12, 200, 3500, .5, .5); b.go(["leaves_2"], -14, 200, 3000, .6); b.some(owl_, 3, -7, (.6, .85)); b.some(lambda i: raw("bellbig_%d" % (2 + i)), 1, -7, (.85, .9), 1); b.tone(["Bb3", "F4", "D5"], -20, 600); return b.out()
def sand(b, db_):
    """Sand that runs over sand: a fine hiss that comes with the wind."""
    t = np.arange(N) / SR; e = np.maximum(0, np.sin(2 * np.pi * 5 * t / SEC + 1) + .7 * np.sin(2 * np.pi * 9 * t / SEC + 4)) ** 1.6
    for c in (0, 1): y = np.fft.irfft(np.fft.rfft(b.r.standard_normal(N)) * (lambda w: 1 / np.sqrt((1 + (2600 / np.maximum(w, 1)) ** 4) * (1 + (w / 7500) ** 4)))(np.fft.rfftfreq(N, 1 / SR)), N); b.x[:, c] += y / np.sqrt((y * y).mean()) * lin(-20 + db_) * (e + .08)
@snd("air_goldsands", 1, -33, what="Golden Sands by day: warm wind, sand that runs, crickets in the dry grass, a caravan's bells far off", **E_)
def f(i, r):
    b = Bed(r); b.go(["windpine_2", "snowwind_1", "snowwind_8"], -4, 100, 2600, 1.0, .9, 2, .9); sand(b, -11); b.go(["crickets_3", "crickets_1"], -15, 3000, 10000, .8, .9, 3, 1.18); b.some(bird(*GRA), 9, -8, (.1, .4)); b.some(lambda i: raw("bellsmall_%d" % (1 + i % 5)), 4, -10, (.6, .85), 4); return b.out()
@snd("air_goldsands_night", 1, -35, what="Golden Sands by night: cool and wide, a few crickets, something that howls thinly at the moon", **E_)
def f(i, r):
    b = Bed(r); b.go(["windpine_2", "snowwind_8"], -5, 80, 1600, .5, .9, 4, .8); sand(b, -16); b.go(["crickets_2"], -8, 1500, 9000, .5, .9, 4, .94); b.some(lambda i: rate(howl_(i), 1.32), 3, -8, (.75, .9)); b.tone(["D3", "A3"], -18, 300); return b.out()
@snd("air_mistveil", 1, -33, what="Mistveil by day: frogs, black water that breathes, drops, flies, a creak of old wood", **E_)
def f(i, r):
    b = Bed(r); b.go(["frogs_2", "frogs_4", "frogs_5"], -9, 150, 4000, .4, .9); b.go(["hullwater_1", "hullwater_2"], -12, 120, 2600, .5, .7); b.go(["leaves_3"], -15, 150, 2600, .6); b.some(lambda i: raw("bubbles_%d" % (1 + i % 3)), 8, -8, (.1, .5)); b.some(drip(r, 600, 1500), 20, -9, (.2, .6), 6); b.some(bird(*BEE), 5, -10, (0, .2)); b.some(lambda i: raw("treecreak_%d" % (1 + i % 4)), 4, -8, (.4, .7)); b.some(bird(*RAV), 2, -8, (.7, .85)); return b.out()
@snd("air_mistveil_night", 1, -33.5, what="Mistveil by night: the frogs in full choir, crickets, owls, the wisps' small glass", **E_)
def f(i, r):
    b = Bed(r); b.go(["frogs_1", "frogs_3", "frogs_5"], -4, 150, 4500, .3, .95); b.go(["crickets_2", "crickets_3"], -13, 1200, 8000, .6); b.go(["hullwater_3"], -15, 120, 2400, .5, .6); b.some(owl_, 4, -6, (.55, .8)); b.some(shine(["B5", "D6", "F#6", "E6", "C#6"], 1.2), 12, -11, (.4, .7), 5); b.some(drip(r, 600, 1500), 14, -10, (.3, .6), 6); b.tone(["B2", "F#3"], -17, 250); return b.out()
@snd("air_frostfang", 1, -32, what="Frostfang by day: wind over snow, ice that works and rings", **E_)
def f(i, r):
    b = Bed(r); b.go(["snowwind_%d" % k for k in range(1, 9)], -1, 100, 6000, .8, .9, 3); b.go(["icecave_1", "icecave_4", "icecave_5"], -13, 120, 5000, .4, .7); b.some(shine(["F#6", "C#7", "A6", "E7", "G#6", "B6"], 2.2), 13, -11, (.35, .7), 6); return b.out()
@snd("air_frostfang_night", 1, -33.5, what="Frostfang by night: the wind deep, the sky's lights hum, a wolf far away", **E_)
def f(i, r):
    b = Bed(r); b.go(["snowwind_2", "snowwind_5", "snowwind_8"], -3, 70, 2600, .8, .9, 3, .84); b.tone(["F#3", "C#4", "G#4", "A4", "E5"], -9, 900); b.some(howl_, 3, -7, (.78, .9)); b.some(shine(["F#6", "C#7", "A6", "E7"], 2.4), 9, -11, (.45, .75), 5); return b.out()
def surf(b, db_, r_=1.0): b.go(["seawash_1", "seawash_2", "seawash_3"], db_, 60, 7000, .35, .9, 3, r_); b.go([*WAVES], db_ - 5, 60, 6000, .3, .9, 3, r_ * .9)
@snd("air_stormcoast", 1, -31, what="Stormbreaker Coast by day: surf below the cliffs, gulls and terns, wind, thunder out at sea", **E_)
def f(i, r):
    b = Bed(r); surf(b, -2); b.go(["windpine_1", "snowwind_4"], -9, 90, 3500, .5, .9, 4); b.some(bird(*GUL), 7, -4, (.25, .6)); b.some(bird(*TER), 6, -7, (.3, .6)); b.some(lambda i: raw("thunderfar_%d" % (1 + i % 4)), 2, -3, (.5, .7), 2); return b.out()
@snd("air_stormcoast_night", 1, -32, what="Stormbreaker Coast by night: the sea in the dark, ropes and hulls, thunder walking past", **E_)
def f(i, r):
    b = Bed(r); surf(b, -2, .88); b.go(["hullwater_1", "hullwater_3"], -12, 100, 3000, .5, .6); b.go(["snowwind_8", "windpine_1"], -10, 70, 2200, .5, .9, 4, .85); b.some(lambda i: raw("thunderfar_%d" % (1 + i % 4)), 3, -2, (.45, .7), 3); b.some(lambda i: raw("treecreak_%d" % (1 + i % 4)), 4, -10, (.3, .6)); b.some(lambda i: raw("bellsmall_%d" % (1 + i % 5)), 2, -11, (.75, .85), 2); return b.out()
@snd("air_evernight", 1, -33, what="Evernight: a night that hums. Low stone, slow wind, broken glass of light, and nothing alive but you", **E_)
def f(i, r):
    b = Bed(r); b.tone(["Bb1", "Bb2", "F3", "Db4", "C5"], -3, 400); b.go(["icecave_2", "icecave_3"], -9, 60, 1800, .4, .9, 3, .8); b.go(["snowwind_8", "windpine_3"], -10, 60, 1800, .5, .9, 4, .72); b.some(shine(["F6", "Db6", "Gb6", "C7", "Bb5", "Ab6"], 2.6), 15, -9, (.45, .8), 6); b.some(lambda i: turned(shine(["F5", "Bb5", "C6"], 1.4)(i)), 5, -12, (.5, .8), 4); return b.out()


# ---------------------------------------------------------------- the single ones, from about him

S_ = {"far": 40, "bus": "World", "q": 2}
@snd("air_sunblossom_one", 6, -31, what="Sunblossom, single ones by day: a bird close by, a bee going past", **S_)
def f(i, r): return raw("lib:" + ["birds/robin:1", "birds/blackbird:2", "birds/warbler:3", "birds/bee:1", "birds/blackbird:4", "birds/robin:3"][i])
@snd("air_sunblossom_one_night", 4, -33, what="Sunblossom, single ones by night: an owl, a frog, leaves that stir", **S_)
def f(i, r): return [lambda: far_(owl_(0), .4), lambda: far_(owl_(2), .5), lambda: over(raw("frogs_1"), 1.6, r) * np.hanning(int(1.6 * SR)), lambda: over(raw("leaves_2"), 1.8, r) * np.hanning(int(1.8 * SR))][i]()
@snd("air_moonwhisper_one", 7, -32, what="Moonwhisper, single ones: an owl, old wood, the Zite's call in glass far among the trees", **S_)
def f(i, r):
    if i < 3: return far_(owl_(i), .35, 2.4)
    if i == 3: return far_(raw("treecreak_2"), .4)
    if i == 4: return far_(raw("treecreak_4"), .4)
    q = [["E5", "B5", "F#6", "G6"], ["G6", "F#6", "B5"]][i - 5]; return far_(mix(*[(glass(n, 2.6, r, 1.4), k * (.34 if i == 5 else .5), -k) for k, n in enumerate(q)]), .3, 3, 0)
@snd("air_dragonspine_one", 6, -31, what="Dragonspine, single ones: a raven, daws, stones that come loose, a hammer on an anvil deep in the hill", **S_)
def f(i, r):
    if i < 2: return far_(raw("lib:birds/raven:%d" % (i * 2)), .3)
    if i == 2: return far_(raw("lib:birds/jackdaw:3"), .3)
    if i in (3, 4): return far_(mix(*[(rate(norm(raw("impactMining_00%d" % (k % 5)) if "impactMining_000" in K._where() else skin("block", k), 0), r.uniform(.7, 1.2)), .12 * k + .4 * (k / 7) ** 2 + r.uniform(0, .08), -3 * k - r.uniform(0, 4)) for k in range(7)]), .35, 1.8)
    return far_(mix(*[(raw("anvil_%d" % (k + 1)), .62 * k, -2 * (k % 2)) for k in range(4)]), .72, 3, 2)
@snd("air_dragonspine_one_night", 4, -32, what="Dragonspine, single ones by night: a wolf far off, an owl, a stone", **S_)
def f(i, r): return far_(howl_(i), .7, 3, 0) if i < 2 else far_(owl_(1), .5) if i == 2 else far_(mix(*[(rate(skin("block", k), r.uniform(.6, .9)), .2 * k + r.uniform(0, .08), -4 * k) for k in range(5)]), .4, 2)
@snd("air_crownlands_one", 6, -32, what="The Crownlands, single ones: pigeons, wings, a bell, a horse, a dog down the lane", **S_)
def f(i, r): return [lambda: raw("lib:birds/pigeon:1"), lambda: raw("lib:birds/wings:2"), lambda: far_(raw("bellbig_2"), .72, 3, 0), lambda: far_(raw("horsesnort_2"), .35), lambda: far_(raw("dogone_3"), .6), lambda: raw("lib:birds/blackbird:5")][i]()
@snd("air_crownlands_one_night", 3, -34, what="The Crownlands, single ones by night: an owl in the park, a dog, the hour struck", **S_)
def f(i, r): return [lambda: far_(owl_(3), .5), lambda: far_(raw("dogone_5"), .75, 2.6, 0), lambda: far_(raw("bellbig_4"), .75, 3.4, 1)][i]()
@snd("air_goldsands_one", 5, -32, what="Golden Sands, single ones: a caravan's bell, sand sliding, a raven over the dunes, a gust", **S_)
def slide(i, r):
    if i < 2: return far_(raw("bellsmall_%d" % (i * 2 + 1)), .55, 1.4, -5)
    if i == 2: return far_(raw("lib:birds/raven:1"), .4, 1.2, -8)
    y = whoosh(2.4, r, (0, 2200), (.9, 4600), (2.4, 1500), wide=1.2, pink=.4, up=.4); return y if i == 3 else mix((y, 0, -3), (over(raw("windpine_2"), 2.4, r) * np.hanning(int(2.4 * SR)), 0, 0))
@snd("air_goldsands_one_night", 4, -33, what="Golden Sands, single ones by night: a thin howl, sand, something scratching under a stone", **S_)
def f(i, r):
    if i < 2: return far_(rate(howl_(i + 1), 1.35), .65, 1.6, -4)
    if i == 2: return whoosh(2.0, r, (0, 2000), (.8, 4200), (2.0, 1500), wide=1.2, pink=.4, up=.4)
    return mix(*[(strike(noise(.05, r, .3), .012), .05 * k + r.uniform(0, .02) + (.4 if k > 6 else 0), -r.uniform(0, 8)) for k in range(14)])
@snd("air_mistveil_one", 7, -31, what="Mistveil, single ones: a frog on its own, a bubble that bursts, a splash, old wood, a drop", **S_)
def f(i, r):
    if i < 2: return over(raw("frogs_%d" % (2 + 2 * i)), 1.5, r) * np.sin(np.linspace(0, np.pi, int(1.5 * SR))) ** .4
    if i in (2, 3): return rate(raw("bubbles_%d" % (i - 1)), .72)
    if i == 4: return far_(raw("waterstep_2"), .2, 1.2, -8)
    if i == 5: return far_(raw("treecreak_1"), .35, 1.8)
    return hall(mix(*[(_drip(n, r), .3 * k + r.uniform(0, .1), -3 * k) for k, n in enumerate((620, 900, 740))]), 1.6, -5)
@snd("air_mistveil_one_night", 4, -32, what="Mistveil, single ones by night: an owl, a wisp that calls you off the path, a splash in the dark", **S_)
def f(i, r):
    if i == 0: return far_(owl_(2), .4)
    if i == 3: return far_(raw("waterstep_3"), .4, 1.8)
    return far_(mix(*[(glass(n, 2.2, r, 1.0), .42 * k, -2 * k) for k, n in enumerate([["B4", "F#5", "C#6", "D6"], ["D6", "C6", "F#5"]][i - 1])]), .3, 2.6, 0)
@snd("air_frostfang_one", 6, -31, what="Frostfang, single ones: ice that cracks under its own weight and rings away, a gust, snow that slides off a roof of rock", **S_)
def f(i, r):
    if i < 3: k = strike(noise(.3, r, .5), .03); g = twinkle(2.0, r, ["F#6", "C#7", "A6", "E7"], 14, 0, .6, lambda u: u ** 2, .5); return hall(mix((k, 0, 0), (boom(.7, 180, 70, .16), 0, -5), (strike(noise(.2, r, .4), .02), .09 + .04 * i, -4), (g, .03, -9)), 2.8, -4, 5200)
    if i == 3: return over(raw("snowwind_3"), 3.0, r) * np.hanning(int(3 * SR))
    if i == 4: return far_(raw("thunderfar_1")[:int(5 * SR)] * np.minimum(1, np.arange(int(5 * SR)) / (.6 * SR)), .75, 2)
    return far_(mix(*[(glass(n, 3, r, 2.0), .5 * k, -2 * k) for k, n in enumerate(["F#5", "C#6", "G#6", "A6"])]), .35, 3.2, 0)
@snd("air_frostfang_one_night", 4, -32, what="Frostfang, single ones by night: a wolf, the ice, a low song in the glacier", **S_)
def f(i, r):
    if i < 2: return far_(howl_(i + 2), .7, 3.2, 1)
    if i == 2: return hall(mix((strike(noise(.3, r, .5), .03), 0, 0), (boom(.9, 140, 55, .22), 0, -3)), 3.2, -2, 3800)
    return hall(hum(3.0, r, ["F#3", "C#4", "A4"], 900, .2) * np.hanning(int(3.0 * SR)), 3, -3)
@snd("air_stormcoast_one", 7, -30.5, what="Stormbreaker Coast, single ones: a gull overhead, a great wave, thunder out at sea, a seal", **S_)
def f(i, r):
    if i < 3: return raw("lib:birds/gull:%d" % i)
    if i == 3: return raw(WAVES[0])
    if i == 4: return far_(raw("thunderfar_2"), .45, 2.4)
    if i == 5: return far_(raw("seal_2"), .4, 1.6)
    return raw(WAVES[3])
@snd("air_stormcoast_one_night", 5, -31, what="Stormbreaker Coast, single ones by night: thunder, the bell on the skerry, a rope that works", **S_)
def f(i, r): return [lambda: far_(raw("thunderfar_3"), .4, 2.4), lambda: far_(raw("thunderfar_4"), .4, 2.4), lambda: far_(raw("bellsmall_2"), .65, 2.6, 0), lambda: far_(raw("creak1"), .2, 1.0, -8), lambda: raw(WAVES[2])][i]()
@snd("air_evernight_one", 7, -31.5, what="Evernight, single ones: the Zite's call, broken; a bell no hand rings; the dragon, very far; a stone that sings", **S_)
def f(i, r):
    if i == 0: return far_(mix(*[(glass(n, 3, r, 1.8), .55 * k, -k) for k, n in enumerate(["Bb4", "F5", "B5", "Db6"])]), .3, 3.6, 1)
    if i == 1: return far_(mix(*[(turned(glass(n, 1.6, r, .8)), .5 * k, -k) for k, n in enumerate(["Db6", "C6", "F5"])]), .3, 3.6, 1)
    if i in (2, 3): return far_(rate(raw("bellbig_%d" % (i + 1)), .72), .75, 3.8, 2)
    if i == 4: return far_(rate(raw("own:dragon_growl_2"), .8), .84, 3.8, 3)
    if i == 5: return hall(hum(3.4, r, ["Bb2", "F3", "Db4"], 700, .2) * np.hanning(int(3.4 * SR)), 3.4, -2)
    return far_(whoosh(3.0, r, (0, 300), (1.4, 900), (3.0, 260), wide=.7, pink=1, up=.45), .4, 3.2, 0)


if __name__ == "__main__": run(workers=2)
