"""Robin's own talents and skills (his plan of 2026-12-31): Bladestorm, Executioner, the breath of Second Wind, Static Overload, Cold Blood, the wild phoenix, the Dawnling as a dragon of flame (Melvin, SD, 2026-12-31).
What comes often is short, low and has many takes; what comes once a minute may be grand. No voice in the breathing: nobody groans (his long fights).
    python sfx/zw/talents.py [names, * allowed]"""
from kit import *
from steel import stroke, swish, edge, air_, brass, thud, iron, blade, ground, ember, cloth_
from spells import fire, breath, crackle, burst, snap, chime_up, CALL, COLD
import importlib.util as _u      # by its path: there is another dawn among the songs
_s = _u.spec_from_file_location('zw_dawn', os.path.join(STUDIO, 'sfx', 'zw', 'dawn.py')); _D = _u.module_from_spec(_s); _s.loader.exec_module(_D)

ROUND = .5          # one turn of the Bladestorm, and one blow of it: every half second
TOP = ROUND - .035  # the blade is loudest a hair before it meets them


# ---------------------------------------------------------------- Bladestorm: 8 s, once a minute

@snd("w_bladestorm_cast", 2, -17.5, far=40, what="Bladestorm begins: horns, a foot set, and the great weapon comes round for the first time; loudest at 0.47 s")
def f(i, r): return hall(mix((brass(["D2", "A2", "D3", "A3"], 1.0, r, .95), 0, -3), (strike(skin("bdrumhard", i), .4), 0, -5), (cloth_(i, .8), .02, -10), (stroke([3, 9][i], 205, TOP, .3, .12, 70), 0, 0), (swish("swish_great", i, TOP, .8, .14), 0, -3), (ground(i, r, .4, .8), 0, -12)), .8, -14, 3000)
@snd("w_bladestorm_turn", 8, -20, far=26, spread=.0, what="One turn of the Bladestorm: the great blade comes round, heavy and wide, and is loudest 0.035 s before the blow that follows; one every half second")
def f(i, r):
    hz = [222, 238, 210, 230, 246, 216, 234, 205][i]
    return mix((stroke([3, 9, 14, 11, 9, 3, 11, 14][i], hz, TOP, .26, .085, 70), 0, 0), (swish("swish_great", i, TOP, [.86, .92, .82, .9, .95, .84, .88, .8][i], .09), 0, -3), (whoosh(.62, r, (0, 130), (TOP, hz * 1.6), (.62, 150), wide=1.2, pink=1.1, amp=((0, -34), (.2, -17), (TOP, 0), (.62, -30))), 0, -4), sec=.62)
@snd("w_bladestorm_loop", 1, -26.5, far=30, loop=1, what="The wind of the Bladestorm: low air dragged round, dust, a far hum of steel; no beat of its own, the turns are w_bladestorm_turn (loops, 6 s)")
def f(i, r):
    s = 6.0; t = T(s + .6); a = norm(tf(noise(s + .6, r, 1.1), lambda f, q: -11 * ((np.log2(f) - np.log2(260) - .35 * np.sin(2 * np.pi * q / 1.5)) / 1.1) ** 2), 0) * lin(1.8 * np.sin(2 * np.pi * t / 1.0))
    return loop(mix((a, 0, 0), (band(noise(s + .6, r, .8), 900, 2600) * lin(3 * np.sin(2 * np.pi * t / .75 + 1)), 0, -17), (norm(hum(s + .6, r, ["D2", "A2"], 420, .3, .05, 2), 0), 0, -13), sec=s + .6), .6)
@snd("w_bladestorm_hit", 12, -19.5, far=18, kind="hit", spread=.06, what="The Bladestorm meets one: short, flat, no tail, for there are up to twenty a second")
def f(i, r): return strike(mix((band(raw("lib:fight/%s:%d" % (("hit_great", "hit_axe", "hit")[i % 3], i // 3)), 210, 5200), 0, 0), (strike(ref("impactPunch_heavy_00%d" % (i % 5), r=[1.2, 1.3, 1.1, 1.25][i % 4], lo=200), .035), 0, -6), sec=.19), .05)
@snd("w_bladestorm_end", 2, -19, far=30, what="The Bladestorm is over: the last turn slows, the weapon's head comes down into the ground, cloth falls, one breath out")
def f(i, r): return mix((stroke([9, 3][i], 175, .30, .24, .22, 60), 0, -1), (swish("swish_great", i + 2, .30, .68, .2), 0, -4), (ground(i + 1, r, .5, .9), .52, -2), (iron(i, .6, .14), .52, -13), (cloth_(i + 1, .75), .36, -10), (exhale(("b2a", "b4b")[i]), .78, -13), sec=1.75)

# Storm of Steel had no sound for the blow itself, so the game took its whole beginning, horn and all, at every beat (recorded 2026-12-31: 11 horns in one storm); Faultline likewise its whole quake for every foe in its way.
# Not named w_faultline_hit: that is what the code calls the quake itself by
@snd("w_steelstorm_hit", 10, -20, far=18, kind="hit", spread=.06, what="The Storm of Steel cuts one: quick and light")
def f(i, r): return strike(mix((lowpass(raw("lib:fight/%s:%d" % (("hit", "hit_axe")[i % 2], i // 2)), 6500), 0, 0), (blade(i, 1.25, .04), 0, -12), sec=.17), .045)
@snd("w_faultline_foe", 6, -20.5, far=22, kind="hit", what="Faultline runs under one foe: stones against him; the quake itself is w_faultline, once")
def f(i, r): return mix((strike(ref("impactMining_00%d" % (i % 5), r=[.8, .88, .75, .84, .92, .7][i], lo=170), .08), 0, 0), (strike(ref("impactPunch_heavy_00%d" % (i % 5), r=.95), .06), 0, -2), (ref("rocksfall_%d" % (1 + i % 6), a=0, b=.4, lo=200), .02, -11), sec=.5)


# Warcrime, a great weapon in each hand, needs no files: recorded with a blow a second the two never pile up; the other hand asks for the same sounds, softer and a little higher (heard.gd)


# ---------------------------------------------------------------- Second Wind: he walks slowly and breathes, 6 s

# Breaths cut out of soundbox's calm ones, those with hardly any voice in them (measured: .3 of 1): (recording, from, to)
AIR = dict(b2i=("br_m_b_2", 5.34, 6.55), b2a=("br_m_b_2", .82, 2.15), b4a=("br_m_b_4", .78, 1.75), b4b=("br_m_b_4", 2.02, 2.95), b4c=("br_m_b_4", 3.24, 4.1), b4d=("br_m_b_4", 4.46, 5.3), b3i=("br_m_b_3", 3.45, 4.35),
           f1i=("br_f_b_1", 1.72, 2.9), f1o=("br_f_b_1", 4.12, 5.45), f2a=("br_f_b_2", .72, 1.95), f2b=("br_f_b_2", 4.95, 6.35))
def breath_of(k, sec, rise, r_=1.0, hi=5200):
    """One breath, `sec` long, fullest at `rise` of it."""
    n, a, b = AIR[k]; x = highpass(rate(raw("own:" + n)[int(a * SR):int(b * SR)], r_), 170); x = steady(x, .75, .12); x = x[:int(sec * SR)] if len(x) >= sec * SR else over(x, sec, np.random.default_rng(len(k)))
    y = env(lowpass(x, hi, 2), (0, -34), (sec * rise * .5, -7), (sec * rise, 0), (sec * (rise + .25), -3), (sec * .85, -15), (sec, -40)); return norm(fade(y, .02, .06), 0)
def exhale(k): return breath_of(k, .85, .16, .94, 3200)
def once(a, b, q, out=0.0):
    """In (.92 s) and out (from 1.06 s), as his chest goes in Percy, AD's breathe_walk (drop 57): one breath, for the game asks for them one by one and may stop between two."""
    x = breath_of(a, .92, .62, q, 5200); y = breath_of(b, 1.05, .15, q * .97, 3400); v = lambda s, at, g: (s * lin(-20 - loud50(s)), at, g); return mix(v(x, 0, -2.5), v(y, 1.06, out), sec=2.15)
@snd("w_second_wind_breath", 6, -22.5, far=12, spread=.03, what="Second Wind, he: one slow deep breath, in and out, only air, no voice; one every 2 to 2.4 s for 6 s")
def f(i, r): return once(*[("b2i", "b2a", 1.0), ("b3i", "b4b", .97), ("b2i", "b4c", .95), ("b3i", "b4a", 1.0), ("b2i", "b4d", .98), ("b3i", "b2a", .95)][i])
@snd("w_second_wind_breath_f", 6, -23, far=12, spread=.03, what="Second Wind, she: the same, a woman's breath")
def f(i, r): return once(*[("f1i", "f1o", 1.0), ("f2b", "f2a", 1.04), ("f1i", "f1o", .95), ("f2b", "f1o", 1.02), ("f1i", "f2a", 1.0), ("f2b", "f1o", .97)][i])


# ---------------------------------------------------------------- Executioner

@snd("executioner_ready", 4, -27, far=12, spread=.0, what="A kill has made the next great blow stronger: a dark breath of iron, two low notes, as if an axe were lifted; at most once in 5 s")
def f(i, r): return lowpass(mix((env(turned(strike(iron(i % 5, .62, .3), .3))[:int(.3 * SR)], (0, -20), (.28, 0)), 0, -9), (note("horn", ["D2", "D2", "A2", "D2"][i], .55, .32), .2, -2), (note("cellopizz", ["A2", "D3", "D2", "F2"][i], .8, .5), .24, -4), (strike(skin("bdrumhard", i), .16), .24, -4), sec=.8), 2600)
@snd("executioner_blow", 5, -17.5, far=24, kind="hit", what="The blow that uses it: lies under the ability's own hit; a low bell, iron, a cut that goes through")
def f(i, r): return mix((strike(band(ref("impactPlank_medium_00%d" % i, r=.66), 110, 2600), .08), 0, -1), (iron(i, .62, .13), 0, 0), (modes([110, 116.5, 110, 98, 110][i], .9, r, BELL, .42), .004, -8), (stroke([9, 3, 14, 11, 9][i], 420, .03, .03, .09, 150), 0, -7), (boom(.3, 120, 45, .1), 0, -14), sec=.9)


# ---------------------------------------------------------------- Static Overload, Cold Blood

@snd("static_overload_hit", 10, -21.5, far=20, kind="hit", spread=.06, what="Static Overload: a small quick bolt out of the sky; short and dry, many at once")
def f(i, r): return mix((zap(.12, r, r.uniform(2300, 3300), 260, .45, .028), 0, 0), (strike(band(ref("impactPunch_heavy_00%d" % (i % 5), r=[1.3, 1.45, 1.2, 1.4, 1.25][i % 5]), 250, 3500), .03), 0, -4), (arcs(.16, r, 16, 1200, 6000, lambda u: u ** 1.6), 0, -9), sec=.2)
@snd("cold_blood_on", 8, -31.5, far=8, spread=.02, what="Cold Blood comes: a breath of cool air and one soft glass, hardly there; it may come every ten seconds for an hour")
def f(i, r): return lowpass(mix((whoosh(.6, r, (0, 900), (.2, [1500, 1300, 1700, 1400][i % 4]), (.6, 700), wide=1.0, pink=.9, up=.35), 0, 0), (glass(["A4", "D5", "E5", "A4", "F#5", "D5", "B4", "E5"][i], .7, r, .3, TINE), .09, -7), sec=.75), 3000)


# ---------------------------------------------------------------- the wild phoenix: smaller, wilder, no song; it hunts one foe until one of them is dead

def scream(i, r_=1.0, sec=.6):
    """A bird of prey, soundbox's own: the cleanest cries of 14 takes."""
    n, a = [("wild_b_1", .57), ("wild_a_5", .30), ("wild_a_2", 1.10), ("wild_c_2", .10), ("wild_a_4", .60)][i % 5]; x = raw("own:" + n)[int(a * SR):int((a + sec * r_) * SR)]; return norm(fade(band(rate(x, r_), 650, 6500), .012, .16), 0)
def flap(r, hz=800, sec=.24): return whoosh(sec, r, (0, hz * .45), (sec * .4, hz), (sec, hz * .5), wide=1.3, pink=1.0, up=.4)
@snd("wild_phoenix_cast", 3, -18, far=30, what="A wild phoenix out of the fire: it catches, two hard wingbeats, and it screams")
def f(i, r): return hall(mix((burst(i, r, .6, .85), 0, 0), (flap(r, 900), .12, -5), (flap(r, 1050), .32, -5), (scream(i, [1.0, .95, .98][i], .62), .2, -3), (crackle(.8, r, 26), .05, -12), sec=1.1), .8, -14, 4500)
@snd("wild_phoenix_loop", 1, -32, far=24, loop=1, what="It hangs in the air by its prey: small flames, uneven wings (loops, 6 s)")
def f(i, r):
    s = 6.0; w = np.zeros(int((s + .6) * SR)); a = 0.0
    while a < s + .2: p = flap(r, r.uniform(520, 760), r.uniform(.24, .32)); k = int(a * SR); m = min(len(p), len(w) - k); w[k:k + m] += p[:m] * lin(-r.uniform(0, 5)); a += r.uniform(.34, .62)
    return loop(mix((fire(s + .6, 1, r, 140, 5200), 0, 0), (w, 0, -1), (breath(s + .6, r, 230, 1300), 0, -7), sec=s + .6), .6)
@snd("wild_phoenix_hit", 8, -19.5, far=20, kind="hit", what="It stoops and strikes: claws of flame, now and then with a cry; every three seconds")
def f(i, r): return mix((burst(i, r, .32, .6), 0, 0), (strike(ref("slap_%02d" % (3 + i), r=1.25), .05), 0, -4), (flap(r, 1300, .2), .03, -8), (scream(i, 1.12 + .04 * (i % 3), .3), .05, -8 if i % 3 == 0 else -60), sec=.55)
@snd("wild_phoenix_end", 2, -23, far=24, what="It goes out: a last beat of wings, sparks that rise, dark")
def f(i, r): return mix((flap(r, 700, .3), 0, -3), (env(fire(1.1, i + 1, r, 160, 6000), (0, -6), (.12, 0), (1.1, -34)), 0, 0), (scream(i + 1, .84, .4), .06, -13), (crackle(.9, r, 22, when=lambda u: u ** 1.4), .05, -11), sec=1.2)


# ---------------------------------------------------------------- Sunfire: the Dawnling is a dragon of flame

@snd("dawnling_sunfire_on", 2, -22, far=24, spread=.02, what="The Dawnling takes fire: it draws breath, the flame runs down its back, and it calls, larger than it is")
def f(i, r):
    v = _D.says(r, *[[("f", "A4", .04, -8), ("a", "D5", .42, -3), ("e", "A5", .62, -2), ("j", "D6", .82, 0)], [("g", "D5", .04, -8), ("b", "A5", .42, -3), ("d", "E5", .66, -2), ("i", "F#5", .84, 0)]][i], halo=-14)
    return hall(mix((v, 0, 0), (rate(v, .5)[:len(v)], .1, -11), (whoosh(1.0, r, (0, 260), (.4, 1500), (1.0, 500), wide=1.4, pink=.8, up=.4), .02, -5), (env(fire(1.5, i, r, 130), (0, -30), (.38, 0), (.8, -4), (1.5, -30)), 0, -2), (burst(i, r, .5, .8), .4, -5), (crackle(1.3, r, 34, when=lambda u: .25 + .75 * u), 0, -12)), .9, -13, 4500)
@snd("dawnling_sunfire_breath", 8, -26.5, far=18, spread=.05, what="Lies on dawnling_breath_fire while it burns: a wider, lower flame, the breath of something larger")
def f(i, r): return mix((env(breath(.62, r, r.uniform(150, 200), r.uniform(900, 1300)), (0, -22), (.11, 0), (.3, -5), (.62, -30)), .03, 0), (blast(.4, r, 2600, 260, .14, .05), .1, -4), (env(fire(.7, i, r, 180, 6000), (0, -20), (.13, 0), (.7, -28)), .02, -3), sec=.75)
@snd("dawnling_sunfire_wing", 6, -31, far=10, spread=.06, what="Lies on dawnling_wing while it burns: flame that is fanned")
def f(i, r): return mix(*[(env(fire(.3, i + k, r, 220, 4200), (0, -26), (.09, 0), (.3, -26)), .14 * k, -2 * k) for k in range(2 + i % 2)], *[(flap(r, 620, .16), .14 * k, -3 - 2 * k) for k in range(2 + i % 2)], sec=.62)


if __name__ == "__main__": import kit; kit.FLAT = True; kit.run()
