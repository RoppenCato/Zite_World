"""The Dawn Stair (Robin's additions, 6; docs/additions.md): steps up Ross's way round the mesa, rails here and there, bowls of light, shrines to get one's breath at, and the top. Read lay.py first. Owner: Chuck.      python tools/places/dawn_lay.py
All of it follows the way "dawn_stair" in Ross's roads.json and the height of the land: if he moves the mesa it only has to be run again. The top: his level round of 25 m."""
from bits import *

G = "ruins/goldsands/dawn_"; MX, MZ = 828.0, -384.0; EAST = 6.5      # the great one stands so far east of the middle: its foot is seen from the road, and round the middle there is room


def main():
    L = Lay("dawn_stair", MX, MZ, 64, seed=60, roads_=False); P = np.array([(p[0], p[2]) for p in next(q for q in roads()["roads"] if q["id"] == "dawn_stair")["pts"]]); L.way(P, 2.2); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = np.arange(0, d[-1], .1); X, Z = np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])
    for _ in range(3): X[8:-8] = np.convolve(X, np.ones(17) / 17, "valid"); Z[8:-8] = np.convolve(Z, np.ones(17) / 17, "valid")      # a point each 3 m: rounded
    Y = np.array([high(x, z) for x, z in zip(X, Z)]); dx, dz = np.gradient(X), np.gradient(Z); n = np.hypot(dx, dz); dx, dz = dx / n, dz / n; r = np.hypot(X - MX, Z - MZ); foot = int(np.argmax((r < 49.5) & (Y > Y[r < 49.5].min() + .5))); way = lambda i: deg(math.atan2(dx[i], dz[i]))      # yaw of who walks up
    out = lambda i, o: (X[i] + dz[i] * -o * SIDE, Z[i] + dx[i] * o * SIDE); SIDE = 1; SIDE = 1 if math.hypot(*(np.array(out(len(q) // 2, 3)) - (MX, MZ))) > r[len(q) // 2] else -1      # o metres outwards from the middle of the way
    slope = lambda i, w=15: (Y[min(len(Y) - 1, i + w)] - Y[max(0, i - w)]) / ((min(len(Y) - 1, i + w) - max(0, i - w)) * .1); end = len(q) - 1; top = high(MX, MZ)
    rests = []      # where the way is level for a piece
    for i in range(foot + 200, end - 60):
        if abs(slope(i, 30)) < .05: rests[-1].append(i) if rests and i - rests[-1][-1] < 20 else rests.append([i])
    rests = [k[len(k) // 2] for k in rests if len(k) > 15]; print("   the way: %d m from its foot, from %.1f to %.1f m; level at %s" % ((end - foot) * .1, Y[foot], Y[end], [round((k - foot) * .1) for k in rests]))
    # the steps: one for each 15 cm it has risen, so that they lie close where it is steep and none lies where it is level; here and there the sand has taken a few
    # Each leans with the ground across the way and lies so high that nothing of its top is in the sand (Roland, GD); where that would lift it far, by the rock or an edge, it moves aside or is a smaller one.
    LX, LZ, LY = MX - 12.9, MZ + .7, top + .075; row = []; u = np.array([-1.8, -1.2, -.6, 0, .6, 1.2, 1.8])
    def lie(i, o, s): a = u * s + o; g = np.array([[high(X[i] + dz[i] * c + dx[i] * b, Z[i] - dx[i] * c + dz[i] * b) for c in a] for b in (-.33 * s, .33 * s)]); low = g.min(0); g = g.max(0); q = float(np.clip(np.polyfit(a - o, g, 1)[0], -.12, .12)); e = g - q * (a - o); return float(e.max()) + .03, q, X[i] + dz[i] * o, Z[i] - dx[i] * o, float(e.max() - (low - q * (a - o)).min())
    last = Y[foot] - .15; k = 0; gone = [(.13, 5), (.31, 4), (.47, 6), (.66, 3), (.83, 4)]
    for i in range(foot, end + 1):
        if Y[i] < last + .15: continue
        last = max(last + .15, Y[i] - .15); k += 1; f = (i - foot) / (end - foot)
        if any(abs(f - a) * (end - foot) * .1 < w / 2 for a, w in gone) or min(abs(i - e) for e in rests) < 38 or abs(X[i] - LX) < 3.2 and Z[i] < LZ + 2.4 + 4 * .74 + .4: continue
        t = [(*lie(i, o, s), s) for s in (1, .86, .74) for o in (0, .25, -.25, .5, -.5, .75, -.75)]; h, q, x, z, _, s = min(t, key=lambda v: max(0, v[0] - high(v[2], v[3]) - .13) * 9 + max(0, v[4] - .37 * v[5]) * 12 + (1 - v[5]) + math.hypot(v[2] - X[i], v[3] - Z[i]) * .3); row.append([k, x, z, deg(math.atan2(dz[i], -dx[i])) + 1.6 * math.sin(k * 2.1), h, q, s, False])
    for n_ in range(4):      # the last four stand close, lead whole onto the landing and carry him
        z = LZ + 2.4 + .36 + .74 * n_; i = foot + int(np.argmin(np.hypot(X[foot:] - LX + 1.4, Z[foot:] - z))); g = max(high(X[i] + c, z + b) for c in u for b in (-.33, 0, .33))
        row.append([(0, 2, 0, 0)[n_], X[i], z, -90, max(LY - .145 * (n_ + 1), g + .02), 0, 1, True])
    for k, x, z, a, h, q, s, on in row: L.put(G + "step_" + "aababaacab"[(k * 7) % 10], x, z, a, Y=h, s=s, clear=False, **({"lean": round(q, 3)} if abs(q) > .004 else {}), **({} if on else {"solid": "no"}))
    done = len(row); off = [h - high(x, z) for _, x, z, _, h, _, _, _ in row]; print("   steps: their middle over the ground %.2f, at the most %.2f; smaller ones %d" % (np.median(off), max(off), sum(b[6] < 1 for b in row)))
    L.put(G + "landing", LX, LZ, 0, Y=LY); L.paved = [(round(LX - 1.7 + 1.4 * i, 2), round(LZ - 1.9 + 1.27 * j, 2), 2.) for i in range(4) for j in range(4)]
    # shrines: at the level places and once between them, their backs to the rock; before each a rail and the view
    bays = sorted(rests + [foot + int(.25 * (end - foot)), (rests[0] + rests[1]) // 2 if len(rests) > 1 else foot + int(.7 * (end - foot))])
    for k, i in enumerate(bays):
        o = -2.35      # as far in as the ledge is level: where it is wide the shrine stands against the rock and one has room before it
        while o > -8 and all(abs(high(*out(i + w, o - 1.3)) - Y[i + w]) < .6 for w in (-22, 0, 22)): o -= .2
        x, z = out(i, o); L.put(G + "shrine", x, z, look(x, z, *out(i, 4)), Y=min(high(*out(i, o + 1.15)), high(*out(i, o)) + .1) + (.02 if i in rests else .12)); L.spot("rest_%d" % (k + 1), *out(i, o + 1.95), look(*out(i, 0), *out(i, 4))); L.put("props/pot_" + "abc"[k % 3], *out(i - 27, o - .1), 40, clear=False)
    # rails on the outer edge: at the shrines, on the last round where it is highest, and pieces of it elsewhere
    rail = {j for i in bays for j in range(i - 60, i + 61)} | set(range(end - 330, end - 45)) | {j for a, w in ((.06, 9), (.19, 12), (.40, 15), (.60, 9), (.77, 12)) for j in range(foot + int(a * (end - foot)), foot + int(a * (end - foot)) + w * 10)}; i = foot; rails = 0
    while i < end - 30:
        if i in rail and i + 30 < end:
            (x0, z0), (x1, z1) = out(i, 2.75), out(i + 30, 2.75); w = math.hypot(x1 - x0, z1 - z0); y0, y1 = high(x0, z0), high(x1, z1); L.put(G + "rail", (x0 + x1) / 2, (z0 + z1) / 2, deg(math.atan2(x1 - x0, z1 - z0)), Y=(y0 + y1) / 2 - .06, s=round(w / 3.0, 3), lean=round((y1 - y0) / w, 3)); rails += 1; i += 30
        else: i += 5
    # bowls of light between them, every 26 m, a little further out than the rails' line leaves the way: by night they draw the way round the mountain
    lit = 0
    for i in range(foot + 60, end - 40, 260):
        j = min(range(i - 60, i + 61, 5), key=lambda c: (min(abs(c - b) for b in bays) < 45, c in rail or c + 15 in rail or c - 15 in rail, abs(c - i))); o = 2.7 if j not in rail else -2.7; L.put(G + "lamp", *out(j, o), 0, Y=high(*out(j, o)) - .05); lit += 1
    # the foot: the gate stands across the way a little before the first step; the sign at the road is set by ways.py
    g = max(0, foot - 125); L.put(G + "gate", X[g], Z[g], way(g) + 180); [L.put(G + "lamp", *out(foot - 25, o), 0) for o in (-2.9, 2.9)]; L.spot("foot", X[foot - 30], Z[foot - 30], way(foot - 30) + 180)
    # the top
    L.put(G + "floor", MX, MZ, 0, Y=top + .05, clear=False); L.put(G + "great", MX + EAST, MZ, 270, Y=top + .03); L.spot("great", MX + EAST - 4.2, MZ, 90); L.spot("top", MX - 9.6, MZ + 2.6, 90)
    for m, a in (("fire", 90), ("thunder", 205), ("frost", 270)):      # each turns its sign halfway from the middle to him who comes up, the bolt, which is nearest to him, further; one reads them from the gate (mine)
        x, z = polar(MX, MZ, 7.5, a); b = look(x, z, MX, MZ); w = b + ((look(x, z, LX, LZ) - b + 180) % 360 - 180) * (.68 if m == "thunder" else .5); L.put(G + m, x, z, w, Y=top + .03); w = b if m != "thunder" else w; q = (x + 2.3 * math.sin(rad(w)), z + 2.3 * math.cos(rad(w))); L.spot(m, *q, look(*q, x, z))
    for a in (141.5, 218.5): L.put(G + "needle", *polar(MX, MZ, 11.2, a), look(*polar(MX, MZ, 11.2, a), MX, MZ), Y=top - .02)      # the gate of the top, and what one sees of it from the road
    c = 11.75; n_ = 24
    for k in range(n_):      # a rail in the north and in the south; the west is where one comes, before the sunrise stands nothing
        a = (k + .5) * 360 / n_; e = min(a, 360 - a)
        if e < 41 or e > 142: continue
        (x0, z0), (x1, z1) = polar(MX, MZ, c, a - 180 / n_), polar(MX, MZ, c, a + 180 / n_); L.put(G + "rail", (x0 + x1) / 2, (z0 + z1) / 2, deg(math.atan2(x1 - x0, z1 - z0)), Y=top - .02, s=round(math.hypot(x1 - x0, z1 - z0) / 3, 3)); rails += 1
    print("   %d steps, %d pieces of rail, %d bowls, %d shrines" % (done, rails, lit + 2, len(bays)))
    L.home = (X[foot - 60], Z[foot - 60]); return L.done(cell=.25)


if __name__ == "__main__": main()
