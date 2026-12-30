"""The golems of the Crystal Hollow: hewn blocks that hang in the air, held together by light. What stone_golem and rare_lodestone share.
    golem(OUT, lode=False)      lode: Old Lodestone, blue iron with a great magnet on his head and everything of metal he ever met sticking to him
    apart(m, name, secs, bones, ...)   a death for anything of loose pieces: each bone's piece falls by its own weight, bounces once and lies"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *; from rig import *; from man import *; from many import where, reach_to; from aid import *
S_ = lambda u, a=0: math.sin(TAU * (u + a))
def slerp(A, B, k):
    M = A.T @ B; return A @ _pt(M, k)
def _pt(M, k): c = (np.trace(M) - 1) / 2; a = math.degrees(math.acos(float(np.clip(c, -1, 1)))); ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]); return np.eye(3) if a < 1e-3 or np.linalg.norm(ax) < 1e-6 else about(ax, a * k)
def apart(m, name, secs, start, lie, order=None, wait=.10, seed=3, spread=.55, also=None, flat=None):
    """start(p, s): the pose before (s seconds); lie: {bone: (delay seconds, (x, y) where it comes to lie or None: as it falls)}; pieces are measured by their corners; flat: {bone: which of its own axes lies upright in the end}"""
    P_ = np.concatenate([k.p for _, k, _ in m.parts]); W_ = np.concatenate([w for _, _, w in m.parts], 1); own = W_.argmax(0); n = int(round(secs * 30)) + 1; Q, T = np.zeros((n, len(m.order), 3, 3)), np.zeros((n, len(m.order), 3)); g = rng(seed); info = {}
    for b, (t0, xy) in lie.items():
        c = P_[own == m.ix(b)]
        if len(c) < 3: continue
        mid = (c.min(0) + c.max(0)) / 2; info[b] = (t0, xy, c, mid, g.uniform(-1, 1, 3))
    first = {}; ends = {}
    for f in range(n):
        s = f / 30; p = Pose(m); start(p, s); p.solve(); G0, P0 = where(m, p); G, P = dict(G0), dict(P0)
        for b, (t0, xy, c, mid, r3) in info.items():
            if s < t0: continue
            if b not in first: first[b] = (G0[b].copy(), P0[b].copy())
            A, H = first[b]; M0 = A @ (mid - m.head[b]) + H
            if b not in ends:      # it comes to lie on the side that is nearest to being down, a little turned
                D = A.T @ V(0, 0, -1); ax = (flat or {}).get(b, int(np.abs(D).argmax())); d = np.eye(3)[ax] * np.sign(D[ax]); E = rz(26 * r3[0]) @ least(A @ d, V(0, 0, -1)) @ A; low = ((c - mid) @ E.T)[:, 2].min(); q = V(*(xy if xy is not None else M0[:2] * (1 + spread * .4) + r3[:2] * spread * .35), -low); ends[b] = (E, q, math.sqrt(2 * max(.02, M0[2] - q[2]) / 9.8))
            E, q, tf = ends[b]; t = s - t0; k = min(1, t / max(tf, .12)); z = M0[2] - 4.9 * t * t if t < tf else q[2] + max(0, .16 * tf * math.sin(math.pi * (t - tf) / (.30 * tf + .08)) if t - tf < .30 * tf + .08 else 0); pos = V(*lerp(M0[:2], q[:2], min(1, k * .85 + .15 * ss(tf, tf + .25, t))), max(z, q[2])); R_ = slerp(A, E, float(k) ** 1.4); G[b] = R_; P[b] = pos - R_ @ (mid - m.head[b])
        for i, b in enumerate(m.order):
            par = m.bones[b][0]
            if par is None: Q[f, i] = G[b]; T[f, i] = P[b] - m.head[b]
            else:
                if b not in info and b not in ('Hips',): G[b] = G[par] @ p.R.get(b, np.eye(3)); P[b] = P[par] + G[par] @ (m.head[b] - m.head[par] + p.t.get(b, 0))      # what carries nothing goes with its parent
                Q[f, i] = G[par].T @ G[b]; T[f, i] = G[par].T @ (P[b] - P[par]) - (m.head[b] - m.head[par])
        if also: also(f / (n - 1), Q[f], T[f])
    m.clips[name] = (Q, T); print('  %-10s %.2f s (falls apart)' % (name, n / 30))
def block(w, d, h, seed, col, top=.92, bev=.16, moss=None, much=.5, cuts=(2, 2, 2), light=None, amt=.035):
    """a hewn stone: bevelled, a little askew, each face its own tone"""
    k = min(w, d, h); s = box((w, d, h), k * bev, col, cuts, top=top, belly=.02); s = wobble(s, k * amt, 1.6 / k, seed); s = crisp(s, 34); n = s.n; c = C(col); v = noise(np.round(n[:, 0] * 2) * 2.1 + seed * 1.7, np.round(n[:, 1] * 2) * 2.7, np.round(n[:, 2] * 2) * 3.3); dye(s, tone(c, .86, 1.15, -10), ss(.45, .75, v) * .7); dye(s, tone(c, 1.06, 1.1, 12), ss(.5, .25, v) * .6); dye(s, light or sunny(c, 1.0), ss(.4, .95, n[:, 2]) * .6)
    if moss: q = noise(s.p[:, 0] / k * 2.2 + seed, s.p[:, 1] / k * 2.2, 1.3 + seed); dye(s, moss, ss(.55, .8, n[:, 2] + (q - .5) * 1.1 + much - .5))
    return s
def spindle(a, b, r, col, seed=0, al=.16):
    """a crystal lying between two joints, sharp at both ends"""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); s = turn([(.001, 0), (r * .8, L * .22), (r, L * .50), (r * .7, L * .80), (.001, L)], 6, col, (1, .9)); s = subdivide(s.facet() if hasattr(s, 'facet') else crisp(s, 10), 0); s.normals(); fn = np.round(s.n * 5); v = noise(fn[:, 0] * 2.7 + seed, fn[:, 1] * 3.1, fn[:, 2] * 3.7); dye(s, 'white', ss(.45, .75, v) * .55); dye(s, tone(C(col), .8, 1.2, -12), ss(.5, .25, v) * .5); s.a[:] = al + .18 * (1 - v); return at(s, a, aim(b - a))
def golem(OUT, lode=False):
    ST, ST2, DK, CR, CR2, LT, MOS, BR, BK_ = ('#a99be0', '#c7b5ea', '#7a68c0', '#ff86dc', '#ffc4f4', '#efe2ff', '#58c49a', 'gold', '#8fd84f') if not lode else ('#5f82cc', '#86a8dc', '#3f58a8', '#5fd2ff', '#c8f4ff', '#d3e8ff', '#e0774a', 'copper', '#ffa060')
    m = Man(S=1.52, leg=.74, torso=1.16, arm=1.30, fore=1.36, shoulder=1.80, hip=1.62, neck=.42, head=1.15, thick=1.0, hand=1.9); J = m.J; HD = J['Head'] + V(0, -.12, -.02); sp2, sp1, B, HP = J['Spine2'], J['Spine1'], J['Spine'], J['Hips']; Z = lambda x, y, z: HD + V(x, y, z); parts = []; add = lambda s, b: parts.append((s, b))
    m.bone('jaw', 'Head', Z(0, -.06, .06), Z(0, -.30, -.05), .05); PC = V(.315, -.055, .055); m.pair('pec', 'Spine2', sp2 + PC, None); m.bone('back', 'Spine2', sp2 + V(0, .25, .05), None); m.bone('collar', 'Spine2', J['Neck'] + V(0, .0, -.05), None); m.bone('heart', 'Spine2', sp2 + V(0, -.14, .0), None); m.pair('rib', 'Spine1', sp1 + V(.20, -.02, -.02), None); m.bone('orbit', 'Spine', B + V(0, 0, .04), None)
    for i in range(5): a = i / 5 * TAU + .3; m.bone('o%d' % i, 'orbit', B + V(math.cos(a) * .27, math.sin(a) * .24, .04 + .05 * math.sin(a * 2)), None)
    # ---- the trunk: two great stones with the heart between them, a slab behind, a collar
    for x, s in ((1, 'L'), (-1, 'R')):
        c = sp2 + PC * [x, 1, 1]; add(at(block(.47, .50, .54, 3 + x, ST, 1.10, moss=MOS, much=.40), c, (6, 0, 9 * x)), 'pec' + s); add(at(block(.27, .32, .22, 8 + x, ST2, .95), sp1 + V(.20 * x, -.02, -.01), (0, 0, 10 * x)), 'rib' + s)
        for z in (.13, -.13): add(at(metal(box((.065, .035, .065), .012, BR), BR), c + V(.13 * x, -.265, z), (6, 0, 9 * x)), 'pec' + s)      # brass clamps of the dwarves who mended him
        ru = rune(6 if x > 0 else 3, .24, .15, CR2, .10); add(at(ru, c + V(-.02 * x, -.262, -.115), (6, 0, 9 * x)), 'pec' + s)
    add(at(block(.66, .20, .62, 14, DK, .92, moss=MOS, much=.5), sp2 + V(0, .26, .04)), 'back'); add(at(block(.40, .42, .15, 16, ST2, .9), J['Neck'] + V(0, .0, -.045)), 'collar')
    hrt = at(gem(.56, .135, 6, CR, tip=.40, base=.55, seed=4, a=.20), sp2 + V(0, -.16, -.25)); tip_ = at(gem(.20, .115, 6, CR, tip=.75, base=.98, seed=5, a=.24), sp2 + V(0, -.16, -.235), (180, 0, 0)); add(fuse([hrt, tip_]), 'heart')
    core = pipe([HP + V(0, 0, .02), B + V(0, 0, .04), sp1 + V(0, 0, .02), sp2 + V(0, -.04, -.18)], [.115, .062, .070, .13], 7, 9, CR2, ends=(None, None)); core.a[:] = .14; add(core, 'Spine')
    for i in range(5): a = i / 5 * TAU + .3; r_ = .105 - .012 * (i % 3); add(at(rock((r_ * 2, r_ * 1.7, r_ * 1.8), 60 + i, (ST, DK, ST2)[i % 3], 60, 7, .06, vox=.016), B + V(math.cos(a) * .27, math.sin(a) * .24, .04 + .05 * math.sin(a * 2)) - V(0, 0, r_ * .4)), 'o%d' % i)
    add(at(block(.60, .40, .27, 21, ST, 1.08), HP + V(0, 0, .0)), 'Hips'); add(at(block(.26, .10, .30, 22, ST2, 1.15), HP + V(0, -.23, -.06), (-6, 0, 0)), 'Hips'); add(at(rune(1 if not lode else 8, .16, .16, CR2, .10), HP + V(0, -.292, -.12), (-6, 0, 0)), 'Hips')
    # ---- the head: a carved dwarf's face, his plaited beard in stone
    add(at(block(.40, .38, .36, 25, ST2, .94, moss=MOS, much=.35), Z(0, .02, .20)), 'Head'); add(at(block(.46, .15, .095, 26, DK, .95, cuts=(4, 1, 1)), Z(0, -.185, .285), (8, 0, 0)), 'Head'); add(at(block(.105, .15, .17, 27, ST, .62), Z(0, -.225, .165), (-10, 0, 0)), 'Head'); [add(at(block(.10, .16, .12, 28 + x, ST2, .9), Z(.145 * x, -.150, .115), (0, 0, 14 * x)), 'Head') for x in (1, -1)]
    for x in (1, -1): e = box((.105, .030, .052), .012, '#fff2ff' if not lode else '#f0fdff'); dye(e, CR, ss(.02, .05, np.abs(e.p[:, 0])) * .8); e.a[:] = .03; add(at(e, Z(.095 * x, -.188, .212), (0, 9 * x, 8 * x)), 'Head')
    for x in (1, -1): add(lock([Z(.03 * x, -.265, .095), Z(.14 * x, -.275, .075), Z(.215 * x, -.225, .02), Z(.225 * x, -.215, -.055)], [.05, .075, .055, .015], [.05, .06, .045, .015], (0, -1, .2), LT, None, 5, .3, 5), 'Head')
    for i, (x, w, h, y) in enumerate(((0, .165, .38, -.215), (.135, .125, .27, -.19), (-.135, .125, .27, -.19))):
        s = block(w, .10, h, 33 + i, LT, 1.30, .2, cuts=(1, 1, 5), amt=.02); s = at(s, Z(x, y, .065 - h / 2), (6, 0, 10 * np.sign(x))); q = (HD[2] + .07 - s.p[:, 2]) / h; dye(s, ST, (np.sin(q * 22 + np.abs(s.p[:, 0] - x) * 40) > .2) * .55); add(s, 'jaw')
    add(at(metal(turn([(.066, -.028), (.076, -.02), (.076, .02), (.066, .028), (.0, .028)], 8, BR, (1, .75)), BR), Z(0, -.20, -.235)), 'jaw'); bd = metal(turn([(.236, -.030), (.250, -.022), (.250, .022), (.236, .030)], 4, BR, (1, .95)), BR); bd = at(bd, (0, 0, 0), (0, 0, 45)); bd = crisp(bd, 30); metal(bd, BR); add(at(bd, Z(0, .02, .335), k=1.10), 'Head')
    if not lode:
        for x, y, h, a, b_, c in ((0, .05, .36, 14, 0, CR), (.12, .06, .25, 10, 22, '#c79aff'), (-.13, .05, .28, 12, -20, CR), (.05, .15, .22, 34, 8, '#8fd0ff'), (-.07, .15, .20, 34, -10, '#c79aff')): add(at(gem(h, h * .20, 5, c, seed=int(h * 100), a=.32), Z(x, y, .335), (-a, b_, 0)), 'Head')
    else:      # the magnet: a horseshoe, red, its ends of bright steel
        t = np.linspace(-1.9, 1.9, 15); P = [Z(.235 * math.sin(a), .05, .60 - .235 * math.cos(a) + (0 if abs(a) < 1.5 else .0)) for a in t]; P = [Z(-.22, .05, .92)] + [Z(-.235, .05, .76)] + [q for q, a in zip(P, t) if abs(a) < 1.45] + [Z(.235, .05, .76)] + [Z(.22, .05, .92)]; mg = pipe(P, .088, 4, 22, '#e8413f', (1, 1), (0, 1, 0), 45, ends=('flat', 'flat')); mg = mg.facet(); mg.normals(); dye(mg, '#ff8a5a', ss(.3, .9, mg.n[:, 2]) * .5); mg.a[:] = 1; e = np.repeat(mg.p[:, 2].reshape(-1, 3).mean(1) - HD[2] > .79, 3); ms = copy(mg); metal(ms, 'silver'); mg.c[e] = ms.c[e]; add(mg, 'Head')
        for x in (1, -1): add(at(spindle((0, 0, 0), (.0, 0, .16), .022, CR2, 3, .05), Z(.225 * x, .05, .93), (0, -52 * x, 0)), 'Head')
    # ---- arms: shoulder stones like gateposts, forearms greater than his legs
    for s, x in (('Left', 1), ('Right', -1)):
        A, E, H = J[s + 'Arm'], J[s + 'ForeArm'], J[s + 'Hand']; k = m.S * m.big * .5; add(at(block(.48, .52, .46, 41 + x, ST, .88, moss=MOS, much=.62), A + V(.02 * x, .01, .09), (0, 6 * x, 0)), s + 'Shoulder'); add(at(block(.25, .27, .27, 44 + x, DK, 1.0), lerp(A, E, .60)), s + 'Arm')
        L = np.linalg.norm(H - E); fa = at(block(.38, .42, L * .86, 47 + x, ST2 if x > 0 else ST, 1.22, moss=None), lerp(E, H, .54), (0, 90 * x, 0)); add(fa, s + 'ForeArm'); g = turn([(.300, -.045), (.318, -.034), (.318, .034), (.300, .045)], 4, BR, (1.0, 1.06)); g = at(g, (0, 0, 0), (0, 0, 45)); g = crisp(g, 30); metal(g, BR); add(at(g, lerp(E, H, .80), (0, 90 * x, 0), .985), s + 'ForeArm'); add(at(rune(5 if x > 0 else 7, .20, .16, CR2, .10), lerp(E, H, .44) + V(-.02, -.232, -.10)), s + 'ForeArm')
        add(at(block(.24, .38, .30, 50 + x, ST2, .94), H + V(.17 * x, 0, -.02)), s + 'Hand'); [add(at(block(.13, .115, .26, 53 + i, ST, .9, cuts=(1, 1, 1)), H + V(.335 * x, .125 - .125 * i, -.095), (0, 10 * x, 0)), s + 'Hand') for i in range(3)]; add(at(block(.20, .12, .13, 57, DK, .9, cuts=(1, 1, 1)), H + V(.20 * x, -.215, -.12), (0, 24 * x, 20 * x)), s + 'Hand')
        add(spindle(lerp(A, E, .16), lerp(A, E, .56), .085, CR, 1), s + 'Arm'); add(spindle(lerp(A, E, .74), lerp(E, H, .20), .090, CR, 2), s + 'ForeArm'); add(spindle(lerp(E, H, .86), H + V(.10 * x, 0, -.01), .095, CR, 3), s + 'Hand')
        U, K, F_ = J[s + 'UpLeg'], J[s + 'Leg'], J[s + 'Foot']; add(at(block(.30, .32, .27, 61 + x, DK, .94), lerp(U, K, .60)), s + 'UpLeg'); add(spindle(U + V(0, 0, .07), lerp(U, K, .48), .080, CR, 4), s + 'UpLeg'); add(spindle(lerp(U, K, .80), lerp(K, F_, .26), .080, CR, 5), s + 'Leg')
        if x < 0 or lode: add(at(block(.37, .39, .36, 64 + x, ST, .84, moss=MOS, much=.2), lerp(K, F_, .60)), s + 'Leg')
        else:      # the dwarves had no stone left: a wine cask
            r_ = lambda t: .165 + .040 * math.sin(math.pi * t); ck = turn([(.0, -.19), (.150, -.19), *[(r_(t), -.19 + .38 * t) for t in (0, .12, .30, .5, .70, .88, 1)], (.150, .19), (.0, .175)], 14, '#d98f4e'); a = np.arctan2(ck.p[:, 1], ck.p[:, 0]); dye(ck, '#a8602e', (np.sin(a * 7) > .55) * .75); dye(ck, '#ffd08a', ss(.10, .17, ck.p[:, 2]) * .4); hp_ = [metal(turn([(r_(t), -.022), (r_(t) + .014, -.018), (r_(t) + .014, .018), (r_(t), .022)], 14, BR), BR) for t in (.17, .83)]; c = lerp(K, F_, .60); add(at(ck, c), s + 'Leg'); [add(at(h_, c + V(0, 0, -.19 + .38 * t)), s + 'Leg') for h_, t in zip(hp_, (.17, .83))]; add(at(metal(ball((0, 0, 0), .028, BR, 6, 4), BR), c + V(.05, -.205, .02)), s + 'Leg')
        add(at(block(.40, .56, .20, 67 + x, ST2, .88), V(F_[0] + .015 * x, F_[1] - .075, .102), (0, 0, 7 * x)), s + 'Foot'); add(spindle(lerp(K, F_, .84), V(F_[0], F_[1], .12), .08, CR, 6), s + 'Foot')
    if not lode: add(at(crystals(5, .40, .075, spread=.55, seed=9, sides=5, cols=(CR, '#c79aff', '#8fd0ff'), a=.34), J['LeftArm'] + V(.05, .06, .29), (-10, 16, 0)), 'LeftShoulder'); fl = petals(6, .060, .05, 'white', 30, 'yellow', None, .3, 1, .2, 3); add(at(fl, J['RightArm'] + V(-.10, -.10, .345), aim((-.2, -.4, 1))), 'RightShoulder')
    else: stuck(m, add, J, sp2, HP, Z, lerp)
    cost(parts, 8); m.one(parts, reach=.16, rays=14); m.marks['heart'] = ('heart', tuple(sp2 + V(0, -.16, 0)))
    # ================================================================ movements
    LO = ['pecL', 'pecR', 'back', 'collar', 'ribL', 'ribR', 'orbit']
    def float_(a=1.0, n=1, open_=0.0, spin=1.0, more=None):
        """the stones hang in the light: each rises and sinks in its own time; open_: how far they stand off from one another (0..1, or -1: drawn close), a number or f(u); spin: turns of the ring about his waist"""
        def f(u, p, s):
            o = open_(u) if callable(open_) else open_; q = lambda i: S_(u * n, i * .37) * a
            for i, (b, d) in enumerate((('pecL', (1, -.25, .25)), ('pecR', (-1, -.25, .25)), ('back', (0, 1, .2)), ('collar', (0, 0, 1)), ('ribL', (1, 0, -.4)), ('ribR', (-1, 0, -.4)))): p.move(b, *(V(*d) * .085 * o + V(0, 0, .010 * q(i))))
            for i, (b, d) in enumerate((('LeftShoulder', (1, 0, .3)), ('RightShoulder', (-1, 0, .3)), ('LeftForeArm', (1, 0, 0)), ('RightForeArm', (-1, 0, 0)), ('LeftHand', (1, 0, 0)), ('RightHand', (-1, 0, 0)))): p.move(b, *(V(*d) * .060 * max(o, -.35) + V(0, .006 * q(i + 3), .010 * q(i))))
            p.move('Head', 0, 0, .05 * o + .012 * q(5)); p.rot('orbit', 0, 360 * spin * u); [p.move('o%d' % i, *(unit(V(math.cos(i / 5 * TAU + .3), math.sin(i / 5 * TAU + .3), 0)) * (.10 * max(o, 0) - .10 * max(-o, 0)) + V(0, 0, .022 * S_(u * max(n, 2), i * .2)))) for i in range(5)]
            p.rot('heart', 0, 60 * S_(u * n) * .3); p.move('heart', 0, -.03 * o, .016 * S_(u * n * 2)); p.rot('jaw', 2 + 2 * S_(u * n)); more and more(u, p, s)
        return f
    m.nature = dict(crouch=.05, wide=.08, out=20, lean={'Spine1': 3, 'Spine2': 5, 'Neck': -3, 'Head': -3})
    def idle_(u, p, s): g = bump(u, .22, .32, .50); h = bump(u, .58, .68, .88); p.rot('Head', 5 * h, 32 * g - 26 * h, -5 * g); p.rot('Neck', 0, 8 * g - 6 * h); p.lift('LeftArm', 10 * h); p.rot('LeftHand', 0, 26 * h, 30 * h)      # he looks at his hand as if it were new
    m.lend('idle', 'idle', slow=.72, also=float_(1, 2, 0, 1, idle_)); m.lend('walk', 'walk', slow=1.75, less=.85, also=float_(1.6, 1, .15, 1, lambda u, p, s: p.rot('Hips', 0, 0, 4 * S_(u)))); m.lend('run', 'jog', slow=1.42, also=float_(2.4, 1, .35, 1, lambda u, p, s: p.rot('Hips', 0, 0, 4 * S_(u))))
    cl = lambda a, b, c, k=1.0: (lambda u: k * key(u, (0, 0), (a, 1), (b, 1), (c, -.45), (c + .12, .1), (1, 0)))      # apart, held, clapped together
    chained(m, 'attack', [('swing_1h_a', .0, .20, .62), ('swing_1h_a', .20, .33, .19), ('swing_1h_a', .33, .80, .98)], .08, also=float_(1, 1, cl(.26, .36, .46, .8), 1))
    chained(m, 'attack2', [('slam', .0, .24, .66), ('slam', .24, .43, .22), ('slam', .43, .60, .40), ('slam', .60, 1.0, .72)], .08, also=float_(1, 1, cl(.26, .36, .45), 1))
    m.lend('cast', 'channel_loop', slow=1.0, also=float_(1.5, 2, .7, 2, lambda u, p, s: p.rot('jaw', 8)))
    def fold(k):
        """arms before the heart, the head drawn in, every stone against the next"""
        def f(u, p, s):
            w = k(u); G, P = where(m, p); g = G['Spine2']
            for q, x in (('Left', 1), ('Right', -1)):
                a = {b: p.R.get(q + b, np.eye(3)).copy() for b in ('Arm', 'ForeArm', 'Hand')}; reach_to(m, p, [q + 'Arm', q + 'ForeArm'], P['Spine2'] + g @ V(-.10 * x, -.56, .02 - .16 * x), g @ V(x, .1, -.9), (G[q + 'Shoulder'], P[q + 'Shoulder']))
                for b in ('Arm', 'ForeArm'): p.R[q + b] = slerp(a[b], p.R[q + b], w)
            p.rot('Head', 24 * w); p.move('Head', 0, .02 * w, -.07 * w); p.rot('Spine2', 7 * w); p.rot('Spine1', 6 * w)
        return f
    sk = lambda u: float(ss(0, .16, u) * ss(1.0, .92, u))
    m.lend('skin', 'guard', cut=(0, 2.6), loop=False, less=.3, also=float_(.4, 1, lambda u: -1.0 * sk(u), 1, fold(sk)))
    chained(m, 'stomp', [('stomp', .0, .37, .56), ('stomp', .37, .53, .34), ('stomp', .53, .63, .13), ('stomp', .63, .93, .50), ('stomp', .93, 1.30, .60)], .08, also=float_(1, 1, cl(.24, .42, .49, 1.3), 1))
    if lode:      # the song that draws all to him: arms wide, the stones far apart, then all of it inward
        chained(m, 'lode', [('cast_big', .0, .23, .50), ('cast_big', .23, .23, .75), ('cast_big', .23, .46, .30), ('cast_big', .46, .69, .35), ('cast_big', .69, 1.60, .70)], .12, also=float_(3, 3, lambda u: 1.5 * key(u, (0, 0), (.20, 1), (.46, 1), (.60, -.5), (.75, .3), (1, 0)), 4, lambda u, p, s: p.rot('jaw', 16 * bump(u, .1, .3, .6))))
    m.lend('hit', 'flinch', slow=1.25, less=.55, also=float_(1, 1, lambda u: .9 * bump(u, 0, .22, .9), 1))
    def start(p, s): u = min(1, s / 2.6); m.stand(p, 'idle', 0, u, s, also=float_(1.5, 1, .9 * float(ss(0, .30, s)), .3), out=26); p.rot('Head', -14 * float(ss(0, .3, s)))
    lie = {'orbit': (9, None), **{'o%d' % i: (.12 + .04 * i, None) for i in range(5)}, 'Hips': (.42, (.0, .06)), 'Spine': (.36, (.34, .30)), 'ribL': (.34, None), 'ribR': (.38, None), 'pecL': (.46, (.52, -.22)), 'pecR': (.50, (-.50, -.16)), 'back': (.52, (.10, .72)), 'collar': (.56, (-.16, -.72)), 'heart': (.62, (.06, -.92)), 'Head': (.66, (.0, -.30)), **{s + b: (t + .05 * (s == 'Right'), None) for s in ('Left', 'Right') for b, t in (('Shoulder', .40), ('Arm', .30), ('ForeArm', .26), ('Hand', .20), ('UpLeg', .46), ('Leg', .54))}}
    lie['Head'] = (.66, (-.04, .02)); apart(m, 'death', 2.3, start, lie, seed=5); beats(m, attack=.83, attack2=.87, stomp=1.01); m.save(OUT)
def stuck(m, add, J, sp2, HP, Z, lerp):
    """what Old Lodestone met on his way"""
    sw = fuse([metal(crisp(turn([(.0, 0), (.050, .02), (.044, .46), (.0, .60)], 4, 'silver', (1, .28)), 20), 'silver'), metal(box((.24, .05, .045), .014, 'gold'), 'gold'), at(pipe([(0, 0, -.16), (0, 0, 0)], .022, 6, 2, 'red'), (0, 0, 0)), metal(ball((0, 0, -.18), .036, 'gold', 7, 5), 'gold')]); add(at(sw, sp2 + V(.44, -.30, -.14), R(0, -38, 0) @ R(4, 0, 0)), 'pecL')
    hs = lambda: metal(pipe([(.075 * math.sin(a), 0, -.080 * math.cos(a)) for a in np.linspace(-2.5, 2.5, 11)], [.018] * 11, 5, 14, 'iron', (1.3, .7), (0, 1, 0)), 'iron'); L, H = J['LeftForeArm'], J['LeftHand']; add(at(hs(), lerp(L, H, .30) + V(0, -.245, .03), (4, 30, 0)), 'LeftForeArm'); add(at(hs(), lerp(J['RightForeArm'], J['RightHand'], .66) + V(0, -.02, .255), (-90, 0, 20)), 'RightForeArm')
    pot = metal(turn([(.0, 0), (.120, .01), (.160, .06), (.165, .15), (.185, .165), (.170, .175), (.145, .16), (.13, .05), (.0, .03)], 12, 'copper'), 'copper'); add(at(pot, J['RightArm'] + V(-.10, .02, .30), R(0, -24, 0) @ R(180, 0, 0) @ np.eye(3), 1.0), 'RightShoulder')
    gear = [(math.cos(a) * r, math.sin(a) * r) for i in range(8) for a, r in ((i / 8 * TAU - .22, .13), (i / 8 * TAU - .14, .175), (i / 8 * TAU + .14, .175), (i / 8 * TAU + .22, .13))]; gr = metal(slab(gear, .05, .010, 'brass'), 'brass'); add(at(gr, sp2 + V(-.42, -.335, .12), (4, 0, 0)), 'pecR'); add(metal(ball(sp2 + V(-.42, -.36, .12), .045, 'copper', 7, 5), 'copper'), 'pecR')
    an = [(-.030, .10), (-.026, -.20), (-.10, -.175), (-.17, -.10), (-.145, -.075), (-.235, -.015), (-.250, -.135), (-.215, -.120), (-.13, -.235), (.0, -.290), (.13, -.235), (.215, -.120), (.250, -.135), (.235, -.015), (.145, -.075), (.17, -.10), (.10, -.175), (.026, -.20), (.030, .10)]      # a ship's anchor, up here: nobody can say how
    ac = fuse([metal(slab(an, .055, .012, 'steel'), 'steel'), metal(box((.26, .050, .045), .012, 'brass', at_=(0, 0, .085)), 'brass'), metal(pipe([(.052 * math.sin(t), 0, .160 + .052 * math.cos(t)) for t in np.linspace(0, TAU, 11)], .015, 5, 10, 'steel', ends=(None, None)), 'steel')]); add(at(ac, sp2 + V(.05, .385, .04), R(0, 14, 0) @ R(0, 0, 180), 1.12), 'back')
    ky = metal(fuse([pipe([(.040 * math.cos(a), 0, .040 * math.sin(a)) for a in np.linspace(0, TAU, 9)], .012, 5, 8, 'gold', ends=(None, None)), pipe([(0, 0, -.04), (0, 0, -.20)], .012, 5, 2, 'gold'), box((.05, .016, .022), .004, 'gold', at_=(.025, 0, -.18))]), 'gold'); add(at(ky, HP + V(.22, -.24, .06), (0, 24, 0)), 'Hips'); fk = metal(fuse([pipe([(0, 0, -.14), (0, 0, .04)], [.012, .016], 5, 2, 'silver'), *[pipe([(x, 0, .04), (x, 0, .15)], .008, 4, 2, 'silver') for x in (-.026, 0, .026)], box((.075, .016, .024), .006, 'silver', at_=(0, 0, .045))]), 'silver'); add(at(fk, lerp(J['RightLeg'], J['RightFoot'], .60) + V(-.215, -.03, .02), R(0, 0, -90) @ R(0, -24, 0)), 'RightLeg')
    ax = fuse([pipe([(0, 0, -.30), (0, 0, .24)], .020, 6, 3, 'wood'), metal(slab([(.0, .10), (.15, .02), (.17, .14), (.15, .27), (.0, .20)], .05, .016, 'steel'), 'steel')]); add(at(ax, J['LeftArm'] + V(.03, .30, .12), R(-4, 40, 0)), 'LeftShoulder')
