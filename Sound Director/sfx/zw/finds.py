"""What falls and flies, hands at work, scrolls, bags (Melvin, SD, 2026-12-30, after Robin's additions). A drop is the Zite's call, D A E' F#', thrown upward and left open; whoever takes the piece hears it come home (loot_* in glass.py).
    python sfx/zw/finds.py [names]"""
from kit import *
from glass import tick, ting, paper, cloth, celesta, run_, dust, CALL
import zite as _Z      # the choirs, the celesta and the rubbed glasses of our own


def spring(r, sec=.16, lo=500, hi=2600): return whoosh(sec, r, (0, lo), (sec, hi), wide=1.1, pink=.5, up=.55)      # it leaps out of the body
def chord(inst, L, v, sec): return mix(*[(note(inst, n, v, sec), .008 * j, 0) for j, n in enumerate(L)])


# ---------------------------------------------------------------- what falls (Robin: "flashy", "surprised and happy")

@snd("drop_common", 6, -31, far=14, spread=.07, what="A plain piece springs out: a small tick of wood, no tune in it")
def f(i, r): return mix((strike(highpass(ref("impactWood_medium_00%d" % (i % 5), r=[2.1, 2.3, 1.95, 2.45, 2.2, 1.85][i]), 350), .02), .035, 0), (spring(r, .06, 700, 1900), 0, -12), (modes([523, 587, 494, 659, 554, 440][i], .16, r, BAR, .03), .035, -11))
@snd("drop_uncommon", 4, -25.5, far=20, spread=.0, what="Uncommon springs out: two warm notes up, D and A, on harp and wood")
def f(i, r): g = [.095, .085, .105, .09][i]; w = lambda n, v: mix((note("harp", n, v, 1.3), 0, 0), (modes(BD.hz(BD.midi(n)), .7, r, TINE, .2), 0, -5)); return mix((spring(r, .1), 0, -13), (w("D4", .7), .02, -1.5), (w("A4", .8), .02 + g, 0), (ting(["A5", "D6", "A5", "E6"][i], .6, .14, TINE, r), .02 + g, -15))
@snd("drop_rare", 3, -21.5, far=32, spread=.0, what="Rare springs out: a glitter that runs up and hangs in the air; he looks up")
def f(i, r):
    top = [["D5", "A5", "E6"], ["D5", "A5", "E6"], ["D5", "A5", "E6"]][i]; up = [["A6", "D7", "E7"], ["B6", "D7", "F#7"], ["A6", "E7", "F#7"]][i]
    return hall(mix((spring(r, .14), 0, -8), (run_(top, .062, 1.6, None, r), .03, 0), (run_(["D4", "A4", "E5"], .062, 1.6, "harp", r), .03, -3), (mix(*[(glass(n, 1.1, r, .4, GLASS), .055 * j, -j) for j, n in enumerate(up)]), .22, -7), (twinkle(1.0, r, ["D6", "F#6", "A6", "B6", "D7", "E7", "F#7"], 26, when=lambda u: u ** 1.6, fall=.3), .2, -4)), 1.1, -11, 7000)
@snd("drop_epic", 2, -18.5, far=50, spread=.0, what="Epic springs out: the whole call leaps up, strings and women's voices open under it; one stops for it")
def f(i, r):
    a = .16; o = a + .24
    return hall(mix((spring(r, .22, 400, 4200), 0, -5), (run_(CALL, .072, 2.0, None, r), a, 2), (run_(["D4", "A4", "E5", "F#5"], .072, 2.1, "harp", r), a, -1), (chord("violins", ["D4", "A4", "F#5"], .75, 1.7), o, -5), (env(chord("choirwa", ["D4", "A4", "F#5"], .6, 1.8), (0, -14), (.18, 0), (1.8, -5)), o, -5), (chord("horn", ["D3", "A3"], .55, 1.4), o, -9),
                    (modes(BD.hz(74 if i == 0 else 78), 2.2, r, BELL, 1.0), o, -9), (strike(lowpass(skin("bdrum", 0), 220)[:SR], .35), o, -7), (twinkle(1.8, r, ["D6", "F#6", "A6", "B6", "D7", "E7", "F#7", "A7"], 56, when=lambda u: u ** 1.4, fall=.35), o - .05, -3)), 1.6, -10, 6500)
@snd("drop_legendary", 1, -16, far=90, spread=.0, hold=1, what="Legendary: half a second of drawn breath, silence, and then it opens: bell, harps, the call on horns, voices, light that falls for a long while")
def f(i, r):
    o = .56; wide = mix((chord("choirwa", ["D4", "A4", "D5", "F#5"], .8, 3.4), 0, 0), (chord("violins", ["A4", "D5", "F#5", "A5"], .85, 3.3), 0, -1), (chord("cellos", ["D3", "A3"], .8, 3.3), 0, -3), (chord("choirm", ["D3", "A3"], .7, 3.2), 0, -4))
    breath = env(turned(hall(wide[:int(1.1 * SR)], 1.0, -4, 6000)[int(.05 * SR):int(.53 * SR)]), (0, -34), (.3, -11), (.46, 0), (.48, -50))
    run = ["D4", "E4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5", "B5", "D6", "E6", "F#6", "A6"]
    call = mix((note("horn", "D3", .8, .4), 0, -2), (note("horn", "A3", .85, .4), .17, -1), (note("horn", "E4", .9, .36), .34, 0), (note("horn", "F#4", .95, 2.6), .51, 1), (note("horn", "D4", .8, 2.5), .53, -3))
    opened = mix((modes(73.4, 4.2, r, BELL, 1.9), 0, -5), (modes(BD.hz(74), 3.6, r, BELL, 1.5), .0, -8), (strike(lowpass(skin("bdrumhard", 0), 260)[:SR * 2], .7), 0, -3), (mix(*[(note("harp", n, .85, 2.6), .026 * j, 0) for j, n in enumerate(run)]), .01, 1), (env(wide, (0, -10), (.12, 0), (2.0, -2), (3.4, -14)), .02, -6),
                 (call, .06, -4), (run_(["D6", "A6", "E7", "F#7"], .17, 2.4, None, r), .06, 1), (skin("cymsoft", 0)[:int(3 * SR)], 0, -8), (twinkle(3.6, r, ["D6", "E6", "F#6", "A6", "B6", "D7", "E7", "F#7", "A7"], 130, when=lambda u: u ** 1.25, fall=.45), .05, -1),
                 (run_(["A6", "F#7", "D7"], .3, 2.2, None, r), 2.0, -5))
    return mix((mix((breath, 0, 0), (whoosh(.48, r, (0, 300), (.42, 3600), (.48, 4200), wide=1.3, amp=((0, -34), (.44, 0), (.48, -40))), 0, -5), (twinkle(.4, r, ["A5", "D6", "F#6", "A6"], 12, when=np.sqrt, fall=.12), 0, -8)), 0, 1), (hall(opened, 2.6, -8, 6500), o, 0))
@snd("drop_land", 4, -30, far=14, spread=.06, what="The piece comes down softly beside the body")
def f(i, r): return mix((strike(ref("impactSoft_heavy_00%d" % i, r=1.45), .05), 0, 0), (strike(ref("footstep_grass_00%d" % (i + 1), r=1.3, lo=300), .05), .004, -4), (tick(i, 1.4, .014), .002, -9), (cloth(i, 1.3), .02, -13), sec=.22)


import kit as _K
if __name__ == "__main__": run()
