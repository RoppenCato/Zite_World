"""Where one can walk, and the level places for camps, lairs, herbs, chests, views. Owner: Ross.
reach(L): which points a walker comes to from the start. choose(L): spots.json's rows. Faults go into L.faults."""
import numpy as np
from nz import *
from plan import *
import stair

STEEP = np.tan(np.radians(38.0))      # what a walker still climbs; ways and camps are far gentler
WADE = 1.25


def decks(L):
    """The land as one walks it: with the bridges laid over."""
    h = L.h.copy(); w = L.face.copy()
    for b in L.bridges + [dict(x=x, z=z, yaw=a, half=40.0, gorge=True, face=LAKE, road=True, deck=45.0) for _, x, z, a in CITY_BRIDGES]:
        if not b["road"] and not b["gorge"]: continue
        a = np.radians(b["yaw"]); dx, dz = X - b["x"], Z - b["z"]; along = dx * np.sin(a) + dz * np.cos(a); side = np.abs(dx * np.cos(a) - dz * np.sin(a)); long_ = b["half"] + (3 if not b["gorge"] or "deck" in b else 14)
        m = (side < 3.2) & (np.abs(along) < long_)
        if "deck" in b: v = b["deck"]
        else:
            e = [float(look(L.h, np.array([b["x"] + np.sin(a) * q]), np.array([b["z"] + np.cos(a) * q]))[0]) for q in (-long_ - 1, long_ + 1)]; v = e[0] + (e[1] - e[0]) * (along / long_ * .5 + .5)
        h = np.where(m, np.maximum(h, v), h); w = np.where(m, -1000, w)
    return h.astype(f32), w


def reach(L):
    h, face = decks(L); L.walkh = h; ok = (face - h) < WADE; lim = f32(STEEP * STEP)
    right = ok[:, 1:] & ok[:, :-1] & (np.abs(np.diff(h, axis=1)) < lim); downw = ok[1:] & ok[:-1] & (np.abs(np.diff(h, axis=0)) < lim)
    new = np.ones((N, N), bool); new[:, 1:] = ~right; run = (np.cumsum(new.ravel()) - 1).reshape(N, N)      # runs along the rows, then joined downwards
    a = run[:-1][downw]; b = run[1:][downw]; e = np.unique(a.astype(np.int64) * (run.max() + 1) + b); a = e // (run.max() + 1); b = e % (run.max() + 1)
    c = np.arange(run.max() + 1)
    while True:
        m = np.minimum(c[a], c[b]); d = c.copy(); np.minimum.at(d, a, m); np.minimum.at(d, b, m); np.minimum.at(d, c[a], m); np.minimum.at(d, c[b], m); d = d[d]; d = d[d]
        if (d == c).all(): break
        c = d
    s = DATA["start"]; j = int(round((s["z"] + HALF) / STEP)); i = int(round((s["x"] + HALF) / STEP)); L.reach = (c[run] == c[run[j, i]]) & ok
    return L.reach


def check(L):
    r = reach(L); s = slope(L.h); out = []
    for id_ in list(HUBS) + list(AREAS):
        x, z = spot(id_); q = np.hypot(X - x, Z - z); m = q < PLACE[id_]["r"] * (.8 if id_ in FIELDS else .6); part = float(r[m].mean())
        if part < (.55 if id_ in FIELDS else .8): out.append("%s: only %.0f %% of it can be reached on foot" % (id_, part * 100))
        if id_ in FIELDS:
            good = r & (s < np.tan(np.radians(14))) & (L.face - L.h < .15); part = float(good[m].mean())
            if part < .4: out.append("%s: only %.0f %% is level and dry" % (id_, part * 100))
        elif id_ in LAIRS:
            m = q < 22; t = float(np.ptp(L.h[m])); 
            if t > 2.2 or (L.face - L.h)[m].max() > .2: out.append("%s: its floor is not level or not dry (%.1f m, water %.1f)" % (id_, t, (L.face - L.h)[m].max()))
    for id_ in list(HUBS) + list(AREAS):                       # each in its own zone, all of it
        x, z = spot(id_); m = np.hypot(X - x, Z - z) < PLACE[id_]["r"]; part = float((L.zone[m] == ZI[PLACE[id_]["zone"]]).mean())
        if part < 1: out.append("%s: %.1f %% of it lies in another zone" % (id_, 100 - part * 100))
    for w in L.roads + L.trails:
        p = w["p"]; m = at(r, p[:, 0], p[:, 1]); 
        far = np.hypot(p[:, 0], p[:, 1]) > 300
        if (~m & far).sum() > 6: k = np.flatnonzero(~m & far); out.append("way %s cannot be walked for %d m near %d, %d" % (w["name"], len(k) * 3, p[k[0], 0], p[k[0], 1]))
        h = look(L.walkh, p[:, 0], p[:, 1]); g = np.abs(h[4:] - h[:-4]) / np.maximum(np.hypot(p[4:, 0] - p[:-4, 0], p[4:, 1] - p[:-4, 1]), 1); g = np.where(far[4:], g, 0)
        if g.max() > .5: k = g.argmax(); out.append("way %s climbs %.0f degrees near %d, %d" % (w["name"], np.degrees(np.arctan(g.max())), p[k, 0], p[k, 1]))
    e = np.zeros((N, N), bool); e[:3] = e[-3:] = True; e[:, :3] = e[:, -3:] = True
    if (r & e).any(): j, i = np.argwhere(r & e)[0]; out.append("one can walk out of the world at %d, %d" % (AX[i], AX[j]))
    L.faults += out
    return out


def choose(L):
    rng = np.random.default_rng(77); s = blur(slope(blur(L.h, 1.5)), 2); r = L.reach; out = []
    dry = away(L.water, 40); wayd = np.minimum(L.dr - 5, L.dt - 3); lands = r & (L.face - L.h < 0)
    L.taken = np.zeros((N, N), bool)

    def row(id_, kind, x, z, rad, yaw=None, **k):
        out.append(dict(id=id_, kind=kind, x=round(float(x), 1), y=round(float(look(L.h, np.array([x]), np.array([z]))[0]), 2), z=round(float(z), 1), yaw=round(float(rng.random() * 6.283 if yaw is None else yaw), 2), r=round(float(rad), 1), **k))

    def pick(ok, value, most, apart, tries=9000):
        """The best places first, none nearer than `apart` to another."""
        j, i = np.nonzero(ok)
        if len(j) == 0: return []
        k = rng.choice(len(j), min(tries, len(j)), replace=False); j, i = j[k], i[k]; o = np.argsort(-value[j, i] - rng.random(len(j)) * .25); got = []
        for q in o:
            x, z = AX[i[q]], AX[j[q]]
            if all((x - a) ** 2 + (z - b) ** 2 > apart ** 2 for a, b in got):
                got.append((x, z))
                if len(got) >= most: break
        return got

    L.moved = []

    def stay(ids, ok):
        """Those that stood here before and still stand well: {id: (x, z)}. The others are sought anew by the caller."""
        h = {}
        for q in ids:
            if q in KEPT:
                if at(ok, *KEPT[q]): h[q] = tuple(KEPT[q])
                else: L.moved.append(q)
        return h

    def fill(ids, have, ok, value, apart):
        """The gaps in ids filled with new places, none near those that stayed."""
        need = [q for q in ids if q not in have]
        if need:
            far = ok.copy()
            for x, z in have.values(): j0, i0 = int((z + HALF) / STEP), int((x + HALF) / STEP); R = int(apart / STEP) + 1; sl = (slice(max(0, j0 - R), j0 + R + 1), slice(max(0, i0 - R), i0 + R + 1)); far[sl] &= np.hypot(X[sl] - x, Z[sl] - z) > apart
            have = {**have, **dict(zip(need, pick(far, value, len(need), apart)))}
        return have

    for id_, hub in HUBS.items(): row("hub_" + id_, "hub", hub["x"], hub["z"], hub["r"], 0)
    for id_ in LAIRS:
        x, z = spot(id_); d = np.hypot(X - x, Z - z); t = L.dt.copy(); ring = (d > 24) & (d < 34); k = np.argmin(np.where(ring, t, 999)); j, i = divmod(int(k), N)
        row(id_, "lair", x, z, 26, np.arctan2(AX[i] - x, AX[j] - z))                       # he looks towards the way in
    for id_ in FIELDS:
        a = AREAS[id_]; d = np.hypot(X - a["x"], Z - a["z"]); wet = a["zone"] in ("mistveil", "stormcoast"); lim = np.tan(np.radians(13))
        ok = lands & (d < a["r"] - 6) & (s < lim) & (wayd > 8) & (dry > (3 if wet else 5)) & (L.bare < .3)
        want = int(np.clip(a["r"] ** 2 * np.pi / 1500, 20, 34)); best = []; ids = [q for q in KEPT if q.rsplit("_", 1)[0] == id_ and q.rsplit("_", 1)[1].isdigit()]
        if ids:
            have = stay(ids, lands & (d < a["r"]) & (s < np.tan(np.radians(16))) & (wayd > 5) & (dry > 2) & (L.bare < .5))
            for gap in (17, 14, 12.5): have = fill(ids, have, ok, 1 - s * 2.2, gap)
            best = [have[q] for q in ids if q in have]
        for gap in () if ids else (24, 21, 18, 16, 14, 12.5):
            best = pick(ok, 1 - s * 2.2, want, gap)
            if len(best) >= min(want, 22): break
        if len(best) < 18: L.faults.append("%s has only %d places for camps" % (id_, len(best)))
        for n, (x, z) in enumerate(best): row("%s_%d" % (id_, n), "camp", x, z, 4.0, area=id_)
    # herbs, 14 a zone, spread over its areas; chests, 6 a zone: one by each lair, the rest where one must go and look (ids as Dale reads them: docs/folk-ids.md)
    for i, z in enumerate(ZONES):
        own = [a for a in FIELDS if AREAS[a]["zone"] == z]; got = []; free_ = lands & (wayd > 6) & (dry > 2) & (L.bare < .3) & (L.zone == i) & (np.hypot(X, Z) > 345)
        for a in own or [None]:
            m = free_ & (s < .45)
            if a: d = np.hypot(X - AREAS[a]["x"], Z - AREAS[a]["z"]); m &= (d > AREAS[a]["r"] * .5) & (d < AREAS[a]["r"] + 50)
            got += [(x, y, a or "") for x, y in pick(m, 1 - np.abs(s - .2), 14 if not a else int(np.ceil(14 / len(own))), 26 if a else 60)]
        ids = ["herb_%s_%d" % (z, n + 1) for n in range(14)]; have = stay(ids, lands & (wayd > 3) & (dry > 1) & (L.zone == i) & (s < .6)); new = [q for q in got if all((q[0] - a) ** 2 + (q[1] - b) ** 2 > 400 for a, b in have.values())]
        for q in ids:
            if q not in have and new: have[q] = new.pop(0)[:2]
            if q in have: x, y = have[q]; o = [a for a in own if np.hypot(x - AREAS[a]["x"], y - AREAS[a]["z"]) < AREAS[a]["r"] + 52]; row(q, "herb", x, y, 1.5, zone=z, area=o[0] if o else "")
            else: L.faults.append("no place for " + q)
        got = []
        for a in [a for a in LAIRS if AREAS[a]["zone"] == z]:
            d = np.hypot(X - AREAS[a]["x"], Z - AREAS[a]["z"]); got += pick(free_ & (s < .3) & (d > AREAS[a]["r"] + 4) & (d < AREAS[a]["r"] + 60) & (L.dt > 9), np.clip(L.dt / 40, 0, 1), 1, 10)
        hide = np.clip(L.mount / 30, 0, 1) + np.clip(wayd / 90, 0, 1) - np.clip(L.dh / -100, 0, 1)
        for x, y in pick(free_ & (s < .3) & (wayd > 26) & (L.da > 4), hide, 12, 130):
            if len(got) < 6 and all((x - a) ** 2 + (y - b) ** 2 > 110 ** 2 for a, b in got): got.append((x, y))
        if len(got) < 6: L.faults.append("%s has only %d chests" % (z, len(got)))
        ids = ["chest_%s_%d" % (z, n + 1) for n in range(6)]; have = stay(ids, lands & (wayd > 4) & (dry > 1) & (L.zone == i) & (s < .5) & (L.den > 31)); new = [q for q in got if all((q[0] - a) ** 2 + (q[1] - b) ** 2 > 60 ** 2 for a, b in have.values())]
        for q in ids:
            if q not in have and new: have[q] = new.pop(0)
            if q in have: row(q, "chest", *have[q], 1.5, np.arctan2(-have[q][0], -have[q][1]), zone=z)
            else: L.faults.append("no place for " + q)
    for id_, hub in HUBS.items():
        if id_ == "aurenhal": continue
        d = np.hypot(X - hub["x"], Z - hub["z"]); got = pick(lands & (d > 12) & (d < 30) & (s < .2) & (L.dr > 6.5) & (L.dr < 13), 1 - d / 40, 1, 5) or [(hub["x"] + 8, hub["z"] + 8)]
        if "way_" + id_ in KEPT: got = [KEPT["way_" + id_]]
        row(id_, "waystone", *got[0], 2.5, hub=id_)
    row("aurenhal", "waystone", 0, 44, 3, 0, hub="aurenhal")
    high = L.h - blur(L.h, 60); near = np.minimum(L.dr, L.dt)
    for i, z in enumerate(ZONES):                                                              # a place to stand still and look
        ok = lands & (L.zone == i) & (s < .3) & (near < 70) & (near > 9) & (high > 2.5) & (L.dl > 20) & (np.hypot(X, Z) > 300)
        ids = [q for q in KEPT if q.startswith(z + "_view_")]; have = fill(ids, stay(ids, lands & (L.zone == i) & (s < .4) & (high > 1.2) & (L.den > 45)), ok, np.clip(high / 14, 0, 1.4), 120)
        for q in ids:
            if q in have: row(q, "view", *have[q], 3, np.arctan2(-have[q][0], -have[q][1]), zone=z)
    for q in out:
        if q["kind"] in ("camp", "chest", "view", "waystone", "herb"):
            r_ = {"camp": 4.5, "view": 3.5, "waystone": 4, "herb": 1.6, "chest": 2.2}[q["kind"]]; i = (q["x"] + HALF) / STEP; j = (q["z"] + HALF) / STEP; R = int(r_ / STEP) + 1; a, b = int(round(j)), int(round(i))
            sl = (slice(max(0, a - R), a + R + 1), slice(max(0, b - R), b + R + 1)); L.taken[sl] |= np.hypot(X[sl] - q["x"], Z[sl] - q["z"]) < r_
    row("chest_goldsands_7", "chest", *stair.CHEST, 1.5, np.arctan2(stair.AT[0] - stair.CHEST[0], stair.AT[1] - stair.CHEST[1]), zone="goldsands")      # on top of the Dawn Stair
    L.spots = out; sunken(L)
    x, z, y = __import__("road").chest(); row("chest_sunblossom_7", "chest", x, z, 1.5, y, zone="sunblossom")      # beside the broken cart on the first road
    return out


def sunken(L):
    """The chests under water: y is the bottom, `depth` how far down it lies, `face` the water over it."""
    s = slope(L.h)
    for z, l in SUNKEN.items():
        for n, (x, y, deep) in enumerate(l):
            j, i = int(round((y + HALF) / STEP)), int(round((x + HALF) / STEP)); b, f = float(look(L.h, np.array([x]), np.array([y]))[0]), float(L.face[j, i]); id_ = "sunken_%s_%d" % (z, n + 1)
            if abs(f - b - deep) > .6 or s[j - 1:j + 2, i - 1:i + 2].max() > .4 or L.zone[j, i] != ZI[z]: L.faults.append("%s: the bottom is not as it was: %.1f m deep, %.2f steep" % (id_, f - b, s[j - 1:j + 2, i - 1:i + 2].max()))
            L.spots.append(dict(id=id_, kind="sunken", x=x, y=round(b, 2), z=y, yaw=round((n * 2.4 + i * .7) % 6.283, 2), r=1.5, zone=z, depth=round(f - b, 1), face=round(f, 2)))
