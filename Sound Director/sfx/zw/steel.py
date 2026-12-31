"""Steel, blows, and the Warrior's book (Melvin, SD, 2026-12-30). Real recordings for the body of everything; the slap is the loudest moment and the first; swings are air that rises to the blow. His magic is ember and brass:
low drums, horns, a ring of iron, never a synth alone.
    python sfx/zw/steel.py [names]"""
from kit import *


def sw(name, k, rate_=1.0):
    """The k-th loudest swing of a recording of many, with its breath before and after."""
    L = sorted(events(name, -26, .1, .05), key=lambda e: -e[2]); a, b, _ = L[k % min(6, len(L))]; return ref(name, a=max(0, a - .07), b=b + .1, r=rate_, lo=90, tail=.08)
def flesh(i, big=1.0, wet=-9): return mix((ref("slap_%02d" % (1 + i * 3 % 19), r=1 / big ** .4), 0, 0), (strike(ref("impactPunch_heavy_00%d" % (i % 5), r=1.05 / big), .07 * big), 0, -3), (strike(lowpass(ref("lowpunch_%d" % (1 + i % 9), r=1 / big), 900), .1 * big), 0, -4), (strike(ref("meat_%d" % (1 + i % 5), r=1.0, lo=400), .07), .004, wet), sec=.35 * big)
def iron(i, r_=1.0, ring=.22): return strike(ref("impactMetal_medium_00%d" % (i % 5), r=r_), ring)
def blade(i, r_=1.0, ring=.3): return strike(highpass(ref("impactMetal_light_00%d" % (i % 5), r=r_), 700), ring)
def thud(i, r_=.7, t=.16): return strike(lowpass(ref("impactSoft_heavy_00%d" % (i % 5), r=r_), 1200), t)
def air_(sec, r, lo, top, wide=1.0, up=.55): return whoosh(sec, r, (0, lo), (sec * up, top), (sec, lo * 1.3), wide=wide, pink=.8, up=up)
def ember(sec, r): return norm(band(over(steady(raw("campfire_1"), .3), sec, r), 200, 8000), 0)
def brass(L, sec, r, v=.8): return mix(*[(note("horn", n, v, sec), .012 * j, -1.5 * j) for j, n in enumerate(L)])
def ground(i, r, sec=1.0, size=1.0): return mix((highpass(strike(ref("impactMining_00%d" % (i % 5), r=.75 / size ** .5), .12 * size), 110), 0, 0), (strike(ref("impactPlank_medium_00%d" % (i % 5), r=.7 / size ** .5, lo=120), .1 * size), 0, -3), (strike(band(ref("slap_%02d" % (1 + i), r=.6), 300, 3500), .05), 0, -4), (boom(.6 * size, 130 / size ** .5, 48, .13 * size), 0, -7), (thud(i, .7 / size ** .5, .2 * size), 0, -6), (env(ref("rocksfall_%d" % (1 + i % 6), a=0, b=sec, lo=150), (0, 0), (sec, -26)), .02, -4), sec=sec)


# ---------------------------------------------------------------- swings and what they meet

# His plain blow goes on by itself every 2 to 3.6 s (Robin, 2026-12-31) and is the survival game's: so its swings are what he liked there (Baldr's craft/sound.md): a low "whoom" that rises to the blow and is gone, no noise
# through a narrow filter. All from one recording of a man with a sabre, 17 clean strokes of it, each with a tone of its own; tuned to the weapon as Skargard's were (seax 590, axe 380, club 310, great axe 245 Hz), and Skargard's own swish under each.
STROKES = [(19.078, 1070), (8.404, 1152), (18.778, 915), (13.766, 570), (11.494, 995), (10.874, 1042), (18.418, 1060), (4.614, 1050), (13.350, 727), (14.150, 557), (7.976, 717), (17.504, 585), (5.466, 722), (3.020, 937), (2.676, 535), (.974, 912), (19.960, 1000)][:16]
def stroke(k, hz, top, rise=.05, gone=.05, lo=110):
    """The k-th stroke of the blade, its tone brought to hz, loudest at second `top`: up 38 dB in the last `rise` seconds, down 20 dB `gone` after."""
    t, own = STROKES[k % 16]; q = hz / own; x = raw("Sabre Swing"); y = highpass(rate(x[int((t - .16) * SR):int((t + .2) * SR)], q), lo, 3); e = frames(weighted(y), .012, .002); m = int((int(e.argmax()) * .002 + .006) * SR); n = int(top * SR)
    y = y[m - n:] if m >= n else np.pad(y, (n - m, 0)); y = y[:int((top + gone * 4) * SR)]; return norm(fade(env(y, (0, -46), (max(.001, top - rise), -30), (top - rise * .35, -5), (top, 0), (top + gone * .4, -3), (top + gone, -20), (top + gone * 4, -50)), .004, .03), 0)
def swish(name, i, top, r_=1.0, gone=.05):
    """Skargard's own swing (Baldr's library, world/fight), loudest at the same moment."""
    y = raw("lib:fight/%s:%d" % (name, i)); y = rate(y, r_) if r_ != 1 else y; e = frames(weighted(y), .012, .002); m = int((int(e.argmax()) * .002 + .006) * SR); n = int(top * SR); y = y[m - n:] if m >= n else np.pad(y, (n - m, 0)); return norm(fade(env(y[:int((top + gone * 4) * SR)], (0, -30), (top * .5, -6), (top, 0), (top + gone, -12), (top + gone * 4, -46)), .004, .03), 0)
def edge(k, top, r_=1.0): return stroke([0, 1, 5, 6, 7, 13, 4, 15][k % 8], 1500 * r_, top, .035, .03, 700)      # what a thin blade adds: a whisper over the whoom


@snd("swing_light", 8, -25, far=14, spread=.04, what="A sword in one hand: a short low whoom that rises to the blow, a whisper of edge; loudest at 0.09 s")
def f(i, r): return mix((stroke([3, 9, 11, 14, 8, 10, 12, 2][i], [540, 590, 515, 565, 610, 530, 575, 500][i], .09), 0, 0), (swish("swish", i, .09, [1, 1.05, .96, 1.02, 1.08, .94, .98, 1.04][i]), 0, -5), (edge(i, .09, [1, 1.08, .95, 1.04, .9, 1.1, .97, 1.02][i]), 0, -11))
@snd("swing_blunt", 8, -24.5, far=14, spread=.04, what="An axe or a mace in one hand: a head on a haft, rounder and lower; loudest at 0.10 s")
def f(i, r): return mix((stroke([14, 3, 9, 11, 12, 8, 10, 2][i], [370, 345, 395, 330, 380, 355, 405, 340][i], .10, .06, .055), 0, 0), (swish("swish_heavy", i, .10, [1.2, 1.12, 1.25, 1.08, 1.18, 1.15, 1.28, 1.1][i], .055), 0, -5), (stroke([9, 14, 3, 8, 10, 11, 2, 12][i], [640, 590, 680, 560, 650, 610, 700, 580][i], .10, .05, .04), 0, -9))
@snd("swing_heavy", 8, -23, far=18, spread=.04, what="A greatsword: long and low with a broad edge; loudest at 0.14 s")
def f(i, r): return mix((stroke([11, 9, 3, 14, 10, 12, 8, 13][i], [355, 330, 380, 345, 315, 365, 340, 390][i], .14, .08, .07), 0, 0), (swish("swish_heavy", i, .14, [1, .95, 1.06, .98, .92, 1.03, .96, 1.08][i], .07), 0, -5), (stroke([3, 14, 11, 9, 8, 10, 12, 2][i], [620, 580, 660, 600, 550, 640, 590, 680][i], .14, .06, .055), 0, -6), (edge(i + 3, .14, [.85, .9, .8, .88, .82, .92, .86, .8][i]), 0, -14))
@snd("swing_great", 8, -22.5, far=20, spread=.04, what="A great axe or a great mace: all of him behind it, slow, deep, the haft in his hands; loudest at 0.20 s")
def f(i, r): return mix((stroke([3, 9, 14, 11, 3, 14, 9, 11][i], [245, 262, 232, 252, 226, 268, 238, 256][i], .20, .12, .10, 80), 0, 0), (swish("swish_great", i, .20, [1, 1.05, .95, 1.02, .92, 1.08, .97, 1.04][i], .10), 0, -5), (stroke([14, 11, 9, 3, 12, 10, 8, 14][i], [470, 500, 445, 485, 430, 510, 455, 490][i], .20, .10, .08), 0, -5), (strike(ref("beltHandle%d" % (1 + i % 2), r=.75, lo=150, hi=2200), .06), .02, -21))


# What the blade says on a body: the hits of Skargard, whose blows these are (Baldr's library, world/fight; "The new music and sounds are great", Robin, 2026-12-28). The slap leads; mine of 2026-12-30 were two thirds under 250 Hz: a bump
def lands_(name, i, r_, weight=-13, big=1.0): return mix((raw("lib:fight/%s:%d" % (name, i)) if r_ == 1 else rate(raw("lib:fight/%s:%d" % (name, i)), r_), 0, 0), (strike(ref("impactPunch_heavy_00%d" % (i % 5), r=1.1 / big), .05 * big), 0, weight), (strike(ref("slap_%02d" % (1 + i * 3 % 19), r=[1, .9, 1.1][i % 3]), .03), .001, -9), sec=.4)
@snd("strike_flesh", 10, -19.5, far=18, near=-17, round=1.5, kind="hit", what="A sword meets hide or skin: a sharp slap, a little weight")
def f(i, r): return mix((lands_("hit", i, 1 if i < 6 else [.94, 1.06, .91, 1.09][i - 6]), 0, 0), (blade(i, 1.2, .06), 0, -13))
@snd("strike_flesh_axe", 10, -19, far=18, near=-16.5, round=1.5, kind="hit", what="An axe in one hand bites")
def f(i, r): return mix((lands_("hit_axe", i, 1 if i < 5 else [.93, 1.07, .95, 1.05, .9][i - 5], -17), 0, 0), (blade(i, .95, .05), 0, -14))
@snd("strike_flesh_mace", 10, -19, far=18, near=-16.5, round=1.5, kind="hit", what="A mace in one hand lands: blunt, bone under it")
def f(i, r): return mix((lands_("hit_mace", i, 1 if i < 5 else [.92, 1.06, .94, 1.04, .9][i - 5], -14, 1.1), 0, 0), (strike(ref("impactWood_medium_00%d" % (i % 5), r=1.2), .04), 0, -9))
@snd("strike_flesh_heavy", 10, -17.5, far=20, near=-16, round=1.5, kind="hit", what="A greatsword or a great axe: the same slap, twice the body")
def f(i, r): return mix((lands_("hit_great", i, 1 if i < 5 else [.93, 1.06, .95, 1.04, .9][i - 5], -17, 1.3), 0, 0), (boom(.2, 150, 60, .06), 0, -18), (blade(i, .8, .08), 0, -14))
@snd("strike_flesh_maul", 10, -17.5, far=20, near=-16, round=1.5, kind="hit", what="A great mace lands: the heaviest, dull iron, all of it at once")
def f(i, r): return mix((lands_("hit_maul", i, 1 if i < 5 else [.93, 1.06, .95, 1.04, .9][i - 5], -15, 1.4), 0, 0), (lands_("hit_mace", i + 2, .82, -20), 0, -2), (boom(.22, 140, 52, .07), 0, -15))
# What he takes himself, every two seconds of a fight: not the sound of what he gives, so that the ear knows whose blow it was; duller and softer
@snd("struck_plate", 10, -21.5, far=16, near=-21, kind="hit", what="He is struck, in plate: a dull knock, the plates give, straps")
def f(i, r): return mix((lowpass(raw("lib:fight/hit_padded:%d" % i), 1800), 0, -3), (strike(band(ref("impactMetal_medium_00%d" % (i % 5), r=[.72, .8, .66, .76, .7, .84, .62, .78, .74, .68][i]), 200, 2400), .045), 0, 0), (strike(ref("impactPunch_heavy_00%d" % ((i + 2) % 5), r=1.0, lo=120), .06), 0, -5), (strike(ref("beltHandle%d" % (1 + i % 2), r=[1, .9, 1.1][i % 3], lo=300, hi=3000), .05), .02, -12), sec=.35)
@snd("struck_cloth", 10, -22, far=16, near=-21, kind="hit", what="He is struck, in cloth: a soft thud, breath out of the robe")
def f(i, r): return mix((lowpass(rate(raw("lib:fight/hurt:%d" % i), 1 if i < 5 else [.93, 1.06, .96, 1.04, .9][i - 5]), 2200), 0, 0), (cloth_(i, 1.1), 0, -10), sec=.32)
@snd("strike_wood", 4, -20, far=18, near=-17.5, round=1.5, kind="hit", what="Steel meets wood: treants, shields of bark, chests")
def f(i, r): return mix((ref("ax_hit_log_%02d" % (1 + i) if "ax_hit_log_%02d" % (1 + i) in W else "wood_hit_0%d" % (1 + i)), 0, 0), (strike(ref("impactWood_heavy_00%d" % i), .08), 0, -2), (blade(i, 1.1, .05), 0, -13), sec=.4)
@snd("strike_stone", 4, -20, far=20, near=-17.5, kind="hit", what="Steel meets stone: golems, crystal; a hard tick, grit and a ring")
def f(i, r): return mix((strike(ref("impactMining_00%d" % i, r=1.05, lo=170), .09), 0, 0), (blade(i, 1.0, .16), 0, -5), (bit("bsb_1022", i, r=1.2, lo=600), .015, -12), sec=.5)
@snd("strike_armour", 5, -19, far=20, near=-17.5, kind="hit", what="Steel meets plate: a hard clank with weight behind")
def f(i, r): return mix((iron(i, .9, .16), 0, 0), (blade(i, .85, .22), 0, -4), (strike(ref("impactPunch_heavy_00%d" % i, r=.9), .07), 0, -3), sec=.55)
@snd("strike_slime", 5, -20, far=18, near=-17.5, round=1.5, kind="hit", what="Steel meets slime: a slap on jelly, and it wobbles")
def f(i, r): return mix((ref("squish_0%d" % (2 + i), r=.95), 0, 0), (ref("slap_%02d" % (2 + i), r=.8), 0, -2), (thud(i, .8, .1), 0, -4), sec=.45)
@snd("strike_bone", 4, -20, far=18, near=-17.5, kind="hit", what="Steel meets bone: dry, cracking")
def f(i, r): return mix((bit("crack0%d" % (1 + i), 0, r=1.15, most=.4), 0, 0), (strike(ref("impactWood_medium_00%d" % i, r=1.5), .05), 0, -2), (strike(ref("impactPunch_heavy_00%d" % i, r=1.1), .05), 0, -5), sec=.4)
@snd("strike_ghost", 4, -21, far=18, near=-18.5, kind="hit", what="Steel meets what is hardly there: a breath, a glass, cold")
def f(i, r): return mix((strike(ref("impactPunch_heavy_00%d" % i, r=.8, hi=1500), .07), 0, 0), (glass(["A5", "E6", "D6", "F#6"][i], .8, r, .25), 0, -5), (whoosh(.5, r, (0, 1400), (.5, 400), up=.05), 0, -4))


@snd("crit", 4, -15.5, far=26, near=-15, round=1.5, kind="hit", what="A great blow: goes on top of the strike; a deep punch, a bright edge")
def f(i, r): return mix((raw("lib:fight/hit_great:%d" % (i + 1)), 0, 0), (raw("lib:fight/hit:%d" % (i + 2)), 0, -3), (boom(.35, 170, 48, .1), 0, -13), (iron(i, .8, .12), 0, -7), (blade(i, .9, .25), 0, -9), (blast(.2, r, 7000, 800, .06, .03), 0, -8), sec=.6)


@snd("miss", 6, -30, far=12, near=-29, what="It goes past: the end of the swing, dull, a real blade and hardly any noise")
def f(i, r): return mix((highpass(lowpass(sw(["Seax Swing", "Axe Swing", "Dagger Swing", "Sabre Swing", "Axe Swing", "Spear Swing"][i], [2, 2, 2, 2, 4, 2][i], [.9, .85, .85, .88, .8, .82][i]), 2600), 220), 0, 0), (air_(.3, r, 300, 1000, .8, .35), 0, -9))
@snd("dodge", 3, -26, far=12, what="Out of the way: cloth and a foot")
def f(i, r): return mix((air_(.28, r, 350, 1100, .9, .35), 0, 0), (ref("cloth%d" % (1 + i), lo=300), .02, -3), (strike(ref("footstep_grass_00%d" % i), .08), .16, -6), sec=.4)
# His dodge, on Ctrl every three seconds of play (Robin, 2026-12-30): six takes, soft; the push, cloth that turns over, the foot that catches him
def roll_(i, r): return mix((strike(lowpass(ref("footstep_grass_00%d" % (i % 5), r=.9), 2500), .07), 0, -5), (cloth_(i, [1.0, .92, 1.08, .96, 1.04, .88][i]), .01, 0), (cloth_(i + 2, [.8, .86, .82, .9, .78, .84][i]), .13, -4), (air_(.3, r, 280, 900, .9, .4), 0, -6), (thud(i, 1.0, .07), .25 + r.uniform(0, .03), -6), (strike(ref("footstep_grass_00%d" % ((i + 2) % 5), r=.95, hi=4000), .06), .27 + r.uniform(0, .03), -5), sec=.5)
def cloth_(i, r_=1.0): return ref("cloth%d" % (1 + i % 4), r=r_, lo=180, hi=5500)
@snd("dodge_roll", 6, -27.5, spread=.05, what="He rolls out of the way: a push, cloth, a foot that catches him")
def f(i, r): return roll_(i, r)
@snd("dodge_roll_plate", 6, -27, spread=.05, what="The same in plate: small irons settle with him")
def f(i, r): return mix((roll_(i, r), 0, 0), *[(strike(ref("impactMetal_light_00%d" % ((i + k) % 5), r=[.95, 1.1, .85][k], lo=500, hi=5000), .05), [.06, .2, .3][k] + r.uniform(0, .02), [-15, -12, -10][k]) for k in range(3)], sec=.55)
@snd("shield_block", 4, -18, far=20, near=-18, kind="hit", what="The shield takes it: wood, iron rim, weight in the arm")
def f(i, r): return mix((strike(ref("impactWood_heavy_00%d" % i, r=.85), .12), 0, 0), (iron(i, .8, .14), 0, -3), (strike(ref("impactPunch_heavy_00%d" % i, r=.8), .08), 0, -3), sec=.5)
@snd("parry_ring", 3, -18.5, far=20, kind="hit", what="Turned aside: blade on blade, a ring")
def f(i, r): return mix((bit("swordsword_%d" % (2 + i), 0, lo=300, most=.7), 0, 0), (blade(i, 1.0, .35), 0, -3), sec=.8)
@snd("arrow_shot", 3, -22, far=24, what="A bow is let go")
def f(i, r): return mix((bit(["English Longbow Shoot", "Scythian Recurve Shoot", "English Longbow Shoot"][i], i, up=-26), 0, 0), (whoosh(.25, r, (0, 1800), (.25, 900), wide=.8, up=.1), .02, -8))
@snd("arrow_hit", 4, -22, far=20, kind="hit", what="An arrow sits")
def f(i, r): return mix((bit("arrowhit_%d" % (1 + i), 0), 0, 0), (strike(ref("impactPunch_heavy_00%d" % i, r=1.3), .04), 0, -3), sec=.35)


# ---------------------------------------------------------------- the Warrior's book

@snd("w_attack", 5, -24, far=16, what="Attack: his ordinary swing (swing_light and swing_heavy go by the weapon)")
def f(i, r): return mix((sw(["Axe Swing", "Seax Swing", "swing_f", "Axe Swing", "swing_e"][i], [0, 0, 0, 1, 0][i], .9), 0, 0), (air_(.32, r, 320, 1350, .9, .55), 0, -2))
@snd("w_attack_hit", 5, -19, far=18, kind="hit", what="and it lands (strike_* go by what it meets)")
def f(i, r): return mix((flesh(i + 9, 1.1), 0, 0), (blade(i, 1.1, .07), 0, -10))


@snd("w_crushing_blow", 3, -17, far=22, kind="hit", what="Crushing Blow: more weight than a swing, iron in it")
def f(i, r): return mix((flesh(i, 1.5), 0, 0), (iron(i, .65, .16), 0, -4), (boom(.35, 140, 45, .1), 0, -2), (thud(i, .6, .15), 0, -4), sec=.6)


@snd("w_war_cry", 2, -16.5, far=40, what="War Cry: horn and drum, and his voice in it")
def f(i, r): return hall(mix((brass(["D3", "A3", "D4"], 1.1, r, .9), 0, 0), (ref("battlecry_%d" % (2 + i), a=0, b=1.6), .02, -3), (strike(skin("bdrumhard", i), .5), 0, -1), (whoosh(.9, r, (0, 300), (.2, 1500), (.9, 500), wide=1.3, up=.25), 0, -8)), 1.1, -12)


@snd("w_charge", 2, -19, far=26, what="Charge: he starts like a bull; feet, iron, wind")
def f(i, r):
    s = [(mix((strike(ref("impactSoft_heavy_00%d" % (j % 5), r=.8), .07), 0, 0), (strike(ref("footstep_grass_00%d" % (j % 5), r=.8), .07), 0, -3), (ref("beltHandle1" if j % 2 else "beltHandle2", r=1.1), 0, -9), sec=.25), a, j * 1.2 - 5) for j, a in enumerate((.02, .16, .29, .41, .52))]
    return mix(*s, (air_(.75, r, 250, 1300, 1.2, .8), 0, -2), (ref("effort_%d" % (2 + i), b=.5, a=0), 0, -6), sec=.85)
@snd("w_charge_hit", 3, -16.5, far=24, kind="hit", what="He comes in with the shoulder: dazed")
def f(i, r): return mix((flesh(i + 2, 1.4), 0, 0), (iron(i + 1, .7, .2), 0, -3), (boom(.35, 130, 45, .11), 0, -2), sec=.6)


@snd("w_open_wounds", 3, -19, far=18, kind="hit", what="Open Wounds: a long cut, wet")
def f(i, r): return mix((blade(i, 1.3, .12), 0, -4), (ref("splat_%d" % (1 + i), r=1.05), .005, 0), (whoosh(.25, r, (0, 3800), (.25, 1200), wide=.9, up=.08), 0, -3), (strike(ref("slap_%02d" % (4 + i), r=1.15), .06), 0, -2), sec=.5)
@snd("w_hamstring", 3, -20, far=18, kind="hit", what="Hamstring: a low quick cut, a string that goes")
def f(i, r): return mix((ref("slap_%02d" % (7 + i), r=1.2), 0, 0), (blade(i, 1.4, .07), 0, -5), (strike(ref("whip_2949", r=1.3), .05), .015, -7), (note("cellopizz", "D2", .9, .4)[:int(.35 * SR)], .02, -10), sec=.4)


@snd("w_cyclone", 3, -18, far=24, what="Cyclone Slash: once round, a great ring of steel")
def f(i, r): return mix((air_(.62, r, 300, 1500, 1.1, .45), 0, 0), (sw("Katana Swing", i, .72), .05, -3), (sw("Axe Swing", i, .62), .1, -2), (env(blade(i, .75, .9), (0, -20), (.2, 0), (.6, -14)), .06, -11), sec=.75)
@snd("w_cyclone_hit", 4, -18.5, far=22, kind="hit", what="The ring meets them")
def f(i, r): return mix((flesh(i + 8, 1.2), 0, 0), (blade(i, .9, .14), 0, -6), sec=.45)


@snd("w_pommel", 3, -18.5, far=18, kind="hit", what="Pommel Strike: iron knob on a head, short")
def f(i, r): return mix((strike(ref("impactMetal_medium_00%d" % (i + 1), r=.75, hi=4000), .05), 0, -1), (strike(ref("punch_%d" % (2461 + i), r=.95), .07), 0, 0), (strike(ref("impactWood_medium_00%d" % i, r=.8), .04), 0, -4), sec=.35)


@snd("w_earthshaker", 3, -14.5, far=36, kind="hit", what="Earthshaker: he stamps and the ground answers")
def f(i, r): return hall(mix((ground(i, r, 1.3, 1.4), 0, 0), (strike(skin("bdrumhard", i), .5), 0, -8)), .7, -15, 1800)


@snd("w_headsman", 2, -14.5, far=30, kind="hit", what="Headsman's Due: the end; a heavy cut and a low bell")
def f(i, r): return hall(mix((flesh(i + 5, 1.8, -5), 0, 0), (strike(ref("impactPlank_medium_00%d" % i, r=.6), .1), 0, -4), (blade(i, .6, .5), 0, -7), (boom(.6, 130, 38, .2), 0, 0), (modes(110, 1.4, r, BELL, .7), .01, -9)), .9, -13, 2500)


@snd("w_skyfall", 1, -20, far=26, what="Skyfall Leap: off the ground, wind in the cloak")
def f(i, r): return mix((ground(1, r, .5, .8), 0, -5), (air_(.75, r, 250, 1800, 1.3, .6), .03, 0), (ref("effort_4", a=0, b=.6), 0, -5), (ref("flag_2", r=.9), .12, -7), sec=.95)
@snd("w_skyfall_hit", 2, -13.5, far=44, kind="hit", what="He comes down on all of them")
def f(i, r): return hall(mix((ground(i + 2, r, 1.7, 1.8), 0, 0), (iron(i, .6, .25), 0, -6), (flesh(i, 1.5), 0, -5), (blast(.6, r, 3500, 200, .2, .06), 0, -5)), .9, -14, 1800)


@snd("w_second_wind", 1, -25, far=14, what="Second Wind: a slow drum, warmth; the breath is w_second_wind_breath, his or hers (Robin, 2026-12-31: he walks slowly and breathes)")
def f(i, r): return hall(mix((brass(["D3", "F#3", "A3"], 1.5, r, .5), .15, -7), (strike(raw("bsb_0243")[:int(.8 * SR)], .5), .1, -3), (env(hum(1.8, r, ["D3", "A3"], 600, .1), (0, -24), (.5, 0), (1.8, -34)), 0, -8)), 1.0, -13)


@snd("w_armorbreaker", 3, -17, far=22, kind="hit", what="Armorbreaker: plates give way")
def f(i, r): return mix((strike(ref("metal_sheet_%02d" % (1 + i) if "metal_sheet_%02d" % (1 + i) in W else "metal_hit_0%d" % (1 + i), r=.85), .25), 0, -2), (iron(i, .75, .12), 0, 0), (strike(ref("impactPunch_heavy_00%d" % i, r=.75), .08), 0, -2), (ref("metal_falling_01" if "metal_falling_01" in W else "metal_falling_1", r=1.3, a=0, b=.5), .08, -12), sec=.7)


@snd("w_steelstorm_loop", 1, -24, far=30, loop=1, what="Storm of Steel: he whirls, 3 s of every 10; one turn is 0.433 s as he turns in the game; light and low, under the Bladestorm (loops, nine turns)")
def f(i, r):
    d = .4333; n = 9; y = np.zeros(int(d * n * SR))
    for j in range(n):
        p = mix((stroke([3, 9, 11, 14, 8, 10, 12, 9, 3][j], [350, 372, 335, 362, 385, 342, 358, 328, 378][j], .24, .14, .09, 100), 0, -1.2 * (j % 2)), (swish("swish_heavy", j, .24, [1.1, 1.18, 1.05][j % 3], .08), 0, -6), (air_(.5, r, 220, 760, 1.1, .5), 0, -5), sec=.6); q = (np.arange(len(p)) + int(d * j * SR)) % len(y); y[q] += p
    return y
# Every 10 s now, for 3 s (Robin, 2026-12-31; it was 45): so no horn any more, that is the Bladestorm's, once a minute; three takes
@snd("w_steelstorm", 3, -20, far=30, near=-20, what="The storm begins: a foot set, the first great swing")
def f(i, r): return hall(mix((stroke([3, 9, 14][i], [330, 355, 310][i], .22, .16, .1, 90), 0, 0), (swish("swish_great", i, .22, [1.1, 1.2, 1.04][i], .1), 0, -3), (cloth_(i, .9), 0, -11), (blade(i, .8, .3), .2, -14)), .5, -17)


@snd("w_iron_skin", 1, -18.5, far=22, kind="hit", what="Iron Skin: plates of iron shut round him")
def f(i, r): return hall(mix((iron(0, .6, .3), 0, 0), (iron(2, .7, .3), .09, -1), (iron(1, .5, .5), .2, 0), (modes(146.8, 1.6, r, BELL, .8), .2, -8), (thud(1, .6, .2), .2, -3)), .9, -13, 3000)


@snd("w_titan", 1, -14.5, far=50, kind="hit", what="Titan's Wrath: he grows huge; drums, horns, a roar")
def f(i, r): return hall(mix((ground(1, r, 1.0, 1.5), 0, -2), (brass(["D2", "A2", "D3", "A3", "D4"], 2.2, r, .95), .05, 0), (rate(ref("battlecry_5", a=0, b=1.5), .72), .08, -4), (air_(1.4, r, 150, 900, 1.3, .7), 0, -5), (env(ember(1.8, r), (0, -10), (.4, 0), (1.8, -26)), .05, -10)), 1.3, -11, 3500)
@snd("w_titan_wave", 3, -18, far=28, what="Each of the giant's swings sends out a wave")
def f(i, r): return mix((air_(.55, r, 180, 1000, 1.3, .35), 0, 0), (boom(.4, 120, 50, .12), .15, -4), (thud(i, .5, .2), .15, -5), sec=.75)
@snd("w_titan_end", 1, -24, far=20, what="He is himself again")
def f(i, r): return mix((air_(.9, r, 700, 250, 1.2, .2), 0, 0), (ref("menbreath_1", a=0, b=1.0), .1, -6), sec=1.1)


@snd("w_faultline", 2, -14, far=44, kind="hit", what="Faultline: the ground tears open ahead, 18 m, block by block")
def f(i, r): return hall(mix((ground(i, r, 1.0, 1.5), 0, 0), *[(ground(i + j, r, .6, 1.1 - .05 * j), .1 * j, -1 - 1.6 * j) for j in range(1, 6)], (env(ref("collapse_%d" % (1 + i), a=0, b=2, lo=60), (0, 0), (2, -30)), .05, -7)), .8, -15, 1800)


@snd("w_ancestors", 1, -17, far=36, what="Call of Ancestors: a horn from the other side; three answer")
def f(i, r): return hall(mix((note("horn", "D3", .7, 1.6), 0, 0), (note("horn", "A3", .6, 1.4), .5, -2), (note("horn", "D4", .55, 1.4), .95, -3), (hall(ref("menlow_3", a=0, b=1.8), 1.5, 0), .5, -7), (whoosh(2.0, r, (0, 500), (1, 1400), (2, 600), wide=1.0, up=.5), 0, -9), (strike(skin("bdrumhard", 0), .6), 0, -3)), 1.9, -7, 3000)
@snd("w_ancestors_hit", 3, -20.5, far=22, kind="hit", what="A ghost warrior's blow")
def f(i, r): return hall(mix((flesh(i + 10, 1.1), 0, 0), (blade(i, .8, .25), 0, -5), (whoosh(.5, r, (0, 1600), (.5, 500), up=.06), 0, -5)), .8, -9)


@snd("w_unbroken", 1, -15, far=30, kind="hit", what="Unbroken: the blow that should have killed; one heartbeat, then the horn")
def f(i, r): return hall(mix((iron(1, .5, .6), 0, 0), (boom(.7, 110, 36, .25), 0, 0), (strike(raw("bsb_0243")[:int(.8 * SR)], .5), .35, 0), (brass(["D3", "A3", "D4", "F#4"], 1.2, r, .95), .7, -2)), 1.3, -11)


@snd("w_worldbreaker_cast", 1, -18, far=60, what="Worldbreaker is called: light gathers above, choir of horns, 1.3 s")
def f(i, r): s = 1.5; return mix((env(brass(["D3", "A3", "D4", "A4"], 1.4, r, .9)[:int(s * SR)], (0, -14), (1.3, 0), (s, -20)), 0, -2), (whoosh(s, r, (0, 400), (1.3, 3600), (s, 4000), wide=1.3, amp=((0, -26), (1.35, 0), (s, -16))), 0, -4), (chime_(["D5", "A5", "E6", "F#6"], .28, r), .1, -7), (env(hum(s, r, ["D2", "A2"], 500, .3, 0, 9), (0, -20), (1.4, 0)), 0, -3))
@snd("w_worldbreaker_hit", 1, -11.5, far=120, kind="hit", what="A blade of light as large as a tower comes down: the greatest blow in the game")
def f(i, r): return hall(mix((ground(2, r, 2.4, 2.4), 0, 6), (flesh(3, 2.0), 0, -1), (blast(1.6, r, 8000, 200, .5, .1), 0, 0), (iron(1, .4, .8), 0, -5), (brass(["D2", "A2", "D3", "F#3", "A3", "D4"], 2.4, r, 1.0), .03, -5), (modes(146.8, 3, r, BELL, 1.4), .01, -8), (env(ref("collapse_3", a=0, b=3), (0, 0), (3, -30)), .1, -8)), 1.7, -11, 3000)


@snd("w_mortal_wound", 2, -15.5, far=24, kind="hit", what="Mortal Wound: deep; nothing heals it for a while")
def f(i, r): return mix((flesh(i + 4, 1.7, -4), 0, 0), (blade(i, .7, .3), 0, -5), (boom(.4, 140, 42, .13), 0, -2), (ref("splat_%d" % (4 + i), r=.8), .01, -5), sec=.75)
@snd("w_blood_frenzy", 2, -22, far=18, what="Blood Frenzy: his blood is up; two quick heartbeats, a breath")
def f(i, r): b = strike(raw("bsb_0243")[:int(.45 * SR)], .25); return mix((b, 0, 0), (rate(b, 1.1), .24, 0), (ref("menbreath_%d" % (3 + i), a=0, b=.6), .05, -7), (note("horn", "D3", .9, .4), .24, -9), sec=.8)
@snd("w_shield_slam", 3, -16.5, far=22, kind="hit", what="Shield Slam: the whole board in his face")
def f(i, r): return mix((bit("shieldhit_%d" % (1 + i), 0), 0, -3), (strike(ref("impactPlank_medium_00%d" % i, r=.75), .12), 0, 0), (iron(i, .65, .18), 0, -2), (flesh(i, 1.3), 0, -3), sec=.6)
@snd("w_aegis", 1, -17, far=30, kind="hit", what="Aegis: a shield of old light stands before him")
def f(i, r): return hall(mix((iron(3, .5, .5), 0, -3), (brass(["D3", "A3", "D4", "F#4"], 1.3, r, .8), .02, -2), (chime_(["D5", "A5", "D6"], .05, r), .05, -5), (thud(2, .5, .25), 0, -2)), 1.3, -11)
@snd("rage_full", 1, -25, what="Rage is full")
def f(i, r): return mix((note("horn", "D3", .85, .35), 0, -3), (strike(skin("bdrumhard", 1), .3), 0, 0), (ember(.6, r) * np.linspace(1, 0, int(.6 * SR)), 0, -9))


# ---------------------------------------------------------------- the hero himself

MAN = dict(hurt=("hurtman_1", "hurtman_2", "hurtman_4", "hurtman_6"), death=("dieman_1", "dieman_3"), effort=("effort_1", "effort_2", "effort_4", "effort_6", "heave_2"))
@snd("hero_m_hurt", 4, -22.5, far=18, kind="hit", what="The hero is hurt, a man: short, no words")
def f(i, r): return first(MAN["hurt"][i], .55)
@snd("hero_m_death", 2, -20, far=24, what="The hero falls, a man")
def f(i, r): return mix((first(MAN["death"][i], 1.3), 0, 0), (ref("bsb_245%d" % (3, 5)[i], hi=2500), .75, -4), (ref("beltHandle1"), .8, -10), sec=1.7)
@snd("hero_m_attack", 5, -25.5, far=16, what="The hero puts his back into it, a man")
def f(i, r): return first(MAN["effort"][i], .45)
@snd("hero_m_jump", 3, -28, far=12, what="Up he goes, a man")
def f(i, r): return first(("effort_3", "effort_5", "heave_4")[i], .3)


@snd("hero_f_hurt", 4, -22.5, far=18, kind="hit", what="The hero is hurt, a woman: short, no words")
def f(i, r): return first(best("woman_hurt")[i], .5)
@snd("hero_f_death", 2, -20, far=24, what="The hero falls, a woman")
def f(i, r): return mix((first(best("woman_death")[i], 1.3), 0, 0), (ref("bsb_245%d" % (3, 5)[i], hi=2500), .75, -4), (ref("beltHandle1"), .8, -10), sec=1.7)
@snd("hero_f_attack", 5, -25.5, far=16, what="The hero puts her back into it, a woman")
def f(i, r): return first(best("woman_effort")[i], .42)
@snd("hero_f_jump", 3, -28, far=12, what="Up she goes, a woman")
def f(i, r): return first(best("woman_jump")[i], .3)
@snd("hero_f_cry", 2, -18, far=40, what="A battle cry, a woman (for War Cry: lay it on w_war_cry)")
def f(i, r): return first(best("woman_cry")[i], 1.8)
@snd("hero_m_cry", 2, -18, far=40, what="A battle cry, a man")
def f(i, r): return first(("battlecry_4", "battlecry_7")[i], 1.6)


@lru_cache(None)
def best(ask): import mobs; return mobs.takes(ask)
def first(n, most, r=1.0): L = events(n, -20, .12, .06, 120) or [(0, most, 0)]; a, b, _ = max(L[:4], key=lambda e: e[2]); return ref(n, a=a, b=min(b + .05, a + most), r=r, lo=90, tail=.09)
def chime_(L, gap, r): return mix(*[(modes(BD.hz(BD.midi(n)), 1.4, r, BELL, .7), gap * j, 0) for j, n in enumerate(L)])


import kit as _K
W = _K._where()
if __name__ == "__main__": run()
