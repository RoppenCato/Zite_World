"""Small groups of things that every place uses. Owner: Chuck."""
from lay import *

NAMES = {"hearthglade": ("Hearthglade", -60, 1290), "millbrook": ("Millbrook", 80, 900), "lanternroot": ("Lanternroot", -830, 900), "anvilrest": ("Anvilrest", -860, -10), "aurenhal": ("Aurenhal", 0, 0), "saffra": ("Saffra", 900, 20), "stiltmere": ("Stiltmere", 880, 940), "emberhall": ("Emberhall", -840, -830), "gullsrest": ("Gull's Rest", 860, -840), "lastlight": ("Last Light", 0, -640)}


def signpost(L, x, z, arms):
    """arms: [(words, towards x, towards z)] or the names of hubs, the highest first"""
    L.put("props/signpost", x, z)
    for k, a in enumerate(arms):
        if isinstance(a, str): a = NAMES[a]
        L.put("props/sign_arm", x, z, deg(math.atan2(-(a[2] - z), a[1] - x)), y=2.55 - .4 * k, clear=False, say=a[0])


def along(pts, every, off=0., start=0.):
    """Places along a line, so far to its right (-: left): [(x, z, the way's direction in degrees)]"""
    P = [np.array(p[:2], float) for p in pts]; out = []; s = start; done = 0.
    for a, b in zip(P, P[1:]):
        d = float(np.hypot(*(b - a)))
        if d < 1e-6: continue
        u = (b - a) / d
        while s <= done + d: c = a + u * (s - done); out.append((c[0] - u[1] * off, c[1] + u[0] * off, deg(math.atan2(u[0], u[1])))); s += every
        done += d
    return out


def road(name, inside=None, cut=None):
    """A road of Ross's as [(x, z)], only what is within (x, z, r) if said."""
    r = next(q for q in roads()["roads"] if q["id"] == name); P = [(p[0], p[2]) for p in r["pts"]]
    return [p for p in P if not inside or math.hypot(p[0] - inside[0], p[1] - inside[1]) < inside[2]]


def lamps(L, pts, every, off, lamp, start=0., both=True, face=True):
    for k, (x, z, a) in enumerate(along(pts, every, 0, start)):
        for s in ((-1, 1) if both == 2 else (1 if k % 2 else -1,)):
            X, Z = x - math.cos(rad(a)) * off * s, z + math.sin(rad(a)) * off * s
            if not wet(X, Z): L.put(lamp, X, Z, look(X, Z, x, z) if face else 0)


def goods(L, x, z, n=5, r=1.6, ids=("props/barrel_a", "props/barrel_b", "props/crate_a", "props/crate_b", "props/sack_a", "props/basket_a")):
    """A small heap of barrels, crates and sacks that touch each other almost."""
    for k in range(n): a = 2.4 * k + L.g.random(); d = r * (k / max(1, n)) ** .6; L.put(ids[L.g.integers(len(ids))], x + math.cos(a) * d, z + math.sin(a) * d, L.g.random() * 360, s=.9 + .2 * L.g.random())


def beds(L, x, z, n, yaw=0, ids=("nature/crownlands/flowerbed_a", "nature/crownlands/flowerbed_b"), gap=1.9, s=1.):
    f = L.frame(x, z, yaw)
    for k in range(n): f.put(ids[k % len(ids)], (k - (n - 1) / 2) * gap, 0, L.g.random() * 360, s=s)


def yard(L, x, z, yaw, dummies=3):
    """Where one learns to fight: dummies in a row, a target, a rack."""
    f = L.frame(x, z, yaw)
    for k in range(dummies): f.put("props/dummy_a", (k - (dummies - 1) / 2) * 2.6, -4, 0)
    f.put("props/target_a", (dummies + 1) * 1.3, -4.4, -12); f.put("props/weapon_rack_a", -(dummies + 1) * 1.3 - .6, -1.5, 90); f.put("props/armour_stand_a", -(dummies + 1) * 1.3 - .6, .6, 90)
    return f
