"""What falls and flies, hands at work, scrolls, bags (Melvin, SD, 2026-12-30, after Robin's additions). A drop is the Zite's call, D A E' F#', thrown upward and left open; whoever takes the piece hears it come home (loot_* in glass.py).
    python sfx/zw/finds.py [names]"""
from kit import *
from glass import tick, ting, paper, cloth, celesta, run_, dust, CALL
import zite as _Z      # the choirs, the celesta and the rubbed glasses of our own


def spring(r, sec=.16, lo=500, hi=2600): return whoosh(sec, r, (0, lo), (sec, hi), wide=1.1, pink=.5, up=.55)      # it leaps out of the body
FLY = dict(common=.62, uncommon=.74, rare=.94, epic=1.18, legendary=1.60)      # seconds in the air (Roland, GD, 2026-12-30; ARC in his drops.gd): a parabola, so the top is at half of it, where the piece is drawn largest. The peak lies there
def chord(inst, L, v, sec): return mix(*[(note(inst, n, v, sec), .008 * j, 0) for j, n in enumerate(L)])


# ---------------------------------------------------------------- what falls (Robin: "flashy", "surprised and happy")

@snd("drop_common", 6, -28, far=14, spread=.07, what="A plain piece springs out: a small tick of wood, no tune in it")
def f(i, r): return mix((strike(highpass(ref("impactWood_medium_00%d" % (i % 5), r=[2.1, 2.3, 1.95, 2.45, 2.2, 1.85][i]), 350), .02), .035, 0), (spring(r, .06, 700, 1900), 0, -12), (modes([523, 587, 494, 659, 554, 440][i], .16, r, BAR, .03), .035, -11))
@snd("drop_uncommon", 4, -22.5, far=20, spread=.0, what="Uncommon springs out: two warm notes up, D and A, on harp and wood")
def f(i, r): g = FLY["uncommon"] / 2 - .02; w = lambda n, v: mix((note("harp", n, v, 1.3), 0, 0), (modes(BD.hz(BD.midi(n)), .7, r, TINE, .2), 0, -5)); return mix((spring(r, .34), 0, -13), (w("D4", .7), .02, -2.5), (w("A4", .8), .02 + g, 0), (ting(["A5", "D6", "A5", "E6"][i], .6, .14, TINE, r), .02 + g, -15))
@snd("drop_rare", 3, -18.5, far=32, spread=.0, what="Rare springs out: a glitter that runs up and hangs in the air; he looks up")
def f(i, r):
    top = [["D5", "A5", "E6"], ["D5", "A5", "E6"], ["D5", "A5", "E6"]][i]; up = [["A6", "D7", "E7"], ["B6", "D7", "F#7"], ["A6", "E7", "F#7"]][i]
    o = FLY["rare"] / 2; k = (o - .03) / 2
    return hall(mix((spring(r, .4), 0, -8), (run_(top, k, 1.6, None, r), .03, 0), (run_(["D4", "A4", "E5"], k, 1.6, "harp", r), .03, -3), (note("harp", "E5", .85, 1.6), o, -2), (mix(*[(glass(n, 1.1, r, .4, GLASS), .05 * j, -j) for j, n in enumerate(up)]), o, -3), (twinkle(1.0, r, ["D6", "F#6", "A6", "B6", "D7", "E7", "F#7"], 28, when=lambda u: u ** 1.6, fall=.3), o - .02, -3)), 1.1, -11, 7000)
@snd("drop_epic", 2, -15.5, far=50, spread=.0, what="Epic springs out: the whole call leaps up, strings and women's voices open under it; one stops for it")
def f(i, r):
    o = FLY["epic"] / 2; k = .15; a = o - 3 * k
    return hall(mix((spring(r, .54, 400, 4200), 0, -5), (run_(CALL, k, 2.0, None, r), a, 1), (run_(["D4", "A4", "E5", "F#5"], k, 2.1, "harp", r), a, -2), (chord("violins", ["D4", "A4", "F#5"], .75, 1.7), o, -5), (env(chord("choirwa", ["D4", "A4", "F#5"], .6, 1.8), (0, -14), (.18, 0), (1.8, -5)), o, -5), (chord("horn", ["D3", "A3"], .55, 1.4), o, -9),
                    (modes(BD.hz(74 if i == 0 else 78), 2.2, r, BELL, 1.0), o, -9), (strike(lowpass(skin("bdrum", 0), 220)[:SR], .35), o, -7), (twinkle(1.8, r, ["D6", "F#6", "A6", "B6", "D7", "E7", "F#7", "A7"], 56, when=lambda u: u ** 1.4, fall=.35), o - .05, -3)), 1.6, -10, 6500)
@snd("drop_legendary", 1, -13, far=90, spread=.0, hold=1, what="Legendary: a breath drawn as it rises; at the top it opens, bell, harps, voices; the call on horns comes to its last note as the piece touches the ground, and light falls for a long while")
def f(i, r):
    o = FLY["legendary"] / 2; k = (FLY["legendary"] - o - .02) / 3; wide = mix((chord("choirwa", ["D4", "A4", "D5", "F#5"], .8, 3.4), 0, 0), (chord("violins", ["A4", "D5", "F#5", "A5"], .85, 3.3), 0, -1), (chord("cellos", ["D3", "A3"], .8, 3.3), 0, -3), (chord("choirm", ["D3", "A3"], .7, 3.2), 0, -4))
    breath = env(turned(hall(wide[:int(1.4 * SR)], 1.0, -4, 6000)[int(.05 * SR):int(.80 * SR)]), (0, -32), (.4, -13), (.72, 0), (.75, -50))
    run = ["D4", "E4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5", "B5", "D6", "E6", "F#6", "A6"]
    call = mix((note("horn", "D3", .8, k + .1), 0, -2), (note("horn", "A3", .85, k + .1), k, -1), (note("horn", "E4", .9, k + .06), 2 * k, 0), (note("horn", "F#4", .95, 2.6), 3 * k, 2), (note("horn", "D4", .8, 2.5), 3 * k, -2), (strike(lowpass(skin("bdrum", 0), 220)[:SR], .45), 3 * k, 0), (modes(73.4, 3.4, r, BELL, 1.5), 3 * k, -7))
    opened = mix((modes(73.4, 4.2, r, BELL, 1.9), 0, -3), (modes(BD.hz(74), 3.6, r, BELL, 1.5), .0, -3), (mix(*[(glass(n, 2.4, r, .9, GLASS), 0, 0) for n in ("D6", "A6", "D7")]), 0, 0), (chord("harp", ["D4", "A4", "D5", "A5"], .95, 2.6), 0, 1), (strike(lowpass(skin("bdrumhard", 0), 260)[:SR * 2], .7), 0, -3), (mix(*[(note("harp", n, .85, 2.6), .026 * j, 0) for j, n in enumerate(run)]), .01, 1), (env(wide, (0, -4), (.06, 0), (2.0, -2), (3.4, -14)), 0, -6),
                 (call, .02, -3), (run_(["D6", "A6", "E7", "F#7"], k, 2.4, None, r), .02, 1), (skin("cymsoft", 0)[:int(3 * SR)], 0, -8), (twinkle(3.6, r, ["D6", "E6", "F#6", "A6", "B6", "D7", "E7", "F#7", "A7"], 130, when=lambda u: u ** 1.25, fall=.45), .05, -1),
                 (run_(["A6", "F#7", "D7"], .3, 2.2, None, r), 2.0, -5))
    return mix((mix((breath, 0, 0), (whoosh(.75, r, (0, 300), (.68, 3600), (.75, 4200), wide=1.3, amp=((0, -34), (.71, 0), (.75, -40))), 0, -5), (twinkle(.66, r, ["A5", "D6", "F#6", "A6"], 18, when=np.sqrt, fall=.12), 0, -8)), 0, 1), (hall(opened, 2.6, -8, 6500), o, 0))
@snd("drop_land", 4, -27, far=14, spread=.06, what="The piece comes down softly beside the body")
def f(i, r): return mix((strike(ref("impactSoft_heavy_00%d" % i, r=1.45), .05), 0, 0), (strike(ref("footstep_grass_00%d" % (i + 1), r=1.3, lo=300), .05), .004, -4), (tick(i, 1.4, .014), .002, -9), (cloth(i, 1.3), .02, -13), sec=.22)


# ---------------------------------------------------------------- hands at work: three strokes and it is done; what is made is green, so it ends on the green one's two notes

def snip(r, i): a = whoosh(.13, r, (0, 2600), (.1, 6200), (.13, 6800), wide=.7, pink=.1, up=.8); return mix((a, 0, 0), (strike(highpass(ref("impactMetal_light_00%d" % (i % 5), r=1.7), 1800), .018), .115, 1), (cloth(i, .9), .05, -7))
def quill(r, sec, many=3):
    """A nib over paper: short strokes, each a scratch that trembles."""
    y = np.zeros(int((sec + .1) * SR)); at = np.sort(r.uniform(0, sec * .82, many * 3))
    for a in at: d = r.uniform(.05, .13); n = noise(d, r, .2); t = np.arange(len(n)) / SR; n = n * (.55 + .45 * np.sign(np.sin(2 * np.pi * r.uniform(70, 130) * t))) * np.hanning(len(n)) ** .5; i_ = int(a * SR); m = min(len(n), len(y) - i_); y[i_:i_ + m] += n[:m] * r.uniform(.5, 1)
    return norm(band(y, 1700, 6800, 2), 0)
def made(i, r, inst="harp"): return mix((note(inst, "D4", .7, .7), 0, 0), (note(inst, "A4", .8, .8), .1, 1), (celesta("D6", .8, .5, r), .2, -10), (dust(.4, r, 5), .15, -16))

@snd("ui_craft_smith", 3, -23.5, what="The smith: three strokes on the anvil, a hiss in the water, done")
def f(i, r):
    k = [(0, 1, 2), (1, 3, 0), (2, 0, 4)][i]
    return hall(mix(*[(strike(ref("lib:work/anvil:%d" % q, r=[1, 1.03, .98][j], lo=250), .3), .42 * j + r.uniform(0, .02), [-2, -1, 0][j]) for j, q in enumerate(k)], (env(whoosh(.6, r, (0, 5200), (.6, 1500), wide=1.6, pink=.3, up=.06), (0, 0), (.6, -26)), 1.2, -9), (made(i, r), 1.36, -5)), .5, -16, 3500)
@snd("ui_craft_tailor", 3, -25.5, what="The tailor: two snips of the shears, a cloth drawn through, done")
def f(i, r): return hall(mix((snip(r, i), 0, 0), (snip(r, i + 1), .36, 0), (cloth(i, .75), .7, 3), (whoosh(.3, r, (0, 900), (.3, 3200), wide=.6, pink=.3, up=.8), .72, -5), (snip(r, i + 2), 1.06, 0), (made(i, r), 1.3, -4)), .4, -18, 4000)
@snd("ui_craft_scribe", 3, -26, what="The scribe: a nib over paper, three lines, a seal set down, done")
def f(i, r): return hall(mix((paper(i, .9), 0, -5), (quill(r, .34), .08, 3), (quill(r, .36), .48, 3), (quill(r, .26, 2), .9, 3), (strike(ref("impactWood_medium_00%d" % (1 + i), r=1.05, hi=2600), .06), 1.22, 1), (made(i, r), 1.36, -3)), .4, -18, 4500)


# ---------------------------------------------------------------- scrolls: a held breath, and then

@snd("scroll_read", 3, -27, what="A scroll is laid on a piece: it unrolls, and a breath is held for 0.8 s")
def f(i, r):
    g = mix(*[(note("glasses", n, .6, 1.0), 0, 0) for n in (["A4", "E5"], ["A4", "D5"], ["B4", "E5"])[i]]); g = env(g[:int(.86 * SR)], (0, -24), (.78, 0), (.82, -4), (.86, -50))
    return mix((paper(i, .78), 0, 0), (paper(i + 1, .7), .11, -4), (g, 0, 1), (env(twinkle(.8, r, ["A5", "B5", "E6", "A6"], 12, when=np.sqrt, fall=.1), (0, -12), (.76, 0), (.86, -40)), 0, -8), sec=.88)
@snd("scroll_took", 3, -22, what="It took: the light goes into the piece, and there is one star more")
def f(i, r): t = [["A5", "D6", "F#6"], ["A5", "E6", "A6"], ["B5", "D6", "A6"]][i]; return hall(mix((strike(ref("impactMetal_light_00%d" % i, r=1.25, lo=700), .1), 0, -10), (run_(t, .06, 1.6, None, r), 0, 0), (run_(["D4", "A4", "D5"], .05, 1.7, "harp", r), 0, -1), (dust(.9, r, 20), .1, -7), (glass("D7", 1.4, r, .5, BELL), .2, -10)), 1.0, -12, 7000)
@snd("scroll_lost", 3, -27.5, what="It did not take: a small oh, and the page is dust. Never a punishment")
def f(i, r): a, b = [("F#5", "E5"), ("E5", "D5"), ("A5", "F#5")][i]; return hall(mix((note("kalimba", a, .6, .5), 0, 0), (note("kalimba", b, .5, 1.2), .15, -1.5), (paper(i, 1.25), .06, -8), (whoosh(.7, r, (0, 2600), (.7, 500), wide=1.2, pink=.5, up=.12), .12, -13)), .7, -14)


# ---------------------------------------------------------------- bags on their pegs

@snd("bag_open", 4, -30, what="One of the hung bags is opened: a flap, a strap")
def f(i, r): return mix((ref(["handleSmallLeather2", "handleSmallLeather", "beltHandle1", "clothBelt2"][i], r=1.12, lo=170, hi=5500), 0, 0), (cloth(i, 1.15), .04, -5))
@snd("bag_hang", 3, -26.5, what="A bag is hung on its peg: leather, wood, and it swings to rest")
def f(i, r): return mix((ref(["beltHandle1", "beltHandle2", "clothBelt"][i], lo=130, hi=5500), 0, 0), (strike(ref("impactWood_medium_00%d" % i, r=1.25, hi=4000), .06), .16, -1), (strike(ref("impactSoft_heavy_00%d" % i, r=1.2), .08), .17, 0), (ref(["handleSmallLeather", "handleSmallLeather2", "clothBelt2"][i], r=.9, lo=150, hi=4500), .3, -9), (ting("D5", .5, .12, TINE, r), .18, -13))


if __name__ == "__main__": import kit; kit.FLAT = True; kit.run()
