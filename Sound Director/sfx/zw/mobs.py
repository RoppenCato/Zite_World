"""The mobs and the bosses (Melvin, SD, 2026-12-30): what each calls, how it strikes, how it is hurt, how it falls, and its special: `<mob>_<special>_tell` (seen coming), `<mob>_<special>` (it happens), `_cast` (holds until it is done or broken).
Throats are soundbox's (own voices, made on this computer), feet, wings, stone, ice and slime are recordings and the kit's. The best takes are chosen by measure: clean, one sound, no noise under it. Nobody has heard them.
    python sfx/zw/mobs.py [names]"""
from kit import *
from spells import burst, crack_ice, snap, shards, chime_up, fire, breath, crackle, COLD, SWEET, HOLY, CALL
from steel import flesh, iron, blade, thud, air_, ground, sw, brass


# ---------------------------------------------------------------- voices: the best takes of an ask

@lru_cache(None)
def takes(ask):
    """All takes of an ask, the best first: how far it stands over its own noise, not cut off, not too much air."""
    ask = {"dragon_attack": "dragon_growl"}.get(ask, ask); L = []; near = [p.replace("\\", "/") for p in sorted(glob.glob(OWN + ask + "_[0-9]*.*") + glob.glob(GEN + ask + "_[0-9]*.*"))]
    for p in near:
        x = read(p); x = highpass(x, 60); e = db(frames(x, .02, .01) + 1e-9); top = np.percentile(e, 98); floor = np.percentile(e, 8); loud_ = e.max(); m = measure(x); q = min(40, top - floor) - max(0, 6 + (e[-3:].max() - top)) * 2 - 60 * max(0, m["flat"] - .05) - (30 if loud_ < -38 else 0); L.append((q, ("own:" if OWN in p else "") + os.path.basename(p).rsplit(".", 1)[0]))
    if not L: raise KeyError("no takes of " + ask)
    return [n for _, n in sorted(L, reverse=True)]


def voice(ask, i=0, r=1.0, most=1.6, lo=70, hi=0, one=False):
    """The i-th best take: from where it begins, or only its loudest cry (one=True)."""
    L = takes(ask); n = L[i % len(L)]; e = events(n, -20, .16 if one else .4, .05, 80)
    if not e: return ref(n, lo=lo, hi=hi, r=r)
    a, b, _ = max(e, key=lambda q: q[2]) if one else (e[0][0], e[-1][1], 0); return ref(n, a=a, b=min(b + .06, a + most * r), r=r, lo=lo, hi=hi, tail=.12)


def fall(i, size=1.0): return mix((lowpass(ref("bsb_245%d" % (3, 5, 3)[i % 3], r=1 / size ** .5), 2500), 0, 0), (thud(i, .8 / size ** .5, .16 * size), .02, -2), (strike(ref("footstep_grass_00%d" % (i % 5), r=.8), .12), .04, -8))
def ghostly(x, r, wet=-3, sec=1.4): return hall(x, sec, wet, 4000)
def rough(x, r, hz=34, k=.4): return x * (1 - k + k * np.abs(np.sin(np.pi * hz * T(len(x) / SR + .01)[:len(x)] + r.uniform(0, 3))))
def slime(i, r_=1.0): return ref("slime_%02d" % (1 + i % 8), r=r_, lo=60)
def bubble(sec, r, i=0): return band(over(raw("bubbles_%d" % (1 + i % 3)), sec, r), 120, 5000)
def rattle(sec, r, i=0, rate_=1.0): return arcs(sec, r, int(26 * sec), 1200, 6000)
def stones(i, sec=.8, r_=1.0): return env(ref("rocksfall_%d" % (1 + i % 6), a=0, b=sec, r=r_, lo=110), (0, 0), (sec / r_, -26))
def grind(sec, r, i=0, r_=1.0): return band(over(rate(raw("stonegrind_%d" % (1 + i % 4)), r_), sec, r), 90, 5000)
def shape(x, a=.1, d=.5): n = len(x) / SR; return env(x, (0, -24), (a * n, 0), (d * n, -2), (n, -34))
def bones(i, r, many=6, sec=.5): return mix(*[(strike(ref("impactWood_medium_00%d" % (r.integers(5)), r=r.uniform(1.6, 2.3)), .03), sec * j / many + r.uniform(0, .03), -r.uniform(0, 7)) for j in range(many)])
def sand(sec, r, lo=900, hi=3000): return whoosh(sec, r, (0, lo), (sec * .4, hi), (sec, lo), wide=1.3, pink=.5, up=.35)
def wingbeat(i, r_=1.0): return ref("own:" + takes_("wing_big", i), a=0, b=.6, r=r_) if False else whoosh(.32 / r_, np.random.default_rng(i), (0, 200 * r_), (.12 / r_, 700 * r_), (.32 / r_, 260 * r_), wide=1.2, pink=1.0, up=.35)


SIZE = dict(s=(-24.5, -23, -21.5, -22, 26), m=(-23, -22, -20.5, -20.5, 32), l=(-20, -18.5, -18.5, -17, 50), b=(-15.5, -17, -18, -13, 110))     # call, attack, hurt, death, how far
NAMES = {}


def mob(name, size, call, attack, hurt, death, idle=None, n=(3, 3, 3, 2), words="", close=True):
    """close: its cries keep under his blow also when it stands before him (2026-12-31: all 55 kinds cried 8 dB over it there). A boss may be louder: his was weighed in his own fight."""
    c, a, h, d, far = SIZE[size]; NAMES[name] = words; near = lambda v, reach=1.4: dict(near=v, reach=reach) if close else {}
    snd(name + "_call", n[0], c, far=far, **near(c + 3.5, 2), what=words + ": it has seen you")(call); snd(name + "_attack", n[1], a, far=far, **near(a + 2.4), what=words + ": it strikes")(attack)
    snd(name + "_hurt", n[2], h, far=far, **near(h + 2.4), what=words + ": hurt")(hurt); snd(name + "_death", n[3], d, far=far, **near(d + 1), what=words + ": it falls")(death)
    snd(name + "_idle", 2, c - 9, far=far * .6, **near(c - 3, 4), what=words + ": to itself")(idle or (lambda i, r: lowpass(call(i + 1, r), 3500)))


def V(ask, one=False, **q): return lambda i, r: voice(ask, i, one=one, **q)
def V2(ask, body, at=0.0, g=-4, one=True, vg=0, **q): return lambda i, r: mix((voice(ask, i, one=one, **q), 0, vg), (body(i, r), at, g))


# ---------------------------------------------------------------- Sunblossom Vale

mob("green_slime", "s", lambda i, r: mix((slime(i, 1.1), 0, 0), (bubble(.6, r, i), 0, -8)), lambda i, r: mix((slime(i + 3, 1.15), 0, 0), (ref("slap_%02d" % (2 + i), r=.8), .08, -4), (air_(.25, r, 300, 900), 0, -8)),
    lambda i, r: mix((ref("squish_0%d" % (3 + i), r=1.0), 0, 0), (slime(i + 5, 1.3), 0, -6)), lambda i, r: mix((ref("splat_%d" % (2 + i), r=.85), 0, 0), (slime(i, .8), .05, -3), (bubble(.9, r, i) * np.linspace(1, 0, int(.9 * SR)), .1, -6), (strike(ref("squishpop"), .08), .3, -5)), lambda i, r: bubble(.7, r, i) * np.hanning(int(.7 * SR)), words="Green Slime")
@snd("slime_hop", 4, -27, far=16, what="A slime hops: off the ground, and a wet landing")
def f(i, r): return mix((slime(i, 1.5), 0, -4), (ref("slap_%02d" % (5 + i), r=.75, hi=3000), .1, 0))
_boar = lambda i, r: voice(("boar", "boar2", "pig")[i % 3], i // 3, .9, 1.3)
mob("wild_boar", "m", _boar, lambda i, r: mix((voice("boar2", i, .95, .6, one=True), 0, 0), (thud(i, .9, .1), .1, -6)), lambda i, r: voice("pigsqueal", i, .85, .5, one=True), lambda i, r: mix((voice("squeal", i, .8, 1.3), 0, 0), (fall(i, 1.2), .7, -3)), words="Wild Boar")
_bee = lambda sec, i, r, r_=1.0: norm(steady(over(rate(raw(takes("bee_call")[i % 3]), r_), sec, r), .4), 0)
mob("giant_bee", "s", lambda i, r: shape(_bee(.9, i, r), .2), lambda i, r: env(_bee(.45, i, r, 1.25), (0, -12), (.15, 0), (.45, -20)), lambda i, r: mix((env(_bee(.3, i, r, 1.45), (0, 0), (.3, -20)), 0, 0), (strike(ref("crack0%d" % (1 + i), r=1.8), .03), 0, -5)), lambda i, r: mix((voice("bee_death", i, 1.0, 1.4), 0, 0), (fall(i, .7), .9, -6)), lambda i, r: shape(_bee(1.2, i, r, .95), .4), words="Giant Bee")


@snd("bee_loop", 1, -33, far=14, loop=1, bus="World", what="A bee hangs in the air (loops)")
def f(i, r): return loop(_bee(3.4, 0, r), .4)


def wolf(name, size, k, more, words):
    mob(name, size, lambda i, r: more(mix((voice("growl" if i % 2 else "doggrowl", i, .92 * k, 1.2), 0, 0)), i, r), lambda i, r: more(mix((voice("wolfpack" if i == 0 else "growl", i + 1, 1.05 * k, .45, one=True), 0, 0), (voice("dogalarm", i, .8 * k, .3, one=True), .05, -3)), i, r), lambda i, r: more(voice("yelp", i, .9 * k, .4, one=True), i, r),
        lambda i, r: more(mix((voice("dogwhine", i, .85 * k, 1.1), 0, 0), (fall(i, .9), .7, -3)), i, r), lambda i, r: more(voice("dogpant", i, .9 * k, 1.2), i, r), words=words)
wolf("meadow_wolf", "m", 1.0, lambda x, i, r: x, "Meadow Wolf")


def folk(name, size, k, ask, words, more=lambda x, i, r: x, big=1.0, hurt=None, idle=None):
    mob(name, size, lambda i, r: more(voice(ask + "_call", i, k, 1.8), i, r), lambda i, r: more(mix((voice(ask + "_attack", i, k, .8 * big, one=True), 0, 0), (air_(.3 * big, r, 300 / big, 1300 / big, 1.0), .06, -7)), i, r), lambda i, r: more(voice(hurt or ask + "_hurt", i, k, .5 * big, one=True), i, r),
        lambda i, r: more(mix((voice(ask + "_death", i, k, 1.7 * big), 0, 0), (fall(i, big), .8 * big, -3)), i, r), idle, words=words)
folk("goblin_scavenger", "s", 1.0, "gob", "Goblin Scavenger"); folk("goblin_slinger", "s", 1.09, "gob", "Goblin Slinger"); folk("goblin_hunter", "s", .92, "gob", "Goblin Hunter")
mob("forest_sprite", "s", lambda i, r: mix((voice("sprite_call", i, 1.05, 1.2), 0, 0), (twinkle(.7, r, SWEET, 8, fall=.3), 0, -7)), lambda i, r: mix((twinkle(.3, r, SWEET, 8, fall=.2), 0, 0), (whoosh(.3, r, (0, 900), (.12, 2600), (.3, 1300)), 0, -3), (voice("sprite_hurt", i + 2, 1.15, .3, one=True), 0, -5)), lambda i, r: mix((voice("sprite_hurt", i, 1.05, .4, one=True), 0, 0), (glass(["A6", "B6", "F#6"][i], .4, r, .12), 0, -7)),
    lambda i, r: mix((voice("sprite_death", i, 1.05, 1.4), 0, 0), (chime_up(["A6", "F#6", "D6", "A5"], .12, .4, r=r, rise=-1), .1, -5), (twinkle(1.0, r, SWEET, 14), .3, -9)), words="Forest Sprite")

# ---------------------------------------------------------------- Moonwhisper Forest

mob("giant_spider", "m", lambda i, r: mix((voice("spider_call", i, .9, 1.4), 0, 0), (rattle(.8, r), .1, -7)), lambda i, r: mix((voice("spider_attack", i, .95, .5, one=True), 0, 0), (rattle(.25, r), 0, -5)), V("spider_hurt", True, r=.95, most=.5), lambda i, r: mix((voice("spider_death", i, .9, 1.5), 0, 0), (rattle(1.0, r), .2, -5), (fall(i, .9), .9, -4)), lambda i, r: rattle(.8, r) * np.hanning(int(.9 * SR))[:int(.9 * SR)], words="Giant Spider")
mob("treant", "l", V("tree_call", r=.85, most=2.0), lambda i, r: mix((voice("tree_attack", i, .85, 1.0), 0, 0), (air_(.6, r, 150, 700, 1.2), .15, -4)), lambda i, r: mix((strike(ref("crack0%d" % (2 + i), r=.8), .25), 0, 0), (voice("tree_attack", i + 2, 1.0, .4, one=True), 0, -4)), lambda i, r: mix((voice("tree_death", i, .9, 3.0), 0, 0), (fall(i, 2.2), 1.6, 0), (ref("bushbrush_%d" % (1 + i), a=0, b=1.0, r=.8), 1.5, -6)), words="Treant")
wolf("enchanted_wolf", "m", .9, lambda x, i, r: mix((x, 0, 0), (hall(twinkle(.8, r, ["D6", "A6", "E6", "F6"], 7, fall=.4), 1.0, -5), .02, -9)), "Enchanted Wolf")

# ---------------------------------------------------------------- Dragonspine

folk("kobold_digger", "s", .9, "kob", "Kobold Digger"); folk("kobold_candler", "s", 1.05, "kob", "Kobold Candler")
folk("harpy", "m", 1.0, "harpy", "Harpy", lambda x, i, r: mix((x, 0, 0), (wingbeat(i), 0, -7)))
folk("mountain_troll", "l", .95, "troll", "Mountain Troll", big=1.7)
mob("stone_golem", "l", lambda i, r: mix((shape(grind(1.4, r, i, .7), .2), 0, 0), (env(hum(1.4, r, ["D2", "A2"], 400, .4, .2, 7), (0, -20), (.4, 0), (1.4, -26)), 0, -3), (stones(i, .6), .2, -8)), lambda i, r: mix((shape(grind(.6, r, i, 1.0), .5), 0, -2), (air_(.6, r, 140, 600, 1.2), 0, 0)), lambda i, r: mix((strike(ref("impactMining_00%d" % i, r=.8, lo=100), .12), 0, 0), (stones(i, .5, 1.2), .02, -6), (glass(["D5", "A5", "E5"][i], .5, r, .15), 0, -12)),
    lambda i, r: mix((shape(grind(.8, r, i, .6), .3), 0, -3), (ref("collapse_%d" % (1 + i), a=0, b=2.2, lo=60), .35, 0), (chime_up(["A5", "E5", "D5"], .2, .5, r=r, rise=-1), .1, -11)), lambda i, r: stones(i, .5, 1.3), words="Stone Golem")
folk("young_wyvern", "l", 1.0, "wyvern", "Young Wyvern", lambda x, i, r: x, 1.4)

# ---------------------------------------------------------------- Goldsands

mob("scarab", "s", lambda i, r: mix((voice("insect_call", i, 1.15, .9), 0, 0), (rattle(.5, r), .05, -8)), lambda i, r: mix((voice("insect_attack", i, 1.1, .4, one=True), 0, 0), (strike(ref("crack0%d" % (3 + i), r=1.6), .03), 0, -5)), lambda i, r: mix((strike(ref("crack0%d" % (1 + i), r=1.5), .05), 0, 0), (voice("insect_attack", i + 2, 1.3, .25, one=True), 0, -5)), lambda i, r: mix((voice("insect_death", i, 1.1, 1.0), 0, 0), (ref("crack0%d" % (4 + i), r=1.2, a=.1, b=.7), .15, -3)), words="Dune Scarab")
def man(name, size, k, words, call, more=lambda x, i, r: x, atk="bandit_attack"):
    mob(name, size, lambda i, r: more(voice(call, i, k, 1.2), i, r), lambda i, r: more(mix((voice(atk, i, k, .5, one=True), 0, 0), (air_(.28, r, 400, 1500, .9), .06, -6)), i, r), lambda i, r: more(voice("pirate_hurt" if i % 2 else "hurtman", i, k * 1.02, .45, one=True), i, r), lambda i, r: more(mix((voice("pirate_death" if i % 2 else "dieman", i, k, 1.4), 0, 0), (fall(i), .8, -2)), i, r), words=words)
man("desert_bandit", "m", 1.05, "Desert Bandit", "bandit_attack"); man("bandit_archer", "m", 1.12, "Bandit Archer", "bandit_attack")
def spirit(sec, r, deep=1.0): return mix((sand(sec, r), 0, 0), (env(hum(sec, r, ["D3", "D#4", "A3"], 900, .5, .15, 6), (0, -20), (sec * .3, 0), (sec, -28)), 0, -6))
mob("sand_spirit", "m", lambda i, r: mix((spirit(1.3, r), 0, 0), (ghostly(voice("wraith_call", i, .75, 1.2, hi=1800), r), 0, -5)), lambda i, r: mix((sand(.5, r, 1200, 4200), 0, 0), (voice("wraith_attack", i, .8, .5, one=True, hi=2500), 0, -7)), lambda i, r: sand(.35, r, 1800, 3500), lambda i, r: mix((sand(1.6, r, 2500, 900), 0, 0), (chime_up(["A5", "E5", "D#5"], .2, .6, BELL, r, -1), 0, -9), (ghostly(voice("wraith_death", i, .75, 1.4, hi=1800), r), 0, -7)), words="Sand Spirit")
mob("giant_scorpion", "l", lambda i, r: mix((voice("insect_call", i + 2, .62, 1.6), 0, 0), (rattle(1.0, r), .1, -5)), lambda i, r: mix((voice("insect_attack", i, .65, .7, one=True), 0, 0), (strike(ref("crack0%d" % (1 + i), r=.9), .06), .05, -3)), lambda i, r: mix((strike(ref("crack0%d" % (4 + i), r=1.0), .07), 0, 0), (voice("spider_hurt", i, .7, .5, one=True), 0, -3)), lambda i, r: mix((voice("insect_death", i, .65, 1.8), 0, 0), (ref("crack0%d" % (2 + i), r=.8, a=.1, b=.9), .3, -3), (fall(i, 1.5), 1.1, -3)), words="Giant Scorpion")
folk("mummy", "m", .95, "mummy", "Mummy", lambda x, i, r: hall(x, .7, -9, 3000)); folk("mummy_priest", "m", .82, "mummy", "Tomb Priest", lambda x, i, r: hall(mix((x, 0, 0), (env(modes(293.7, 1.0, r, BELL, .5), (0, 0)), 0, -15)), 1.0, -7, 3000))

# ---------------------------------------------------------------- Mistveil

mob("giant_leech", "m", V("leech_call", r=.9, most=1.3), lambda i, r: mix((voice("leech_attack", i, .95, .6, one=True), 0, 0), (ref("slap_%02d" % (8 + i), r=.8), .1, -5)), lambda i, r: mix((ref("squish_0%d" % (2 + i), r=.9), 0, 0), (voice("leech_attack", i + 2, 1.3, .3, one=True), 0, -5)), lambda i, r: mix((voice("leech_call", i + 2, .7, 1.4), 0, 0), (ref("splat_%d" % (5 + i), r=.8), .5, -2)), words="Giant Leech")
folk("lizardman_warrior", "m", .92, "lizard", "Scaleback Warrior"); folk("lizardman_shaman", "m", 1.08, "lizard", "Scaleback Shaman", lambda x, i, r: mix((x, 0, 0), (rattle(.5, r), .1, -10)))
folk("drowned_dead", "m", 1.05, "mummy", "Drowned Dead", lambda x, i, r: mix((x, 0, 0), (bubble(min(1.2, len(x) / SR), r, i), 0, -6)))
mob("bone_archer", "m", lambda i, r: mix((bones(i, r, 9, .8), 0, 0), (voice("mummy_call", i + 3, 1.25, 1.0, lo=300), 0, -3)), lambda i, r: mix((bones(i, r, 4, .2), 0, 0), (voice("mummy_attack", i, 1.25, .5, one=True, lo=300), 0, -4)), lambda i, r: mix((bones(i, r, 4, .15), 0, 0), (voice("mummy_hurt", i, 1.25, .4, one=True, lo=300), 0, -4)), lambda i, r: mix((bones(i, r, 18, 1.1), .1, 0), (voice("mummy_death", i, 1.2, 1.2, lo=250), 0, -3)), lambda i, r: bones(i, r, 5, .7), words="Bone Archer")
folk("bog_troll", "l", .85, "troll", "Bog Troll", lambda x, i, r: mix((x, 0, 0), (bubble(min(1.0, len(x) / SR), r, i), 0, -9)), 1.7)
folk("swamp_witch", "m", 1.0, "witch", "Swamp Witch")

# ---------------------------------------------------------------- Frostfang

wolf("ice_wolf", "m", 1.06, lambda x, i, r: mix((x, 0, 0), (shards(.5, r, 8), .02, -10)), "Ice Wolf")
folk("yeti", "l", .95, "yeti", "Yeti", big=1.6)
mob("ice_elemental", "m", lambda i, r: mix((chime_up([["A5", "E6", "D6"], ["E5", "B5", "A5"], ["A5", "C#6", "E6"]][i % 3], .14, .7, r=r), 0, 0), (whoosh(1.0, r, (0, 900), (.4, 3000), (1, 1200)), 0, -5), (ref("icecrack_%d" % (1 + i % 5), a=0, b=1, lo=300), 0, -9)), lambda i, r: mix((whoosh(.4, r, (0, 1500), (.2, 4000), (.4, 1500)), 0, 0), (shards(.4, r, 14), .1, -3)), lambda i, r: crack_ice(i, r, .25, .7), lambda i, r: mix((crack_ice(i, r, 1.0, 1.7), .1, 0), (shards(1.4, r, 50, when=lambda u: u ** 1.2), .1, -2)), words="Ice Elemental")
folk("frost_giant", "l", .9, "giant", "Frost Giant", big=1.9)
folk("frost_wraith", "m", 1.0, "wraith", "Frost Wraith", lambda x, i, r: mix((ghostly(x, r, -4), 0, 0), (whoosh(min(1.4, len(x) / SR), r, (0, 1500), (.4, 2600), (min(1.4, len(x) / SR), 900)), 0, -9)))

# ---------------------------------------------------------------- Stormcoast

folk("pirate_cutthroat", "m", 1.05, "pirate", "Blackwake Cutthroat"); folk("pirate_gunner", "m", .92, "pirate", "Blackwake Gunner")
folk("siren", "m", 1.0, "siren", "Siren", lambda x, i, r: hall(x, 1.4, -7, 6000))
def wave_(i, sec=1.2, r_=1.0): return env(over(rate(raw("seawash_%d" % (1 + i % 3)), r_), sec, np.random.default_rng(i + 5)), (0, -14), (sec * .25, 0), (sec, -24))
mob("water_elemental", "m", lambda i, r: mix((wave_(i, 1.4, .8), 0, 0), (bubble(1.0, r, i), 0, -4)), lambda i, r: mix((ref("splash_%d" % (1 + i)), .1, 0), (air_(.35, r, 250, 900), 0, -2)), lambda i, r: ref("splash_%d" % (2 + i), r=1.25), lambda i, r: mix((ref("splash_%d" % (3 + i), r=.6), 0, 0), (wave_(i + 1, 1.8, .7), .1, -2)), words="Tide Elemental")
folk("storm_harpy", "m", .86, "harpy", "Storm Harpy", lambda x, i, r: mix((x, 0, 0), (arcs(.5, r, 22), 0, -9), (wingbeat(i, .85), 0, -7)))
folk("sea_serpent", "l", .9, "serpent", "Sea Serpent", lambda x, i, r: mix((x, 0, 0), (ref("splash_%d" % (1 + i % 4), r=.7), 0, -7)), 1.7, hurt="serpent_attack")

# ---------------------------------------------------------------- Evernight

folk("shadow_beast", "m", .9, "shadow", "Shadow Beast", lambda x, i, r: hall(x, .9, -9, 2500))
mob("corrupted_mage", "m", V("mage_call", r=.95, most=1.6), lambda i, r: mix((voice("mage_attack", i, .95, .6, one=True), 0, 0), (whoosh(.4, r, (0, 300), (.12, 1200), (.4, 350)), 0, -5)), lambda i, r: voice("pirate_hurt", i + 3, 1.1, .4, one=True), lambda i, r: mix((voice("mage_attack", i + 2, .8, .9), 0, 0), (hall(whoosh(1.4, r, (0, 2000), (1.4, 200)), 1, -6), 0, -5), (fall(i), .9, -4)), words="Corrupted Mage")
folk("dark_knight", "l", .88, "knight", "Dark Knight", lambda x, i, r: mix((x, 0, 0), (strike(ref("impactMetal_medium_00%d" % (i % 5), r=.6, hi=3000), .2), 0, -9)), 1.2)
def marble(L, r, sec=1.6): return mix(*[(modes(BD.hz(BD.midi(n)), sec, r, BELL, .9), .02 * j, -2 * j) for j, n in enumerate(L)])
mob("fallen_guardian", "l", lambda i, r: hall(mix((marble(["D3", "A3", "D4"], r), 0, 0), (shape(grind(1.2, r, i, .8), .2), 0, -4), (env(hum(1.5, r, ["D3", "A3", "F4"], 1200, .2), (0, -20), (.5, 0), (1.5, -30)), 0, -4)), 1.4, -9), lambda i, r: mix((air_(.55, r, 160, 800, 1.2), 0, 0), (iron(i, .5, .4), .25, -6)), lambda i, r: mix((strike(ref("impactMining_00%d" % i, r=.9, lo=120), .1), 0, 0), (iron(i, .6, .35), 0, -3), (marble([["A4", "D5"], ["D4", "A4"], ["F4", "A4"]][i], r, .7), 0, -9)),
    lambda i, r: hall(mix((ref("collapse_%d" % (3 + i), a=0, b=2.4, lo=60), .3, 0), (marble(["D4", "A3", "D3"], r, 2.4), 0, -4), (iron(1, .4, .8), .5, -4)), 1.5, -10), words="Fallen Guardian")
mob("ancient_dragon", "b", V("dragon_call", r=1.0, most=3.5), lambda i, r: mix((voice("dragon_growl", i, 1.1, 1.0, one=True), 0, 0), (air_(.6, r, 140, 700, 1.2), .1, -5)), V("dragon_hurt", True, r=1.0, most=1.2), lambda i, r: mix((voice("dragon_death", i, .95, 5.0), 0, 0), (fall(i, 3), 3.4, 0), (ground(i, r, 1.2, 1.6), 3.4, -2)), V("dragon_growl", r=.9, most=2.5), words="Ancient Dragon")

# ---------------------------------------------------------------- the bosses: the same peoples, larger, in their halls

H = lambda x, sec=1.2, wet=-11, dark=3500: hall(x, sec, wet, dark)
def deep(x, k=.5, g=-5): return mix((x, 0, 0), (lowpass(rate(x, k), 500)[:len(x) + SR // 2], 0, g))                       # an octave under itself: twice as large
def boss(name, words, call, attack, hurt, death, rage=None, n=(2, 3, 4, 1)):
    mob(name, "b", call, attack, hurt, death, None, n, words, close=False); snd(name + "_rage", 1, -14, far=120, what=words + ": at half his health he changes")(rage or (lambda i, r: H(mix((deep(call(2, r)), 0, 0), (skin("bdrumhard", 0)[:SR], 0, -4)), 1.5)))
boss("king_gloop", "King Gloop", lambda i, r: H(mix((slime(i, .45), 0, 0), (slime(i + 2, .6), .3, -2), (bubble(1.6, r, i), 0, -7), (voice("troll_call", i, .8, 1.6, hi=900), .05, -5))), lambda i, r: mix((slime(i + 1, .55), 0, 0), (ref("slap_%02d" % (2 + i), r=.5), .25, 0), (thud(i, .5, .3), .25, -2)), lambda i, r: mix((ref("squish_0%d" % (2 + i), r=.55), 0, 0), (slime(i + 4, .7), 0, -3)), lambda i, r: H(mix((slime(1, .4), 0, 0), (ref("splat_2", r=.45), .5, 0), (ref("splat_5", r=.55), .8, -2), (bubble(2.4, r) * np.linspace(1, 0, int(2.4 * SR)), .6, -5), *[(raw("lib:doors/coins:%d" % j), 1.0 + .1 * j, -9) for j in range(5)])))
boss("old_bristleback", "Old Bristleback", lambda i, r: H(deep(voice("boarboss_call", i, .75, 2.6))), lambda i, r: mix((voice("boarboss_call", i + 1, .85, .8, one=True), 0, 0), (thud(i, .5, .25), .15, -3)), lambda i, r: voice("squeal", i, .55, .8, one=True), lambda i, r: H(mix((deep(voice("squeal", 0, .5, 2.4)), 0, 0), (fall(1, 2.6), 1.9, 2), (ref("bushbrush_2", a=0, b=1), 1.9, -7))))
boss("queen_honeymaw", "Queen Honeymaw", lambda i, r: H(mix((shape(_bee(1.8, i, r, .6), .25), 0, 0), (voice("insect_call", i, .6, 1.4), .1, -5))), lambda i, r: env(_bee(.7, i, r, .8), (0, -14), (.25, 0), (.7, -22)), lambda i, r: mix((voice("spider_hurt", i, .75, .6, one=True), 0, 0), (env(_bee(.5, i, r, .9), (0, 0), (.5, -20)), 0, -3)), lambda i, r: H(mix((voice("bee_death", 0, .55, 2.6), 0, 0), (voice("spider_death", 1, .7, 1.8), .1, -4), (fall(0, 2), 2.0, 0))))
boss("vexweave", "Vexweave the Silkmother", lambda i, r: H(mix((deep(voice("spider_call", i, .6, 2.0)), 0, 0), (rattle(1.6, r), .1, -7))), lambda i, r: mix((voice("spider_attack", i, .62, .8, one=True), 0, 0), (rattle(.4, r), 0, -5), (thud(i, .7, .12), .15, -5)), lambda i, r: voice("spider_hurt", i, .62, .8, one=True), lambda i, r: H(mix((deep(voice("spider_death", 0, .55, 2.8)), 0, 0), (rattle(2.0, r), .2, -6), (fall(1, 2), 2.1, 0))))
boss("elderbark", "Elderbark the Hollow", lambda i, r: H(mix((deep(voice("tree_call", i, .65, 3.0)), 0, 0), (chime_up(["D5", "A5", "F6"], .3, .8, r=r), .3, -13))), lambda i, r: mix((voice("tree_attack", i, .65, 1.2), 0, 0), (air_(.7, r, 110, 550, 1.2), .2, -2)), lambda i, r: mix((strike(ref("crack0%d" % (3 + i), r=.55), .35), 0, 0), (voice("tree_attack", i + 2, .7, .6, one=True), 0, -3)), lambda i, r: H(mix((voice("tree_death", 0, .7, 4.5), 0, 0), (fall(0, 3.5), 2.9, 2), (ref("collapse_2", a=0, b=2.4), 2.9, -3), (chime_up(["F6", "A5", "D5"], .5, 1.0, r=r, rise=-1), .4, -9))))
def huge(name, words, ask, k, more=lambda x, i, r: x, hurt=None):
    boss(name, words, lambda i, r: H(more(deep(voice(ask + "_call", i, k, 3.2)), i, r)), lambda i, r: more(mix((voice(ask + "_attack", i, k, 1.1, one=True), 0, 0), (air_(.6, r, 130, 650, 1.2), .12, -5)), i, r), lambda i, r: more(voice(hurt or ask + "_hurt", i, k, .8, one=True), i, r), lambda i, r: H(more(mix((deep(voice(ask + "_death", i, k * .95, 4.0)), 0, 0), (fall(i, 2.8), 2.4, 1)), i, r), 1.6))
huge("gorrok", "Gorrok Stonefist", "troll", .78)
boss("skarn", "Skarn, the Crystal Colossus", lambda i, r: H(mix((shape(grind(2.2, r, i, .5), .2), 0, 0), (chime_up([["D4", "A4", "E5", "F#5"], ["D4", "F#4", "A4", "E5"]][i % 2], .25, 1.4, r=r), .1, -4), (hum(2.2, r, ["D2", "A2"], 400, .4, .2, 5) * np.hanning(int(2.2 * SR)), 0, -4))), lambda i, r: mix((shape(grind(.7, r, i, .8), .5), 0, -2), (air_(.7, r, 120, 550, 1.2), 0, 0), (glass(["D5", "A4", "E5"][i], .9, r, .35), .3, -9)), lambda i, r: mix((crack_ice(i, r, .5, 1.6), 0, 0), (strike(ref("impactMining_00%d" % i, r=.6, lo=90), .15), 0, 0)), lambda i, r: H(mix((crack_ice(1, r, 1.4, 2.2), .1, 0), (ref("collapse_1", a=0, b=3, lo=50), .4, 0), (shards(2.4, r, 90, 1400, when=lambda u: u), .3, -3), (chime_up(["F#5", "E5", "A4", "D4"], .35, 1.4, r=r, rise=-.5), .2, -6)), 1.8))
huge("vyrathax", "Vyrathax the Stormwing", "wyvern", .72, lambda x, i, r: mix((x, 0, 0), (arcs(.8, r, 34), .05, -11), (wingbeat(i, .5), 0, -6)))
boss("sekhar", "Sekhar the Deathstalker", lambda i, r: H(mix((deep(voice("insect_call", i, .42, 2.4)), 0, 0), (rattle(1.8, r), 0, -6), (sand(1.6, r, 500, 1800), 0, -8))), lambda i, r: mix((voice("insect_attack", i, .45, .9, one=True), 0, 0), (strike(ref("crack0%d" % (1 + i), r=.6), .1), .08, -2)), lambda i, r: mix((strike(ref("crack0%d" % (4 + i), r=.65), .12), 0, 0), (voice("spider_hurt", i, .5, .8, one=True), 0, -3)), lambda i, r: H(mix((deep(voice("insect_death", 0, .42, 3.2)), 0, 0), (fall(1, 2.8), 2.2, 1), (sand(1.6, r), 2.2, -5))))
huge("ankhamet", "Ankhamet, the Buried King", "mummy", .68, lambda x, i, r: hall(mix((x, 0, 0), (modes(146.8, 1.8, r, BELL, .9), 0, -12)), 2.0, -7, 2500))
huge("mother_murkroot", "Mother Murkroot", "witch", .86, lambda x, i, r: mix((x, 0, 0), (bubble(min(2, len(x) / SR), r, i), 0, -10)))
boss("mawgrim", "Mawgrim the Drowned Maw", lambda i, r: H(mix((deep(voice("hydra_call", i, .75, 3.4)), 0, 0), (voice("serpent_call", i, .8, 2.6), .25, -3), (ref("splash_1", r=.5), 0, -6))), lambda i, r: mix((voice("serpent_attack", i, .8, .8, one=True), 0, 0), (ref("splash_%d" % (1 + i), r=.7), .1, -5)), lambda i, r: voice("wyvern_hurt", i, .65, .8, one=True), lambda i, r: H(mix((deep(voice("serpent_death", 0, .75, 4.2)), 0, 0), (ref("splash_3", r=.4), 2.6, 0), (bubble(2, r), 2.8, -5))))
huge("hrimgar", "Hrimgar, Jarl of the Frost Giants", "giant", .76)
boss("isolde", "Isolde, the Rime Queen", lambda i, r: H(mix((voice("queen_laugh", i, .95, 2.4), 0, 0), (chime_up(["A5", "E6", "D6", "C6"], .3, 1.0, r=r), .1, -7)), 2.0, -7, 6000), lambda i, r: H(mix((voice("siren_attack", i, .9, .6, one=True), 0, 0), (whoosh(.5, r, (0, 1200), (.2, 4000), (.5, 1500)), 0, -4)), 1.3, -9, 6000), lambda i, r: H(mix((voice("siren_hurt", i, .95, .6, one=True), 0, 0), (shards(.4, r, 10), 0, -8)), 1.2, -10, 6000), lambda i, r: H(mix((voice("wraith_death", 0, 1.0, 3.2), 0, 0), (crack_ice(1, r, 1.3, 2.0), 1.6, 0), (shards(2.0, r, 80, when=lambda u: u ** 1.3), 1.6, -2), (chime_up(["E6", "D6", "C6", "A5"], .4, 1.2, r=r, rise=-.5), 0, -8)), 2.2, -8, 6000))
huge("dreadmoor", "Captain Dreadmoor", "pirate", .78, lambda x, i, r: hall(x, 1.4, -7, 2500))
boss("thalassor", "Thalassor, the Leviathan", lambda i, r: H(mix((deep(voice("serpent_call", i, .62, 3.6)), 0, 0), (voice("whale", i, .7, 3.0), .1, -4), (wave_(i, 3, .6), 0, -5)), 2.0), lambda i, r: mix((voice("serpent_attack", i, .62, 1.0, one=True), 0, 0), (ref("splash_%d" % (1 + i), r=.5), .15, -3)), lambda i, r: voice("dragon_hurt", i, .85, 1.2, one=True), lambda i, r: H(mix((deep(voice("serpent_death", 1, .6, 5)), 0, 0), (voice("whale", 1, .55, 4), .3, -2), (ref("splash_2", r=.35), 3.2, 1), (wave_(2, 3.5, .5), 3.2, 0)), 2.2))
boss("morvane", "Morvane the Hollow Archmage", lambda i, r: H(mix((voice("mage_call", i, .8, 2.4), 0, 0), (chime_up(["D5", "G#5", "F6"], .3, 1.2, BELL, r), 0, -10)), 2.2, -6), lambda i, r: H(mix((voice("mage_attack", i, .8, .8, one=True), 0, 0), (whoosh(.5, r, (0, 250), (.15, 1300), (.5, 300)), 0, -3)), 1.4, -9), lambda i, r: H(voice("knight_hurt", i, 1.05, .6, one=True), 1.4, -7), lambda i, r: H(mix((voice("mage_attack", 1, .65, 1.4), 0, 0), (whoosh(3, r, (0, 3500), (3, 150), amp=((0, -20), (.6, 0), (3, -24))), .3, -2), (chime_up(["F6", "G#5", "D5", "D4"], .35, 1.4, BELL, r, -.5), .3, -5), (boom(1.2, 110, 36, .4), 1.6, -3)), 2.4, -7))
huge("nyxaroth", "Nyxaroth, the Evernight Dragon", "dragon", .8, lambda x, i, r: hall(x, 1.8, -10, 2500))
boss("zithrael", "King Zithrael, the Evernight King", lambda i, r: H(mix((deep(voice("man_laugh", i, .85, 2.8)), 0, 0), (modes(73.4, 2.6, r, BELL, 1.4), 0, -8)), 2.4, -7), lambda i, r: H(mix((voice("knight_attack", i, .85, .8, one=True), 0, 0), (air_(.6, r, 150, 900, 1.2), .05, -3), (blade(i, .6, .5), .1, -10)), 1.4, -10), lambda i, r: H(voice("knight_hurt", i, .85, .7, one=True), 1.4, -8), lambda i, r: H(mix((deep(voice("knight_death", 0, .75, 3.4)), 0, 0), (iron(1, .4, .9), 1.9, -2), (modes(73.4, 4, r, BELL, 2), 1.9, -3), (chime_up(CALL, .3, 1.6, BELL, r), 2.6, -5), (shards(2.2, r, 60, when=lambda u: u ** 1.2), 2.4, -9)), 2.8, -6),
     lambda i, r: H(mix((deep(voice("knight_attack", 0, .75, 1.6)), 0, 0), (skin("bdrumhard", 0)[:SR], 0, -2), (marble(["D2", "A2", "G#3"], r, 3), 0, -3), (whoosh(2.2, r, (0, 250), (2, 2800), (2.2, 3000), up=.8), 0, -6)), 2.6, -7))


import kit as _K
if __name__ == "__main__":
    print(len(RECIPES)); run()
