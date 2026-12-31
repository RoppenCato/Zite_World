"""The Magician's sounds, and the magic everybody shares (Melvin, SD, 2026-12-30). Fire breathes and cracks, frost rings like glass, thunder snaps and hums. All in one key family, D with the call D A E' F#', so that
spells on top of each other and on top of the music stay sweet. Every blow begins with its loudest moment; every cast holds and is cut by the game when it is done.
    python sfx/zw/spells.py [names, * allowed]"""
from kit import *

CALL = ["D5", "A5", "E6", "F#6"]                 # the Zite's call: 1, 5, 2', 3'
SWEET = ["D6", "F#6", "A6", "E6", "B6", "D7", "F#7", "A7"]; COLD = ["A5", "E6", "B6", "F#6", "C#7", "E7", "B7", "G#7"]; HOLY = ["G5", "D6", "A6", "B6", "D7", "E7"]


# ---------------------------------------------------------------- the three schools' stuff

def fire(sec, i, r, lo=70, hi=9000): return norm(band(steady(over(raw(("campfire_1", "bsb_3322", "campfire_2", "bsb_3322")[i % 4]), sec, r), .3), lo, hi), 0)
def breath(sec, r, deep=150, high=1500): return norm(tf(noise(sec, r, 1.0), lambda f, t: -9 * ((np.log2(f) - np.log2(deep)) / 1.5) ** 2 + 5 * np.sin(t * 17 + np.log2(f)) * np.sin(t * 7.3), 1024) + norm(tf(noise(sec, r, .8), lambda f, t: -10 * ((np.log2(f) - np.log2(high)) / 1.2) ** 2 + 6 * np.sin(t * 23 + 2 * np.log2(f))), 0) * .22, 0)
def crackle(sec, r, many=26, lo=1200, hi=9000, when=lambda u: u): return arcs(sec, r, many, lo, hi, when, 16)
def burst(i, r, sec=.7, size=1.0):
    """Fire that opens: a thump of hot air, the slap of it, flames that roll away, sparks."""
    p = strike(lowpass(ref("impactSoft_heavy_00%d" % (i % 5), r=.55 / size ** .5), 900), .1 * size); s = strike(band(ref("impactPunch_heavy_00%d" % (i % 5), r=1.05), 500, 6000), .03)
    return mix((blast(sec, r, 5200, 300, .26 * size, .05), 0, 0), (boom(.5 * size + .1, 150 / size, 46, .13 * size), 0, -3), (p, 0, -5), (s, 0, -4), (env(fire(sec, i, r, 200), (0, -8), (.05, 0), (sec, -26)), .01, -7), (crackle(sec, r, 30, when=lambda u: u ** 1.7), .03, -9), sec=sec + .1)


def shards(sec, r, many=16, lo=2200, notes_=COLD, when=lambda u: u ** 1.8): return mix((twinkle(sec, r, notes_, many, when=when, fall=.12, soft=12), 0, 0), (arcs(sec, r, many * 2, lo, 11000, when, 14), 0, -7))
def crack_ice(i, r, sec=.6, size=1.0):
    """Ice that breaks: a dry crack of a real thing, the ring of thick glass, splinters that fall."""
    c = strike(highpass(ref(("crack_1", "crack_2", "crack_3")[i % 3], r=1.25 / size), 500), .05); k = strike(highpass(ref("impactMining_00%d" % (i % 5), r=1.5 / size ** .5), 300), .05); g = mix(*[(glass(n, .9, r, .3 * size), .002 * j, -3 * j) for j, n in enumerate([["A5", "E6", "C#7"], ["E5", "B5", "G#6"], ["A5", "F#6", "E7"], ["B5", "E6", "B6"]][i % 4])])
    return mix((c, 0, -1), (k, 0, -1), (norm(g, 0), 0, -4), (shards(sec, r, int(16 * size)), .02, -6), (blast(.18, r, 9000, 1500, .06, .03), 0, -9), sec=sec + .35)


def snap(i, r, sec=.6, size=1.0):
    """Lightning that strikes near by: the crack, the torn tone that falls, arcs that run off, the hum left in the air."""
    k = strike(highpass(raw("lib:weather/lightning:%d" % i)[:int(.5 * SR)], 200), .09) if i % 2 == 0 else strike(band(ref("impactMetal_medium_00%d" % (i % 5), r=.7), 300, 7000), .03)
    return mix((zap(.3, r, 4200, 120 / size, .35, .055 * size), 0, -1), (blast(.25, r, 9500, 500, .08 * size, .02), 0, -1), (norm(k, 0), 0, -6), (boom(.3 * size, 170, 55, .08 * size), 0, -4), (arcs(sec, r, 40, 1500, 9000, lambda u: u ** 2.2), .01, -5), (env(hum(sec, r, ["D3", "A3"], 1500, .3, .4), (0, -6), (.1, 0), (sec, -40)), .02, -13), sec=sec + .1)


def far_roll(sec, r, a=0.0): x = raw(("thunderclose_1", "thunderclose_2", "thunderclose_3", "thunderclose_4")[int(r.integers(4))]); return norm(fade(lowpass(x[int(a * SR):int((a + sec) * SR)], 900), .02, sec * .5), 0)
def chime_up(L, gap=.06, fall=.5, kind=GLASS, r=None, rise=1.5): return mix(*[(glass(n, fall * 2 + .3, r, fall, kind), gap * j, rise * j - rise * len(L)) for j, n in enumerate(L)])


# ---------------------------------------------------------------- Spark, Fireball, Frostbolt, Thunderbolt

# They go by themselves between her spells, the wand every 1.8 s, the staff every 3 (Robin, 2026-12-31): eight takes, small, round and an octave lower than at first, so that they lie under the spells and the ear has rest
def pip(n, r, fall, soft=3200): return lowpass(glass(n, fall * 2.2 + .08, r, fall, TINE), soft)
@snd("m_wand", 8, -28.5, far=14, spread=.03, what="Spark from a wand: a flick of the wrist and one small round light")
def f(i, r): return mix((stroke_(i, 900, .035, r), 0, -4), (pip(["D6", "A5", "E6", "B5", "F#6", "A5", "D6", "E6"][i], r, .085), .022, -3), (pip(["A6", "E6", "B6", "F#6", "A6", "D6", "F#6", "B6"][i], r, .05), .04, -12), sec=.3)
@snd("m_staff", 8, -27, far=16, spread=.03, what="Spark from a staff: slower and rounder, wood and a low light")
def f(i, r): return mix((stroke_(i, 420, .06, r), 0, -1), (strike(lowpass(ref("impactWood_medium_00%d" % (i % 5), r=.8), 1500), .04), .03, -13), (pip(["D5", "A4", "E5", "F#5", "B4", "A4", "D5", "F#5"][i], r, .15, 2200), .045, -2), (pip(["A5", "E5", "B5", "D6", "F#5", "D5", "F#5", "A5"][i], r, .1, 2600), .06, -10), sec=.45)
def stroke_(i, hz, top, r): return whoosh(top * 4, r, (0, hz * .7), (top, hz * 1.25), (top * 4, hz * .7), wide=1.3, pink=1.0, up=.25)


@snd("m_wand_hit", 8, -26, far=14, kind="hit", spread=.04, what="Spark strikes: a small soft tick of light")
def f(i, r): return mix((strike(band(ref("impactPunch_heavy_00%d" % (i % 5), r=[1.5, 1.4, 1.6, 1.45, 1.55, 1.35, 1.65, 1.5][i]), 200, 3200), .035), 0, 0), (pip(["A5", "E6", "D6", "F#5", "B5", "D6", "A5", "E6"][i], r, .07), 0, -8), (blast(.1, r, 3600, 500, .03, .02), 0, -9), sec=.24)
@snd("m_staff_hit", 8, -24.5, far=16, kind="hit", spread=.04, what="The staff's spark strikes: a push with a little more behind it")
def f(i, r): return mix((strike(band(ref("impactPunch_heavy_00%d" % (i % 5), r=[1.1, 1.0, 1.15, 1.05, .95, 1.12, 1.02, .98][i]), 130, 2600), .055), 0, 0), (pip(["D5", "A5", "F#5", "E5", "B4", "D5", "A4", "E5"][i], r, .11, 2400), 0, -8), (blast(.16, r, 2800, 350, .05, .03), 0, -8), sec=.34)


@snd("m_fireball_cast", 4, -27, far=14, what="Fireball gathers: fire is drawn into the hands, breathes faster and brighter; holds 2.2 s")
def f(i, r):
    s = 2.3; return mix((env(fire(s, i, r), (0, -22), (.25, -8), (1.6, -2), (2.05, 0), (s, -14)), 0, 0), (env(breath(s, r, 170, 1500), (0, -24), (.3, -6), (1.9, 0), (s, -16)), 0, -3), (env(whoosh(s, r, (0, 260), (1.2, 500), (2.0, 1500), (s, 1900), wide=1.1, amp=((0, -30), (1, -12), (2.0, 0), (s, -20))), (0, 0), (s, 0)), 0, -5), (env(hum(s, r, ["D3", "A3", "D4"], 700, .35, 0, 7), (0, -30), (.5, -6), (2, 0), (s, -20)), 0, -9), (crackle(s, r, 34, when=np.sqrt), 0, -12))


@snd("m_fireball_fly", 3, -27, far=18, loop=1, near=-26, what="Fireball on its way: a rushing flame (loops)")
def f(i, r): x = mix((fire(1.9, i, r, 90, 7000), 0, 0), (breath(1.9, r, 210, 1700), 0, 0)); return loop(x[:int(1.8 * SR)], .3)


@snd("m_fireball_go", 5, -23, far=16, what="Fireball leaves the hand: a whoof")
def f(i, r): return mix((whoosh(.45, r, (0, 300), (.09, 1300), (.45, 400), wide=1.4, pink=.9, up=.2), 0, 0), (blast(.3, r, 3500, 250, .1, .05), .02, -4), (env(fire(.5, i, r), (0, -10), (.06, 0), (.5, -30)), 0, -5))


@snd("m_fireball_hit", 5, -18.5, far=20, kind="hit", what="Fireball strikes: a thump of hot air, a slap, flames rolling away")
def f(i, r): return burst(i, r, .75, 1.0)


@snd("burn_tick", 4, -31, far=12, what="Burning: a lick of flame, for each second of harm")
def f(i, r): return mix((env(fire(.4, i, r, 250), (0, -20), (.05, 0), (.4, -30)), 0, 0), (crackle(.25, r, 7), 0, -7), (whoosh(.3, r, (0, 500), (.1, 1200), (.3, 600), up=.3), 0, -5))


@snd("m_frostbolt_cast", 4, -28, far=14, what="Frostbolt gathers: frost creeps over glass, small bells close in; holds 2 s")
def f(i, r):
    s = 2.1; sing = norm(sum(modes(BD.hz(BD.midi(n)), s, r, [(1, 0), (2.0, -20)], 30, .003) for n in ("A5", "E6", "B5")), 0)
    return mix((env(sing, (0, -30), (.5, -8), (1.8, 0), (s, -16)), 0, -8), (twinkle(s - .3, r, COLD, 26, when=np.sqrt, fall=.22), 0, -3), (env(arcs(s, r, 150, 2500, 10000, np.sqrt, 14), (0, -10), (s, 0)), 0, -9), (whoosh(s, r, (0, 900), (1.8, 3200), (s, 3600), wide=1.0, amp=((0, -24), (.4, -10), (1.8, 0), (s, -18))), 0, -7), (env(hum(s, r, ["A3", "E4"], 900, .2, 0, 4), (0, -30), (.6, -6), (s, -8)), 0, -14))


@snd("m_frostbolt_fly", 3, -29, far=18, loop=1, near=-28, what="Frostbolt on its way: cold air and a thin ring (loops)")
def f(i, r): s = 2.2; return loop(mix((whoosh(s, r, (0, 2400), (1, 2900), (s, 2400), wide=.8, amp=((0, 0), (s, 0))), 0, -2), (twinkle(s - .7, r, COLD, 26, fall=.16), 0, -3), (hum(s, r, ["E5", "B5"], 3000, .4, 0, 9), 0, -16))[:int(1.5 * SR)], .3)


@snd("m_frostbolt_go", 5, -24, far=16, what="Frostbolt leaves the hand: a whip of cold air")
def f(i, r): return mix((whoosh(.32, r, (0, 1200), (.07, 4200), (.32, 1800), wide=.9, up=.2), 0, 0), (chime_up([["E6", "B6"], ["F#6", "C#7"], ["A6", "E7"]][i], .03, .14, r=r), .02, -7), (arcs(.2, r, 16, 3000, 11000), 0, -10))


@snd("m_frostbolt_hit", 5, -19, far=20, kind="hit", what="Frostbolt strikes: ice cracks, thick glass rings, splinters fall")
def f(i, r): return crack_ice(i, r, .5, 1.0)


@snd("m_thunderbolt_cast", 4, -27.5, far=14, what="Thunderbolt gathers: a hum that climbs, sparks that gather; holds 2 s")
def f(i, r):
    s = 2.1; t = T(s); ph = 2 * np.pi * np.cumsum(73.4 * 2 ** (t / s * 1.0)) / SR; w = sum(np.sin(k * ph) / k ** .8 * (1 if k * 146 < 7000 else 0) for k in range(1, 30)); w = lowpass(norm(w, 0) * (.6 + .4 * np.sign(np.sin(2 * np.pi * (18 + 14 * t) * t))), 2600)
    return mix((env(w, (0, -30), (.4, -9), (1.8, 0), (s, -18)), 0, -6), (env(arcs(s, r, 170, 1300, 9000, np.sqrt, 14), (0, -8), (s, 0)), 0, -2), (whoosh(s, r, (0, 500), (1.8, 2600), (s, 2800), wide=1.1, amp=((0, -26), (1, -10), (1.9, 0), (s, -14))), 0, -7), (twinkle(s - .3, r, ["D6", "A6", "E7"], 9, when=np.sqrt, fall=.15), 0, -13))


@snd("m_thunderbolt_go", 5, -22, far=18, kind="hit", what="Thunderbolt leaves the hand: a snap and a rip through the air")
def f(i, r): return lowpass(mix((zap(.22, r, 3600, 320, .45, .06), 0, 0), (arcs(.3, r, 34, 1200, 6500, lambda u: u ** 1.5), 0, -5), (whoosh(.3, r, (0, 2400), (.3, 600), wide=1.2, up=.1), 0, -2), (boom(.15, 260, 110, .05), 0, -7)), 7500)


@snd("m_thunderbolt_hit", 5, -18, far=22, kind="hit", what="Thunderbolt strikes: the crack, the torn tone that falls, a hum left in the air")
def f(i, r): return snap(i, r, .55, 1.0)


@snd("m_thunderbolt_jump", 3, -21, far=20, kind="hit", what="A crit leaps on to the next one: a short bright arc")
def f(i, r): return lowpass(mix((zap(.2, r, 3400, 380, .5, .05), 0, 0), (arcs(.35, r, 40, 1200, 6500, lambda u: u ** 1.8), 0, -5), (glass(["A5", "D6", "E6"][i], .4, r, .12), 0, -9), (boom(.14, 240, 100, .045), 0, -7)), 7500)


@snd("static_charge", 3, -29, far=10, what="A Static Charge comes: a small tick of power that stays")
def f(i, r): return mix((arcs(.16, r, 12), 0, -2), (glass(["A6", "D7", "E7"][i], .4, r, .12, TINE), 0, -5), (env(hum(.35, r, ["A4"], 2500, .2, .3), (0, -20), (.05, 0), (.35, -30)), 0, -12))


@snd("static_full", 1, -25, far=10, what="Five Static Charges: the hum is full, let them go")
def f(i, r): return mix((arcs(.5, r, 40, when=np.sqrt), 0, -4), (chime_up(CALL, .07, .3, TINE, r), 0, -2), (env(hum(.8, r, ["D4", "A4"], 2200, .5, .3, 11), (0, -24), (.35, 0), (.8, -26)), 0, -8))


# ---------------------------------------------------------------- the rest of his book, in the order he learns it

@snd("m_kindled_mind", 1, -25, far=14, what="Kindled Mind: a warm light opens behind the brow; harp and a breath of fire")
def f(i, r): return hall(mix((notes("D5", "A5", "E6", "F#6", gap=.1, inst="harp"), .1, -4), (env(breath(1.6, r, 220, 1300), (0, -30), (.35, 0), (1.6, -34)), 0, -5), (twinkle(1.0, r, SWEET, 14, fall=.4), .25, -8), (env(hum(1.9, r, ["D4", "A4", "F#4"], 900, .15), (0, -30), (.4, 0), (1.9, -36)), 0, -8)), 1.2, -12)


@snd("m_frost_ring", 3, -16.5, far=26, kind="hit", what="Frost Ring: the ground freezes outwards; a deep crack, then ice running off")
def f(i, r): return hall(mix((crack_ice(i, r, .8, 1.7), 0, 0), (boom(.5, 120, 44, .14), 0, -4), (whoosh(.9, r, (0, 3200), (.2, 2400), (.9, 5200), wide=1.1, up=.12), 0, -4), (env(ref("icecrack_%d" % (i + 1), a=.0, b=1.6, lo=400), (0, 0), (1.2, -20), (1.6, -40)), .04, -6), (shards(1.1, r, 34, when=lambda u: u ** 1.2), .05, -5)), .8, -13, 7000)


@snd("frozen", 3, -24, far=16, kind="hit", what="Someone is frozen fast: ice closes")
def f(i, r): return mix((strike(highpass(ref("crack_%d" % (i + 1), r=1.7), 900), .03), 0, -2), (chime_up([["E6", "B6", "E7"], ["F#6", "C#7", "F#7"], ["A5", "E6", "C#7"]][i], .035, .2, r=r, rise=-1), 0, -5), (arcs(.35, r, 60, 2500, 10000, lambda u: u), 0, -5))


@snd("shatter", 4, -18, far=20, kind="hit", what="The ice round someone breaks")
def f(i, r): return mix((crack_ice(i + 1, r, .7, 1.3), 0, 0), (shards(.8, r, 40, when=lambda u: u ** 1.3), .01, -3))


@snd("m_blink", 3, -21, far=18, what="Blink: air folds shut and opens somewhere else")
def f(i, r):
    a = turned(whoosh(.22, r, (0, 3800), (.22, 700), wide=1.1, up=.05)); g = turned(chime_up(["F#7", "D7", "A6"], .03, .1, r=r))
    return mix((a, 0, -2), (g[-int(.25 * SR):], 0, -9), (whoosh(.34, r, (0, 500), (.05, 2600), (.34, 700), wide=1.3, up=.12), .2, 0), (boom(.2, 190, 70, .05), .2, -6), (chime_up([["D6", "A6"], ["E6", "B6"], ["F#6", "A6"]][i], .035, .25, r=r), .21, -7), (twinkle(.4, r, SWEET, 8, fall=.15, when=lambda u: u ** 2), .22, -12))


@snd("m_chain_lightning_cast", 2, -26.5, far=16, what="Chain Lightning gathers: a hum in two strings that beat, sparks running; holds 1.8 s")
def f(i, r):
    s = 1.9; return mix((env(hum(s, r, ["D3", "A3", "D4", "E4"], 2400, .5, .5, 13), (0, -26), (.4, -6), (1.6, 0), (s, -16)), 0, -5), (env(arcs(s, r, 220, 1100, 9000, np.sqrt, 14), (0, -6), (s, 0)), 0, 0), (whoosh(s, r, (0, 400), (1.6, 3000), (s, 3400), wide=1.2, amp=((0, -28), (1.7, 0), (s, -12))), 0, -6))


@snd("m_chain_lightning_hit", 5, -16.5, far=26, kind="hit", what="Chain Lightning strikes each: a harder crack than the bolt, and thunder under it")
def f(i, r): return mix((snap(i, r, .7, 1.35), 0, 0), (env(far_roll(1.1, r, .1), (0, 0), (1.1, -24)), .02, -9))


@snd("m_cinderbrand", 3, -22, far=18, kind="hit", what="Cinderbrand: a hot iron set down; hiss, then embers")
def f(i, r): return mix((blast(.4, r, 7500, 900, .16, .12), 0, -3), (strike(band(ref("impactPunch_heavy_00%d" % i, r=1.2), 200, 4000), .04), 0, -2), (env(fire(.7, i, r, 200), (0, 0), (.7, -26)), 0, -5), (crackle(.6, r, 24, when=lambda u: u ** 1.4), .02, -8), (glass(["D5", "E5", "A4"][i], .5, r, .12, BAR), 0, -14))


@snd("m_discharge", 3, -16.5, far=24, kind="hit", what="Discharge: all charges let go at once, round about")
def f(i, r): return mix((snap(i, r, .7, 1.4), 0, 0), (whoosh(.5, r, (0, 4500), (.5, 500), wide=1.5, up=.04), 0, -5), (chime_up(["D7", "A6", "D6"], .02, .2, TINE, r), 0, -12), (arcs(.8, r, 70, 1200, 9000, lambda u: u ** 1.6), .02, -4))


@snd("m_frost_ward", 2, -21, far=16, what="Frost Ward: a shield of ice closes round him, piece by piece")
def f(i, r): return hall(mix(*[(mix((strike(highpass(ref("impactMining_00%d" % (j % 5), r=1.7 + .1 * j), 500), .03), 0, -6), (glass(n, .9, r, .4), 0, -4)), .06 * j, 1.2 * j - 5) for j, n in enumerate(["A4", "E5", "B5", "E6", "A6"])], (whoosh(.7, r, (0, 1200), (.35, 3600), (.7, 2000), up=.45), 0, -6), (twinkle(.6, r, COLD, 14, fall=.3), .25, -9)), 1.0, -13, 7000)


@snd("ward_hit", 3, -22, far=14, kind="hit", what="The ward takes a blow: thick ice, unbroken")
def f(i, r): return mix((strike(highpass(ref("impactMining_00%d" % i, r=1.3), 250), .05), 0, 0), (glass(["E5", "A5", "B5"][i], .5, r, .15), 0, -5), (arcs(.15, r, 14, 2500, 10000, lambda u: u ** 2), 0, -9))


@snd("ward_break", 2, -17.5, far=20, kind="hit", what="The ward is broken through")
def f(i, r): return mix((crack_ice(i, r, .9, 1.6), 0, 0), (shards(1.0, r, 44, when=lambda u: u ** 1.2), .01, -2), (glass("D5", .7, r, .2), 0, -9))


@snd("m_hush", 2, -20, far=18, kind="hit", what="Hush: a word is taken out of the air; everything is drawn in and shut")
def f(i, r): return mix((boom(.3, 210, 80, .08), 0, -4), (glass(["A5", "G5"][i], .5, r, .1, BELL), 0, -5), (norm(tf(noise(.55, r, .8), lambda f, t: -10 * np.log10(1 + (f / (300 + 7000 * np.exp(-t / .07))) ** 4) - 40 * t), 0), 0, -2), (turned(whoosh(.3, r, (0, 3000), (.3, 600), up=.05)), .02, -9))


@snd("cast_break", 3, -21, far=18, kind="hit", what="A cast is broken: it cracks and drops")
def f(i, r): return mix((strike(ref("crack_%d" % (i + 1), r=1.2), .04), 0, -2), (norm(env(modes(620 - 60 * i, .4, r, [(1, 0), (1.5, -4), (2.2, -8)], .12) * 1, (0, 0), (.4, -20)), 0), 0, -6), (whoosh(.35, r, (0, 2600), (.35, 300), wide=1.2, up=.05), 0, -4), (arcs(.2, r, 16, when=lambda u: u ** 2), 0, -9))


@snd("cast_fail", 1, -27, what="The cast does not come: a puff")
def f(i, r): return mix((whoosh(.25, r, (0, 900), (.25, 250), up=.1), 0, 0), (strike(lowpass(ref("impactSoft_heavy_001"), 700), .05), 0, -5))


@snd("m_blizzard_loop", 1, -24, far=30, loop=1, what="Blizzard: wind that howls high, ice falling without end (loops, 7 s)")
def f(i, r):
    s = 8.0; w = steady(over(raw("blizzard_1"), s, r), .5); return loop(mix((band(w, 150, 6000), 0, 0), (whoosh(s, r, (0, 1200), (2, 2200), (4, 1300), (6, 2500), (s, 1200), wide=.6, amp=((0, -3), (2, 0), (4, -4), (6, 0), (s, -3))), 0, -5), (twinkle(s - .8, r, COLD, 90, fall=.16, soft=14), 0, -5), (arcs(s, r, 260, 2500, 10000, big=16), 0, -10)), 1.0)


@snd("m_blizzard_hit", 5, -22, far=20, kind="hit", what="One spear of ice of the Blizzard lands")
def f(i, r): return mix((crack_ice(i, r, .35, .8), 0, 0), (strike(lowpass(ref("impactSoft_heavy_00%d" % i, r=.9), 600), .05), 0, -5))


@snd("m_wellspring_loop", 1, -26, far=12, loop=1, what="Wellspring: water of light rises; bowls, harp far off, a brook (loops)")
def f(i, r):
    s = 6.6; h = mix(*[(note("harp", n, .55, 1.4), .75 * j, -r.uniform(0, 3)) for j, n in enumerate(["D4", "A4", "E5", "F#5", "A4", "D5", "A5", "E5"])], sec=s); return loop(mix((h, 0, -6), (hum(s, r, ["D4", "A4", "D5"], 1100, .2, 0, .8), 0, -9), (twinkle(s - .8, r, SWEET, 34, fall=.5), 0, -8), (band(over(raw("bubbles_1"), s, r), 200, 5000), 0, -9)), .6)


@snd("m_wellspring_end", 1, -22, far=12, what="The well is full: the call, rising")
def f(i, r): return hall(mix((notes(*CALL, gap=.075), 0, -2), (twinkle(.7, r, SWEET, 14, fall=.4), .15, -8)), 1.1, -11)


@snd("m_wildfire", 3, -17, far=24, kind="hit", what="Wildfire: a burst, and the flames run off to all sides")
def f(i, r): return mix((burst(i, r, .9, 1.35), 0, 0), (whoosh(1.0, r, (0, 500), (.2, 1500), (1.0, 700), wide=1.4, pink=.9, up=.25), .03, -4), (env(ref("firecatch_%d" % (i + 1), a=1.0, b=2.2, lo=150), (0, -8), (.15, 0), (1.2, -30)), .05, -4), (crackle(1.0, r, 44), .05, -8))


@snd("m_meteor_cast", 1, -25, far=22, what="Meteor is called: the sky answers from far off; holds 1.7 s")
def f(i, r): s = 1.8; return mix((env(hum(s, r, ["D2", "A2", "D3"], 420, .3, 0, 9), (0, -26), (1.5, 0), (s, -10)), 0, -2), (env(breath(s, r, 130, 1100), (0, -26), (1.6, 0), (s, -14)), 0, -3), (whoosh(s, r, (0, 3000), (s, 500), wide=.9, amp=((0, -34), (1.6, 0), (s, -8))), 0, -6), (chime_up(["D5", "A5", "E6"], .4, .5, BELL, r), .1, -14))


@snd("m_meteor_fall", 1, -20, far=60, what="The rock comes down, 1 s: a roar that falls towards you")
def f(i, r): s = 1.15; return mix((whoosh(s, r, (0, 2200), (.7, 900), (s, 260), wide=1.2, pink=1, amp=((0, -34), (.5, -14), (1.0, 0), (s, -10))), 0, 0), (env(fire(s, 1, r, 80), (0, -30), (1.0, 0), (s, -12)), 0, -3), (env(modes(430, s, r, [(1, 0), (1.01, -3)], 9) * 1, (0, -30), (.9, 0), (s, -20)), 0, -22))


@snd("m_meteor_hit", 3, -12.5, far=70, kind="hit", what="Meteor lands: the greatest blow of fire; ground, stone and flame")
def f(i, r): return hall(mix((burst(i, r, 1.6, 2.2), 0, 0), (boom(1.2, 95, 34, .32), 0, -1), (strike(ref("impactMining_00%d" % i, r=.45), .2), 0, -4), (env(ref("earthfall_%d" % (i + 1), a=0, b=2.2), (0, 0), (2.2, -30)), .05, -6), (env(far_roll(2.2, r), (0, 0), (2.2, -26)), .02, -8), (crackle(1.6, r, 60, when=lambda u: u ** 1.4), .06, -10)), 1.1, -14, 2500)


@snd("m_meteor_loop", 1, -29, far=16, loop=1, what="The burning crater (loops)")
def f(i, r): s = 6.8; return loop(mix((steady(over(raw("bsb_3322"), s, r), .4), 0, 0), (breath(s, r, 120, 900), 0, -7)), .8)


@snd("m_crystal_tomb", 1, -18, far=20, what="Crystal Tomb: he is shut in crystal; a great bell of glass that hangs")
def f(i, r): return hall(mix((crack_ice(1, r, .5, 1.5), 0, -5), (chime_up(["A4", "E5", "A5", "C#6", "E6"], .05, 1.1, r=r, rise=-.5), .02, 0), (whoosh(.8, r, (0, 4000), (.2, 1500), (.8, 3000), up=.12), 0, -6), (env(hum(1.8, r, ["A3", "E4"], 900, .2), (0, -20), (.2, 0), (1.8, -34)), 0, -9)), 1.6, -10, 6000)


@snd("m_crystal_tomb_loop", 1, -31, far=12, loop=1, what="Inside the crystal: a held ring (loops)")
def f(i, r): s = 5; return loop(mix((hum(s, r, ["A4", "E5", "A5"], 1500, .25, 0, .7), 0, 0), (twinkle(s - .8, r, COLD, 16, fall=.6), 0, -8)), .8)


@snd("m_crystal_tomb_end", 1, -18, far=20, kind="hit", what="The crystal bursts open")
def f(i, r): return mix((crack_ice(2, r, .9, 1.6), 0, 0), (shards(1.1, r, 44), .01, -2), (chime_up(CALL, .05, .4, r=r), .03, -7))


@snd("m_ball_lightning", 2, -21, far=20, what="Ball Lightning is let go: it swells up humming")
def f(i, r): return mix((env(hum(.8, r, ["D3", "A3", "A4"], 2600, .5, .5, 16), (0, -20), (.15, 0), (.8, -26)), 0, 0), (zap(.3, r, 2600, 300, .4, .09), 0, -5), (arcs(.7, r, 60, when=lambda u: u ** 1.5), 0, -3), (whoosh(.5, r, (0, 400), (.12, 1800), (.5, 600), up=.2), 0, -5))


@snd("m_ball_lightning_loop", 1, -25, far=22, loop=1, what="The ball drifts: a hum that turns and spits (loops)")
def f(i, r): s = 3.4; return loop(mix((hum(s, r, ["D3", "D4", "A3"], 2000, .5, .5, 6), 0, 0), (arcs(s, r, 170, 1200, 8000), 0, -1)), .5)


@snd("m_ball_lightning_hit", 4, -22.5, far=20, kind="hit", what="The ball strikes one near by")
def f(i, r): return mix((zap(.16, r, 3800, 500, .6, .04), 0, 0), (arcs(.3, r, 34, when=lambda u: u ** 2), 0, -1), (boom(.12, 220, 90, .04), 0, -7))


@snd("m_stormcaller", 1, -14.5, far=40, kind="hit", what="Stormcaller: he calls the storm down; a great stroke, thunder rolls off")
def f(i, r): return hall(mix((snap(0, r, 1.0, 1.9), 0, 0), (env(ref("lib:weather/thunder", a=0, b=3.0), (0, 0), (3, -24)), 0, -3), (chime_up(CALL, .09, .5, BELL, r), .12, -12)), 1.2, -14, 3000)


@snd("m_stormcaller_loop", 1, -27, far=20, loop=1, what="The storm over him: wind, hum, far thunder (loops)")
def f(i, r): s = 8; return loop(mix((band(over(raw("bsb_0146"), s, r), 80, 2500), 0, -2), (hum(s, r, ["D2", "A2", "D3"], 700, .4, .3, 3), 0, -5), (env(far_roll(5, r), (0, -10), (1, 0), (5, -30)), 1.2, -5), (arcs(s, r, 120, 1200, 8000), 0, -8)), 1.0)


@snd("m_stormcaller_hit", 4, -18, far=24, kind="hit", what="The storm strikes one")
def f(i, r): return mix((snap(i + 1, r, .6, 1.2), 0, 0), (env(far_roll(.9, r, .1), (0, 0), (.9, -26)), .01, -9))


@snd("m_glacier_orb", 2, -20, far=20, what="Glacier Orb is let go: a ball of ice grinds off")
def f(i, r): return mix((whoosh(.7, r, (0, 600), (.15, 2400), (.7, 1200), up=.2), 0, -1), (crack_ice(i, r, .4, 1.1), 0, -4), (env(ref("stonegrind_%d" % (i + 1), a=.2, b=1.2, r=1.5, lo=300), (0, -6), (.2, 0), (.65, -30)), 0, -5), (chime_up(["E5", "B5", "E6"], .05, .4, r=r), .03, -7))


@snd("m_glacier_orb_loop", 1, -25, far=22, loop=1, what="The orb rolls: ice over stone, cold air, glass (loops)")
def f(i, r): s = 4.2; return loop(mix((steady(over(band(rate(raw("stonegrind_1"), 1.5), 250, 7000), s, r), .5), 0, -2), (whoosh(s, r, (0, 1900), (2, 2600), (s, 1900), wide=.8, amp=((0, 0), (s, 0))), 0, -4), (twinkle(s - .8, r, COLD, 44, fall=.2), 0, -4)), .6)


@snd("m_glacier_orb_shard", 4, -25, far=18, what="The orb throws a shard: a thin whistle of ice")
def f(i, r): return mix((whoosh(.2, r, (0, 5200), (.2, 2400), wide=.6, up=.12), 0, 0), (glass(["E7", "B6", "C#7", "F#7"][i], .3, r, .08), 0, -6))


@snd("m_glacier_orb_hit", 2, -16, far=28, kind="hit", what="The orb bursts")
def f(i, r): return hall(mix((crack_ice(i, r, 1.0, 1.9), 0, 0), (boom(.5, 130, 45, .15), 0, -4), (shards(1.2, r, 50, when=lambda u: u ** 1.3), .01, -2)), .8, -14, 6000)


@snd("m_phoenix_cast", 1, -25, far=20, what="Phoenix is called: wings of flame beat faster; holds 1.7 s")
def f(i, r): s = 1.8; b = mix(*[(whoosh(.3, r, (0, 350), (.12, 900), (.3, 400), wide=1.2, pink=1, up=.35), a, 1.2 * j - 9) for j, a in enumerate((0, .34, .64, .9, 1.13, 1.33, 1.5))], sec=s); return mix((b, 0, 0), (env(fire(s, 1, r), (0, -24), (1.6, 0), (s, -14)), 0, -3), (chime_up(CALL, .32, .5, BELL, r), .2, -12))


@snd("m_phoenix", 1, -15, far=50, kind="hit", what="Phoenix: a bird of fire opens its wings; its cry is the call, on horns of glass")
def f(i, r):
    c = ref("lib:zite/skargard/falcon_far" if "zite/skargard/falcon_far" in CRY else "gull2_1", r=.8, a=0, b=1.2); return hall(mix((burst(1, r, 1.4, 1.7), 0, 0), (chime_up(CALL, .1, .9, BELL, r), .1, -4), (hall(band(c, 700, 6000), 1.4, -3), .12, -9), (whoosh(1.4, r, (0, 400), (.3, 1600), (1.4, 500), wide=1.4, pink=.9, up=.25), .05, -4)), 1.3, -12, 4000)


@snd("m_phoenix_attack", 3, -21, far=22, what="The phoenix strikes: a wing of flame")
def f(i, r): return mix((whoosh(.4, r, (0, 400), (.12, 1700), (.4, 500), wide=1.3, pink=.9, up=.3), 0, 0), (burst(i, r, .4, .8), .11, -4))


@snd("m_phoenix_end", 1, -20, far=30, what="The bird goes out, or gives its life for his: embers rise, and the call")
def f(i, r): return hall(mix((env(fire(1.8, 1, r), (0, 0), (1.8, -34)), 0, -4), (notes(*CALL, gap=.14, sec=2), .1, -2), (chime_up(["D6", "A6", "E7", "F#7"], .14, .7, r=r), .1, -8), (crackle(1.6, r, 40), 0, -10)), 1.5, -10)


@snd("m_time_warp", 1, -18, far=26, what="Time Warp: a clock runs fast, the air bends upward, then all is quicker")
def f(i, r):
    t = 0; L = []
    for j in range(15): L.append((strike(highpass(ref("impactWood_medium_00%d" % (j % 5), r=2.2 + .06 * j), 900), .015), t, -8 + .4 * j)); t += .16 * .86 ** j + .02
    return hall(mix(*L, (whoosh(1.4, r, (0, 300), (1.0, 4000), (1.4, 5000), wide=.9, amp=((0, -26), (1.0, 0), (1.4, -30))), 0, -3), (mix(*[(glass(n, 1.0, r, .5, BELL), .1 * j, 0) for j, n in enumerate(["D5", "E5", "A5", "D6", "E6", "A6", "D7"])]), .3, -5), (boom(.5, 160, 60, .14), 1.0, -6)), 1.2, -12)


@snd("m_cataclysm_cast", 1, -21, far=40, what="Cataclysm: fire, frost and thunder gather at once; holds 2.2 s")
def f(i, r): s = 2.3; return mix((env(hum(s, r, ["D2", "A2", "D3", "E3"], 800, .5, .3, 8), (0, -26), (2, 0), (s, -10)), 0, 0), (env(fire(s, 1, r), (0, -26), (2, 0), (s, -14)), 0, -3), (env(arcs(s, r, 260, 1100, 9000, np.sqrt, 14), (0, -10), (s, 0)), 0, -3), (twinkle(s - .3, r, COLD, 40, when=np.sqrt, fall=.25), 0, -5), (whoosh(s, r, (0, 250), (2, 3000), (s, 3500), wide=1.4, amp=((0, -30), (2.1, 0), (s, -8))), 0, -3))


@snd("m_cataclysm_loop", 1, -20, far=60, loop=1, what="The sky comes down: storm, fire and ice together (loops; the blows are m_meteor_hit, m_blizzard_hit, m_stormcaller_hit)")
def f(i, r): s = 9; return loop(mix((band(steady(over(raw("bsb_3115"), s, r), .8), 30, 1500), 0, 0), (band(steady(over(raw("blizzard_2"), s, r), .6), 200, 6000), 0, -4), (steady(over(raw("bsb_3322"), s, r), .4), 0, -4), (arcs(s, r, 300, 1100, 8000, big=16), 0, -5), (hum(s, r, ["D2", "A2"], 500, .4, .2, 3), 0, -6)), 1.0)


@snd("m_combustion", 2, -14, far=30, kind="hit", what="Combustion: a fire crit takes the air with it")
def f(i, r): return mix((burst(i, r, 1.0, 1.6), 0, 0), (snap(1, r, .2, .8), 0, -7), (crackle(.9, r, 50), .03, -7))


@snd("m_ice_lance", 3, -19, far=22, kind="hit", what="Ice Lance: one long splinter through and through")
def f(i, r): return mix((whoosh(.18, r, (0, 6000), (.18, 2500), wide=.6, up=.05), 0, -4), (crack_ice(i, r, .4, .8), .012, 0), (glass(["E6", "F#6", "B6"][i], .7, r, .3), .012, -5))


@snd("m_overload", 2, -16, far=28, kind="hit", what="Overload: the charges run through him; a double stroke")
def f(i, r): return mix((snap(i, r, .5, 1.1), 0, -2), (snap(i + 1, r, .7, 1.4), .11, 0), (chime_up(["A6", "D7"], .11, .2, TINE, r), 0, -12))


# ---------------------------------------------------------------- what all share

@snd("heal", 3, -23, far=16, what="Healed: warm, rising; harp and soft glass")
def f(i, r): L = [["D5", "F#5", "A5", "D6"], ["A4", "D5", "F#5", "A5"], ["F#5", "A5", "B5", "D6"]][i]; return hall(mix((notes(*L, gap=.07, v=.7), 0, 0), (twinkle(.8, r, SWEET, 12, fall=.4), .1, -8), (env(hum(1.1, r, ["D4", "A4"], 900, .1), (0, -24), (.25, 0), (1.1, -30)), 0, -9), (whoosh(.8, r, (0, 900), (.4, 2200), (.8, 1500), up=.4), 0, -12)), 1.0, -12)


@snd("mana", 2, -25, far=12, what="Mana comes back: a drop and its rings")
def f(i, r): return hall(mix((ref("drop_%d" % (i + 1), r=1.1), 0, -5), (chime_up([["A5", "E6"], ["D6", "A6"]][i], .08, .4, r=r), .02, -3), (twinkle(.5, r, SWEET, 7, fall=.35), .1, -10)), .9, -12)


@snd("dazed", 2, -23, far=14, kind="hit", what="Dazed: a dull knock, and stars")
def f(i, r): return mix((strike(ref("impactWood_heavy_00%d" % (i + 1), r=.8, hi=2500), .06), 0, 0), (mix(*[(glass(n, .6, r, .2, TINE), .09 * j, -2 * j) for j, n in enumerate(["B6", "A6", "B6", "A6", "B6"])]), .05, -9))


@snd("silenced", 1, -23, far=14, what="Silenced: the voice shuts")
def f(i, r): return mix((turned(whoosh(.3, r, (0, 2600), (.3, 500), up=.05)), 0, 0), (strike(lowpass(ref("impactSoft_heavy_002", r=.8), 800), .08), .27, -1), (glass("G5", .3, r, .06, BAR), .27, -10))


@snd("slowed", 2, -27, far=12, what="Slowed: steps that sink")
def f(i, r): return mix((whoosh(.6, r, (0, 1400), (.6, 250), wide=.9, up=.15), 0, 0), (mix(*[(glass(n, .5, r, .15, BAR), .12 * j, -2 * j) for j, n in enumerate(["E5", "D5", "B4"])]), 0, -8))


@snd("poison_tick", 3, -30, far=10, what="Poison: a small seethe")
def f(i, r): return mix((env(band(over(raw("bubbles_%d" % (i + 1)), .4, r), 300, 5000), (0, -14), (.05, 0), (.4, -30)), 0, 0), (blast(.3, r, 5000, 2000, .1, .2), 0, -9))


@snd("bleed_tick", 3, -31, far=10, what="Bleeding: a small wet drop")
def f(i, r): return mix((strike(ref("drop_%d" % (i + 3), r=.8, hi=4000), .06), 0, 0), (strike(lowpass(ref("squish_0%d" % (i + 3), r=1.2 + .1 * i), 2500), .05), 0, -8))


@snd("shadow_hit", 4, -20, far=20, kind="hit", what="A blow of shadow: the light goes out of the air")
def f(i, r): return mix((boom(.45, 170, 48, .13), 0, -1), (norm(tf(noise(.6, r, 1.0), lambda f, t: -10 * np.log10(1 + (f / (250 + 4500 * np.exp(-t / .06))) ** 4) - 30 * t), 0), 0, 0), (env(hum(.6, r, ["D3", "G#3", "A3"], 1500, .6, .3, 19), (0, 0), (.6, -30)), 0, -7), (strike(ref("impactPunch_heavy_00%d" % i, r=.8), .06), 0, -3))


@snd("shadow_cast", 2, -26, far=16, what="Shadow gathers: whispers drawn inwards; holds 2 s")
def f(i, r): s = 2.1; w = band(turned(over(rate(raw("leanwhisper_%d" % (i + 1)), .7), s, r)), 400, 6000); return mix((env(hall(w, 1.0, -4)[:int(s * SR)], (0, -24), (1.8, 0), (s, -14)), 0, -3), (env(hum(s, r, ["D3", "G#3", "D4"], 900, .5, .2, 7), (0, -26), (1.7, 0), (s, -16)), 0, 0), (whoosh(s, r, (0, 1800), (s, 350), wide=1.1, amp=((0, -26), (1.8, 0), (s, -14))), 0, -4))


@snd("shadow_go", 2, -24, far=16, what="A bolt of shadow leaves")
def f(i, r): return mix((whoosh(.4, r, (0, 250), (.1, 1100), (.4, 300), wide=1.3, pink=1, up=.2), 0, 0), (env(hum(.4, r, ["D3", "G#3"], 1100, .5, .3, 23), (0, -6), (.08, 0), (.4, -30)), 0, -5))


@snd("nature_cast", 2, -27, far=14, what="A spell of leaf and root gathers; holds 2 s")
def f(i, r): s = 2.1; return mix((env(over(raw("bushbrush_%d" % (i + 1)), s, r), (0, -18), (1.8, 0), (s, -16)), 0, -2), (mix(*[(note("kalimba", n, .6, 1), .22 * j, j - 9) for j, n in enumerate(["D4", "A4", "D5", "E5", "A5", "D6", "E6", "A6"])], sec=s), 0, -4), (whoosh(s, r, (0, 600), (1.8, 2000), (s, 2300), amp=((0, -26), (1.8, 0), (s, -14))), 0, -6))


@snd("nature_hit", 4, -20.5, far=18, kind="hit", what="A blow of leaf and pollen")
def f(i, r): return mix((strike(ref("impactSoft_heavy_00%d" % i, r=1.1), .06), 0, 0), (strike(highpass(ref("footstep_grass_00%d" % i), 400), .1), 0, -2), (note("kalimba", ["D5", "A5", "E5", "F#5"][i], .8, .6)[:int(.6 * SR)], 0, -6), (blast(.25, r, 6000, 1200, .09, .06), 0, -6))


@snd("water_hit", 4, -20, far=20, kind="hit", what="A blow of water")
def f(i, r): return mix((ref("splash_%d" % (i + 1)), 0, 0), (strike(ref("impactPunch_heavy_00%d" % i, r=.9, hi=2500), .05), 0, -1), (boom(.2, 160, 70, .06), 0, -7))


@snd("holy_hit", 3, -19, far=20, kind="hit", what="A blow of light")
def f(i, r): return mix((strike(ref("impactPunch_heavy_00%d" % i, r=1.1), .04), 0, -2), (chime_up([["D6", "A6", "D7"], ["E6", "B6", "E7"], ["F#6", "A6", "D7"]][i], .012, .4, BELL, r), 0, -1), (blast(.3, r, 9000, 1500, .09, .05), 0, -6))


@snd("proc_flaming", 3, -23.5, far=16, what="Flaming, on the weapon: a gust of fire with the blow")
def f(i, r): return burst(i, r, .4, .7)
@snd("proc_frozen", 3, -23.5, far=16, what="Frozen, on the weapon")
def f(i, r): return crack_ice(i, r, .3, .7)
@snd("proc_thundering", 3, -23.5, far=16, what="Thundering, on the weapon")
def f(i, r): return snap(i, r, .3, .7)




CRY = {q for q in __import__("kit")._lib()}
if __name__ == "__main__": run()
