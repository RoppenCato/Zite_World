"""What grows where: trees in groves with clearings, bushes at their edges, stones at the cliffs' feet, reeds along the water. Owner: Ross.
Model ids are Percy, AD's (Art Director/docs/names.md). Each row of GROW: ids with their shares, metres between two, a field that says how thick (0..1), and what the ground must be."""
import numpy as np
from nz import *
from plan import *


def fields(L):
    """The things a plant asks of a place, 0..1 each."""
    f = {}; h = L.h; s = slope(blur(h, 2)); f["slope"] = s; f["open"] = np.ones((N, N), f32)
    dry = np.where(L.water, 0, away(L.water, 60)); f["dry"] = dry; dep = np.where(L.water, L.face - h, 0); f["deep"] = dep
    inn = ss(6, -14, L.da); lair = ss(26, 6, L.dl); f["in"] = inn
    way = np.minimum(L.dr - 4.2, L.dt - 2.4); f["way"] = way
    n = fbm(X, Z, 120, 3, 201); n2 = noise(X, Z, 38, 204); f["n"] = n; f["n2"] = n2
    # groves: noise against how wooded a stretch is
    w = np.zeros((N, N), f32)
    for zone, much in dict(sunblossom=.40, moonwhisper=.80, dragonspine=.56, crownlands=.34, goldsands=.10, mistveil=.50, frostfang=.46, stormcoast=.40, evernight=.42).items(): w += L.w[ZI[zone]] * much
    south = ss(1120, 1230, Z) * L.w[0]; w = w + south * .34                                        # the woods round the camp
    w = w + ss(60, 10, L.edge) * .14 - inn * .20 + ss(5, 40, L.mount) * .10
    v = n * .55 + n2 * .28 + .5; f["wood"] = ss(1 - w - .10, 1 - w + .14, v); f["rim"] = np.clip(1 - np.abs(v - (1 - w)) / .13, 0, 1) * (1 - lair)
    f["much"] = w; f["patch"] = ss(.12, .34, noise(X, Z, 30, 207)); f["patch2"] = ss(.12, .34, noise(X, Z, 26, 208)); f["patch3"] = ss(.15, .36, noise(X, Z, 34, 209)); f["patch4"] = ss(.15, .36, noise(X, Z, 22, 210))
    f["shore"] = ss(9, 2, dry) * (dry > .5); f["bank"] = ss(26, 6, dry) * (dry > 1.5); f["wade"] = ss(0, .15, dep) * ss(1.1, .6, dep)
    f["stone"] = np.clip(ss(.30, .62, s) + ss(1.5, 8, L.mount) * ss(30, 8, L.mount) * .8, 0, 1); f["cliff"] = ss(.75, 1.15, s); f["foot"] = ss(.5, 4, L.mount) * ss(26, 7, L.mount)
    f["crag"] = L.crag; f["skirt"] = np.clip(blur(L.crag, 7) * 2.2, 0, 1) * (L.crag < .5); f["high"] = L.mount; f["by"] = ss(26, 6, way) * ss(1, 3, way); f["round"] = np.clip(1 - np.abs(L.dl - 6) / 12, 0, 1) * ss(5, 9, L.dt); f["beach"] = ss(20, 6, L.coast) * (L.coast > 1); f["sea"] = ss(-90, -14, L.coast) * (L.coast < -7)
    f["chasm"] = ss(14, 3, L.chasm) * (L.chasm > .5); f["lair"] = lair
    return f


def near(id_, r, soft=25):
    x, z = spot(id_); return ss(r + soft, r, np.hypot(X - x, Z - z))


BIG, TREE, BUSH, SMALL, ROCK, GIANT = 700, 520, 170, 80, 240, 1500


def grow(L, f):
    """rows: zone, {id: share}, gap, thickness, dict(slope at most, free: radius kept free, size (from, to), far, solid, water, sink, turn)"""
    g = lambda *n: np.minimum(1, sum(np.maximum(0, f[k]) for k in n)); wood, rim, op = f["wood"], f["rim"], 1 - f["wood"]; inn = f["in"]; R = []
    calm = 1 - inn * .55; lowland = ss(70, 30, f["high"])

    def put(zone, ids, gap, thick, **k): R.append((zone, ids, gap, thick, k))
    T = dict(far=TREE, solid=.45, free=1.9, slope=.62, size=(.82, 1.28)); B = dict(far=BUSH, solid=0, free=.9, slope=.75, size=(.75, 1.3)); S = dict(far=SMALL, solid=0, free=.35, slope=.6, size=(.75, 1.35)); K = dict(far=ROCK, solid=.8, free=1.1, slope=1.4, size=(.7, 1.5), sink=.18, tilt=1)

    # ---- Sunblossom Valley
    z = "sunblossom"; south = ss(1130, 1230, Z); river = f["bank"]
    put(z, dict(oak_a=3, oak_b=3, oak_c=2), 9.5, wood * .72, **{**T, "free": 2.8, "solid": .6, "far": BIG})
    put(z, dict(birch_a=1, birch_b=1), 6, wood * (.10 + .34 * f["patch"]) + rim * .20 * f["patch"], **T)
    put(z, dict(blossom_a=2, blossom_b=2, blossom_c=1), 7, rim * .34 + op * f["patch2"] * .13, **{**T, "free": 2.4})
    put(z, dict(poplar_a=1, poplar_b=1), 6.5, op * (f["by"] * f["patch3"] * .55 + river * f["patch4"] * .3), **T)
    put(z, dict(appletree_a=1, appletree_b=1), 8, near("millbrook", 60, 80) * op * f["patch3"] * .5 + op * .008, **{**T, "solid": .3})
    put(z, dict(boulder_a=1, boulder_b=1), 14, f["foot"] * .15 + near("goblin_tors", 90, 30) * .16 + .005, **{**K, "solid": 1.6, "free": 2.2, "far": 420})
    put(z, dict(standing_stone_a=1, standing_stone_b=1, standing_stone_c=1), 13, near("goblin_tors", 95, 20) * .15 + near("windmill_fields", 40, 60) * .015, **{**K, "size": (.85, 1.2), "far": BIG, "slope": .4})
    put(z, dict(comb_a=1, comb_b=1), 6, np.clip(1 - np.abs(L.dl - 3) / 8, 0, 1) * near("honeycomb_cliffs", 50, 10) * .7, **{**K, "size": (.8, 1.3)})
    put(z, dict(bush_a=2, bush_b=2, bush_c=1), 4, rim * .24 + wood * .13 + river * .07 + near("bramble_run", 90, 20) * .10 + near("bristle_hollow", 80, 20) * .10, **B)
    put(z, dict(flowerbush_a=1, flowerbush_b=1), 5, rim * .20 + op * f["patch2"] * .07 + f["by"] * .05, **B)
    put(z, dict(berrybush_a=1), 6, rim * .12 + near("bramble_run", 95, 20) * .20, **B)
    put(z, dict(fern_a=1, fern_b=1), 3, wood * (.06 + .16 * f["patch4"]), **S)
    put(z, dict(mushrooms_a=1, mushrooms_b=1), 4, wood * f["patch3"] * .07, **S)
    put(z, dict(log_a=1, stump_a=1), 13, wood * .14, **{**B, "solid": .4, "size": (.8, 1.2)})
    put(z, dict(rock_a=1, rock_b=1, rock_c=1, rock_d=1), 7, f["stone"] * .35 + f["shore"] * .16 + op * .014 + near("goblin_tors", 110, 20) * .10, **K)
    for q, p in (("daisy_a", "patch"), ("poppy_a", "patch2"), ("bluebell_a", "patch3"), ("buttercup_a", "patch4"), ("tulip_a", "patch2")): put(z, {q: 1}, 3.4, op * ss(.5, 1, f[p]) * (.045 + .10 * near("humming_meadow", 105, 25)) + (wood * f[p] * .07 if q == "bluebell_a" else 0), **S)
    put(z, dict(sunflower_a=1), 3, near("millbrook", 58, 40) * f["patch"] * .22 + near("windmill_fields", 100, 20) * f["patch"] * .08, **S)
    put(z, dict(clover_a=1, tallgrass_a=2), 5, op * .035, **S)
    put(z, dict(reeds_a=1, reeds_b=1), 2.2, f["shore"] * f["n2"].clip(0, 1) * .8, **{**S, "far": 130})
    put(z, dict(lily_a=1, lily_b=1), 2.6, f["wade"] * f["patch"] * .3, **{**S, "water": 1})

    # ---- Moonwhisper Woods
    z = "moonwhisper"
    put(z, dict(elder_a=1, elder_b=1, elder_c=1), 17, wood * .62 + rim * .12, **{**T, "free": 4.2, "solid": 1.7, "far": BIG, "size": (.85, 1.3)})
    put(z, dict(moontree_a=1, moontree_b=1, moontree_c=1), 8, wood * .34 + rim * .30 + river * .16, **{**T, "far": BIG})
    put(z, dict(twisted_a=1, twisted_b=1), 9, wood * .16 + near("silkwood", 130, 30) * .16 + rim * .1, **T)
    put(z, dict(glowcap_a=2, glowcap_b=2, glowcap_c=1), 7, f["patch2"] * (.16 + .30 * near("gleamcap_path", 115, 30)) + river * .08, **{**T, "solid": .4, "free": 1.5, "size": (.6, 1.35)})
    put(z, dict(root_a=1, root_b=1), 24, wood * .30, **{**B, "far": 320, "free": 3.5, "solid": 0, "size": (.8, 1.3), "slope": .35})
    put(z, dict(fairy_arch_a=1), 40, near("fairy_ruins", 90, 20) * .5, **{**K, "size": (.9, 1.2), "far": BIG, "slope": .3})
    put(z, dict(fairy_stone_a=1, fairy_stone_b=1, fairy_stone_c=1), 9, near("fairy_ruins", 95, 20) * .20 + .004, **{**K, "size": (.8, 1.25), "slope": .4})
    put(z, dict(web_a=1, web_b=1), 14, near("silkwood", 130, 15) * .24 + near("silk_cathedral", 40, 30) * .5, **{**B, "size": (.7, 1.3)})
    put(z, dict(cocoon_a=1), 11, near("silkwood", 120, 15) * .12 + near("silk_cathedral", 40, 25) * .35, **B)
    put(z, dict(boulder_a=1), 14, f["foot"] * .16 + .012, **{**K, "solid": 1.6, "free": 2.2, "far": 420})
    put(z, dict(crystal_a=1, crystal_b=1), 11, f["patch4"] * .07 + near("moonpool", 60, 30) * .10, **{**K, "size": (.6, 1.3)})
    put(z, dict(bush_a=1, bush_b=1), 5, wood * .12 + rim * .16, **B)
    put(z, dict(glowfern_a=1, glowfern_b=1), 3, wood * (.05 + .20 * f["patch"]) + f["shore"] * .12, **{**S, "far": 110})
    put(z, dict(moonflower_a=1, moonflower_b=1, moonflower_c=1), 3.4, f["patch3"] * .16 + river * .10, **{**S, "far": 110})
    put(z, dict(gleamcaps_a=1, gleamcaps_b=1), 3.4, f["patch2"] * .15 + wood * .02, **{**S, "far": 110})
    put(z, dict(log_a=1, stump_a=1), 14, wood * .16, **{**B, "solid": .4})
    put(z, dict(rock_a=1, rock_b=1, rock_c=1), 7.5, f["stone"] * .28 + f["shore"] * .14 + .014, **K)
    put(z, dict(lily_a=1), 2.6, f["wade"] * .22, **{**S, "water": 1})

    # ---- Dragonspine Mountains
    z = "dragonspine"; line = ss(205, 165, L.h + f["n"] * 40)
    put(z, dict(pine_a=2, pine_b=2, pine_c=1), 6.2, ((wood * .55 + rim * .12) * calm + inn * f["patch"] * ss(0, .3, f["n"]) * .26 + f["skirt"] * .22) * line, **{**T, "far": BIG, "slope": .85})
    put(z, dict(snowpine_a=1, snowpine_b=1), 7, (wood * .40 + rim * .1) * (1 - line) * calm, **{**T, "far": BIG, "slope": .85})
    put(z, dict(dwarfpine_a=1), 5, f["stone"] * .14 + rim * .12, **{**B, "slope": 1.0, "far": 260})
    put(z, dict(spire_a=1, spire_b=1), 44, f["foot"] * .20 + near("crystal_hollow", 150, 40) * .10, **{**K, "far": GIANT, "solid": 4, "free": 6, "size": (.7, 1.3)})
    put(z, dict(cliff_a=1, cliff_b=1, cliff_c=1), 18, f["cliff"] * .16, **{**K, "far": BIG, "solid": 4, "free": 4, "size": (.8, 1.5), "slope": 3})
    cr = near("crystal_hollow", 118, 30); vault = near("colossus_vault", 45, 40)
    put(z, dict(crystal_giant_a=1, crystal_giant_b=1), 24, cr * ss(.1, .5, 1 - inn * .8) * .55 + vault * f["round"] * .8, **{**K, "far": GIANT, "solid": 2.6, "free": 4, "size": (.7, 1.35), "slope": 2})
    put(z, dict(crystal_a=1, crystal_b=1, crystal_c=1, crystal_d=1), 8, cr * .22 + vault * .30 + f["cliff"] * .012, **{**K, "far": 420, "solid": 1.1, "size": (.6, 1.4)})
    put(z, dict(crystal_small_a=1, crystal_small_b=1), 4, cr * .13 + vault * .2 + f["stone"] * .012, **{**K, "solid": 0, "free": .6, "far": 130})
    put(z, dict(nest_a=1), 24, near("feather_crags", 115, 10) * .22 + near("wyvern_roost", 120, 10) * .26, **{**K, "size": (.8, 1.3), "far": 420, "slope": .5, "tilt": 0})
    put(z, dict(bones_a=1), 18, near("trollbridge", 120, 10) * .2 + near("wyvern_roost", 120, 10) * .22 + near("gorroks_throne", 38, 10) * .4, **{**B, "size": (.8, 1.3)})
    put(z, dict(boulder_a=1, boulder_b=1), 9, f["foot"] * .20 + f["stone"] * .10 + .018 + f["crag"] * .30 + f["skirt"] * .34, **{**K, "solid": 1.5, "free": 2, "far": 420, "slope": 1.0})
    put(z, dict(rock_a=1, rock_b=1, rock_c=1, rock_d=1), 5.5, f["stone"] * .22 + .026 + f["shore"] * .2 + f["skirt"] * .26, **K)
    put(z, dict(heather_a=1), 3, f["patch"] * op * .34 * line * lowland, **S); put(z, dict(alpine_a=1, alpine_b=1), 3, f["patch3"] * op * .28 * lowland, **S)
    put(z, dict(bush_a=1, fern_a=1), 5, wood * .12 * line, **S); put(z, dict(log_a=1), 16, wood * .12, **{**B, "solid": .4})

    # ---- The Crownlands
    z = "crownlands"
    put(z, dict(blossom_a=1, blossom_b=1, blossom_c=1), 7.5, wood * .55 + rim * .30 + f["by"] * f["patch"] * .3, **{**T, "free": 2.4, "far": BIG})
    put(z, dict(plane_a=1, plane_b=1), 11, wood * .35 + op * .012, **{**T, "free": 2.8, "solid": .6, "far": BIG})
    put(z, dict(cypress_a=1, cypress_b=1), 6, f["by"] * .10 + f["foot"] * .10 + op * f["patch3"] * .06, **T)
    put(z, dict(rosebush_a=1, rosebush_b=1), 4.5, rim * .13 + f["by"] * .10, **B); put(z, dict(topiary_a=1), 12, f["by"] * ss(420, 330, np.hypot(X, Z)) * .16, **B)
    put(z, dict(flowerbed_a=1, flowerbed_b=1), 6, op * f["patch2"] * .07 + f["bank"] * .06, **{**S, "far": 130})
    put(z, dict(reeds_a=1), 2.4, f["shore"] * f["n2"].clip(0, 1) * .55, **S); put(z, dict(lily_a=1), 2.6, f["wade"] * f["patch"] * .25, **{**S, "water": 1})
    put(z, dict(rock_a=1, rock_b=1), 8, f["stone"] * .22 + f["shore"] * .10 + .006, **K); put(z, dict(boulder_a=1), 15, f["foot"] * .10, **{**K, "solid": 1.5, "free": 2, "far": 420})

    # ---- Golden Sands
    z = "goldsands"; oasis = ss(75, 20, np.minimum(np.hypot(X - 936, Z - 62) - 34, np.hypot(X - 882, Z - 98) - 15)); tomb = near("necropolis", 135, 25)
    put(z, dict(palm_a=1, palm_b=1, palm_c=1), 6, oasis * .42 + f["bank"] * .2 + f["beach"] * f["patch"] * .2, **{**T, "far": BIG, "solid": .35})
    put(z, dict(acacia_a=1, acacia_b=1), 13, op * .05 + rim * .10, **{**T, "far": BIG})
    put(z, dict(mesa_a=1, mesa_b=1), 80, f["foot"] * .20 + .035 * calm, **{**K, "far": GIANT, "solid": 9, "free": 12, "size": (.7, 1.4), "slope": .4, "tilt": 0})
    put(z, dict(rockarch_a=1), 90, f["foot"] * .25 + near("stinger_canyon", 120, 20) * .3, **{**K, "far": GIANT, "solid": 0, "free": 7, "size": (.8, 1.4), "slope": .4, "tilt": 0})
    put(z, dict(skull_a=1, ribs_a=1), 42, near("whispering_waste", 130, 30) * .2 + near("stinger_canyon", 120, 20) * .28 + .02, **{**K, "far": BIG, "free": 3, "slope": .4, "size": (.8, 1.4)})
    put(z, dict(obelisk_a=1, ruin_statue_a=1), 26, tomb * .24, **{**K, "far": BIG, "solid": 1.2, "free": 2.5, "size": (.85, 1.2), "slope": .3, "tilt": 0})
    put(z, dict(ruin_column_a=1, ruin_column_b=1, ruin_column_c=1), 9, tomb * .16 + near("buried_palace", 60, 25) * .16 + .002, **{**K, "far": BIG, "solid": .7, "size": (.85, 1.2), "slope": .4})
    put(z, dict(ruin_wall_a=1, ruin_wall_b=1), 13, tomb * .14 + near("caravan_wreck", 110, 20) * .03, **{**K, "far": 420, "solid": 1.6, "size": (.85, 1.2), "slope": .4}); put(z, dict(sarcophagus_a=1), 14, tomb * .12, **{**K, "size": (1, 1.1), "slope": .3})
    put(z, dict(cactus_a=1, cactus_b=1, cactus_c=1, cactus_d=1), 9, op * (.05 + .12 * f["patch"]) * calm, **{**B, "solid": .35, "far": 300})
    put(z, dict(drybush_a=1, drybush_b=1), 6, op * (.02 + .10 * f["patch2"]), **B); put(z, dict(aloe_a=1, desertrose_a=1), 5, f["patch3"] * .05 + oasis * .12, **S)
    put(z, dict(papyrus_a=1), 2.4, f["shore"] * oasis * .6, **{**S, "far": 130}); put(z, dict(lily_a=1), 2.6, f["wade"] * oasis * f["patch"] * .3, **{**S, "water": 1})
    put(z, dict(boulder_a=1), 13, f["foot"] * .22 + .006, **{**K, "solid": 1.5, "free": 2, "far": 420}); put(z, dict(rock_a=1, rock_b=1, rock_c=1), 7, f["stone"] * .22 + .012, **K)

    # ---- Mistveil Marshes
    z = "mistveil"; gr = near("sunken_graves", 122, 20)
    put(z, dict(willow_a=1, willow_b=1, willow_c=1), 10.5, wood * .55 + f["bank"] * ss(-.2, .2, f["n2"]) * .34, **{**T, "free": 2.8, "solid": .6, "far": BIG})
    put(z, dict(mangrove_a=1, mangrove_b=1), 9, f["wade"] * .16 + f["shore"] * .14, **{**T, "wet": 1, "far": BIG}); put(z, dict(deadtree_a=1, deadtree_b=1, deadtree_c=1), 10, wood * .16 + f["wade"] * .05 + near("witchlight_fen", 120, 20) * .14 + .01, **{**T, "wet": 1})
    put(z, dict(mound_a=1), 22, near("bogtroll_mounds", 120, 15) * .45, **{**K, "solid": 2.2, "free": 4, "size": (.8, 1.5), "far": 420, "slope": .3, "tilt": 0})
    put(z, dict(tomb_a=1, ruin_arch_a=1), 26, gr * .30, **{**K, "far": BIG, "solid": 1.6, "free": 3, "size": (.9, 1.15), "slope": .3}); put(z, dict(ruin_column_a=1), 14, gr * .08 + near("drowned_shrine", 60, 40) * .2, **{**K, "far": 420, "wet": 1, "size": (.8, 1.2)})
    put(z, dict(grave_a=1, grave_b=1, grave_c=1, grave_d=1), 5.5, gr * .20, **{**K, "solid": .5, "size": (.85, 1.2), "slope": .3, "far": 200})
    put(z, dict(reeds_a=1, reeds_b=1), 2.4, f["shore"] * f["n2"].clip(0, 1) * .55 + f["wade"] * f["patch"] * .16, **{**S, "wet": 1, "far": 140}); put(z, dict(cattail_a=1), 2.6, f["shore"] * f["patch2"] * .4, **{**S, "wet": 1, "far": 140})
    put(z, dict(pitcher_a=1), 6, f["patch3"] * .10 + near("witchlight_fen", 120, 20) * .06, **{**B, "far": 200}); put(z, dict(glowmoss_a=1, mushrooms_a=1, mushrooms_b=1), 4, f["patch4"] * .12 + wood * .03, **S)
    put(z, dict(lily_a=1, lily_b=1), 2.6, f["wade"] * f["patch"] * .30, **{**S, "water": 1}); put(z, dict(fern_a=1), 3.5, wood * .12, **S); put(z, dict(log_a=1, stump_a=1), 13, wood * .15 + .01, **{**B, "solid": .4})
    put(z, dict(rock_a=1, rock_b=1, rock_c=1), 8, f["shore"] * .08 + .01 + f["stone"] * .2, **K); put(z, dict(boulder_a=1), 16, f["foot"] * .15 + .008, **{**K, "solid": 1.5, "free": 2, "far": 420})

    # ---- Frostfang Peaks
    z = "frostfang"; ice = ss(8, -2, L.ice)
    put(z, dict(fir_a=1, fir_b=1, fir_c=1), 6.2, (wood * .55 + rim * .12) * (1 + near("howling_firs", 120, 30) * .4) * calm, **{**T, "far": BIG, "slope": .85})
    put(z, dict(deadfir_a=1), 11, rim * .10 + near("castle_rime", 135, 30) * .07, **T); put(z, dict(icetree_a=1, icetree_b=1), 10, near("mirror_lake", 150, 50) * f["bank"].clip(0, 1) * .3 + near("mirror_lake", 128, 40) * (L.ice > 6) * .10 + near("castle_rime", 135, 30) * .12, **T)
    put(z, dict(icespire_a=1, icespire_b=1), 40, f["foot"] * .20 + near("castle_rime", 150, 50) * .10, **{**K, "far": GIANT, "solid": 3, "free": 5, "size": (.6, 1.3)}); put(z, dict(cliff_a=1, cliff_b=1), 18, f["cliff"] * .13, **{**K, "far": BIG, "solid": 4, "free": 4, "size": (.8, 1.5), "slope": 3})
    put(z, dict(iceshard_a=1, iceshard_b=1, iceshard_c=1, iceshard_d=1), 9, near("mirror_lake", 125, 15) * .10 + near("rime_throne", 60, 30) * .25 + f["cliff"] * .02, **{**K, "far": 420, "size": (.6, 1.4)})
    put(z, dict(frozen_man_a=1, frozen_man_b=1), 20, near("castle_rime", 135, 20) * .18 + near("giants_steading", 125, 10) * .06, **{**K, "size": (.95, 1.1), "far": 300, "slope": .3, "tilt": 0}); put(z, dict(bones_a=1), 18, near("yeti_terraces", 120, 10) * .18 + near("giants_steading", 125, 10) * .16, **B)
    put(z, dict(snowdrift_a=1, snowdrift_b=1), 13, op * .10 + f["foot"] * .10, **{**B, "far": 300, "size": (.8, 1.7), "slope": .5}); put(z, dict(boulder_a=1, boulder_b=1), 12, f["foot"] * .18 + f["stone"] * .08 + .01, **{**K, "solid": 1.5, "free": 2, "far": 420, "slope": 1.0})
    put(z, dict(rock_a=1, rock_b=1, rock_c=1), 7, f["stone"] * .18 + .012, **K); put(z, dict(frostflower_a=1), 3.5, f["patch"] * op * .11, **{**S, "far": 110}); put(z, dict(bush_a=1), 6, rim * .16, **B); put(z, dict(log_a=1), 17, wood * .12, **{**B, "solid": .4})

    # ---- Stormbreaker Coast
    z = "stormcoast"; land_ = ss(4, 16, L.coast)
    put(z, dict(windpine_a=1, windpine_b=1, windpine_c=1), 7.2, (wood * .52 + rim * .20 + inn * f["patch"] * ss(0, .3, f["n"]) * .24 + f["skirt"] * .16) * land_, **{**T, "far": BIG}); put(z, dict(seastack_a=1, seastack_b=1, seastack_c=1), 30, f["sea"] * (.08 + .8 * f["patch"]) * (L.cliff * .7 + .3), **{**K, "far": GIANT, "solid": 5, "free": 8, "size": (.7, 1.4), "deep": 1, "tilt": 0})
    put(z, dict(cliff_a=1, cliff_b=1), 13, f["cliff"] * .15 + f["crag"] * near("screaming_cliffs", 130, 20) * .5, **{**K, "far": BIG, "solid": 4, "free": 4, "size": (.7, 1.4), "slope": 3}); hd = f["skirt"] * .25 + ss(70, 24, L.coast) * ss(14, 26, L.coast) * L.cliff * op * .16; put(z, {"sunblossom/standing_stone_a": 1, "sunblossom/standing_stone_b": 1, "sunblossom/standing_stone_c": 1}, 12, hd * f["patch3"] * ss(8, 14, L.h), **{**K, "size": (.9, 1.35), "far": BIG, "slope": .4})
    put(z, {"dragonspine/heather_a": 1}, 2.8, land_ * op * f["patch"] * ss(5, 12, L.h) * .42, **S); put(z, dict(whalebone_a=1), 40, f["beach"] * .5, **{**K, "far": BIG, "free": 3, "slope": .3, "size": (.8, 1.3)})
    put(z, dict(barnacle_rock_a=1), 7, f["beach"] * .14 + f["wade"] * .08 + near("tidepools", 135, 10) * f["shore"] * .22, **{**K, "wet": 1}); put(z, dict(coral_a=1, coral_b=1, coral_c=1), 5, f["wade"] * f["patch"] * .30 + near("tidepools", 135, 10) * (f["shore"] * .3 + f["wade"] * .3), **{**K, "wet": 1, "solid": 0, "size": (.7, 1.6)})
    put(z, dict(shell_a=1, shell_b=1), 8, f["beach"] * .12 + f["shore"] * .06, **{**S, "size": (.6, 1.3)}); put(z, dict(driftwood_a=1, driftwood_b=1), 13, f["beach"] * .20 + f["shore"] * .05, **{**B, "size": (.8, 1.3)}); put(z, dict(kelp_a=1), 4, f["shore"] * f["patch2"] * .3, **{**S, "wet": 1})
    put(z, dict(seagrass_a=1), 3, land_ * op * f["patch"] * .14 + f["beach"] * f["patch3"] * .10, **S); put(z, dict(thrift_a=1), 3, land_ * op * f["patch2"] * .32, **S); put(z, dict(bush_a=1), 5.5, (rim * .22 + f["skirt"] * .2 + op * f["patch3"] * .07) * land_, **B)
    put(z, dict(boulder_a=1), 10, f["foot"] * .16 + f["shore"] * .05 + .016 * land_ + f["crag"] * .28 + f["skirt"] * .34, **{**K, "solid": 1.5, "free": 2, "far": 420, "wet": 1}); put(z, dict(rock_a=1, rock_b=1, rock_c=1), 6.5, f["stone"] * .22 + f["shore"] * .10 + .02 + f["skirt"] * .24, **{**K, "wet": 1})

    # ---- Evernight Kingdom
    z = "evernight"; ru = np.maximum(near("fallen_abbey", 112, 20), near("shattered_gardens", 118, 20)); field = near("knights_field", 125, 15)
    put(z, dict(moonwood_a=1, moonwood_b=1, moonwood_c=1), 8.5, wood * .50 + rim * .14 + near("shattered_gardens", 118, 20) * .05, **{**T, "far": BIG}); put(z, dict(deadtree_a=1, deadtree_b=1), 10, rim * .14 + near("ashen_march", 115, 20) * .10 + field * .05, **T)
    put(z, dict(floating_rock_a=1, floating_rock_b=1, floating_rock_c=1), 34, .10 + f["chasm"] * .4 + near("shattered_gardens", 118, 20) * .30, **{**K, "far": GIANT, "solid": 0, "free": 0, "size": (.6, 1.7), "slope": 3, "tilt": 0, "up": (9, 26)})
    put(z, dict(shard_a=1, shard_b=1, shard_c=1), 9, f["chasm"] * .5 + f["foot"] * .05 + f["patch4"] * .025, **{**K, "far": BIG, "solid": 1, "size": (.6, 1.4)}); dg = near("dragon_graves", 120, 15)
    put(z, dict(dragonbone_a=1, dragonbone_b=1, dragonbone_c=1), 20, dg * .34 + near("nyx_eyrie", 60, 20) * .2, **{**K, "far": BIG, "free": 3, "slope": .4, "size": (.8, 1.35)})
    put(z, dict(ruin_arch_a=1, statue_a=1, statue_b=1), 21, ru * .20 + near("evernight_castle", 130, 30) * .10, **{**K, "far": BIG, "solid": 1.2, "free": 3, "slope": .3, "size": (.9, 1.15), "tilt": 0}); put(z, dict(ruin_column_a=1, ruin_column_b=1, ruin_column_c=1, ruin_wall_a=1, ruin_wall_b=1), 11, ru * .16 + .004, **{**K, "far": 420, "solid": 1, "slope": .35, "size": (.85, 1.2)})
    put(z, dict(grave_a=1, grave_b=1), 6, near("fallen_abbey", 112, 10) * .14 + field * .10, **{**K, "solid": .5, "slope": .3, "far": 200, "size": (.85, 1.2)}); put(z, dict(thorn_a=1, thorn_b=1), 7, rim * .14 + near("ashen_march", 115, 20) * .06 + f["patch2"] * .04, **B)
    put(z, dict(glowbush_a=1), 6, rim * .16 + f["patch"] * .05, **B); put(z, dict(nightrose_a=1, nightrose_b=1), 4, f["patch3"] * .09 + near("shattered_gardens", 118, 20) * .07, **{**S, "far": 110}); put(z, dict(starflower_a=1), 3, f["patch"] * op * .13, **{**S, "far": 110}); put(z, dict(violetgrass_a=1), 3.5, op * .06, **S)
    put(z, dict(boulder_a=1), 13, f["foot"] * .18 + .01, **{**K, "solid": 1.5, "free": 2, "far": 420}); put(z, dict(rock_a=1, rock_b=1, rock_c=1), 7, f["stone"] * .22 + .012, **K)
    return R


def sow(L, say=print, more=None):
    """more: rows as grow() gives them, sown between what stands already (marsh.py); then nothing else is sown."""
    f = fields(L); L.f = f; rng = np.random.default_rng(404 if more is None else 405); M = 1.0; n1 = int(SIZE / M) + 1; full = np.zeros((n1, n1), bool)
    # what is kept free from the start: ways, what Chuck builds, camps, lairs
    big = lambda m: np.kron(m[:-1, :-1], np.ones((2, 2), bool))
    keep = (L.dr < 5.5) | (L.dt < 3.8) | (L.bare > .4) | L.taken | (L.den < 37) | (np.hypot(X, Z) < 215); full[:-1, :-1] = big(keep)
    rows_ = grow(L, f) if more is None else more; out = {} if more is None else dict(L.plants); total = 0; order = sorted(range(len(rows_)), key=lambda i: -rows_[i][4]["free"] - (.2 if rows_[i][4].get("solid", 0) else 0)); s = f["slope"]
    gx, gz, gs = (np.array(q, f32) for q in zip(*L.greats))                         # the great trees first, where their roots lie
    for p, k in out.values(): i_, j = ((p[:, 0] + HALF).astype(int), (p[:, 2] + HALF).astype(int)); R_ = int(np.ceil(k["solid"] * 1.6)); [full.__setitem__((np.clip(j + a, 0, n1 - 1), np.clip(i_ + b, 0, n1 - 1)), True) for a in range(-R_, R_ + 1) for b in range(-R_, R_ + 1)]
    for q in range(3 if more is None else 0):
        m = np.arange(len(gx)) % 3 == q; k = dict(far=BIG, solid=1.7); a = np.column_stack([gx[m], look(L.h, gx[m], gz[m]) - .5, gz[m], rng.random(m.sum()) * 6.283, .85 + gs[m] * .38, np.clip(rng.normal(.5, .2, m.sum()), 0, 1)]).astype(f32); out["nature/moonwhisper/elder_%s" % "abc"[q]] = (a, k); total += len(a)
    for x, z in zip(gx, gz): j, i_ = int(z + HALF), int(x + HALF); full[max(0, j - 5):j + 6, max(0, i_ - 5):i_ + 6] = True
    for i in order:
        zone, ids, gap, thick, k = rows_[i]; zi = ZI[zone]; jj, ii = np.nonzero(L.zone == zi); 
        x0, x1, z0, z1 = AX[ii.min()] - 40, AX[ii.max()] + 40, AX[jj.min()] - 40, AX[jj.max()] + 40; nx = int((x1 - x0) / gap) + 1; nz = int((z1 - z0) / gap) + 1
        a, b = np.meshgrid(np.arange(nx), np.arange(nz)); jit = .5 * (1 - .28); x = x0 + (a + .5 * (b & 1) + rng.uniform(-jit, jit, a.shape)) * gap; z = z0 + (b + rng.uniform(-jit, jit, a.shape)) * gap; x = x.ravel(); z = z.ravel()
        ok = (np.abs(x) < HALF - 3) & (np.abs(z) < HALF - 3); x, z = x[ok], z[ok]
        ok = (at(L.zone, np.clip(x + rng.normal(0, 17, len(x)), -HALF, HALF), np.clip(z + rng.normal(0, 17, len(x)), -HALF, HALF)) == zi) & (rng.random(len(x)) < at(thick, x, z)); x, z = x[ok], z[ok]      # at a border the two mix
        dep = at(f["deep"], x, z); st = at(s, x, z)
        ok = st < k["slope"]
        if k.get("water"): ok &= dep > .12
        elif k.get("deep"): ok &= dep > 1.5
        elif k.get("wet"): ok &= dep < 1.1
        else: ok &= (dep <= 0) & (at(f["dry"], x, z) > 1.0)
        x, z, st, dep = x[ok], z[ok], st[ok], dep[ok]
        if k["free"] > 0:                                                       # not into what stands already
            ci = np.clip(((x + HALF) / M).astype(int), 0, n1 - 1); cj = np.clip(((z + HALF) / M).astype(int), 0, n1 - 1); r = min(k["free"], 3.0); hit = full[cj, ci].copy()
            for q in range(8): e = q * np.pi / 4; hit |= full[np.clip(((z + HALF + np.sin(e) * r) / M).astype(int), 0, n1 - 1), np.clip(((x + HALF + np.cos(e) * r) / M).astype(int), 0, n1 - 1)]
            x, z, st, dep, ci, cj = x[~hit], z[~hit], st[~hit], dep[~hit], ci[~hit], cj[~hit]
            r = max(k["free"] * .8, .5); R_ = int(np.ceil(r))
            for dj in range(-R_, R_ + 1):
                for di in range(-R_, R_ + 1):
                    if di * di + dj * dj <= r * r: full[np.clip(cj + dj, 0, n1 - 1), np.clip(ci + di, 0, n1 - 1)] = True
        if len(x) == 0: continue
        lo, hi = k["size"]; size = lo + (hi - lo) * rng.beta(2, 2.4, len(x)); size = size * (1 + .12 * at(f["n2"], x, z))
        y = look(L.h, x, z) - k.get("sink", .05) * size - st * min(k["free"], 2.0) * .35
        if k.get("water"): y = at(L.face, x, z)
        if "up" in k: y = y + rng.uniform(*k["up"], len(x))
        shade = np.clip(.5 + .32 * at(f["n"], x, z) + rng.normal(0, .16, len(x)), 0, 1); yaw = rng.random(len(x)) * 2 * np.pi
        names = list(ids); p = np.array([ids[q] for q in names], float); p /= p.sum(); which = rng.choice(len(names), len(x), p=p)
        for q, nm in enumerate(names):
            m = which == q
            if m.any():
                id_ = nm if nm.count("/") > 1 else "nature/%s" % nm if "/" in nm else "nature/%s/%s" % (zone, nm); a = np.column_stack([x, y, z, yaw, size, shade])[m].astype(f32); total += len(a)
                out[id_] = (np.vstack([out[id_][0], a]), out[id_][1]) if id_ in out else (a, k)
    L.plants = out; say("  %d plants%s of %d kinds" % (total, "" if more is None else " more", len(out)))
    return out


def write(L, folder):
    import json, os
    raw = []; models = {}; first = 0
    for id_, (p, k) in sorted(L.plants.items()):
        bx = ((p[:, 0] + HALF) // 64).astype(int); bz = ((p[:, 2] + HALF) // 64).astype(int); o = np.lexsort((bx, bz)); p, bx, bz = p[o], bx[o], bz[o]; blocks = {}
        key = bz * 100 + bx; u, a, c = np.unique(key, return_index=True, return_counts=True)
        for q, i, n in zip(u, a, c): blocks["%d_%d" % (q % 100, q // 100)] = [int(first + i), int(n)]
        models[id_] = {"far": k["far"], "solid": k["solid"], "count": len(p), "blocks": blocks}; raw.append(p); first += len(p)
    np.vstack(raw).astype("<f4").tofile(os.path.join(folder, "plants.bin"))
    json.dump({"_": "tools/worldgen/README.md", "count": first, "block": 64, "row": ["x", "y", "z", "yaw", "scale", "tint"], "models": models}, open(os.path.join(folder, "plants.json"), "w", newline="\n"), separators=(",", ":"))
