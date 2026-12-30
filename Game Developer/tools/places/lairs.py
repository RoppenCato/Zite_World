"""The nineteen lairs. Read lay.py and bits.py first. Owner: Chuck.      python tools/places/lairs.py [gloop_grotto ...]
Seen from the arena's middle, +z of the frame f is the way in (Ross's spots.json: yaw). Within R nothing stands but what the fight itself brings (Curt: Bristleback's stones, Skarn's crystals); the throne or nest stands at its far rim, a gate on the trail."""
from bits import *
from hubs2 import gate_on

S = spots(); N = "nature/"; TRAIL = dict(gloop_grotto="gloop", bristle_den="bristle", honeycomb_cliffs="honey", silk_cathedral="cathedral", hollow_heart="heart", gorroks_throne="gorrok", colossus_vault="vault", stormnest="stormnest", deathstalker_pit="pit", buried_palace="palace", murkroots_hut="murk", drowned_shrine="shrine", hrimgars_hall="hrim", rime_throne="throne_ice", the_black_wake="black_wake", leviathans_maw="maw", hollow_observatory="observatory", nyx_eyrie="eyrie", throne_of_night="throne")
ALL = {}


def lair(R=25, far=60):
    def deco(fn):
        def go():
            id = fn.__name__; s = S[id]; x, z = s["x"], s["z"]; t = road(TRAIL[id], (x, z, far - 6)); home = max(t, key=lambda p: math.hypot(p[0] - x, p[1] - z)); L = Lay(id, x, z, far, seed=len(id) * 7, home=home); L.free(x, z, R); L.goals.append((x, z, high(x, z), "the arena")); L.R = R; L.d = lambda a, b: math.hypot(a - x, b - z)
            f = L.frame(x, z, deg(s["yaw"])); fn(L, f, R); L.spot("throne", *f.at(0, -R + 3), deg(s["yaw"])); return L.done(seat=True)
        ALL[fn.__name__] = go; return go
    return deco


def rim(L, f, ids, n, r, gap=24, face=True, s=(1., 1.), jr=0., wide=1.2, only=None, **more):
    """n of them round the arena, open towards the way in for gap degrees to each side; nothing on a way."""
    for k in range(n):
        a = gap + (360 - 2 * gap) * (k + .5) / n
        if only and not only(a): continue
        q = r + (L.g.random() - .5) * 2 * jr; lx, lz = q * math.sin(rad(a)), q * math.cos(rad(a)); x, z = f.at(lx, lz)
        if L.near(x, z, wide): continue
        f.put(ids[k % len(ids)] if isinstance(ids, (list, tuple)) else ids, lx, lz, a + 180 if face else L.g.random() * 360, s=s[0] + (s[1] - s[0]) * L.g.random(), **more)


def nave(L, m, trail, far, off, s=1.):
    """The same thing left and right of the way in, its face to it, so far from the middle: a church without a roof."""
    P = road(TRAIL.get(L.id, trail), (L.cx, L.cz, 70)); D = [(abs(math.hypot(a[0] - L.cx, a[1] - L.cz) - r), k) for r in far for k, a in [min(enumerate(P[:-1]), key=lambda q: abs(math.hypot(q[1][0] - L.cx, q[1][1] - L.cz) - r))]]
    for _, k in D:
        a, b = P[k], P[k + 1]; l = math.dist(a, b) or 1; nx, nz = (b[1] - a[1]) / l, -(b[0] - a[0]) / l
        for q in (-1, 1): L.put(m, a[0] + nx * off * q, a[1] + nz * off * q, look(0, 0, -nx * q, -nz * q), s=s)


def side(L, f, m, r, size=1., free=70, **more):
    """Sets a great thing at the rim where the ground is most level, facing the middle. -> its local angle"""
    y0 = high(L.cx, L.cz); w = KIT[m]["box"]; h = max(w[1][0], w[1][2]) * size
    def off(a): return max(abs(high(*f.at((r + u) * math.sin(rad(a)) + v * math.cos(rad(a)), (r + u) * math.cos(rad(a)) - v * math.sin(rad(a)))) - y0) for u in (-h, 0, h) for v in (-h, 0, h)) + abs(a - 180) * .004
    a = min(range(free, 361 - free, 5), key=off); x, z = r * math.sin(rad(a)), r * math.cos(rad(a)); f.put(m, x, z, a + 180, s=size, **more); print("   %s at %d degrees, ground off by %.1f" % (m, a, off(a))); return a


def gone(L, *places):
    """A plant or a rock that hides something goes, last of all, so that the dice of the others stay as they fell."""
    for x, z in places:
        t = min((q for q in L.things if q["m"].startswith("nature/")), key=lambda q: math.hypot(q["x"] - x, q["z"] - z))
        if math.hypot(t["x"] - x, t["z"] - z) < 1.6: L.things.remove(t)
        else: print("   nothing to take away at", x, z)


def wild(L, ids, n, r0, r1, gap=1.2, s=(.8, 1.2), **more): return L.strew(ids, n, lambda x, z: r0 < L.d(x, z) < r1, gap, s=s, **more)
def n_(zone, *names): return [N + zone + "/" + q for q in names]


@lair(24)
def gloop_grotto(L, f, R):
    """A green mouth in the rock, inside it a round of puddles that shine, his heap of slime at the end."""
    gate_on(L, "ruins/sunblossom/grotto_mouth", "gloop", R + 9); f.put("ruins/sunblossom/gloop_throne", 0, -R - 3.6, 0, s=1.15); f.put("props/coins_a", 3.6, -R - .2); f.put("props/chest_a", -4.4, -R - 1.2, 30, solid="no") if 0 else None
    rim(L, f, n_("sunblossom", "boulder_a", "rock_b", "boulder_a"), 26, R + 3.2, 20, False, (1.1, 1.9), 1.2); rim(L, f, n_("moonwhisper", "glowcap_b", "glowcap_a", "glowcap_c"), 15, R + 2.4, 26, False, (.7, 1.2), 1.4, .6); wild(L, n_("moonwhisper", "glowcap_a", "glowfern_a", "glowfern_a"), 30, R + 1, R + 14, .5); wild(L, n_("sunblossom", "oak_a", "oak_c"), 9, R + 7, 56, 3); wild(L, n_("sunblossom", "bush_a", "flowerbush_a", "rock_a"), 24, R + 2, 56, 1)
    gone(L, (-411, 1173), (-415, 1178))      # they hid half of the throne (Percy, AD)


@lair(27)
def bristle_den(L, f, R):
    """Roots like a gate, a wallow trodden bare, thorns and broken trunks all round."""
    gate_on(L, "ruins/sunblossom/root_arch", "bristle", R + 7); f.put("ruins/sunblossom/root_arch", 0, -R - 3.5, 0, s=1.2); f.put(N + "sunblossom/boulder_a", -4.5, -R - 5, 0, s=2.4); f.put(N + "sunblossom/boulder_a", 5, -R - 5, 70, s=2.2)
    rim(L, f, n_("evernight", "thorn_a", "thorn_b"), 20, R + 2.6, 22, False, (1.0, 1.5), .8); rim(L, f, n_("sunblossom", "oak_b", "oak_a", "oak_c"), 13, R + 8.5, 26, False, (.9, 1.25), 2.2, 2.4); rim(L, f, n_("stormcoast", "driftwood_a", "driftwood_b"), 8, R + 4.6, 30, False, (1.6, 2.3), 1); wild(L, n_("sunblossom", "bush_a", "bush_b", "rock_a", "boulder_a"), 36, R + 2, 57, 1); wild(L, ["props/bone_pile_a", N + "dragonspine/bones_a"], 7, R + .5, R + 6, .8)


@lair(24)
def honeycomb_cliffs(L, f, R):
    """Walls of comb that drip gold, arch behind arch, the queen's seat at the end in a wall of flowers."""
    gate_on(L, "ruins/sunblossom/comb_arch", "honey", R + 7); f.put("ruins/sunblossom/comb_throne", 0, -R - 2.6, 0, s=1.25); [f.put("ruins/sunblossom/comb_arch", s * 13.5, -R - 1.4, -s * 24, s=.9) for s in (-1, 1)]
    rim(L, f, "ruins/sunblossom/comb_arch", 5, R + 6.5, 52, True, (.7, 1.0), .6, 3.6, only=lambda a: abs(a - 180) > 44); rim(L, f, "props/beehive_a", 11, R + 2.2, 28, True, (1.6, 2.6), .8); rim(L, f, n_("sunblossom", "sunflower_a", "flowerbush_a", "sunflower_a", "flowerbush_b"), 46, R + 1.6, 18, True, (1.0, 1.5), .7, .5); wild(L, n_("sunblossom", "blossom_a", "blossom_c", "oak_a"), 10, R + 8, 57, 3.4); wild(L, n_("sunblossom", "flowerbush_a", "flowerbush_b", "sunflower_a", "rock_b"), 40, R + 3, 57, .8)


@lair(25)
def silk_cathedral(L, f, R):
    """Pillars of web up into the dark like a church, arch behind arch down the way in, eggs that glimmer."""
    for r, s in ((R + 5, 1.15), (R + 15, 1.0), (R + 25, .85)): gate_on(L, "ruins/moonwhisper/web_arch", "cathedral", r, s=s)
    f.put("ruins/moonwhisper/web_arch", 0, -R - 3, 0, s=1.35); [f.put("ruins/moonwhisper/eggs", x, z, x * 30, s=q) for x, z, q in ((0, -R - 1.6, 1.4), (-4.4, -R - .4, 1.0), (4.8, -R - .8, 1.1))]
    rim(L, f, "ruins/moonwhisper/web_pillar", 10, R + 2.4, 22, True, (.95, 1.2), .3, only=lambda a: abs(a - 180) > 16); rim(L, f, n_("moonwhisper", "elder_a", "elder_b", "elder_c"), 9, R + 13, 26, False, (.8, 1.1), 2, 4); rim(L, f, "ruins/moonwhisper/eggs", 9, R + 5.6, 34, False, (.6, 1.0), 2); wild(L, n_("moonwhisper", "glowcap_a", "glowfern_a", "moonflower_a", "root_a", "glowcap_b"), 60, R + 1, 57, .9)


@lair(24, 64)
def hollow_heart(L, f, R):
    """One tree, so great that its hollow trunk is the arena: one looks up in it as in a tower. Its crown is seen from Lanternroot."""
    f.put("ruins/moonwhisper/hollow_tree", 0, 0, 0, s=2.05, clear=False); f.put("ruins/moonwhisper/heart_root", 0, -R - .2, 0, s=1.25); [f.put(N + "moonwhisper/crystal_b", x, z, x * 20, s=1.3) for x, z in ((-6, -R + 1.4), (6.2, -R + 1.6))]
    rim(L, f, n_("moonwhisper", "glowcap_c", "glowcap_b", "glowcap_a"), 14, R + 1.0, 32, False, (.7, 1.1), .3, .4); rim(L, f, "town/lanternroot/mushroom_lamp_c", 6, R - .2, 40, False, (1., 1.), 0, 0) if 0 else None
    for s in (-1, 1):
        for k in range(4): x, z = f.at(s * (5.2 + k * .3), R + 9 + k * 6.5); L.near(x, z, .2) or L.put("town/lanternroot/mushroom_lamp_c", x, z, 0)
    wild(L, n_("moonwhisper", "moontree_a", "moontree_b", "moontree_c"), 12, 46, 62, 3); wild(L, n_("moonwhisper", "glowcap_a", "glowfern_a", "moonflower_a", "root_b"), 50, 41, 62, 1)


@lair(25)
def gorroks_throne(L, f, R):
    """A gate of tusks at the end of the ledge, bonfires, a chair of rock and skulls against the peak."""
    gate_on(L, "ruins/dragonspine/skull_gate", "gorrok", R + 6); f.put("ruins/dragonspine/gorrok_throne", 0, -R - 2.6, 0, s=1.3); [f.put("props/skull_pike_a", s * x, -R - .4, 0, s=1.4) for s in (-1, 1) for x in (7.2, 9.4)]; [f.put("town/emberhall/brazier", s * 11.8, -R + .4, 0, s=1.3) for s in (-1, 1)]
    rim(L, f, "props/skull_pike_a", 16, R + 1.4, 20, True, (1.1, 1.5), .4, .3); rim(L, f, "town/emberhall/brazier", 4, R + 2.0, 46, True, (1.2, 1.2)); rim(L, f, n_("dragonspine", "boulder_a", "rock_b", "boulder_a", "rock_d"), 18, R + 5, 26, False, (1.2, 2.3), 1.4); wild(L, ["props/bone_pile_a", N + "dragonspine/bones_a", "props/barrel_b", "props/campfire_a"], 14, R + .6, R + 7, .9); wild(L, n_("dragonspine", "snowpine_a", "snowpine_b", "pine_a"), 14, R + 7, 57, 2.4)


@lair(25)
def colossus_vault(L, f, R):
    """A dwarf portal grown through by pink crystal, a double row of pillars with shining hearts, the wall behind all crystal."""
    gate_on(L, "ruins/dragonspine/vault_gate", "vault", R + 9); rim(L, f, "ruins/dragonspine/vault_pillar", 10, R + 4.2, 26, True, (1.1, 1.1), 0, 1.6)
    for x, z, s, m in ((0, -R - 9, 2.0, "a"), (-7.5, -R - 7, 1.4, "b"), (8, -R - 8, 1.6, "b"), (-14, -R - 3.5, 1.1, "a"), (14.5, -R - 4, 1.2, "a")): f.put(N + "dragonspine/crystal_giant_" + m, x, z, x * 13, s=s)
    rim(L, f, n_("dragonspine", "crystal_c", "crystal_a", "crystal_d", "crystal_b"), 26, R + 7.5, 24, False, (1.0, 1.9), 2, .8); [f.put("town/anvilrest/brazier", s * 7.4, R - .2, 0) for s in (-1, 1)]; wild(L, n_("dragonspine", "rock_a", "rock_b", "pine_a", "crystal_b"), 26, R + 8, 57, 1.6)


@lair(25)
def stormnest(L, f, R):
    """The highest place of the west: a nest of whole trees, needles of rock and copper round it that catch the lightning."""
    a = side(L, f, "ruins/dragonspine/storm_nest", R + 7, 1.1, 60, y=-1.5); rim(L, f, "ruins/dragonspine/storm_spike", 9, R + 3.4, 22, True, (.75, 1.25), .8, 1.4, only=lambda b: abs((b - a + 180) % 360 - 180) > 26); q = gate_on(L, "ruins/dragonspine/storm_spike", "stormnest", R + 14, s=.01) if 0 else None
    for t in (R + 9, R + 19): 
        for s in (-1, 1): x, z = f.at(s * 6.4, t); L.near(x, z, .8) or L.put("ruins/dragonspine/storm_spike", x, z, 0, s=.6)
    rim(L, f, n_("dragonspine", "boulder_a", "rock_d", "rock_b"), 18, R + 6.4, 24, False, (1.1, 2.0), 1.6); wild(L, [N + "dragonspine/bones_a", "props/bone_pile_a", N + "stormcoast/driftwood_a"], 12, R + .8, R + 9, .9, (1.0, 1.7)); wild(L, n_("dragonspine", "rock_a", "rock_b", "snowpine_b"), 18, R + 8, 57, 1.8)


@lair(26)
def deathstalker_pit(L, f, R):
    """An arch of red rock, behind it a round of sand under the ribs of something that was larger than he."""
    gate_on(L, "ruins/goldsands/rock_gate", "pit", R + 9); rim(L, f, N + "goldsands/ribs_a", 7, R + 4.5, 36, True, (1.6, 2.4), .6, 2.6); f.put(N + "goldsands/skull_a", 0, -R - 3, 0, s=2.3); rim(L, f, n_("goldsands", "boulder_a", "rock_b", "boulder_a", "rock_a"), 26, R + 6.6, 24, False, (1.4, 2.9), 2); rim(L, f, n_("goldsands", "ruin_column_b", "ruin_column_c"), 6, R + 2.6, 40, False, (.9, 1.2), .6); wild(L, ["props/bone_pile_a", N + "dragonspine/bones_a", N + "goldsands/cactus_b"], 16, R + .8, R + 14, .9); wild(L, n_("goldsands", "cactus_a", "rock_b", "rock_c", "boulder_a"), 28, R + 6, 57, 1.6)


@lair(26, 62)
def buried_palace(L, f, R):
    """Two kings, one without an arm, guard the way down; columns stand out of the sand; at the end a gold chair under a sun that shines."""
    for s in (-1, 1): f.put("ruins/goldsands/colossus", s * 13.5, R + 9, -s * 16) if s < 0 else f.put("ruins/goldsands/colossus", s * 13.5, R + 9, -s * 16, sx=-1) if 0 else f.put("ruins/goldsands/colossus", s * 13.5, R + 9, -s * 16)
    f.put("ruins/goldsands/sun_throne", 0, -R - 2.4, 0, s=1.25); [f.put("town/tombs/hall_wall", x, -R - 6.6, 0, s=1.15) for x in (-18, -9, 0, 9, 18)]; rim(L, f, "town/tombs/hall_column", 12, R + 2.4, 24, True, (1., 1.), 0, 1.4, only=lambda a: abs(a - 180) > 22); rim(L, f, "town/tombs/guard_statue", 6, R + .4, 34, True, (1., 1.), 0, 0, only=lambda a: abs(a - 180) > 20) if 0 else None
    for s in (-1, 1): f.put("town/tombs/brazier", s * 7.4, -R + .6, 0); f.put("town/tombs/guard_statue", s * 10.6, -R - 1.2, -s * 12, s=1.2); f.put("town/tombs/gold_heap_a", s * 5.8, -R - 2.6, s * 50); f.put("town/tombs/obelisk", s * 7.4, R + 3.4, 0)
    rim(L, f, n_("goldsands", "ruin_wall_a", "ruin_column_c", "ruin_wall_b", "ruin_column_a"), 15, R + 8, 34, True, (.9, 1.3), 2.4, 1.6, only=lambda a: abs(a - 180) > 40); wild(L, ["town/tombs/jar_a", "town/tombs/jar_b", N + "goldsands/rock_a"], 24, R + .6, R + 9, .5); wild(L, n_("goldsands", "palm_a", "rock_b", "boulder_a", "ruin_column_b"), 16, R + 8, 58, 2)


@lair(25)
def murkroots_hut(L, f, R):
    """A hut that stands on its own feet over a green cauldron, willows that hang into the light of a hundred little lamps."""
    f.put("town/stiltmere/witch_hut", 0, -R - 4.6, 0, s=1.35); f.put("ruins/mistveil/cauldron_great", 8.6, -R - .8, 0, s=1.1); f.put("ruins/mistveil/witch_hat_hut", -14, -R - 1.5, 28, s=.9); q = gate_on(L, "town/lanternroot/gate", "murk", R + 7, s=1.05)
    rim(L, f, N + "mistveil/willow_b", 8, R + 7.5, 30, False, (.9, 1.2), 1.6, 3.2); rim(L, f, ["props/skull_pike_a", "town/lanternroot/mushroom_lamp_b", "props/torch_a"], 21, R + 1.6, 18, True, (1., 1.2), .4, .3); rim(L, f, n_("moonwhisper", "glowcap_b", "glowcap_a"), 12, R + 4.4, 26, False, (.7, 1.1), 1.2); wild(L, ["props/pot_a", "props/bookshelf_a", "props/bone_pile_a", "props/basket_a", "props/cauldron_a"], 12, R + .6, R + 5, .9, only=None) if 0 else wild(L, ["props/pot_a", "props/bone_pile_a", "props/basket_a", "props/pot_c"], 14, R + .6, R + 6, .9)
    wild(L, n_("mistveil", "willow_a", "deadtree_a", "willow_c"), 8, R + 10, 57, 4); wild(L, n_("mistveil", "cattail_a", "reeds_a", "rock_b", "grave_a"), 40, R + 2, 57, 1)


@lair(27, 62)
def drowned_shrine(L, f, R):
    """Broken arches over black stone, bells in a tower that leans, at the end the shrine the water gave back."""
    f.put("town/stiltmere/shrine", 0, -R - 6.2, 0, s=1.2, Y=high(L.cx, L.cz) - .9); f.put("ruins/mistveil/bell_tower", -19, -R + 2.6, 30, s=1.1) if 0 else f.put("ruins/mistveil/bell_tower", -22, -R - 3, 30, s=1.1); nave(L, N + "mistveil/ruin_arch_a", "shrine", (R + 5, R + 12, R + 19, R + 26), 4.6, s=1.45)
    rim(L, f, n_("mistveil", "ruin_column_a", "ruin_arch_a", "ruin_column_a"), 15, R + 2.8, 22, True, (1.1, 1.5), .5, 1.2, only=lambda a: abs(a - 180) > 20); rim(L, f, "town/lastlight/brazier", 5, R + .4, 40, True, (1, 1), 0, 0) if 0 else None; [f.put("ruins/evernight/safe_light", s * 9, -R - .6, 0) for s in (-1, 1)]
    wild(L, n_("mistveil", "grave_a", "grave_b", "cattail_a", "reeds_a", "rock_b"), 50, R + 3, 58, 1); wild(L, n_("mistveil", "willow_a", "deadtree_a", "willow_b"), 9, R + 9, 58, 4)


@lair(26, 64)
def hrimgars_hall(L, f, R):
    """An arch of ice, then a hall for one who is as high as a house, its door open and red with fire."""
    gate_on(L, "ruins/frostfang/ice_arch", "hrim", R + 7); f.put("town/emberhall/giants_hall", 0, -R - 14, 0, s=1.15, clear=True); f.put("town/emberhall/giant_table", -12, -R + 1.2, 80, s=1.3) if 0 else None; [f.put("town/emberhall/totem", s * 12, -R + .2, -s * 10, s=1.5) for s in (-1, 1)]; [f.put("town/emberhall/brazier", s * 6.6, -R + .6, 0, s=1.7) for s in (-1, 1)]
    rim(L, f, "town/emberhall/brazier", 6, R + 1.4, 34, True, (1.3, 1.3), 0, .8, only=lambda a: abs(a - 180) > 40); rim(L, f, n_("frostfang", "boulder_a", "iceshard_c", "rock_b", "iceshard_d"), 24, R + 5, 26, False, (1.2, 2.3), 1.4, 1, only=lambda a: abs(a - 180) > 46); f.put("town/emberhall/giant_table", 20, 8, 78, s=1.1) if 0 else None
    wild(L, n_("frostfang", "fir_a", "fir_b", "fir_c"), 16, R + 8, 60, 2.6); wild(L, n_("frostfang", "snowdrift_a", "snowdrift_b", "rock_a", "bones_a"), 26, R + 2, 60, 1.4)


@lair(26, 64)
def rime_throne(L, f, R):
    """A gate, a court of ice columns, statues of those who came before, the throne of a queen on her steps, all blue from within."""
    gate_on(L, "town/rime/gate", "throne_ice", R + 8); f.put("town/rime/throne", 0, -R - 5.0, 0, s=1.4); rim(L, f, "town/rime/column", 14, R + 2.6, 22, True, (1.2, 1.2), 0, 1.4, only=lambda a: abs(a - 180) > 20); rim(L, f, "town/rime/statue", 8, R + 6.4, 34, True, (1.1, 1.1), 0, 1.2, only=lambda a: abs(a - 180) > 24); [f.put("town/rime/lamp", s * 6.0, z, 0) for s in (-1, 1) for z in (-R + .4, R + 1)]
    [f.put("town/rime/tower", s * 22, -R - 8, 0, s=.95) for s in (-1, 1)]; rim(L, f, n_("frostfang", "iceshard_d", "iceshard_b", "iceshard_c"), 30, R + 10, 26, False, (1.2, 2.6), 2, .9); wild(L, n_("frostfang", "fir_c", "deadfir_a", "snowdrift_a", "snowdrift_b"), 26, R + 9, 60, 1.8)


@lair(29, 66)
def the_black_wake(L, f, R):
    """The wreck lies on the sand as she ran aground, broken open; lanterns still burn in her stern. The fight is on the beach before her, for nobody but the hero climbs planks (mine)."""
    f.put("town/blackwake/galleon", -2, -R - 9.5, 82, s=1.45); f.put("ruins/stormcoast/wreck_ribs", 23, -R + 3, 25, s=1.25) if 0 else f.put("ruins/stormcoast/wreck_ribs", 30, -14, 12, s=1.4); f.put("ruins/stormcoast/wreck_ribs", -33, 4, -20, s=1.2); [f.put("town/blackwake/mast", x, z, y, s=1.1) for x, z, y in ((32, 12, 60), (-30, 20, 130))]
    gate_on(L, "ruins/stormcoast/sea_arch", "black_wake", R + 9, s=.85); rim(L, f, ["town/blackwake/cannon", "town/blackwake/keg", "props/barrel_b", "props/crate_a", "town/blackwake/keg"], 24, R + 1.4, 24, True, (1.1, 1.3), .7, .4, only=lambda a: abs(a - 180) > 50); rim(L, f, "town/blackwake/flag", 6, R + 2.6, 26, True, (1.1, 1.1), .4, .6, only=lambda a: abs(a - 180) > 60); f.put("town/blackwake/treasure", 17, -R + 5.4, 20, s=1.3); f.put("town/blackwake/treasure", -17.5, -R + 3.0, -40, s=1.1)
    [f.put("props/campfire_a", x, z, 0, s=1.4) for x, z in ((21, -22.5), (-24.5, -19))]; wild(L, n_("stormcoast", "rock_b", "driftwood_a", "shell_a", "coral_a", "driftwood_b"), 44, R + 2, 63, 1.2); wild(L, n_("stormcoast", "boulder_a", "windpine_a"), 9, R + 8, 62, 3)
    gone(L, (1221.6, -1338.8), (1252.8, -1367.5))      # one grew into the bow of the wreck, one hid it from the east (Percy, AD)


@lair(27, 64)
def leviathans_maw(L, f, R):
    """One walks in between the teeth of a sea dragon, to a round of wet sand among shells and coral, the sea on every side."""
    gate_on(L, "ruins/stormcoast/maw_gate", "maw", R + 9); [f.put("ruins/stormcoast/sea_arch", x, z, y, s=q) for x, z, y, q in ((0, -R - 8, 0, 1.15), (-27, -R + 8, 52, .85), (28, -R + 9, -50, .85))]; f.put("ruins/stormcoast/siren_shell", 0, -R - .8, 0, s=1.5)
    rim(L, f, N + "goldsands/ribs_a", 8, R + 4.4, 34, True, (1.5, 2.0), .4, 2.2, only=lambda a: abs(a - 180) > 34); rim(L, f, n_("stormcoast", "coral_c", "shell_b", "coral_b", "coral_a", "coral_c"), 36, R + 2, 20, False, (1.1, 2.4), 1, .5); wild(L, n_("stormcoast", "rock_a", "rock_b", "boulder_a", "shell_a", "coral_b"), 40, R + 3, 61, 1.2)


@lair(25, 62)
def hollow_observatory(L, f, R):
    """Silver rings as high as a house turn over broken marble round a star that went out."""
    f.put("ruins/evernight/armillary", 0, 0, 0, y=15.5, s=1.35, clear=False, spin=["y", .16], bob=.7); a = side(L, f, "town/evernight/observatory", R + 12, 1.05, 60, y=-.8); gate_on(L, "town/evernight/arch", "observatory", R + 6, s=.95)
    rim(L, f, n_("evernight", "ruin_column_a", "ruin_column_b", "ruin_column_a", "ruin_column_c"), 14, R + 2.4, 20, True, (1.2, 1.4), .3, 1.2, only=lambda b: abs(b - a) > 28); rim(L, f, "props/orb", 8, R + .8, 30, True, (1.3, 1.5), 0, .3, only=lambda b: abs(b - a) > 28); [f.put("town/evernight/brazier", s * 11.6, -R + .2, 0) for s in (-1, 1)]; [f.put("props/bookshelf_a", s * 14.2, -R - .6, -s * 24, s=1.3) for s in (-1, 1)]
    for k, (x, z, y) in enumerate(((-30, -20, 9), (31, -12, 12), (26, 24, 8), (7, -37, 13))): f.put("town/evernight/floating_ruin_" + "abc"[k % 3], x, z, k * 70, y=y, s=.8, bob=.6, clear=False, solid="no")
    f.put("town/aurenhal/orrery", -R - 1.8, -9, 0, y=2.8, spin=["y", -.3], bob=.2, s=1.2, clear=False); wild(L, n_("evernight", "shard_a", "shard_b", "nightrose_a", "rock_b", "glowbush_a"), 46, R + 2, 59, 1.1); wild(L, n_("evernight", "moonwood_a", "deadtree_a"), 8, R + 9, 59, 3.4)


@lair(28, 66)
def nyx_eyrie(L, f, R):
    """A ring of black stone as a door, beyond it the dragon's ground under broken rocks that float, and the skulls of her brothers."""
    gate_on(L, "ruins/evernight/moon_gate", "eyrie", R + 8, s=1.15); [f.put("ruins/evernight/dragon_skull", x, z, y, s=q) for x, z, y, q in ((0, -R - 5, 0, 1.5), (-24, -R + 7, 46, 1.0), (25, -R + 8, -48, 1.05))]
    rim(L, f, n_("evernight", "shard_c", "shard_b", "shard_c", "shard_a"), 30, R + 4.6, 22, False, (1.1, 2.1), 1.6, 1.2, only=lambda a: abs(a - 180) > 16); rim(L, f, n_("evernight", "thorn_a", "thorn_b"), 16, R + 9, 26, False, (1.1, 1.6), 2)
    for k in range(11): a = k * 32.7 + 14; r = R + 6 + 4.0 * (k % 3); f.put(N + "evernight/floating_rock_" + "abc"[k % 3], r * math.sin(rad(a)), r * math.cos(rad(a)), a, y=9 + 5 * (k % 4), s=1.0 + .3 * (k % 2), bob=.8, clear=False, solid="no")
    wild(L, n_("evernight", "rock_a", "rock_b", "nightrose_a", "boulder_a") + ["props/bone_pile_a"], 34, R + 1.5, 62, 1.2)


@lair(28, 66)
def throne_of_night(L, f, R):
    """The end of the way: a floor of black marble over the void, windows without a church behind them, a throne with stars in it."""
    gate_on(L, "town/evernight/castle_gate", "throne", R + 10, s=.95); f.put("town/evernight/throne_dais", 0, -R - 3, 0, Y=high(L.cx, L.cz)); f.put("town/evernight/throne", 0, -R - 6, 0, Y=high(L.cx, L.cz) + 1.35, s=1.35)
    rim(L, f, "town/evernight/window_wall", 12, R + 4.4, 26, True, (1.1, 1.1), 0, 2.0, only=lambda a: abs(a - 180) > 34); rim(L, f, "town/evernight/brazier", 8, R + .8, 24, True, (1.2, 1.2), 0, .4, only=lambda a: abs(a - 180) > 28); [f.put("town/evernight/castle_tower", s * 21, -R - 14, 0, s=1.0) for s in (-1, 1)]; [f.put("town/evernight/banner", s * 8.4, -R + .4, 0, s=1.3) for s in (-1, 1)]; [f.put("ruins/evernight/great_sword", x, z, y, s=1.0) for x, z, y in ((-25, -R - 2 + 4, 40), (25.5, -R + 2.5, -30))]
    for k in range(9): a = k * 40 + 20; r = R + 17; f.put("town/evernight/floating_ruin_" + "abc"[k % 3], r * math.sin(rad(a)), r * math.cos(rad(a)), a, y=14 + 6 * (k % 3), s=.9 + .2 * (k % 2), bob=.9, clear=False, solid="no")
    wild(L, n_("evernight", "shard_b", "shard_c", "nightrose_a", "rock_b"), 34, R + 6, 62, 1.3)


if __name__ == "__main__":
    for k, go in ALL.items():
        if len(sys.argv) < 2 or k in sys.argv[1:]: go()
    if len(sys.argv) < 2:
        from PIL import Image
        import os; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out") + "/"
        P = Image.new("RGB", (2500, 2000)); [P.paste(Image.open(O + "%s.png" % k).convert("RGB").resize((500, 500)), (500 * (n % 5), 500 * (n // 5))) for n, k in enumerate(ALL)]; P.save(O + "_lairs.png")
