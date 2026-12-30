"""The mounts: a step for each foot that comes down, a call as he gets on, a small sound to itself while it stands. `mount_<name>_step _call _idle`, and the wyrm's wings.     python sfx/zw/mounts.py [names]     (Melvin, SD, 2026-12-30)"""
from kit import *
from spells import chime_up, crackle, SWEET
from steel import thud, air_
from mobs import voice, wingbeat, stones
import zite as _Z      # the men's voices

def lib(k, n): return lambda i, **q: ref("lib:%s:%d" % (k, i % n), **q)
HOOF = lib("beasts/horse_step", 6); PAW = lib("steps/step_grass", 4); CLAW = lib("steps/step_gravel", 4)
def shine(i, r, n=5): return twinkle(.5, r, SWEET, n, fall=.16)

@snd("mount_moonstag_step", 6, -28, far=26, kind="hit", what="The moonstag's hoof comes down: a real hoof, and a little light in it")
def f(i, r): return mix((HOOF(i, r=1.08 + .03 * (i % 3)), 0, 0), (shine(i, r, 3), .02, -19))
@snd("mount_emberlion_step", 6, -29, far=24, kind="hit", what="The emberlion's paw: soft and heavy, a spark or two")
def f(i, r): return mix((thud(i, .75, .12), 0, 0), (PAW(i, r=.72), 0, -2), (crackle(.35, r) if i % 2 else shine(i, r, 1), .03, -17))
@snd("mount_starwyrm_step", 6, -27.5, far=30, kind="hit", what="The starwyrm's claw: weight, and nails over the ground")
def f(i, r): return mix((thud(i, .6, .18), 0, 0), (CLAW(i, r=.68), .004, -3), (shine(i, r, 2), .03, -21))
@snd("mount_starwyrm_wing", 4, -25, far=36, what="One beat of the starwyrm's wings")
def f(i, r): return mix((wingbeat(i, .8), 0, 0), (ref("cloth%d" % (1 + i % 4), r=.5, hi=2600) if "cloth1" in _K else wingbeat(i + 4, .6), .05, -4), (shine(i, r, 4), .1, -20))
# At a run the stag and the lion bound: hind feet, then fore feet (Percy, AD's rounds: .57 and .53 s, feet down at 0, .04, .42, .54 of it), and the wyrm glides .34 m up and beats its wings once in 1.37 s.
# One sound for one round, so it stays with the legs. Level 20, 40, 60 are a step each (Robin, 2026-12-30: "fastest and coolest at 60"): light hooves; weight and fire; no foot at all, only wings and a trail of stars.
FEET = [(0, -3), (.035, -5), (.245, -1), (.31, 0)]
@snd("mount_moonstag_run", 6, -28, far=26, what="One bound of the moonstag: hind hooves, fore hooves, light, a little moon in it")
def f(i, r): return mix(*[(HOOF(i + k, r=[1.0, 1.06, 1.12, 1.1][k] + r.uniform(-.02, .02)), t + r.uniform(0, .006), v) for k, (t, v) in enumerate(FEET)], (shine(i, r, 4), .25, -17), sec=.62)
@snd("mount_emberlion_run", 6, -26, far=30, what="One bound of the emberlion: great soft paws, the ground gives, fire streams off its mane")
def f(i, r): return mix(*[(mix((thud(i + k, .6, .13), 0, 0), (PAW((i + k) % 4, r=.66), 0, -3)), t * .93 + r.uniform(0, .006), v) for k, (t, v) in enumerate(FEET)], (boom(.22, 90, 48, .06), .26, -7), (whoosh(.5, r, (0, 260), (.3, 900), (.5, 350), wide=1.3, pink=.9, up=.6), 0, -9), (crackle(.45, r), .05, -13), sec=.62)
@snd("mount_starwyrm_run", 6, -24, far=40, what="One beat of the starwyrm's wings as it glides over the ground, 1.4 s: air as wide as a sail, a deep push, stars that trail behind")
def f(i, r): return mix((whoosh(1.0, r, (0, 130), (.4, 520), (1.0, 170), wide=1.3, pink=1.1, up=.42), .04, 0), (ref("cloth%d" % (1 + i % 4), r=.42, lo=90, hi=1800), .16, -8), (boom(.5, 74, 40, .16), .3, -4), (whoosh(1.5, r, (0, 2200), (.8, 3600), (1.5, 2400), wide=.7, pink=.4, up=.5), 0, -17), (twinkle(1.4, r, SWEET, 11, fall=.3), .1, -15), sec=1.75)
# The calls climb with them: two notes of the Zite's call, three, and at sixty the whole of it.
def calls_(insts, L, gap, r, sec=1.6, v=.8): return mix(*[(note(q, n, v, sec), gap * j, g) for j, n in enumerate(L) for q, g in insts])
@snd("mount_moonstag_call", 3, -21.5, far=40, what="The moonstag calls as he gets on; a harp has the first two notes of the Zite's call")
def f(i, r): return hall(mix((voice("moonstag", i, 1.0, 1.8), 0, 0), (calls_([("harp", 0)], ["D5", "A5"], .24, r), .35, -9), (shine(i, r, 10), .25, -15)), 1.6, -9, 4200)
@snd("mount_emberlion_call", 3, -19.5, far=44, what="The emberlion greets him: a roar not in anger, embers, two horns with three notes of the call")
def f(i, r): return hall(mix((voice("lion_call", i, .88, 2.0), 0, 0), (calls_([("horn", 0)], ["D3", "A3", "E4"], .3, r, 1.3), .3, -8), (boom(.5, 95, 45, .14), .05, -6), (crackle(1.5, r), .2, -13)), 1.5, -10, 3800)
@snd("mount_starwyrm_call", 3, -17.5, far=50, what="The starwyrm comes down out of the night: two wingbeats, the ground shakes, its voice, and horns and voices with the whole of the Zite's call; stars fall")
def f(i, r): return env(hall(mix((whoosh(.6, r, (0, 150), (.25, 600), (.6, 200), wide=1.3, pink=1.1, up=.4), 0, -6), (whoosh(.6, r, (0, 150), (.25, 650), (.6, 200), wide=1.3, pink=1.1, up=.4), .42, -4), (boom(.9, 88, 36, .26), .8, -1), (stones(i, .7, .8), .82, -14), (voice("dragon_call", i, 1.45, 2.6, 110), .9, 0), (voice("dragon_call", i + 1, 1.0, 2.4, 60), .95, -9),
    (calls_([("horn", 0), ("choirm", -3)], ["D3", "A3", "E4", "F#4"], .32, r, 2.0), 1.1, -15), (glass("F#6", 2.0, r, 1.2), 2.1, -16), (twinkle(2.4, r, SWEET, 26, fall=.35, when=lambda u: u ** .7), 1.2, -13)), 2.2, -9, 4600), (0, 0), (3.6, 0), (4.9, -40))[:int(4.9 * SR)]
@snd("mount_moonstag_idle", 2, -31, far=18, what="The moonstag breathes out")
def f(i, r): return ref("horsesnort_%d" % (3 + i), a=0, b=1.0, r=1.12, tail=.2)
@snd("mount_emberlion_idle", 2, -31, far=18, what="The emberlion hums low in its chest")
def f(i, r): return lowpass(voice("lion_call", i + 3, .72, 1.4), 900)
@snd("mount_starwyrm_idle", 2, -31, far=20, what="The starwyrm mutters")
def f(i, r): return hall(lowpass(voice("dragon_growl", i + 1, 1.7, 1.6, 160), 2400), .9, -12)

@snd("mount_cast", 2, -25, far=20, what="He calls his mount: two notes whistled, and light gathers for a second and a bit")
def f(i, r): return hall(mix((note("flute", "D5", .75, .22), .02, 0), (note("flute", "A5", .8, .5), .24, 0), (twinkle(1.1, r, SWEET, 12, fall=.25, when=lambda u: np.sqrt(u)), .1, -13), (whoosh(1.1, r, (0, 300), (1.0, 1500), wide=1.2, pink=.8, up=.9), 0, -12)), 1.0, -12, 5200)

import kit
_K = kit._where()
if __name__ == "__main__": run()
