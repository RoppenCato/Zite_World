"""The painted ground: which kinds of ground lie where (ground.png, ground2.png), its colour as a painter would lay it (tint.png), the grass and its flowers (grass.png), the streams' way (flow.png). Owner: Ross.
A zone's palette: a, b the two greens (or sands, or snows) in wide washes; sun: shoulders that look at the light; deep: hollows; lush: by water; rock, rock2; path; sand; glow: what shines; drift: blossom, dust, ripples."""
import numpy as np
from nz import *
from plan import *

PAL = {
    "sunblossom": dict(a=(92, 166, 58), b=(146, 194, 70), sun=(214, 208, 92), deep=(48, 126, 92), lush=(58, 160, 84), rock=(168, 152, 148), rock2=(206, 186, 160), path=(196, 158, 108), sand=(236, 214, 160), snow=(240, 244, 252), glow=(255, 226, 150), drift=(255, 142, 190), drift2=(255, 232, 92), wood=(60, 118, 58)),
    "moonwhisper": dict(a=(34, 98, 98), b=(66, 88, 138), sun=(122, 128, 172), deep=(46, 38, 100), lush=(28, 142, 132), rock=(86, 82, 124), rock2=(120, 116, 160), path=(128, 112, 134), sand=(134, 130, 152), snow=(220, 226, 248), glow=(96, 246, 222), drift=(206, 104, 206), drift2=(90, 200, 230), wood=(34, 66, 78)),
    "dragonspine": dict(a=(98, 148, 82), b=(142, 166, 92), sun=(206, 192, 120), deep=(84, 92, 148), lush=(86, 160, 104), rock=(132, 108, 156), rock2=(204, 164, 182), path=(184, 160, 142), sand=(204, 188, 178), snow=(240, 242, 253), glow=(255, 150, 226), drift=(186, 132, 206), drift2=(130, 196, 250), wood=(70, 112, 84)),
    "crownlands": dict(a=(118, 184, 78), b=(168, 206, 92), sun=(236, 218, 122), deep=(78, 156, 112), lush=(92, 188, 104), rock=(202, 190, 178), rock2=(232, 218, 196), path=(224, 200, 156), sand=(242, 226, 184), snow=(244, 246, 252), glow=(150, 244, 236), drift=(255, 164, 202), drift2=(255, 238, 196), wood=(92, 152, 78)),
    "goldsands": dict(a=(238, 184, 102), b=(246, 208, 134), sun=(255, 226, 154), deep=(212, 126, 106), lush=(118, 176, 88), rock=(212, 128, 84), rock2=(240, 178, 116), path=(250, 220, 164), sand=(242, 194, 114), snow=(246, 240, 236), glow=(70, 214, 220), drift=(232, 150, 116), drift2=(250, 214, 160), wood=(196, 168, 88)),
    "mistveil": dict(a=(70, 106, 60), b=(106, 126, 62), sun=(160, 158, 80), deep=(44, 66, 66), lush=(58, 128, 78), rock=(104, 106, 96), rock2=(142, 140, 112), path=(118, 98, 74), sand=(112, 106, 80), snow=(226, 232, 226), glow=(176, 255, 128), drift=(150, 112, 170), drift2=(196, 196, 96), wood=(66, 88, 56)),
    "frostfang": dict(a=(226, 235, 251), b=(210, 225, 249), sun=(255, 226, 224), deep=(150, 174, 236), lush=(180, 226, 246), rock=(98, 104, 156), rock2=(150, 156, 204), path=(206, 200, 216), sand=(210, 218, 238), snow=(234, 240, 253), glow=(130, 226, 255), drift=(244, 198, 224), drift2=(176, 222, 250), wood=(196, 212, 234)),
    "stormcoast": dict(a=(78, 142, 96), b=(118, 164, 98), sun=(184, 190, 112), deep=(56, 102, 116), lush=(66, 158, 118), rock=(96, 106, 128), rock2=(148, 152, 160), path=(186, 170, 140), sand=(230, 214, 176), snow=(232, 238, 246), glow=(120, 236, 230), drift=(232, 150, 186), drift2=(206, 200, 120), wood=(64, 114, 84)),
    "evernight": dict(a=(84, 60, 138), b=(116, 76, 164), sun=(164, 108, 196), deep=(40, 36, 98), lush=(66, 92, 170), rock=(68, 58, 102), rock2=(112, 92, 146), path=(206, 186, 200), sand=(120, 112, 150), snow=(196, 194, 236), glow=(196, 112, 255), drift=(98, 196, 255), drift2=(214, 120, 206), wood=(52, 44, 104)),
}
GRASS = ["none", "meadow", "tall", "fern", "alpine", "dune", "reed", "frost", "sea", "violet", "glow"]                      # ground.png's grass kinds: R of grass.png = 24 * number
FLOWER = ["none", "daisy", "poppy", "bluebell", "buttercup", "tulip", "clover", "moonflower", "gleamcap", "heather", "alpine", "rose", "desertrose", "marshlight", "frostflower", "thrift", "nightrose", "starflower"]   # B = 14 * number
KIND = dict(sunblossom=1, moonwhisper=3, dragonspine=4, crownlands=1, goldsands=5, mistveil=6, frostfang=7, stormcoast=8, evernight=9)
BLOOM = dict(sunblossom=(1, 2, 3, 4, 5, 6), moonwhisper=(7, 8, 3, 7), dragonspine=(9, 10, 9, 1), crownlands=(1, 11, 5, 6), goldsands=(12, 12), mistveil=(13, 6, 13), frostfang=(14, 14), stormcoast=(15, 1, 15), evernight=(16, 17, 17))


def cl(x): return np.clip(x, 0, 1)


def paint(L, say=print):
    h, w, f = L.h, L.w, L.f; s = f["slope"]; g = lambda n: w[ZI[n]]; n = f["n"]; n30 = fbm(X, Z, 34, 2, 301); n8 = noise(X, Z, 8, 303); n4 = noise(X, Z, 4.4, 304); wide = fbm(X, Z, 190, 3, 305); dry = f["dry"]
    # borders: the zones reach into each other in patches
    q = [w[i] * np.exp(2.4 * noise(X, Z, 46, 310 + i) + 1.0 * noise(X, Z, 13, 320 + i)) for i in range(9)]; t = sum(q) + 1e-9; q = [a / t for a in q]; qz = lambda k: q[ZI[k]]
    # ---- kinds of ground
    edge_ = n30 * 1.4 + n8 * .8
    rockat = .66 + .10 * (qz("goldsands") + qz("sunblossom")) - .06 * (qz("dragonspine") + qz("stormcoast")) + .10 * qz("frostfang")
    rock = ss(-.10, .16, s - rockat + (n8 * .07 + n30 * .05)) * (1 - ss(.6, .2, s))
    rock = np.maximum(rock, ss(.35, .7, f["foot"] * .6 + n30 * .5 + n4 * .2) * (qz("dragonspine") + .5 * qz("stormcoast") + .5 * qz("evernight")) * .75)
    wayw = np.minimum(L.dr - 3.4 - n8 * 1.1 - n30 * .5, L.dt - 1.7 - n8 * .9 - n30 * .3); path = ss(1.1, -.9, wayw) * (1 - ss(.0, .3, L.face - h)); trod = ss(7, 0, wayw)      # a worn middle, its edge ragged
    camp = np.zeros((N, N), f32)
    for q_, r in enumerate(L.spots):
        if r["kind"] in ("waystone", "lair") or r["kind"] == "camp" and q_ * 37 % 100 < 34:          # one camp in three has worn the ground
            R = 26 if r["kind"] == "lair" else 3.5 + q_ * 13 % 7 * .55; i = int((r["x"] + HALF) / STEP); j = int((r["z"] + HALF) / STEP); k = int(R / STEP) + 3; sl = (slice(max(0, j - k), j + k), slice(max(0, i - k), i + k)); camp[sl] = np.maximum(camp[sl], ss(R, R * .4, np.hypot(X[sl] - r["x"], Z[sl] - r["z"]) + n8[sl] * 2.4 + n4[sl]))
    path = np.maximum(path, camp * .55 * (1 - qz("frostfang") * .7 - qz("goldsands") * .8)); far0 = np.hypot(X, Z) > 260; pave = np.where(far0, look(L.pave, X + n30 * 16 + n8 * 5, Z + noise(X, Z, 21, 306) * 9 + n4 * 2) * mix(1, ss(-.42, .05, n8 + n30 * .7 + n4 * .3), .75), L.pave); pave = np.where(L.water, 0, pave)
    c = L.coast; beach = ss(24, 9, c + n30 * 9 + n8 * 2) * ss(5.5, 2.2, h) * (c > -400) * (1 - .8 * qz("mistveil")); under = ss(-.1, .5, L.face - h); shorew = ss(3.6, .6, dry + n8 * 1.2) * (1 - qz("mistveil"))
    p_ = PLACE["wreckers_beach"]; r_ = np.hypot(X - p_["x"], Z - p_["z"] + 20); beach = np.maximum(beach, ss(104, 62, r_ + n30 * 34 + n8 * 6) * ss(11, 7, h) * (1 - .35 * ss(.1, .4, n30 + n8 * .3)))      # the wreckers' sand reaches from the shore to behind their tents
    desert = cl(qz("goldsands") * (1 - .85 * ss(46, 10, np.minimum(np.hypot(X - 936, Z - 62) - 34, np.hypot(X - 882, Z - 98) - 15) + n30 * 14)))
    sand = np.maximum(np.maximum(desert, beach), np.maximum(under * .9, shorew * .6)); sand = sand * (1 - cl(rock * 1.1))
    line = 196 + n30 * 24 + wide * 30 - 26 * ss(.1, -.2, (blur(h, 8) - h) / 6); snow = np.maximum(qz("frostfang"), qz("dragonspine") * ss(-10, 14, h - line)) * (1 - rock * ss(.6, .95, s)); snow = snow * ss(-1, 3, dry + 3 - under * 9)
    snow = np.maximum(snow, ss(150, 172, h + n30 * 16) * qz("evernight") * .0)
    wood = f["wood"]; moss = cl(qz("moonwhisper") * (.35 + .55 * wood + .3 * n30 + L.root * .8) + qz("mistveil") * ss(5.5, 1, dry + n30 * 5) * 1.0 + (qz("sunblossom") + qz("crownlands")) * wood * .42 + qz("dragonspine") * wood * .35 + qz("evernight") * wood * .25)
    # what each zone has for itself
    near_ = lambda i, r, so: ss(r + so, r, np.hypot(X - PLACE[i]["x"], Z - PLACE[i]["z"]) + n30 * 24)
    vein = 1 - np.abs(noise(X + n30 * 14, Z + n * 18, 44, 331)) * 7; vein = np.maximum(vein, (1 - np.abs(noise(X + n30 * 9, Z, 21, 332)) * 6) * .8); vein = ss(.3, .95, vein) * ss(.02, .34, noise(X, Z, 110, 333))
    crystal = near_("crystal_hollow", 95, 50) * cl(.35 + n30 + vein * .8) + near_("colossus_vault", 30, 30) * .7 + vein * f["foot"] * .5
    ice = np.maximum(ss(5, -3, L.ice + n8 * 3), rock * ss(.75, 1.1, s) * ss(-.15, .2, noise(X, Z, 70, 334))); crack = ss(11, 0, L.chasm + n8 * 3) * (.45 + .55 * ss(.0, .4, n8 + n4 * .6)); veine = vein * wood * .5
    petals = ss(.05, .35, noise(X + Z * .4, Z * 1.6, 30, 335) + f["rim"] * .22 - .1) * ss(9, 2, np.abs(n8) * 6) * .8; foam = beach * ss(9, 3, c + n8 * 2) * .6 * ss(1, 6, wayw); algae = ss(4, .5, dry) * ss(.1, .4, n30)
    tiles = near_("necropolis", 88, 40) * ss(-.05, .25, n30 + n8 * .5) * .7 + near_("buried_palace", 40, 24) * .5
    special = cl(qz("moonwhisper") * vein * (.4 + .6 * cl(f["bank"] + wood)) + qz("dragonspine") * crystal + qz("frostfang") * ice + qz("evernight") * np.maximum(crack, veine) + (qz("crownlands") + .35 * qz("sunblossom")) * petals * .6 + qz("stormcoast") * foam + qz("mistveil") * algae * .7 + qz("goldsands") * tiles)
    # they share the ground: what lies on top first
    left = np.ones((N, N), f32); G = {}
    rock = np.maximum(rock, L.crag * (.55 + n8 * .5 + n4 * .3))
    for k, v in (("paving", pave), ("special", special * .92), ("path", path * (1 - .5 * qz("frostfang"))), ("rock", rock), ("snow", snow), ("sand", sand), ("moss", moss)): v = cl(v) * left; G[k] = v; left = left - v
    G["grass"] = left
    L.G = G

    # ---- the colour, wash upon wash
    bh = blur(h, 11); gz, gx = np.gradient(bh, STEP); sunny = cl((gx * -.55 + gz * .62) * -1.0 * -1.4 + .0); shady = cl((gx * .55 - gz * .62) * 1.4)      # the low sun stands in the south-west: slopes that fall that way are warm
    sunny, shady = cl((gx * .6 - gz * .8) * 1.7 - .06), cl((-gx * .6 + gz * .8) * 1.7 - .06)
    b2 = blur(h, 24); gz, gx = np.gradient(b2, STEP); sun2, shade2 = cl((gx * .6 - gz * .8) * 2.0 - .05), cl((-gx * .6 + gz * .8) * 2.0 - .05); b3 = blur(h, 5); gz, gx = np.gradient(b3, STEP); st_ = ss(.4, .8, np.sqrt(gx * gx + gz * gz)); sun2 = mix(sun2, cl((gx * .6 - gz * .8) * 1.2), st_); shade2 = mix(shade2, cl((-gx * .6 + gz * .8) * 1.2), st_)      # snow is lit in broad planes
    hol = blur(h, 26) - blur(h, 5); hollow = ss(.4, 5.5, hol) ; crown = ss(.4, 6, -hol); small_h = ss(.05, 1.2, blur(h, 9) - blur(h, 2))
    col = np.zeros((N, N, 3), f32); A = lambda c_: np.array(c_, f32)
    wash = ss(-.36, .36, wide + n30 * .28 + n8 * .06)[..., None]; p30 = ss(-.12, .40, n30 + n8 * .12)[..., None]; dab = ss(-.02, .20, n4 * .75 + n8 * .55)[..., None]; p8 = (n8 * .5 + n4 * .3)[..., None]
    lush = cl(ss(34, 3, dry) * .85 + algae * .2)[..., None]; strata = .5 + .5 * np.sin(h * .62 + n30 * 2.2 + n8 * .7); strata2 = ss(-.2, .5, np.sin(h * 1.9 + n30 * 3))
    dust = ss(.0, .34, noise(X * .8 + Z * .5, Z * .9 - X * .4, 52, 336) + n30 * .3)[..., None]; dust2 = ss(.08, .34, noise(X + Z * .3, Z, 41, 337) + n30 * .25)[..., None]
    rip = .5 + .5 * np.sin((X * .82 + Z * .57 + noise(X, Z, 40, 338) * 14 + noise(X, Z, 13, 339) * 3) / 1.35 * 1.0)      # ripples in the sand, across the wind
    for z in ZONES:
        P = {k: A(v) for k, v in PAL[z].items()}; W = q[ZI[z]]
        if W.max() < .002: continue
        c_ = mix(P["a"], P["b"], wash); c_ = mix(c_, P["sun"], cl(sunny * .85 + crown * .30)[..., None] * .72); c_ = mix(c_, P["lush"], p30 * .28); c_ = mix(c_, P["lush"], lush * .62)
        c_ = mix(c_, P["wood"], (wood * .55)[..., None]); c_ = mix(c_, P["deep"], cl(hollow * .62 + shady * .55)[..., None] * .80)
        flower = {"sunblossom": .42, "crownlands": .40, "moonwhisper": .20, "dragonspine": .22, "stormcoast": .26, "evernight": .30, "mistveil": .16, "goldsands": .0, "frostfang": .22}[z] * (1 - wood * .6)[..., None]
        soft = .16 if z in ("sunblossom", "crownlands", "stormcoast", "dragonspine") else .55      # on green, blossom lies in dabs: as a wash it turns grey
        c_ = mix(c_, P["drift"], dust * flower * (soft + 1.5 * (1 - soft) * dab)); c_ = mix(c_, P["drift2"], dust2 * (1 - dust) * flower * (soft + 1.4 * (1 - soft) * dab) * .85)
        rk = mix(P["rock"], P["rock2"], (strata * .55 + sunny * .4 + .15 * strata2)[..., None].clip(0, 1)); rk = mix(rk, P["deep"], (shady * .5 + small_h * .25)[..., None]); 
        sd = mix(P["sand"], P["sun"], cl(sunny + crown * .3)[..., None] * .6); sd = mix(sd, P["deep"], cl(shady * .9 + hollow * .35)[..., None] * .62)
        if z == "goldsands": sd = mix(sd, mix(P["b"], P["drift"], wash), .38); sd = sd * (1 + (.10 * (rip - .5) * (1 - ss(.3, .55, s)))[..., None])
        sn = mix(mix(P["snow"], P["b"] if z == "frostfang" else P["snow"], wash), P["sun"], (sun2 * .85)[..., None]); sn = mix(sn, P["deep"], cl(shade2 * .85 + hollow * .5)[..., None] * .74); sn = mix(sn, P["drift"], ss(-.1, .5, wide)[..., None] * .30)
        pt = mix(P["path"], P["sun"], .16 + p30 * .12); ms = mix(mix(P["wood"], P["lush"], .35 + .5 * p30), P["deep"], (hollow * .5)[..., None])
        sp = {"dragonspine": mix(P["glow"], P["drift2"], ss(-.2, .2, noise(X, Z, 26, 340))[..., None]), "frostfang": mix(P["glow"], A((92, 150, 222)), ss(-.3, .3, n30 + n8 * .4)[..., None]), "evernight": mix(P["glow"], P["drift"], ss(-.1, .3, noise(X, Z, 60, 341))[..., None]), "crownlands": np.broadcast_to(P["drift"], (N, N, 3)), "sunblossom": np.broadcast_to(P["drift"], (N, N, 3)),
              "stormcoast": np.broadcast_to(A((240, 246, 240)), (N, N, 3)), "goldsands": mix(A((70, 130, 170)), P["rock2"], ss(-.1, .2, n8)[..., None]), "moonwhisper": mix(mix(P["glow"], P["drift"], ss(-.05, .25, noise(X, Z, 60, 342))[..., None]), P["a"], .28), "mistveil": np.broadcast_to(P["glow"], (N, N, 3))}[z]
        a_ = lambda k: G[k][..., None]
        c_ = c_ * a_("grass") + pt * a_("path") + rk * a_("rock") + sd * a_("sand") + sn * a_("snow") + ms * a_("moss") + mix(P["path"], A((226, 214, 200)), .55) * a_("paving") + sp * a_("special")
        c_ = mix(c_, P["path"], (trod * .16)[..., None]); col += c_ * W[..., None]
    calmly = (1 - .75 * qz("frostfang"))[..., None]; col *= 1 + p8 * .10 * calmly + (n30 * .06)[..., None] * calmly; col *= (1 - small_h * .10 + crown * .05)[..., None]
    deepw = ss(.2, 5, L.face - h)[..., None]; col = mix(col, A((40, 120, 150)), deepw * .55)
    L.tint = np.clip(col, 0, 255)
    say("  colours")

    # ---- grass and flowers
    thick = {"sunblossom": 1.0, "moonwhisper": .62, "dragonspine": .62, "crownlands": .85, "goldsands": .10, "mistveil": .62, "frostfang": .16, "stormcoast": .85, "evernight": .80}
    tk = sum(q[ZI[z]] * v for z, v in thick.items()); gr = cl(G["grass"] * 1.15 + G["moss"] * .55 + G["sand"] * .16 * ss(.1, .4, n30) + G["snow"] * .22 * ss(.12, .4, n30)) * tk * cl(.62 + n30 * 1.1 + n8 * .3) * (1 - under) * ss(-.3, .8, dry); gr = gr * (1 - trod * .55) * (1 - camp * .4) * (1 - .9 * qz("mistveil") * ss(.0, .14, L.face - h) * ss(-.25, .1, n8 + n4 * .5 + .12))      # the marsh's pools are open water with tufts in it
    gr = gr * (1 - qz("mistveil") * .85 * ss(.05, -.22, n30 + n8 * .35))      # and bare wet ground between its tussocks
    L.thick = cl(gr)
    tall = cl(.42 + n30 * .9 + wide * .5 + ss(16, 3, dry) * .5 - trod * .35 - camp * .3 + wood * .1); tall = cl(tall - .30 * qz("mistveil")); num = np.argmax(np.stack(q), 0); kind = np.array([KIND[z] for z in ZONES], np.uint8)[num]
    kind = np.where((kind == 1) & (tall > .62) & (n30 > .12), 2, kind); kind = np.where((num <= 3) & (num != 1) & (wood > .6), 3, kind); kind = np.where((num == 1) & (vein > .35), 10, kind); kind = np.where((dry < 4) & (dry > 0) & np.isin(num, [0, 1, 3, 4]) & (n8 > 0), 6, kind); kind = np.where(gr < .02, 0, kind)
    bloom = np.zeros((N, N), np.uint8); best = np.full((N, N), f32(-9), f32)
    for z in ZONES:
        for k, b in enumerate(BLOOM[z]): v = np.where(num == ZI[z], noise(X, Z, 38 + 7 * k, 350 + k + ZI[z] * 6), -9); m = v > best; best[m] = v[m]; bloom[m] = b
    rich = {"sunblossom": .95, "crownlands": .85, "moonwhisper": .5, "dragonspine": .5, "stormcoast": .5, "evernight": .6, "mistveil": .35, "frostfang": .3, "goldsands": .12}
    many_ = cl(ss(.10, .42, best + n8 * .18) * sum(q[ZI[z]] * v for z, v in rich.items()) * (1 - wood * .55) * ss(.08, .4, gr + .25 * qz("frostfang")) * (1 + .6 * near_("humming_meadow", 100, 40)))
    L.grass = np.stack([kind * 24, (tall * 255).astype(np.uint8), bloom * 14, (many_ * 255).astype(np.uint8)], -1).astype(np.uint8)

    # ---- which way the water goes
    fl = np.zeros((N, N, 2), f32); vx = np.zeros((N, N), f32); vz = np.zeros((N, N), f32)
    ls = []
    for r in L.rivers:
        p = r["p"]; d = np.gradient(p[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6; fall = np.abs(np.gradient(p[:, 3])) / np.maximum(np.gradient(length(p)), .1); v = np.clip(.55 + fall * 26 + 2.0 / np.maximum(p[:, 2], 1.5), .4, 4.0); ls.append(np.column_stack([p[:, :2], d[:, 0] * v, d[:, 1] * v]))
    d, vx, vz = near_line(ls, 60, 2); m = ss(L.vw + 7, L.vw + 1, d); mid = cl(1.15 - (d / np.maximum(L.vw, 1)) ** 2 * .55); L.flow = np.stack([vx * m * mid, vz * m * mid], -1); L.speed = np.hypot(L.flow[..., 0], L.flow[..., 1])
    say("  grass and streams")
    return L
