"""The mounts: a step for each foot that comes down, a call as he gets on, a small sound to itself while it stands. `mount_<name>_step _call _idle`, and the wyrm's wings.     python sfx/zw/mounts.py [names]     (Melvin, SD, 2026-12-30)"""
from kit import *
from spells import chime_up, crackle, SWEET
from steel import thud, air_
from mobs import voice, wingbeat, stones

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
@snd("mount_moonstag_call", 3, -21, far=40, what="The moonstag calls as he gets on")
def f(i, r): return hall(mix((voice("moonstag", i, 1.0, 1.8), 0, 0), (shine(i, r, 10), .25, -15)), 1.6, -9, 4200)
@snd("mount_emberlion_call", 3, -20.5, far=44, what="The emberlion greets him: a roar not in anger, embers")
def f(i, r): return hall(mix((voice("lion_call", i, .95, 1.8), 0, 0), (crackle(1.2, r), .2, -15)), 1.3, -11, 3800)
@snd("mount_starwyrm_call", 3, -20, far=50, what="The starwyrm's voice: high for a dragon, and stars fall from it")
def f(i, r): return hall(mix((voice("dragon_call", i, 1.7, 2.6, 170), 0, 0), (shine(i, r, 14), .3, -13)), 2.0, -8, 4600)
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
