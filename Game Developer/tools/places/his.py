"""How Percy, AD's models are set down, and what of them is solid: written into kit.json as "his" beside my stand-in's own, and used wherever his model is there.  Owner: Chuck.
    python tools/places/his.py [folder with his models, else game/models]        after make.py, and when a drop of his has come; then the layouts again
"fit" [turn in degrees, x, y, z, size, and how much longer along z]: where his nought or his front is not what the places were laid out with.  "solids" as in kit.json, already turned."""
import json, math, os, sys
import numpy as np
import fit
from fit import GAME, points, tris, turned, filled

F = GAME + "/world/places/kit.json"
SHUT = """town/copperdig/mine_entrance town/aurenhal/house_a town/aurenhal/house_b town/aurenhal/house_c town/aurenhal/house_d town/aurenhal/house_e town/aurenhal/house_f town/aurenhal/house_narrow town/aurenhal/inn town/aurenhal/smithy town/aurenhal/stables town/aurenhal/crown_hall
 town/aurenhal/warriors_hall town/aurenhal/mages_tower town/aurenhal/bell_tower town/aurenhal/glasshouse town/aurenhal/spire town/aurenhal/wall_tower town/aurenhal/wall town/aurenhal/terrace_wall town/aurenhal/gate town/aurenhal/arch_house town/aurenhal/market_hall town/aurenhal/pergola town/aurenhal/arch
 town/millbrook/barn town/millbrook/cottage_a town/millbrook/cottage_b town/millbrook/cottage_c town/millbrook/inn town/millbrook/windmill town/millbrook/arbor town/millbrook/fence_gate town/lanternroot/mushroom_house_a town/lanternroot/mushroom_house_b town/lanternroot/roothouse_a town/lanternroot/roothouse_b
 town/lanternroot/roothouse_c town/lanternroot/gate town/hearthglade/tent_a town/hearthglade/bigtent town/hearthglade/bower town/hearthglade/gate ruins/moonwhisper/web_arch ruins/moonwhisper/heart_root ruins/sunblossom/comb_arch ruins/sunblossom/comb_throne ruins/sunblossom/gloop_throne ruins/sunblossom/grotto_mouth ruins/sunblossom/root_arch
 props/cart_a props/wagon props/forge""".split()
FIT = {**{"ruins/goldsands/dawn_step_" + k: [90, 0, 0, 0, 1] for k in "abc"}, "town/hearthglade/rope_bridge": [90, 0, 0, 0, 1], "town/lanternroot/rope_bridge": [90, 0, 0, 0, 1], "town/millbrook/bridge": [90, 0, 0, 0, 1], "town/aurenhal/bridge": [90, 0, 0, 0, 1], "town/millbrook/watermill_wheel": [90, 0, 0, 0, 1], "props/cart_a": [180, 0, 0, 0, 1], "props/wagon": [180, 0, 0, 0, 1],
       "town/aurenhal/stairs": [0, 0, 0, 0, 1, 1.25],
       **{"town/aurenhal/sign_" + k: [-90, 2.3, -3.0, .3, 1] for k in "abcd"}}
RINGS = {      # floors in steps: [radius, top]
    "town/aurenhal/temple": [(7.35, .25), (6.95, .5), (6.55, .75)], "town/aurenhal/zite_anchor": [(6., .2), (5.6, .4), (5.2, .6)], "town/aurenhal/pavilion": [(3.1, .2), (2.8, .4)], "ruins/moonwhisper/moon_well": [(3.2, .2), (2.35, .45)]}
STEPS = {"town/aurenhal/crown_hall": [(-3.95, 3.95, 9, 11.65, .2), (-3.95, 3.95, 9, 11.15, .4), (-3.95, 3.95, 9, 10.65, .6)], "town/aurenhal/warriors_hall": [(-2.95, 2.95, 6.4, 8.25, .2), (-2.95, 2.95, 6.4, 7.85, .4), (-2.95, 2.95, 6.4, 7.35, .6)], "town/aurenhal/mages_tower": [(-1.95, 1.95, 5.4, 6.95, .2), (-1.95, 1.95, 5.4, 6.55, .4), (-1.95, 1.95, 5.4, 6.25, .6)],
         "town/aurenhal/market_hall": [(-9.4, 9.4, -6.45, 6.45, .05), (-8.95, 8.95, -6.0, 6.0, .22)], "town/aurenhal/gate": [(-3.4, 3.4, -3.1, 3.1, .1)]}
KEEP = {"town/aurenhal/market_hall": .3}       # nothing lower than this counts as a wall
SMOKE = {      # the mouths of his chimneys; none: he gave it none
    "props/forge": [0, 3.5, 0, .6], "town/anvilrest/dwarf_house_a": [2.3, 8.0, -1.5, .6], "town/anvilrest/dwarf_house_b": [2.0, 10.0, -1.4, .6], "town/anvilrest/great_forge": [-2, 12, -2, 1.1], "town/aurenhal/house_a": [2.3, 11, -1.7, .5], "town/aurenhal/house_b": [-3.3, 11, -1.1, .5], "town/aurenhal/house_c": [3.9, 6.8, -1, .5],
    "town/aurenhal/house_d": [3.3, 9, -1.3, .5], "town/aurenhal/house_e": None, "town/aurenhal/house_f": [2.8, 10.4, -1.3, .5], "town/aurenhal/house_narrow": [1.3, 12, -1.5, .5], "town/aurenhal/inn": [-5.6, 12.6, -1.9, .6], "town/aurenhal/smithy": [-2.7, 12, -.9, .9], "town/lanternroot/mushroom_house_a": [.9, 7.3, -.6, .4], "town/lanternroot/mushroom_house_b": None,
    "town/millbrook/cottage_a": [2.1, 7, -.8, .5], "town/millbrook/cottage_b": [1.2, 6.2, -1.1, .5], "town/millbrook/cottage_c": [1.7, 6.5, -.8, .5], "town/millbrook/inn": [3.5, 10, -1.3, .5]}
SOLID = ("house", "hall", "inn", "forge", "tower", "tent", "hut", "gate", "arch", "statue", "throne", "pillar", "column", "wall", "barn", "mill", "temple", "tomb", "palace", "domed", "minaret", "observatory", "pyramid", "sphinx", "obelisk", "mound")      # his own walls when they are not mine
r2 = lambda s: [q if isinstance(q, str) else round(float(q), 2) for q in s]


def largest(m):
    """The largest full rectangle of a mask: (size, row0, row1, col0, col1)."""
    h = np.zeros(m.shape[1], int); best = (0, 0, 0, 0, 0)
    for i, row in enumerate(m):
        h = (h + 1) * row; st = []
        for j in range(len(h) + 1):
            c = h[j] if j < len(h) else 0; s = j
            while st and st[-1][1] >= c:
                s, k = st.pop()
                if k * (j - s) > best[0]: best = (k * (j - s), i - k + 1, i + 1, s, j)
            st.append((s, c))
    return best


def walls(P, most=14, least=.05, step=.12):
    """Boxes (or one round) over all that stands in a walker's way."""
    r = np.abs(P[:, [0, 2]]).max() + .3; n = int(2 * r / step) + 1; i = ((P[:, [0, 2]] + r) / step).astype(int); w = (P[:, 1] > .45) & (P[:, 1] < 1.7); m = np.zeros((n, n), int); np.add.at(m, (i[w, 1], i[w, 0]), 1); m = filled(m > 0); c = lambda k: k * step - r; lo = max(-2., P[:, 1].min()); out = []
    def top(q):
        y = np.sort(P[q, 1]); y = y[y > .4]
        if not len(y): return 1.7
        g = np.where(np.diff(y) > .7)[0]; return float(y[g[0]] if len(g) else y[-1])
    a, b = np.where(m)
    if not len(a): return []
    x, z = c(b + .5), c(a + .5); mx, mz = (x.min() + x.max()) / 2, (z.min() + z.max()) / 2; R = math.sqrt(len(a) * step ** 2 / math.pi)
    if (np.hypot(x - mx, z - mz) < R * 1.03).mean() > .955: return [["r", mx, mz, R * 1.01, lo, top(np.hypot(P[:, 0] - mx, P[:, 2] - mz) < R)]]
    left = m.copy(); full = m.sum()
    while len(out) < most and left.sum() > .012 * full:
        k, i0, i1, j0, j1 = largest(left)
        if k * step ** 2 < least: break
        while True:      # let it grow over what is already covered, or nearly full
            g = [(i0 - 1, i1, j0, j1), (i0, i1 + 1, j0, j1), (i0, i1, j0 - 1, j1), (i0, i1, j0, j1 + 1)]; ok = [q for q in g if q[0] >= 0 and q[2] >= 0 and q[1] <= n and q[3] <= n and m[q[0]:q[1], q[2]:q[3]].sum() - m[i0:i1, j0:j1].sum() > .72 * ((q[1] - q[0]) * (q[3] - q[2]) - (i1 - i0) * (j1 - j0))]
            if not ok: break
            i0, i1, j0, j1 = ok[0]
        left[i0:i1, j0:j1] = False; x0, x1, z0, z1 = c(j0), c(j1), c(i0), c(i1); q = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 2] > z0) & (P[:, 2] < z1); out.append(["b", (x0 + x1) / 2, (z0 + z1) / 2, 0, (x1 - x0) / 2, (z1 - z0) / 2, lo, top(q)])
    return out


def deck(P, half, rail, high_, n):
    """A bridge along z: a floor that follows his boards, rails at its sides."""
    e = np.linspace(P[:, 2].min(), P[:, 2].max(), n + 1); out = []
    for a, b in zip(e[:-1], e[1:]):
        q = P[(abs(P[:, 0]) < half * .5) & (P[:, 2] >= a) & (P[:, 2] < b) & (P[:, 1] < 2.6), 1]; q = np.sort(q); y = float(np.quantile(q, .97)); z, h = (a + b) / 2, (b - a) / 2; out.append(["b", 0, z, 0, half, h, y - .35, y])
        out += [["b", s * rail, z, 0, .1, h, y - .4, y + high_] for s in (-1, 1)]
    return out


def shell(P, step=12, y=(.5, 2.2), top=20):
    """A hollow round thing one can walk into: a wall for each part of the round where it has one."""
    q = P[(P[:, 1] > y[0]) & (P[:, 1] < y[1])]; R = np.hypot(q[:, 0], q[:, 2]); a = np.degrees(np.arctan2(q[:, 0], q[:, 2])) % 360; out = []
    for d in range(0, 360, step):
        w = (a >= d) & (a < d + step)
        if w.sum() < 60: continue
        r0, r1 = np.quantile(R[w], [.03, .97]); m = math.radians(d + step / 2); out.append(["b", math.sin(m) * (r0 + r1) / 2, math.cos(m) * (r0 + r1) / 2, d + step / 2, math.radians(step) * r1 / 2, max(.3, (r1 - r0) / 2), -2, top])
    return out


def helix(a0, y0, turn, n, rise, r0, r1, deep=.5, inner=True, off=.6, early=0.):
    """A winding stair of n treads from the angle a0, each `turn` degrees on and `rise` higher. The walls of it are lower steps (.16) than one sees: two steps ahead must never stand in his way."""
    out = []; up, round_ = rise * n, turn * n; k = math.ceil(up / .16); w = math.radians(abs(round_ / k)) * (r0 + r1 * 2) / 3 / 2 * 1.08; R = (r0 + r1) / 2
    level = lambda i: y0 - rise + up * min(1., (i + 1) / k * abs(round_) / (abs(round_) - early))      # `early` degrees before the end he is at the top: room to turn in
    for i in range(k): a = a0 - turn / 2 + round_ * (i + .5) / k; y = level(i); out.append(["b", math.sin(math.radians(a)) * R, math.cos(math.radians(a)) * R, a, w, (r1 - r0) / 2, y - deep, y])
    # rails, so that nobody steps off: outside to the top, inside from the first tread till the floor is a step away (sooner, and he walks in under it); open where one steps on, and outside for the last `off` where a landing goes on
    for i in range(k):
        a = a0 - turn / 2 + round_ * (i + .5) / k; y = level(i)
        for q, on in ((r1 + .3, y0 + .5 < y < y0 - rise + up - off + .01), (r0 - .3, inner and y0 - .1 < y < y0 - rise + up - .33)):
            if on: out.append(["b", math.sin(math.radians(a)) * q, math.cos(math.radians(a)) * q, a, math.radians(abs(round_ / k)) * q / 2 * 1.1, .06, y - .1, y + .95 if q > R else min(y + .95, y0 - rise + up + .3)])      # the inner one never stops him who stands above
    if early:      # the open end over the drop is closed
        a = a0 - turn / 2 + round_ * 1.0 + math.copysign(4, round_); out.append(["b", math.sin(math.radians(a)) * (R + .35), math.cos(math.radians(a)) * (R + .35), a, .06, (r1 - r0) / 2 - .05, y0 - rise + up - .1, y0 - rise + up + .95])
    return out


def ring(cx, cz, r, y0, y1, gaps, step=15):
    """A railing round a floor, but for its gaps (angles from, to)."""
    return [["b", cx + math.sin(math.radians(a)) * r, cz + math.cos(math.radians(a)) * r, a, r * math.radians(step) / 2, .08, y0, y1] for a in np.arange(step / 2, 360, step) if not any((a - g0) % 360 < (g1 - g0) % 360 for g0, g1 in gaps)]


def own(m, P):
    n = m.split("/", 1)[1]
    # a floor or a rail whose lower edge is said to lie over its top carries him and holds him, but never stops the head of him who climbs under it
    if n == "hearthglade/treehouse_a": return [["r", 0, 0, 1.0, -1, 4.7], ["r", 0, 0, 2.55, 6.95, 5.0], ["r", 0, 0, 1.45, 5, 9], *helix(258, .2, 6.2, 25, .2, 2.6, 3.6, off=0, early=11), *ring(0, 0, 2.62, 6.85, 5.95, [(42, 80)])]
    if n == "hearthglade/treehouse_b": return [["r", 0, 0, 1.0, -1, 4.7], ["r", -.2, .25, 2.5, 6.95, 5.0], ["r", -.2, .1, 1.45, 5, 9], *helix(92, .2, -5.75, 25, .2, 2.55, 3.65, off=0, early=11), *ring(-.2, .25, 2.6, 6.85, 5.95, [(293, 338), (88, 128)])]
    if n == "lanternroot/spiral_stair":      # the landing lies low over the stair: it holds him up and never stops his head
        return [["r", 0, 0, .3, -1, 6.5], *helix(-8, .2, 14.4, 25, .2, .2, 1.72, .35, False), ["b", 0, -1.48, 0, 1.05, .9, 5.7, 5.0]]
    if n == "lanternroot/platform": return [["r", 0, 0, 3.5, -.4, 0.], *ring(0, 0, 3.34, 0, 1.2, [(-14, 14), (76, 104), (166, 194), (256, 284)], 10)]
    if n in ("hearthglade/rope_bridge", "lanternroot/rope_bridge"): return deck(P, .95, 1.0, .95, 10)
    if n == "millbrook/bridge": return deck(P, 1.75, 1.85, 1.0, 16)
    if n == "aurenhal/bridge": return deck(P, 4.4, 4.55, 1.1, 5)
    if n == "aurenhal/canal_bridge": return deck(P, 1.35, 1.6, 1.0, 14)
    if n == "hearthglade/tent_b": return [["b", 0, 0, 0, 1.75, 2.05, -.3, 2.9]]
    if n == "hearthglade/tent_c": return [["r", 0, -.2, 2.25, -.3, 3.0]]
    if n == "moonwhisper/hollow_tree": return shell(P)
    if n == "millbrook/barn": return [["b", 0, .05, 0, 4.6, 3.38, -1.525, 5.9]]      # shut (a hurdle stands in its door): one box, for on the edges of twelve he stuck outside too
    # three that need few and clean ones by hand (walls() lays eight boxes round one needle)
    if n == "goldsands/dawn_great": return [["r", 0, 0, 2.9, -.8, .55], ["r", 0, 0, 1.9, .55, 6.4]]      # one steps on its round of stone, the crystal itself holds him off
    if n in ("goldsands/dawn_fire", "goldsands/dawn_frost", "goldsands/dawn_thunder"): return [["r", 0, 0, 1.1, -.5, 1.9]]
    if n == "dragonspine/storm_spike": return [["r", 0, .1, 1.95, -1, 16]]
    if n == "stormcoast/siren_shell": return [["b", 0, .1, 0, 2.6, 1.2, -.5, .9], ["r", 0, .3, 1.1, -.5, 2.1], ["b", .35, 1.45, 0, 1.3, .3, -.5, .6], ["b", .05, -.95, 0, 2.85, .45, -.5, 4.3]]
    if n == "stormcoast/wreck_ribs":      # its two sides, the feet of the ribs (low: the eye goes over them), both ends; mast, stem and stern post. One walks in between the ends and along its middle
        return [["b", k * 3.5, 0, 0, .6, 7.3, -1.2, 5] for k in (-1, 1)] + [["b", k * 2.2, z, 0, .8, .35, -1.2, .9] for k in (-1, 1) for z in range(-6, 7, 2)] + [["b", k * 2, z, 0, 1, .4, -1.2, 2.5] for k in (-1, 1) for z in (-8, 8)] + [["r", -.5, -3, .5, -1.2, 8], ["b", 0, 9, 0, .45, 1.4, -1.2, 10], ["r", 0, -9.75, .5, -1.2, 1.1]]
    return None


def area(S, P, st=.15):
    """How much of what stands in a walker's way has no wall, how much wall stands where nothing is seen, and all that stands (m2)."""
    r = np.abs(P[:, [0, 2]]).max() + .3; n = int(2 * r / st) + 1; i = ((P[:, [0, 2]] + r) / st).astype(int); w = (P[:, 1] > .45) & (P[:, 1] < 1.7); m = np.zeros((n, n), int); np.add.at(m, (i[w, 1], i[w, 0]), 1); m = m > 0; c = (np.arange(n) + .5) * st - r; X, Z = np.meshgrid(c, c); q = np.zeros((n, n), bool)
    for k, a, b in fit.raster(S, X, Z): q |= k & (a < 1.6) & (b > .5)
    f = filled(m); return (m & ~q).sum() * st * st, (q & ~f).sum() * st * st, f.sum() * st * st


MORE = {"town/emberhall/great_hall": [["r", -4.0, 7.8, .85, -1, 4.2], ["r", 4.0, 7.8, .85, -1, 4.2]],      # what he has added to a house of mine: the two totems before the bear's mouth
        "town/copperdig/mine_entrance": [["b", 0, 1.3, 0, 2.3, 1.4, 4.1, 6.6], ["b", 0, -1.4, 0, 2.3, 1.7, 6.6, 7.6], ["b", 0, -3.02, 0, 2.34, .3, -2, 7.5], ["b", 0, -4.28, 0, 2.34, .97, 3.6, 7.5]],      # what hangs over his head there, its back wall (thicker than the 0.4 m that stop the eye, places.gd), and behind it a niche one can walk into: only the rock over it is solid
        "town/saffra/cushions": [["r", 0, 0, .55, 0, .5]],      # the tea table in their middle: nobody stands in it
        "town/anvilrest/great_bell": [["b", 0, 0, 0, 2.75, 1.2, 4.9, 6.1], ["r", 0, 0, 1.25, 2.3, 4.9]]}

SMALL = {"cat_a": 0, "cat_b": 0, "cat_c": 0, "cups": 0, "chess_table": 0, "fruit_crate_a": ["b", 0, 0, 0, .45, .3, 0, .42], "fruit_crate_b": ["b", 0, 0, 0, .45, .3, 0, .42], "fruit_crate_c": ["b", 0, 0, 0, .45, .3, 0, .38], "flower_tub_a": 0, "flower_tub_b": 0, "flower_tub_c": 0,
         "snowman_a": 0, "snowman_b": ["r", 0, 0, .34, 0, 1.12], "snow_lantern": ["r", 0, 0, .36, 0, .6]}      # small things that Percy, AD made after me: his measures in place of mine; 0: what stands there is as wide as before

def main():
    R = sys.argv[1] if len(sys.argv) > 1 else GAME + "/models"; kit = json.load(open(F)); k = 0; bad = []; new = []
    for m, v in kit.items():
        f = "%s/%s.glb" % (R, m)
        if not os.path.exists(f): continue
        P = turned(points(tris(f), .07), FIT.get(m)); h = {}
        if m in FIT: h["fit"] = FIT[m]
        s = own(m, P)
        if s is None and m in SHUT: s = walls(P[P[:, 1] > KEEP.get(m, -9)], 20 if "market" in m or "hall" in m else 12)
        if s is None and m in kit and m.startswith(("town/", "ruins/")) and m not in RINGS and not m.endswith(("_wheel", "_sails")) and any(w in m.split("/")[-1] for w in SOLID):
            w = walls(P); a, b = area(w, P), area(v.get("solids", []), P)
            if b[0] > max(1.0, .10 * b[2]) or b[1] > max(1.5, .2 * b[2]):
                if any(q[0] == "s" or .1 < q[-1] < 1.0 or q[-2] > .5 for q in v.get("solids", [])): bad.append("%s: seen, not solid %.1f, solid, not seen %.1f of %.1f m2; one walks on it, look at it by hand" % (m, *b))
                else: s = w; new.append(m)
        if m in SMOKE: h["smokes"] = [SMOKE[m]] if SMOKE[m] else []
        if m in RINGS: s = (walls(P[np.hypot(P[:, 0], P[:, 2]) < 9], 24) if m != "town/aurenhal/zite_anchor" else [["r", 0, 0, 1.4, 0, 3.7], *[["r", math.sin(a) * 4.5, math.cos(a) * 4.5, .35, 0, 4] for a in np.arange(8) * math.pi / 4]]) if m != "ruins/moonwhisper/moon_well" else [["r", 0, 0, 1.95, -1, 1.25]]; s = [["r", 0, 0, a, -1.5, y] for a, y in RINGS[m]] + s
        if m in MORE: s = [*(s if s is not None else v.get("solids", [])), *MORE[m]]
        if m in STEPS: s = [["b", (a + b) / 2, (c + d) / 2, 0, (b - a) / 2, (d - c) / 2, -1.5, y] for a, b, c, d, y in STEPS[m]] + (s or [])
        if s is not None: h["solids"] = [[v if isinstance(v, str) else round(float(v), 3) for v in q] for q in s]      # millimetres: treads of 0.17 rounded to 0.18 stop his foot
        if m.startswith("ruins/goldsands/dawn_"): h["wakes"] = 1      # two meshes, dead and lit: Places.wake
        if h: h["box"] = [r2(P.min(0)), r2(P.max(0))]; k += 1
        if m[6:] in SMALL and m.startswith("props/"):
            q = SMALL[m[6:]]; v["box"] = [r2(P.min(0)), r2(P.max(0))]; v["tris"] = len(tris(f))
            if q: v["solids"] = [q]
        v.pop("his", None)
        if h: v["his"] = h
    with open(F, "w", newline="\n") as o: o.write("{\n" + ",\n".join('"%s": %s' % (i, json.dumps(kit[i], separators=(",", ":"))) for i in sorted(kit)) + "\n}\n")
    print(k, "of his models have their own way of standing; walls taken from the shape:", ", ".join(new)); [print("  ?? " + q) for q in bad]


if __name__ == "__main__": main()
