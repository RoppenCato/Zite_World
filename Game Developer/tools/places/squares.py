"""The middle of each hub, dressed: small groups of three to six things that tell something (a cart being unloaded, a game of chess left standing, a cat on the crates). Owner: Chuck.
Called by hubs1.py, hubs2.py and aurenhal.py after everything great stands and before anything is strewn:
    S = Square(L, look_from=(x, z))        keeps free: 4 m of every way, a round and 5 m before everybody who stands there (10 m for what is high: the eye behind the hero), the stone, and where he arrives
    S.tell("unload", dx, dz, yaw)          the group as near to that place (from the hub's middle) as there is room for; turned a little if that helps
    S.beds("town/.../lamp", tub)           flowers round the lamps of the square
    S.edges([small plants], n)             tufts where the paving ends
    S.wide()                               after it: can everybody still be reached on a way 4 m wide, who could before?"""
from lay import *

P = "props/"
GROUND2 = np.array(Image.open(LAND + "/ground2.png"))[..., 2].astype(float) if os.path.exists(LAND + "/ground2.png") else None


def crates(k=0): return [(P + "crate_a", 0, 0, 8, {}), (P + "crate_b", 1.05, .12, -14, {}), (P + "crate_a", .1, 0, 31, dict(y=.8, s=.8))]


# a group: [(model, x, z, yaw, {y, s ...})], its front to +z. y: standing on something.
STORIES = {
    # work
    "unload": [(P + "cart_a", 0, 0, 8, {}), (P + "crate_a", -1.75, .5, 12, {}), (P + "crate_a", -1.72, .46, 40, dict(y=.8, s=.82)), (P + "crate_b", -1.95, 1.55, -10, {}), (P + "sack_a", 1.55, 1.0, 20, {}), (P + "sack_a", 1.75, .25, 80, dict(s=.9)), (P + "cat_a", -1.95, 1.5, 200, dict(y=.62))],
    "crates_cat": [(P + "crate_a", 0, 0, 6, {}), (P + "crate_a", .98, .1, -8, {}), (P + "crate_b", .45, -.95, 20, {}), (P + "barrel_a", -.95, -.25, 0, {}), (P + "cat_b", .05, 0, 25, dict(y=.8)), (P + "basket_a", 1.0, 1.05, 0, {}), (P + "sack_a", -.85, .7, 40, dict(s=.9))],
    "miners": [("town/copperdig/rails", 0, 0, 90, {}), ("town/copperdig/minecart", .2, 0, 90, dict(y=.08)), ("town/copperdig/ore_pile_b", -2.9, .3, 30, dict(s=.75)), (P + "crate_b", 1.9, 1.4, 10, {}), (P + "crate_a", 2.3, -1.2, -14, {}), (P + "cat_b", 2.3, -1.2, 60, dict(y=.8))],
    "smithy_out": [(P + "table_a", 0, 0, 0, {}), (P + "weapon_rack_a", -1.9, -.6, 14, {}), (P + "armour_stand_a", 1.7, -.5, -18, {}), (P + "barrel_b", 1.5, .7, 0, {}), (P + "stool_a", -.4, 1.0, 0, {}), (P + "cups", -.55, .05, 20, dict(y=.82))],
    "nets": [("town/gullsrest/net_rack", 0, 0, 0, {}), (P + "fish_rack_a", 2.9, .5, -24, {}), (P + "barrel_b", -1.8, .3, 0, {}), (P + "fruit_crate_c", -1.5, 1.3, 12, {}), (P + "fruit_crate_c", -.5, 1.35, -6, {}), (P + "cat_a", .6, 1.3, -40, {}), (P + "basket_a", 1.4, 1.2, 0, {})],
    "boat_mended": [("town/gullsrest/boat_a", 0, 0, 78, {}), (P + "barrel_b", -1.6, 1.5, 0, {}), (P + "stool_a", .2, 1.6, 0, {}), (P + "crate_a", 1.6, 1.5, 14, {}), (P + "cauldron_a", -2.9, 1.3, 0, dict(s=.55))],
    "marsh_boat": [("town/stiltmere/boat", 0, 0, 84, {}), ("town/stiltmere/net_rack", -.2, -1.6, 0, {}), (P + "basket_a", 1.2, 1.3, 0, {}), (P + "fruit_crate_c", -1.0, 1.35, 8, {}), (P + "cat_c", .1, 1.35, 30, {})],
    # rest
    "chess": [(P + "chess_table", 0, 0, 20, {}), (P + "stool_a", 1.0, .05, 0, {}), (P + "stool_a", -1.0, .1, 0, {}), (P + "barrel_a", 1.5, -1.0, 0, {}), (P + "cups", 1.5, -1.0, 60, dict(y=.96, s=.85)), (P + "cat_c", -.5, 1.05, 160, {})],
    "table": [(P + "table_a", 0, 0, 0, {}), (P + "cups", .55, .05, 10, dict(y=.82)), (P + "cups", -.55, -.05, 190, dict(y=.82)), (P + "stool_a", -.5, 1.0, 0, {}), (P + "stool_a", .6, .95, 0, {}), (P + "stool_a", .3, -.95, 0, {}), (P + "basket_a", 1.5, .4, 0, {})],
    "brewer": [(P + "barrel_a", 0, 0, 0, {}), (P + "barrel_a", .86, 0, 40, {}), (P + "barrel_b", .43, 0, 0, dict(y=.96)), (P + "table_a", -1.9, .5, 8, {}), (P + "cups", -2.4, .45, 0, dict(y=.82)), (P + "cups", -1.4, .6, 120, dict(y=.82)), (P + "stool_a", -2.3, 1.5, 0, {}), (P + "stool_a", -1.4, 1.6, 0, {})],
    "reading": [(P + "bookshelf_a", 0, -.6, 0, {}), (P + "book_stand_a", 1.3, .1, -24, {}), (P + "rug_a", -.1, .75, 90, {}), (P + "stool_a", -1.2, .2, 0, {}), (P + "cat_b", -.1, .8, 20, dict(y=.06))],
    # trade
    "fruit": [(P + "fruit_crate_a", -.95, 0, 0, {}), (P + "fruit_crate_b", 0, .05, 0, {}), (P + "fruit_crate_a", .95, 0, 0, {}), (P + "crate_a", -.5, -.95, 6, {}), (P + "crate_b", .6, -.95, -8, {}), (P + "basket_a", 1.8, .1, 0, {}), (P + "sack_a", -1.85, -.1, 0, {}), (P + "cat_a", -.5, -.95, 10, dict(y=.8))],
    "rugs": [(P + "rug_a", 0, 0, 90, {}), (P + "rug_a", 1.75, .15, 96, {}), ("town/saffra/pots", -1.7, -.3, 20, {}), (P + "pot_a", .1, -.4, 0, dict(y=.05)), (P + "pot_b", .5, .3, 0, dict(y=.05, s=.8)), (P + "basket_a", 1.7, -.3, 0, dict(y=.05)), (P + "pot_c", 1.9, .55, 0, dict(y=.05, s=.7)), (P + "cat_c", 1.2, .5, 0, dict(y=.05))],
    "tea": [("town/saffra/cushions", 0, 0, 0, {}), ("town/saffra/pots", 2.3, -.6, 40, {}), (P + "flower_tub_a", -2.3, -.7, 0, {}), (P + "cat_c", 1.7, .9, 20, {})],
    "spices": [("town/saffra/stall_a", 0, 0, 0, {}), ("town/saffra/pots", 2.4, .3, 0, {}), (P + "sack_a", -2.0, .5, 0, {}), (P + "sack_a", -2.2, -.2, 60, {}), (P + "fruit_crate_a", -1.1, 1.7, 0, {}), (P + "basket_a", 1.2, 1.7, 0, {})],
    # the snow's
    "snowfolk": [(P + "snowman_a", 0, 0, 6, {}), (P + "snowman_b", 1.15, .3, -14, {}), (P + "snow_lantern", -1.2, .55, 0, {}), (P + "snow_lantern", 2.1, .9, 0, dict(s=.8)), ("town/emberhall/sled", -2.6, -.3, 70, {})],
    "sleds": [("town/emberhall/sled", 0, 0, 12, {}), ("town/emberhall/fur_rack", -2.2, -.3, 24, {}), (P + "sack_a", 1.4, .6, 0, {}), (P + "sack_a", 1.5, -.2, 50, dict(s=.9)), (P + "crate_b", 1.5, -1.2, 0, {}), (P + "cat_b", 1.42, -1.2, 40, dict(y=.62))],
    "broth": [(P + "cauldron_a", 0, 0, 0, dict(s=.9)), (P + "table_a", 1.9, .1, -8, {}), (P + "cups", 2.4, .0, 0, dict(y=.82)), (P + "cups", 1.3, .15, 90, dict(y=.82)), (P + "stool_a", 1.5, 1.1, 0, {}), (P + "stool_a", 2.4, 1.05, 0, {}), (P + "woodpile_a", -1.5, -.8, 24, dict(s=.8))],
    # the watch's
    "vigil": [("town/copperdig/candles_a", 0, 0, 0, {}), ("nature/evernight/shard_a", 0, -1.2, 20, dict(s=.8)), (P + "rug_a", 0, 1.0, 0, {}), ("town/copperdig/candles_a", 1.3, -.6, 80, dict(s=.8)), ("town/copperdig/candles_a", -1.3, -.5, 200, dict(s=.8)), (P + "flower_tub_c", -2.1, .2, 0, {})],
    "map": [(P + "table_a", 0, 0, 0, {}), (P + "book_stand_a", 1.5, .2, -20, {}), (P + "stool_a", -.4, 1.0, 0, {}), (P + "banner_a", -1.8, -.6, 0, {}), (P + "crate_a", 1.6, -.9, 10, {}), (P + "cups", -.55, 0, 0, dict(y=.82)), (P + "cat_b", 1.6, -.9, 90, dict(y=.8))],
    "arms": [(P + "weapon_rack_a", 0, 0, 0, {}), (P + "armour_stand_a", 1.7, .1, -12, {}), (P + "barrel_b", -1.6, .1, 0, {}), (P + "crate_a", -1.5, 1.05, 12, {}), (P + "stool_a", .5, 1.1, 0, {})],
    # the great fire of the last camp: seats all round it, the night's supper on it
    "watchfire": [("town/lastlight/brazier", 0, 0, 0, dict(s=1.25)), ("town/hearthglade/log_bench", 2.7, 0, -90, {}), ("town/hearthglade/log_bench", -2.7, 0, 90, {}), ("town/hearthglade/log_bench", 0, -2.7, 0, {}), (P + "woodpile_a", -2.6, -2.5, 40, dict(s=.8)), (P + "cat_a", 2.75, .5, -70, dict(y=.46))],
    "shards": [("town/lastlight/shard", 0, 0, 0, dict(s=.42)), ("town/copperdig/candles_a", 1.25, .5, 0, dict(s=.8)), ("town/copperdig/candles_a", -1.2, .6, 120, dict(s=.8)), ("nature/evernight/nightrose_a", .5, 1.3, 0, {}), ("nature/evernight/nightrose_a", -.6, 1.4, 80, dict(s=.8))],
    "tent_out": [("town/lastlight/tent_a", 0, 0, 0, dict(s=.62)), (P + "crate_a", 2.4, 1.0, 10, {}), (P + "sack_a", -2.3, 1.2, 0, {}), (P + "rug_a", 0, 3.0, 90, {}), (P + "cat_c", .5, 3.0, 30, dict(y=.05))],
    "warm": [("town/lastlight/brazier", 0, 0, 0, dict(s=.8)), ("town/hearthglade/log_bench", 0, 2.0, 180, {}), ("town/hearthglade/log_bench", 2.0, -.2, -90, {}), (P + "sack_a", -1.8, .3, 0, {}), (P + "cat_b", .35, 2.0, 20, dict(y=.46))],
    # the city's
    "seat": [("town/aurenhal/bench", 0, 0, 0, {}), ("town/aurenhal/flower_urn", -1.75, 0, 0, {}), ("town/aurenhal/flower_urn", 1.75, 0, 0, {})],
    "seat_cat": [("town/aurenhal/bench", 0, 0, 0, {}), ("town/aurenhal/flower_urn", -1.75, 0, 0, {}), (P + "flower_tub_b", 1.75, 0, 0, {}), (P + "cat_c", .55, .05, 10, dict(y=.6))],
    "city_stall": [("town/aurenhal/stall_a", 0, 0, 0, {}), (P + "fruit_crate_a", 2.2, .9, -10, {}), (P + "fruit_crate_b", -2.2, .9, 10, {}), (P + "flower_tub_b", 2.3, -.4, 0, {}), (P + "basket_a", -2.2, -.2, 0, {})],
    "city_flowers": [("town/aurenhal/stall_c", 0, 0, 0, {}), (P + "flower_tub_a", 2.2, .9, 0, {}), (P + "flower_tub_b", -2.2, .9, 0, {}), (P + "flower_tub_c", 2.3, -.2, 0, dict(s=.85)), ("town/aurenhal/flower_urn", -2.3, -.3, 0, {})],
    "city_books": [("town/aurenhal/stall_b", 0, 0, 0, {}), (P + "book_stand_a", 2.2, .6, -20, {}), (P + "bookshelf_a", -2.4, -.1, 20, {}), (P + "stool_a", -1.6, 1.4, 0, {}), (P + "cat_b", 2.2, -.4, 0, {})],
    "city_chess": [(P + "chess_table", 0, 0, 45, {}), (P + "stool_a", .75, .7, 0, {}), (P + "stool_a", -.75, -.7, 0, {}), ("town/aurenhal/bench", 0, -2.0, 0, {}), (P + "flower_tub_b", 1.9, -1.9, 0, {}), (P + "flower_tub_a", -1.9, -1.9, 0, {})],
    "banners": [("town/aurenhal/banner", 0, 0, 0, dict(s=.8)), (P + "flower_tub_a", -1.1, .25, 0, {}), (P + "flower_tub_b", 1.1, .25, 0, {})],
    "tubs": [(P + "flower_tub_a", 0, 0, 0, {}), (P + "flower_tub_b", 1.0, .25, 0, dict(s=.85)), (P + "flower_tub_a", .55, .95, 40, dict(s=.7))],
    "moontubs": [(P + "flower_tub_c", 0, 0, 0, {}), (P + "flower_tub_c", 1.0, .25, 0, dict(s=.85)), (P + "flower_tub_c", .55, .95, 40, dict(s=.7))]}
HIGH = 1.35      # what is higher than this must not stand between him and his eye


class Square:
    def __init__(self, L, Y=None, eye=None, half=2.0):
        """Y: a floor of its own over the ground (decks). eye: (x, z, yaw) where he arrives; else 9 m south of the middle, looking north."""
        if not eye:      # lamps beside the way stand aside of the eye of him who has come
            for t in L.things:
                dx, dz = t["x"] - L.cx, t["z"] - L.cz - 9
                if (t["m"].endswith("/lamp") or "mushroom_lamp" in t["m"]) and abs(dx) < 6.0 and .3 < dz < 10: t["x"] = round(L.cx + math.copysign(6.6, dx), 2)
        self.L, self.Y = L, Y; self.low = []; self.high = []; self.told = []; self.first = len(L.things)
        for P_, h in L.ways:
            if h < 2.7: [self.low.append((*a, *b, max(half, h * .9))) for a, b in zip(P_, P_[1:])]
        for n, s in L.spots.items():
            x, z, a = s["x"], s["z"], s["yaw"]; d = (math.sin(a), math.cos(a))
            if n == "waystone": self.low.append((x, z, x, z, 4.6)); self.high.append((x, z, x + (L.cx - x) * .5, z + (L.cz - z) * .5, 5.0)); self.low.append((x, z, L.cx, L.cz, 2.0)); continue
            self.low.append((x, z, x + d[0] * 5, z + d[1] * 5, 2.0)); self.high.append((x, z, x + d[0] * 11, z + d[1] * 11, 2.2)); self.low.append((x, z, x, z, 2.5))
        x, z, a = eye or (L.cx, L.cz + 9, 180); d = (math.sin(rad(a)), math.cos(rad(a))); self.low.append((x, z, x + d[0] * 6, z + d[1] * 6, 2.2)); self.low.append((x, z, x - d[0] * 3, z - d[1] * 3, 1.6)); self.high.append((x + d[0] * 9, z + d[1] * 9, x - d[0] * 11, z - d[1] * 11, 2.4)); self.at = (x, z, a)
        self.before = self._wide() if Y is None else None

    @staticmethod
    def _off(x, z, c):
        dx, dz = c[2] - c[0], c[3] - c[1]; t = max(0, min(1, ((x - c[0]) * dx + (z - c[1]) * dz) / max(1e-9, dx * dx + dz * dz))); return math.hypot(c[0] + dx * t - x, c[1] + dz * t - z) - c[4]

    def _fits(self, parts, x, z, yaw):
        L = self.L; a = rad(yaw); c, n = math.cos(a), math.sin(a); ys = []
        for m, px, pz, py, o in parts:
            X, Z = x + px * c + pz * n, z - px * n + pz * c
            if o.get("y"): continue
            t = {"m": m, "x": X, "z": Z, "yaw": rad(yaw + py), "s": o.get("s", 1)}; b = KIT[m]["box"]; r = min(b[1][0] - b[0][0], b[1][2] - b[0][2]) / 2 * t["s"]; F = L.foot(t); tall = (b[1][1] * t["s"]) > HIGH
            pts = F + [((F[i][0] + F[(i + 1) % 4][0]) / 2, (F[i][1] + F[(i + 1) % 4][1]) / 2) for i in range(4)] + [(X, Z)]
            if any(self._off(q[0], q[1], w) < 0 for q in pts for w in self.low) or (tall and any(self._off(q[0], q[1], w) < 0 for q in pts for w in self.high)): return False
            if any(self._on(q[0], q[1], .55) for q in pts): return False
            if self.Y is None:
                if any(wet(*q) for q in pts): return False
                ys += [high(*q) for q in pts]
            elif not all(self.floor(*q) for q in pts): return False
        return not ys or max(ys) - min(ys) < .45

    floor = staticmethod(lambda x, z: True)

    def _on(self, x, z, r):
        """What stands there? Upon boards the boards themselves do not count."""
        if self.Y is None: return self.L.on(x, z, r)
        for t in self.L.things:
            if abs(t["x"] - x) > 7 or abs(t["z"] - z) > 7 or any(w in t["m"] for w in ("/deck", "/walkway", "lily", "/plaza", "terrace_walk")) or t.get("Y", 9) + KIT[t["m"]]["box"][1][1] * t.get("s", 1) < self.Y + .3: continue
            F = self.L.foot(t, r); s = [(b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]) for a, b in zip(F, F[1:] + F[:1])]
            if all(q >= 0 for q in s) or all(q <= 0 for q in s): return True
        return False

    def tell(self, name, dx, dz, yaw=None, within=7., parts=None, turns=(0, 15, -15, 35, -35, 60, -60, 90, -90)):
        """yaw: None: its front to where he arrives."""
        L = self.L; parts = parts or STORIES[name]; best = None; tried = 0
        for r in np.arange(0, within + .1, .5):
            for k in range(max(1, int(r * 5))):
                q = 2 * math.pi * k / max(1, int(r * 5)); x, z = L.cx + dx + r * math.cos(q), L.cz + dz + r * math.sin(q); w = look(x, z, self.at[0], self.at[1]) if yaw is None else yaw
                for t in turns:
                    if not self._fits(parts, x, z, w + t): continue
                    f = self._set(parts, x, z, w + t); tried += 1
                    if self.before is None or not (self.before - self._wide()): best = (x, z, w + t); break
                    self._undo(len(parts))      # it would stand in somebody's 4 m
                    if tried > 8: break
                if best: break
            if best: break
        if not best: L.notes.append("   no room to tell '%s' at %d, %d" % (name, dx, dz)); return None
        self.told.append((name, round(best[0] - L.cx, 1), round(best[1] - L.cz, 1))); return f

    def _undo(self, n):
        L = self.L; del L.things[-n:]; k = self._n
        if k: del L.occ[-k:]
        if hasattr(L, "_sq"): del L._sq

    def _set(self, parts, *best):
        L = self.L; f = L.frame(*best); n0 = len(L.occ)
        for m, px, pz, py, o in parts:
            o = dict(o); y = o.pop("y", None); more = dict(clear=y is None, **o)
            if y is not None: more["solid"] = "no"
            if self.Y is not None: more["Y"] = self.Y + (y or 0)
            elif y is not None:      # what stands on something stands level with it
                X, Z = f.at(px, pz); below = min((q for q in parts if not q[4].get("y")), key=lambda q: math.hypot(q[1] - px, q[2] - pz)); more["Y"] = high(*f.at(below[1], below[2])) + y
            f.put(m, px, pz, py, **more)
        self._n = len(L.occ) - n0; return f

    def beds(self, lamp, tub, r=15, n=3, out=.78):
        """Flowers about the lamps of the square."""
        L = self.L; k = 0
        for t in [t for t in L.things if t["m"] == lamp and math.hypot(t["x"] - L.cx, t["z"] - L.cz) < r]:
            for a in range(n):
                q = t.get("yaw", 0) + math.pi + (a - (n - 1) / 2) * 1.15; x, z = t["x"] + math.sin(q) * out, t["z"] + math.cos(q) * out
                if any(self._off(x, z, w) < -.2 for w in self.low) or L.on(x, z, .02) and not math.hypot(x - t["x"], z - t["z"]) < 1.2: continue
                L.put(tub, x, z, a * 70, s=.62, **({"Y": self.Y} if self.Y is not None else {}), solid="no"); k += 1
        return k

    def edges(self, ids, n, r=26, s=(.7, 1.1), tries=60):
        """Small green where the paving thins out: in its joints, at its rim."""
        L = self.L; k = 0; g = np.random.default_rng(77)
        for _ in range(n * tries):
            if k >= n: break
            a, q = g.random() * 6.283, r * math.sqrt(g.random()); x, z = L.cx + q * math.cos(a), L.cz + q * math.sin(a); p = float(_at(GROUND2, x, z))
            if not 40 < p < 215 or wet(x, z) or L.on(x, z, .25) or any(self._off(x, z, w) < -1.0 for w in self.low if w[4] < 4): continue
            L.put(ids[k % len(ids)], x, z, g.random() * 360, s=round(s[0] + (s[1] - s[0]) * g.random(), 2), clear=False, solid="no"); k += 1
        return k

    def _wide(self, half=1.9, cell=.5):
        """Who can be reached from the start on a way 2 * half wide?"""
        L = self.L; R = min(L.r, 60); n = int(2 * R / cell) + 1; x0, z0 = L.cx - R, L.cz - R; X, Z = np.meshgrid(x0 + np.arange(n) * cell, z0 + np.arange(n) * cell); G = _at(H, X, Z); ok = _at(W, X, Z) < G + .6
        for q in L.solids():
            r = (q[4] if q[0] == "r" else math.hypot(q[4], q[5])) + half
            i0, i1 = max(0, int((q[1] - r - x0) / cell)), min(n, int((q[1] + r - x0) / cell) + 2); j0, j1 = max(0, int((q[2] - r - z0) / cell)), min(n, int((q[2] + r - z0) / cell) + 2)
            if i0 >= i1 or j0 >= j1: continue
            dx, dz = X[j0:j1, i0:i1] - q[1], Z[j0:j1, i0:i1] - q[2]
            if q[0] == "r": m = np.hypot(dx, dz) < q[4] + half
            else: c, s = math.cos(q[3]), math.sin(q[3]); u, v = np.abs(dx * c - dz * s) - q[4], np.abs(dx * s + dz * c) - q[5]; m = np.hypot(np.maximum(u, 0), np.maximum(v, 0)) < half
            g = G[j0:j1, i0:i1]; ok[j0:j1, i0:i1] &= ~(m & (q[7] > g + .4) & (q[6] < g + 1.9))
        seen = np.zeros_like(ok); hx, hz = L.home or (L.cx, L.cz); c = lambda x, z: (int(round((z - z0) / cell)), int(round((x - x0) / cell))); j, i = c(hx, hz); todo = []
        for a in range(-6, 7):
            for b in range(-6, 7):
                if ok[j + a, i + b]: seen[j + a, i + b] = True; todo.append((j + a, i + b))
        while todo:
            a, b = todo.pop()
            for p, q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= p < n and 0 <= q < n and ok[p, q] and not seen[p, q]: seen[p, q] = True; todo.append((p, q))
        out = set()
        for name, s in L.spots.items():
            x, z = s["x"] + math.sin(s["yaw"]) * 2.6, s["z"] + math.cos(s["yaw"]) * 2.6
            if abs(x - L.cx) > R - 3 or abs(z - L.cz) > R - 3: continue
            a, b = c(x, z); k = 5
            if seen[max(0, a - k):a + k + 1, max(0, b - k):b + k + 1].any(): out.add(name)
        return out

    def wide(self):
        now = self._wide() if self.before is not None else set(); lost = (self.before or set()) - now
        if lost: self.L.notes.append("!! no way of 4 m any more to " + ", ".join(sorted(lost)))
        self.L.notes.append("   the square tells: " + ", ".join("%s %g,%g" % t for t in self.told) + "; 4 m wide to %d of %d" % (len(now), len(self.L.spots))); return not lost


from lay import _at      # noqa
