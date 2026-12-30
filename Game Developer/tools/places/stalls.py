"""The stalls of the tailor and the scribe in the nine towns from Millbrook on (Robin's additions, 2). Owner: Chuck.
stalls(L, tailor=(x, z, yaw), scribe=(x, z, yaw)) sets them last of all, when everything else stands: nothing in the town moves for them, only what was strewn and lies under them goes.
    python tools/places/stalls.py [hub ...]      seeks room for them in the layouts as they are and tells the best places"""
from lay import *

TAILOR = [("props/loom_a", -.75, -.42, 12, {}), ("props/cloth_rolls", 1.0, -.85, -8, {}), ("props/sign_tailor", -1.15, 1.30, 0, dict(y=2.36, clear=False, solid="no"))]
SCRIBE = [("props/scribe_desk", 0, .50, 0, {}), ("props/scroll_rack", -.80, -.92, 6, {}), ("props/sign_scribe", -1.15, 1.30, 0, dict(y=2.36, clear=False, solid="no"))]
STANDS = {"tailor": (.95, .55), "scribe": (.10, -.32)}      # the tailor beside the loom, the scribe behind the desk
OWN = ("/booth", "loom_a", "cloth_rolls", "scribe_desk", "scroll_rack", "sign_tailor", "sign_scribe")      # a new search does not see what an old one has set
OUT = {"millbrook": [(240, 1052), (182, 1126), (280, 1078)]}      # where one goes straight across the fields from a town: the Humming Meadow
WIDE, DEEP = 1.95, 1.45      # half of what must be free of others
SOFT = ("flower", "bush", "daisy", "buttercup", "clover", "fern", "grass", "rock", "tuft", "heath", "moss", "poppy", "mushroom_s", "glowcap_a", "reeds", "cattail", "papyrus", "nightrose", "lily", "snowdrop", "thrift", "shell", "crystal_a", "root", "iceshard_a", "seagrass", "moonflower", "rosebush")


def stalls(L, tailor=None, scribe=None, Y=None):
    for name, at, parts in (("tailor", tailor, TAILOR), ("scribe", scribe, SCRIBE)):
        if not at: continue
        f = L.frame(*at, Y=Y); n = len(L.things); inside = lambda t: abs((t["x"] - f.x) * f.c - (t["z"] - f.z) * f.s) < WIDE and abs((t["x"] - f.x) * f.s + (t["z"] - f.z) * f.c) < DEEP + .1
        L.things = [t for t in L.things if not (inside(t) and any(w in t["m"].split("/")[-1] for w in SOFT) and "lamp" not in t["m"])]; went = n - len(L.things)
        f.put("town/%s/booth" % L.id, 0, 0, 0); [f.put(m, x, z, a, **o) for m, x, z, a, o in parts]; f.spot(name, *STANDS[name], 0, behind=name == "scribe")
        if went: L.notes.append("   %s: %d small plants made room" % (name, went))


def loom(L):
    """Where a tailor has his house already (Lanternroot, Aurenhal): his loom and his cloths beside him, where there is room."""
    s = L.spots["tailor"]; f = Frame(L, s["x"], s["z"], deg(s["yaw"])); got = []
    for m, w, d in (("props/loom_a", .85, .55), ("props/cloth_rolls", .7, .4)):
        for x, z in ((1.7, -.1), (-1.7, -.1), (2.0, .5), (-2.0, .5), (2.6, 0), (-2.6, 0), (3.2, .3), (-3.2, .3), (3.9, .2), (-3.9, .2)):
            P = [f.at(x + u, z + v) for u in (-w, 0, w) for v in (-d, 0, d)]
            if not any(L.on(*p, .12) for p in P) and max(high(*p) for p in P) - min(high(*p) for p in P) < .2: f.put(m, x, z, -8 if x > 0 else 8); got.append(m); break
    if len(got) < 2: L.notes.append("!! no room for the tailor's %s" % ("cloths" if got else "loom"))


def seek(hub, near=9.5, far=36., n=12, cell=.25):
    """Where there is room: level, dry, nothing stands there but small plants, 5 m free before it, off the roads and the written ways, and he sees it from the waystone or the square. All on a raster of `cell` metres."""
    d = json.load(open(GAME + "/world/places/%s.json" % hub)); W_ = json.load(open(HERE + "/ways/%s.json" % hub))["ways"]; w = d["spots"]["waystone"]; mine = [q for q in STANDS if any("/booth" in t["m"] and math.hypot(t["x"] - d["spots"].get(q, w)["x"], t["z"] - d["spots"].get(q, w)["z"]) < 1.6 for t in d["things"])]; [(d["spots"].pop(q), W_.pop(q, None)) for q in mine]; d["things"] = [t for t in d["things"] if not any(q in t["m"] for q in OWN)]; L = Lay(hub, d["x"], d["z"], d["r"]); floor = w.get("y"); soft = lambda t: any(q in t["m"].split("/")[-1] for q in SOFT) and "lamp" not in t["m"]; deck = lambda t: any(q in t["m"] for q in ("/deck", "/walkway"))
    N_ = int((far + 12) / cell); ax = np.arange(-N_, N_ + 1) * cell; X, Z = np.meshgrid(w["x"] + ax, w["z"] + ax); full = np.zeros(X.shape, bool); wall = full.copy(); wood = full.copy(); way = full.copy(); up = np.vectorize(high)(X[::4, ::4], Z[::4, ::4]).repeat(4, 0).repeat(4, 1)[:X.shape[0], :X.shape[1]] if floor is None else np.zeros(X.shape)
    def fill(to, F, grow=0.):
        k = np.ones(X.shape, bool); t = Lay._turn(F)
        for (ax_, az), (bx, bz) in zip(F, F[1:] + F[:1]): k &= ((bx - ax_) * (Z - az) - (bz - az) * (X - ax_)) * t > -grow * math.hypot(bx - ax_, bz - az)
        to |= k
    def line(to, P, h):
        for a, b in zip(P, P[1:]):
            if min(math.hypot(a[0] - w["x"], a[1] - w["z"]), math.hypot(b[0] - w["x"], b[1] - w["z"])) > far + 30: continue
            dx, dz = b[0] - a[0], b[1] - a[1]; t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / max(1e-9, dx * dx + dz * dz), 0, 1); to |= np.hypot(a[0] + dx * t - X, a[1] + dz * t - Z) < h
    for t in d["things"]:
        if math.hypot(t["x"] - w["x"], t["z"] - w["z"]) > far + 26: continue
        if deck(t): fill(wood, L.foot(t), -.1); continue
        if soft(t) or L.base(t) + KIT[t["m"]]["box"][0][1] * t.get("s", 1) > (floor if floor is not None else high(t["x"], t["z"])) + 3.6 or (floor is not None and "lily" in t["m"]): continue
        fill(full, L.foot(t))
        if t.get("solid") != "no" and KIT[t["m"]]["solids"]: fill(wall, L.foot(t))
    for q in trunks(w["x"], w["z"], far + 8): full |= np.hypot(X - q[1], Z - q[2]) < q[4] + .3; wall |= np.hypot(X - q[1], Z - q[2]) < q[4]
    for P, h in L.ways: line(way, P, h + .3)
    for v in W_.values():
        if v: line(way, [(q[0], q[1]) for q in v], .9)
    for s_, q in d["spots"].items():
        if s_ == "waystone": full |= np.hypot(X - q["x"], Z - q["z"]) < 3.6; continue
        full |= np.hypot(X - q["x"], Z - q["z"]) < 1.6; wall |= np.hypot(X - q["x"], Z - q["z"]) < 1.0; f = Frame(L, q["x"], q["z"], deg(q["yaw"])); fill(way, [f.at(-1.5, 0), f.at(1.5, 0), f.at(1.5, 5), f.at(-1.5, 5)])
    x_, z_ = d["x"], d["z"] + 9; full |= (np.abs(X - x_) < 3.4) & (Z > z_ - 24) & (Z < z_ + 13)      # where he arrives, looking north over the square: nothing high there, the eye is behind him
    if floor is None: full |= np.vectorize(wet)(X[::4, ::4], Z[::4, ::4]).repeat(4, 0).repeat(4, 1)[:X.shape[0], :X.shape[1]]
    else: full |= ~wood; wall |= ~wood
    U, V = np.meshgrid(np.arange(-WIDE, WIDE + .01, cell), np.arange(-DEEP, DEEP + .01, cell)); U2, V2 = np.meshgrid(np.arange(-1.3, 1.31, cell), np.arange(DEEP, 5.2, cell)); best = []; c0 = np.arange(-int(far), int(far) + 1); gx, gz = [q.ravel().astype(float) for q in np.meshgrid(c0, c0)]; r = np.hypot(gx, gz); k = (r > near) & (r < far); gx, gz, r = gx[k], gz[k], r[k]
    look_ = lambda M_, u, v, a: M_[np.rint((gz[:, None] - u.ravel() * math.sin(rad(a)) + v.ravel() * math.cos(rad(a))) / cell).astype(int) + N_, np.rint((gx[:, None] + u.ravel() * math.cos(rad(a)) + v.ravel() * math.sin(rad(a))) / cell).astype(int) + N_]
    P2 = np.array([(q[0], q[1]) for v in W_.values() if v for q in v]); sell = [(q["x"], q["z"]) for s_, q in d["spots"].items() if s_ in ("seller", "smith", "market", "smith_weapons", "apothecary")]
    folk = [(q["x"], q["z"]) for s_, q in d["spots"].items()]; ring = [(d["x"] + q * math.cos(b * .785), d["z"] + q * math.sin(b * .785)) for q in (8, 15) for b in range(8)]; S = np.array([(*p, *q) for i, p in enumerate(folk + ring) for q in folk[:len(folk)] if p != q and math.dist(p, q) < 75 and (i >= len(folk) or p < q)] + [(*p, *q) for p in folk + ring for q in OUT.get(hub, ())]); cx_, cz_ = (w["x"] + gx)[:, None], (w["z"] + gz)[:, None]; dx, dz = S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]; t = np.clip(((cx_ - S[:, 0]) * dx + (cz_ - S[:, 1]) * dz) / (dx * dx + dz * dz), 0, 1); cross = (np.hypot(S[:, 0] + t * dx - cx_, S[:, 1] + t * dz - cz_) < 2.1).sum(1)      # how many go straight through here to somebody (straight.py)
    for a in range(0, 360, 15):
        h = look_(up, U, V, a); h2 = look_(up, U2, V2, a); lv = h.max(1) - h.min(1); al = np.maximum(h.max(1), h2.max(1)) - np.minimum(h.min(1), h2.min(1)); ok = ~look_(full, U, V, a).any(1) & ~look_(way, U, V, a).any(1) & ~look_(wall, U2, V2, a).any(1) & (lv < .34) & (al < .8)
        for i in np.nonzero(ok)[0]:
            x, z = w["x"] + gx[i], w["z"] + gz[i]; fx, fz = x + math.sin(rad(a)) * 3, z + math.cos(rad(a)) * 3; to = np.hypot(P2[:, 0] - fx, P2[:, 1] - fz).min(); turn = min(abs((a - look(x, z, *c) + 180) % 360 - 180) for c in ((w["x"], w["z"]), (d["x"], d["z"]))); mates = min([math.hypot(p - x, q - z) for p, q in sell] or [30])
            best.append((r[i] * .35 + turn * .09 + max(0, to - 2) * 1.2 + mates * .25 + lv[i] * 8 + cross[i] * 1.0, round(x, 1), round(z, 1), a, round(r[i]), round(turn), round(to, 1), round(mates), round(lv[i], 2), int(cross[i])))
    best.sort(); out = []
    for q in best:
        if all(math.hypot(q[1] - p[1], q[2] - p[2]) > 5 for p in out): out.append(q)
        if len(out) >= n: break
    print("%s: %d places" % (hub, len(best))); [print("   (%g, %g, %d)   %d m from the stone, turned %d off it, %g m from a way, %d m from a seller, %g uneven, %d go through   %.1f" % (*q[1:], q[0])) for q in out]


if __name__ == "__main__": [seek(h) for h in sys.argv[1:] or "millbrook lanternroot anvilrest aurenhal saffra stiltmere emberhall gullsrest lastlight".split()]
