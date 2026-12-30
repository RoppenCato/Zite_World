"""The dawnling: a dragon the size of a cat, born of light (Melvin, SD, 2026-12-30). One throat for all of it: short tones cut out of soundbox's own small animals, all near 940 Hz to begin with, each brought to a note of the Zite's call,
with a breath of glass on the same note: that is the light it was born of. So whatever it says is in tune with the music.
    python sfx/zw/dawn.py [names]"""
from kit import *
from glass import dust
from spells import fire, crackle
import zite as _Z
# (recording, from, to, its pitch in Hz): the cleanest tones of 27 takes, measured
P = dict(a=("dawn_chirp_4", .88, 1.16, 932), b=("dawn_chirp_4", 1.21, 1.55, 944), c=("dawn_chirp_4", 1.64, 2.55, 960), d=("dawn_chirp_4", 2.70, 2.92, 976), e=("dawn_chirp_4", 3.01, 3.17, 872), f=("dawn_chirp_6", 1.01, 1.12, 960), g=("dawn_chirp_6", 2.98, 3.19, 940), h=("dawn_chirp_6", 3.78, 3.95, 956),
         i=("dawn_chirp_3", .87, 1.31, 940), j=("dawn_chirp_3", .42, .81, 940), k=("dawn_chirp_2", 1.62, 2.34, 764), l=("dawn_new_5", 1.11, 1.43, 1090), m=("dawn_new_5", 2.14, 2.36, 1090), n=("dawn_ask_2", .96, 1.90, 1392), o=("dawn_new_4", 3.16, 3.62, 790))
HZ = lambda n: BD.hz(BD.midi(n))


@lru_cache(None)
def tone(k, to):
    """One small tone of its throat, brought to a note."""
    n, a, b, hz = P[k]; x = raw("own:" + n)[int(max(0, a - .012) * SR):int((b + .04) * SR)]; x = rate(highpass(x, 260), HZ(to) / hz); return norm(fade(lowpass(highpass(x, 420), 9500), .006, min(.05, len(x) / SR / 3)), 0)
def says(r, *L, halo=-15, gap=None):
    """L: (which tone, note, at s, dB)"""
    return mix(*[(tone(k, n) * lin(-16 - loud50(tone(k, n))), t, v) for k, n, t, v in L], *[(glass(up8(n), .9, r, .28, GLASS) * lin(-16), t + .01, v + halo + 5) for k, n, t, v in L])
up8 = lambda n: n[:-1] + str(int(n[-1]) + 1)
room_ = lambda x, wet=-17: hall(x, .5, wet, 6000)


@snd("dawnling_call", 6, -31, far=13, spread=.03, what="The dawnling says something: two or three small tones, curious")
def f(i, r): return room_(says(r, *[[("a", "A5", 0, -2), ("b", "D6", .24, 0)], [("e", "D6", 0, -2), ("a", "D6", .15, -1), ("i", "E6", .34, 0)], [("b", "D6", 0, 0), ("g", "A5", .33, -3)], [("n", "E6", 0, 0)], [("f", "A5", 0, -3), ("h", "D6", .12, -2), ("j", "F#6", .26, 0)], [("c", "D6", 0, 0)]][i]))
@snd("dawnling_happy", 5, -29.5, far=14, spread=.03, what="It is happy: the call of the Zite in half a second, and it turns over")
def f(i, r): return room_(mix((says(r, *[[("f", "D6", 0, -3), ("e", "A5", .1, -2), ("h", "E6", .2, -1), ("b", "F#6", .31, 0)], [("d", "D6", 0, -1), ("d", "E6", .17, -1), ("i", "F#6", .34, 0)], [("h", "A5", 0, -2), ("g", "D6", .13, -1), ("a", "F#6", .29, 0), ("e", "D6", .56, -3)], [("f", "D6", 0, -2), ("f", "E6", .09, -2), ("f", "D6", .18, -2), ("f", "E6", .27, -1), ("j", "A6", .37, 0)], [("n", "F#6", 0, 0), ("h", "A6", .62, -2)]][i], halo=-12), 0, 0), (dust(.5, r, 6), .2, -19)), -15)
@snd("dawnling_hatch", 1, -22, far=24, spread=.0, what="The first sound it ever makes: too small a breath, one weak tone, another, and then it finds its voice")
def f(i, r): return hall(mix((dust(1.0, r, 14), 0, -12), (says(r, ("l", "A5", .5, -13), ("m", "A5", 1.05, -10), ("m", "D6", 1.32, -8), ("o", "D6", 1.95, -5), ("j", "E6", 2.42, -2), ("n", "F#6", 2.86, 0), halo=-10), 0, 0), (ref("breath_2", r=1.9, lo=700, hi=7000), .12, -20)), 1.4, -11, 6500)
@snd("dawnling_sleep", 4, -35, far=8, spread=.03, what="It sleeps on the shoulder: one small purring breath, now and then a tone from a dream")
def f(i, r): a = [.05, 2.0, .6, 3.0][i]; b = ref("catpurr_%d" % (1 + i), a=a if i < 1 else .2, b=(a if i < 1 else .2) + 1.7, r=1.35, lo=60, hi=3200); return mix((env(b, (0, -26), (.45, 0), (.8, -4), (1.25, -24)), 0, 0), (tone("e", "A5"), .9, -19) if i % 2 else (tone("g", "D6"), .95, -40), sec=1.5)
@snd("dawnling_wing", 5, -38, far=9, spread=.07, what="Its wings: two or three soft beats, skin and air")
def f(i, r): L = events("own:dawn_wing_3", -20, .06, .05); q = (lambda x: x[int(.02 * SR):int(.7 * SR)])(raw("lib:birds/wings:%d" % (i % 4))); return mix((highpass(norm(q, 0), 180), 0, 0), (mix(*[(whoosh(.1, r, (0, 500), (.06, 1100), (.1, 700), wide=1.2, pink=.5, up=.5), .13 * k, -2 * k) for k in range(2 + i % 2)]), .01, -8), sec=.62)
def small_breath(i, r, note_): return (says(r, (("a", "d", "g")[i], note_, 0, 0), halo=-20), 0, -9)      # it draws itself up, and lets go


# It breathes every two seconds of every fight for thirty levels: eight takes, and only in half of them its voice is heard; the rest is breath (after the recordings of 2026-12-30)
def effort(i, r, k): return (says(r, ("adgb"[(i + k) % 4], ("D6", "E6", "A5", "D6")[(i // 2 + k) % 4], 0, 0), halo=-22), 0, -8 if i % 2 == 0 else -60)
@snd("dawnling_breath_fire", 8, -25.5, far=16, spread=.07, what="It breathes fire, a small one: a whoof, sparks, now and then a tone of effort")
def f(i, r): return mix(effort(i, r, 0), (whoosh(.5, r, (0, 500), (.12, r.uniform(1500, 2300)), (.5, 800), wide=1.5, pink=.5, up=.2), .1, 0), (env(fire(.55, i, r, 260), (0, -8), (.08, 0), (.55, -24)), .12, -3), (crackle(.4, r, 14), .14, -14))
@snd("dawnling_breath_frost", 8, -26, far=16, spread=.07, what="It breathes frost: cold air, small ice, now and then a tone of effort")
def f(i, r): return mix(effort(i, r, 1), (whoosh(.5, r, (0, 2200), (.1, r.uniform(4400, 5800)), (.5, 2600), wide=1.0, pink=.2, up=.2), .1, -1), (twinkle(.45, r, ["A6", "B6", "D7", "E7", "A7"], 16, when=lambda u: u ** 1.4, fall=.12), .1, -5), (ref("lib:magic/cold:%d" % (i % 4), lo=900, r=1 + .12 * (i // 4)), .1, -10), sec=.95)
@snd("dawnling_breath_thunder", 8, -25.5, far=16, spread=.07, what="It breathes thunder: a spit of sparks, a small clap, now and then a tone of effort")
def f(i, r): return mix(effort(i, r, 2), (zap(.3, r, r.uniform(3700, 4800), 420, .4, .07), .1, -3), (arcs(.4, r, 26, 1500, 8000, lambda u: u ** 1.5), .1, -2), (strike(lowpass(ref("impactPunch_heavy_00%d" % (i % 5), r=1.6 - .1 * (i // 5)), 2600), .05), .1, 0), sec=.75)


# ---------------------------------------------------------------- the three small crystals of the Dawn Stair: each the note its voice begins with

def lit(n, r): return mix((modes(HZ(n), 4.2, r, BELL, 1.7), 0, 0), (glass(up8(n), 4.0, r, 1.4), .02, -5), (glass(up8(up8(n)), 3.0, r, .8), .04, -14))
@snd("dawn_lit_fire", 1, -24, far=40, spread=.0, what="The crystal of fire is lit: D, warm, a flame that stays")
def f(i, r): return hall(mix((lit("D4", r), .06, 0), (note("horn", "D4", .6, 3.0), .1, -5), (whoosh(.7, r, (0, 400), (.12, 1700), (.7, 500), wide=1.4, pink=.5, up=.2), 0, -8)), 2.4, -9, 5000)
@snd("dawn_lit_frost", 1, -24.5, far=40, spread=.0, what="The crystal of frost is lit: A, clear, like the rim of a glass")
def f(i, r): return hall(mix((lit("A4", r), .06, -1), (note("glasses", "A5", .7, 3.0), .06, -3), (dust(1.2, r, 16), .1, -10), (whoosh(.5, r, (0, 3000), (.1, 6000), (.5, 3000), wide=.9, pink=.2, up=.2), 0, -14)), 2.6, -9, 6500)
@snd("dawn_lit_thunder", 1, -24, far=40, spread=.0, what="The crystal of thunder is lit: E, deep, men's voices and a drum far off")
def f(i, r): return hall(mix((lit("E4", r), .06, -1), (note("choirm", "E3", .8, 3.0), .08, 0), (note("choirm", "E4", .7, 3.0), .1, -5), (strike(lowpass(skin("warsoft", 0), 300)[:SR], .4), 0, 0), (arcs(.5, r, 22, 1500, 8000, lambda u: u ** 1.5), .02, -12)), 2.6, -9, 5000)

# The great one calls her who stands with her back to it, twice, 1.4 s apart, while the song goes on. D, where the call of the Zite begins; a bell whose overtones are octaves and fifths only:
# a bell of bronze has a minor third in it and sounds like a warning, and a major one would be the F sharp that the stair keeps back. Dull at the top and with much room: it comes from behind.
KIND = [(.5, -13), (1, -5), (1.5, -12), (2, 0), (3, -7), (4, -4), (6, -12), (8, -15), (12, -24)]
@snd("dawn_calls", 1, -21.5, far=40, spread=.0, what="The great crystal calls her: one deep, kind note, a very large bell of glass")
def f(i, r):
    x = mix((modes(HZ("D3"), 2.4, r, KIND, 3.4, beat=.0015, soft=.16), .03, 0), (note("glasses", "D4", .8, 2.0), .0, -4), (note("glasses", "D5", .7, 2.0), .02, -10), (note("choirm", "D3", .6, 1.6), .0, -10))
    return env(hall(lowpass(x, 5200), 1.3, -9, 3600), (0, 0), (.9, 0), (1.4, -7), (1.75, -18), (1.98, -60))[:int(1.98 * SR)]


if __name__ == "__main__": import kit; kit.FLAT = True; kit.run()
