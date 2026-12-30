"""nature/moonwhisper: violet dusk under huge trees; what grows here shines teal and pink. python tools/zite/bl.py tools/zite/make/nature/moonwhisper.py [names] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow import *
MAKE = {}
ELDER = ('#262468', '#3a42a4', '#5f68d6', '#9a92f2', '#cdb6fc'); BARK, BLIGHT, BDARK = '#7d66b0', '#c0a8f2', '#46408e'; MOSS = '#2f9a86'; TUFT = ('#1c5a78', '#3fc4a8'); TEAL, PINK = '#6ff5e0', '#ff86dc'
def shelf(r, col=TEAL, top='#7a4fc0', seed=0, n=7, a=.10):
    """a fungus like a shelf, growing out toward -y from the nought; its underside shines"""
    g = rng(seed); A = np.linspace(-.12, math.pi + .12, n); w = g.uniform(.9, 1.08, n); e = np.stack([np.cos(A) * r * w, -np.sin(A) * r * w * .85, A * 0], 1); b = np.stack([e[:, 0] * .86, e[:, 1] * .86, A * 0 - r * .16], 1); t = np.array([[0, .1 * r, r * .34]]); u = np.array([[0, .1 * r, -r * .20]]); p = np.concatenate([e, b, t, u]); T, U = 2 * n, 2 * n + 1; f = [(i, i + 1, T)[::-1] for i in range(n - 1)] + [(i, i + n, i + n + 1)[::-1] for i in range(n - 1)] + [(i, i + n + 1, i + 1)[::-1] for i in range(n - 1)] + [(i + n, U, i + n + 1)[::-1] for i in range(n - 1)]
    s = Skin(p, f); s.c = np.concatenate([np.broadcast_to(sunny(C(top), .9), (n, 3)), np.broadcast_to(C(col), (n, 3)), [C(top)], [sunny(C(col), .3)]]); s.a = np.array([1.0] * n + [a] * n + [1, a * 1.5]); return crisp(s, 60)
def spark(p, r=.06, col=TEAL, a=.06, w=.5): s = ball(p, (r, r, r * 1.15), col, 4, 3); s.a[:] = a; s.w[:] = w; return s
def fungi(b, n, z0, z1, r, seed, cols=(TEAL, PINK), centre=(0, 0), arc=(0, 360)):
    """rows of shelves climbing a trunk"""
    hit = onto(b); g = rng(seed); L = []; a = g.uniform(*arc); z = z0; c = 0
    for i in range(n):
        if i % 4 == 0 and i: a = g.uniform(*arc); c += 1; z = g.uniform(z0, z1)
        v = np.abs(b.p[:, 2] - z) < 1; q = hit(np.array([*centre, z]) + pol(a, 0, 9), -pol(a))
        if q is not None and abs(q[1][2]) < .75: k = r * g.uniform(.6, 1.2) * (1 - .12 * (i % 4)); L.append(at(shelf(k, cols[c % len(cols)], ('#7a4fc0', '#5a5ad0')[c % 2], i), q[0] - q[1] * k * .12, facing(q[1]) @ R(0, g.uniform(-9, 9), 0)))
        a += g.uniform(8, 24) * (1 if c % 2 else -1) * min(1, .6 / r + .3); z += r * g.uniform(.7, 1.3)
    return fuse(L) if L else None
def hangers(C_, n, l, seed, w=.30, cols=('#2a5a90', '#46b8b4'), light=TEAL, low=(-1, -.25), lights=.5, r=.09, under=.95):
    """moss that hangs from a crown's underside, here and there a small light at its end"""
    L = []; g = rng(seed)
    for p, d in on_puffs(C_, n, seed, low[0], low[1], under):
        h = l * g.uniform(.5, 1.25); k = g.rand(); s_ = pol(g.uniform(0, 360), 0, .25 * h * .3); L.append(ribbon([p + [0, 0, .2], p + s_ * .5 - V(0, 0, h * .4), p + s_ - V(0, 0, h)], [w * .8, w, w * .4], cols[0], cols[1], pol(g.uniform(0, 360)), (.1, .9), k, True))
        if g.rand() < lights: L.append(spark(p + s_ - V(0, 0, h + r * .5), r, light if g.rand() < .7 else PINK, .06, .9)); L[-1].k[:] = k
    return fuse(L)
def elder(seed, w, B, puffs, crown, wood=1900, extra=None, moss=.62, nl=24, ll=3.4, fn=18, n=900, size=1.7):
    b = w.skin(wood, BARK, BLIGHT, BDARK, None, 7, .55, .15, .05, MOSS, moss, .85, 1.3); L = [b, cloud(puffs, crown, n, size, seed, sides=8, hue=8, tops=.06, sway=.5, heartlit=.7, low=-.8, tipk=.4, lit=.10, litcol=('#7af0e4', '#8fb4ff', '#ff9ce4'), lita=.40), hangers(puffs, nl, ll, seed, .42, r=.16), fungi(b, fn, 1.6, 11, .95, seed)]
    if extra: L.append(extra(b))
    s = fuse(L); s.hand = dict(sun=.20, low=.35, reach=2.2); return s
def elder_a():      # the tall one: turns once about itself and opens into a roof
    w = Wood(201); P = [(0, 0, -.6), (.1, 0, 1.5), (-.5, .2, 5), (-.2, -.3, 9), (.5, 0, 13), (.3, .1, 16.5)]; w.limb(P, [2.0, 1.75, 1.45, 1.30, 1.05, .6], n=22); w.roots(7, 1.7, 4.6, 201, 1.35, 10, 1.1, thick=.50); C_ = []
    for t, yaw, up, l, r, pf in ((.62, 200, 24, 6.4, .62, (3.3, 3.0, 1.5)), (.68, 20, 22, 6.6, .60, (3.4, 3.1, 1.6)), (.74, 110, 28, 5.4, .52, (3.1, 2.9, 1.5)), (.76, 290, 26, 5.8, .52, (3.2, 3.0, 1.5)), (.92, 155, 42, 4.2, .4, (3.0, 2.8, 1.6)), (.94, 335, 40, 4.2, .4, (3.0, 2.8, 1.6)), (.40, 70, 34, 2.6, .34, (1.5, 1.4, .8))): q = bow(along(P, t), yaw, up, l, .5, .08); w.limb(q, [r, r * .72, r * .5, r * .26], .5, 9); C_.append((*(q[-1] + [0, 0, pf[2] * .3]), *pf))
    C_ += [(.3, .1, 20.4, 3.9, 3.7, 2.3)]; return elder(201, w, None, C_, ELDER)
MAKE['elder_a'] = elder_a
def elder_b():      # two that leaned together in their youth: a gate between their feet
    w = Wood(202); A = [(-2.3, 0, -.6), (-2.1, 0, 1.6), (-1.0, .1, 4.4), (-.35, .3, 7.6), (-1.3, .5, 12), (-2.6, .3, 17.5)]; Bb = [(2.3, .2, -.6), (2.0, .2, 1.8), (.9, -.1, 4.6), (.45, -.3, 7.8), (1.6, -.4, 12.5), (2.4, 0, 19.0)]; w.limb(A, [1.35, 1.2, 1.15, 1.1, .85, .45], n=22); w.limb(Bb, [1.4, 1.25, 1.2, 1.15, .9, .45], .5, 22); w.roots(5, 1.15, 3.6, 202, 1.5, 100, 1.1, at_=(-2.4, 0, 0), thick=.5); w.roots(5, 1.2, 3.6, 203, 1.5, -80, 1.1, at_=(2.4, .2, 0), thick=.5); C_ = []
    for P, t, yaw, up, l, r, pf in ((A, .66, 190, 22, 5.4, .52, (3.1, 2.8, 1.4)), (A, .78, 260, 26, 4.8, .46, (2.9, 2.7, 1.4)), (A, .84, 110, 30, 4.4, .42, (2.8, 2.6, 1.4)), (Bb, .62, -10, 20, 5.8, .54, (3.2, 2.9, 1.5)), (Bb, .74, 70, 28, 4.8, .46, (3.0, 2.8, 1.5)), (Bb, .80, 290, 28, 4.8, .44, (3.0, 2.8, 1.5))): q = bow(along(P, t), yaw, up, l, .5, .08); w.limb(q, [r, r * .72, r * .5, r * .26], .4, 9); C_.append((*(q[-1] + [0, 0, pf[2] * .3]), *pf))
    C_ += [(-2.8, .3, 19.6, 3.3, 3.1, 2.1), (2.6, 0, 22.2, 3.7, 3.5, 2.5)]
    def ex(b): hit = onto(b); L = []; g = rng(8); [L.append(spark(V(x, .1, z), .13, c, .05, .5)) or L.append(ribbon([(x, .1, z + .1), (x, .1, z + 1.5)], .05, '#3a7a9a', '#2a4a86', (0, -1, 0), (.8, 0), .3, False)) for x, z, c in ((-.45, 3.3, TEAL), (.35, 2.9, PINK), (.05, 3.7, TEAL))]; return L
    return elder(202, w, None, C_, ('#211f62', '#37349a', '#5f56cc', '#9a86f0', '#d0b2fa'), 2000, ex, nl=22, fn=16)
MAKE['elder_b'] = elder_b
def elder_c():      # broad, bowed and hollow: light lives in it
    w = Wood(203); P = [(0, 0, -.6), (.2, 0, 1.4), (-.6, .1, 4.0), (-1.9, .1, 6.8), (-2.2, 0, 9.6), (-1.2, 0, 12.4)]; w.limb(P, [2.25, 2.0, 1.75, 1.45, 1.1, .6], n=22); w.roots(8, 1.9, 4.4, 204, 1.35, 22, 1.1, thick=.48, skip=(5,)); C_ = []
    for t, yaw, up, l, r, pf in ((.52, 5, 20, 7.6, .70, (3.6, 3.2, 1.6)), (.60, 185, 14, 5.4, .55, (3.2, 2.9, 1.4)), (.70, 95, 24, 5.6, .5, (3.2, 3.0, 1.5)), (.72, 270, 22, 5.8, .5, (3.3, 3.0, 1.5)), (.86, 40, 36, 4.4, .42, (3.2, 3.0, 1.7)), (.92, 215, 36, 3.8, .4, (3.0, 2.8, 1.6))): q = bow(along(P, t), yaw, up, l, .5, .08); w.limb(q, [r, r * .72, r * .5, r * .26], .5, 9); C_.append((*(q[-1] + [0, 0, pf[2] * .3]), *pf))
    w.limb([(-.05, -3.2, .9), (-.10, -1.5, 1.3), (-.15, -.4, 1.5)], [.80, .72, .55], .15, 6, cut=True); w.limb([(-.10, -3.2, 2.0), (-.15, -1.4, 2.2), (-.2, -.5, 2.2)], [.5, .45, .3], .3, 6, cut=True); C_ += [(-1.0, 0, 15.6, 3.7, 3.5, 2.2)]
    def ex(b):
        q = b.p; d = np.linalg.norm((q - V(-.12, -.9, 1.5)) / V(1.0, 1.35, 1.35), axis=1); glow(b, '#ffd27a', .22, ss(1.05, .55, d) * ss(-2.1, -1.5, q[:, 1])); return [spark(V(-.25, -1.2, 1.7), .16, '#fff0b0', .03, .2), spark(V(.15, -1.45, 1.2), .10, '#ffe08a', .03, .2), spark(V(-.45, -1.5, 2.3), .08, '#ffe08a', .03, .2)]
    return elder(204, w, None, C_, ('#1d2a66', '#25519a', '#3f80c4', '#78a8ee', '#b4c2fa'), 2100, ex, nl=26, fn=20)
MAKE['elder_c'] = elder_c
MOON = ('#1c3a7c', '#177a94', '#24b4a8', '#6fe8cc', '#c2fbe4')
def lamps(C_, n, seed, r=.15, l=.7, col='#ffe6f6', a=.08):
    """round moon fruits hanging on threads"""
    L = []; g = rng(seed)
    for i, (p, d) in enumerate(on_puffs(C_, n, seed, -.95, -.3, .95)): h = l * g.uniform(.6, 1.4); k = g.rand(); s = ball(p - V(0, 0, h + r), (r, r, r * 1.1), col if i % 3 else PINK, 6, 5); s.a[:] = a; s.w[:] = .9; s.k[:] = k; L += [ribbon([p, p - V(0, 0, h)], .035, '#2a6a90', '#6fd8d0', pol(g.uniform(0, 360)), (.4, .9), k, False), s]
    return fuse(L)
def moontree_a():      # shelves of cloud with the dusk between them
    P = [(0, 0, 0), (.4, 0, 1.8), (-.1, .1, 4.2), (-.5, 0, 6.6), (.1, 0, 9.2)]; B = [(.42, 10, 14, 3.2, .26, (2.2, 1.9, .75)), (.52, 185, 12, 3.0, .24, (2.1, 1.8, .7)), (.62, 95, 16, 2.4, .2, (1.8, 1.6, .65)), (.68, 275, 14, 2.6, .2, (1.9, 1.7, .65)), (.82, 340, 18, 2.2, .17, (1.7, 1.5, .62)), (.86, 170, 20, 2.0, .16, (1.6, 1.4, .60))]
    return tree(211, P, [.62, .46, .38, .30, .14], B, MOON, 1050, .72, BARK, 7, 1.8, 950, [(.15, 0, 10.0, 1.7, 1.6, .85)], light=BLIGHT, dark=BDARK, moss=MOSS, twist=1.0, gnarl=.14, tops=.12, hue=7, lit=.14, litcol=('#8ffbe4', '#6fe8f0'), lita=.38, more=lambda b, C_: fuse([lamps(C_, 11, 211), fungi(b, 5, .9, 3, .26, 211)]))
MAKE['moontree_a'] = moontree_a
def moontree_b():      # bows down over itself, a veil of strands
    P = [(0, 0, 0), (-.5, 0, 1.8), (-.4, 0, 4.0), (.7, 0, 6.2), (2.2, 0, 7.4)]; B = [(.55, 175, 44, 3.0, .24, (1.9, 1.7, 1.1)), (.66, 95, 34, 2.6, .22, (1.8, 1.6, 1.0)), (.72, 268, 32, 2.6, .22, (1.8, 1.6, 1.0)), (.96, 5, 10, 1.7, .2, (2.0, 1.8, 1.1))]
    return tree(212, P, [.64, .48, .40, .32, .2], B, ('#22367e', '#2068a0', '#2f9cb8', '#74d8dc', '#c8f4f0'), 950, .70, BARK, 7, 1.8, 950, [(1.2, 0, 9.0, 2.5, 2.2, 1.6)], light=BLIGHT, dark=BDARK, moss=MOSS, tops=.12, hue=7, lit=.14, litcol=('#8ffbe4', '#6fe8f0'), lita=.38, more=lambda b, C_: fuse([hangers(C_, 34, 2.6, 212, .22, ('#2487a8', '#8ff5e0'), TEAL, (-.85, .0), .45, .08), fungi(b, 5, .8, 3, .26, 212, (PINK, TEAL))]))
MAKE['moontree_b'] = moontree_b
def moontree_c():      # a sickle: the crown sits in the crook of the moon
    P = [(0, 0, 0), (1.1, 0, 1.8), (1.75, 0, 4.4), (1.5, 0, 7.4), (.2, 0, 9.9), (-1.5, 0, 11.2), (-2.7, 0, 11.3)]; B = [(.42, 175, 20, 2.0, .2, (1.6, 1.5, .85)), (.55, 20, 26, 1.8, .18, (1.6, 1.5, .9)), (.60, 100, 24, 2.0, .18, (1.6, 1.5, .85)), (.62, 262, 22, 2.0, .18, (1.6, 1.5, .85)), (.74, 60, 40, 1.6, .15, (1.5, 1.4, .9))]
    def ex(b, C_): e = V(-2.75, 0, 10.4); s = ball(e - V(0, 0, .75), (.42, .42, .46), '#fff2dc', 10, 7); s.a[:] = .06; s.w[:] = .6; return fuse([s, ribbon([e + V(0, 0, .95), e - V(0, 0, .3)], .06, '#2a6a90', '#6fd8d0', (0, -1, 0), (.2, .6), .5, False), lamps(C_, 6, 213), fungi(b, 4, .9, 3, .24, 213, centre=(1.2, 0))])
    return tree(213, P, [.60, .46, .40, .33, .24, .16, .07], B, MOON, 1000, .68, BARK, 7, 1.7, 1000, [(.1, .1, 11.1, 1.9, 1.7, 1.1), (-1.9, 0, 11.9, 1.3, 1.2, .75)], light=BLIGHT, dark=BDARK, moss=MOSS, tops=.12, hue=7, lit=.14, litcol=('#8ffbe4', '#6fe8f0'), lita=.38, more=ex)
MAKE['moontree_c'] = moontree_c
def curl(a, yaw, l, r, turns=1.3, up=30, k=1.0):
    """a bough that rolls itself up at its end"""
    d = pol(yaw); a = np.asarray(a, float); q = [a, a + pol(yaw, up, l * .35), a + pol(yaw, up * .8, l * .7)]; c = q[-1] + pol(yaw, up - 90 + 180, 0) + V(0, 0, 0); R0 = l * .26 * k; ctr = q[-1] + V(0, 0, R0) * 1.0
    for t in np.linspace(.08, 1, int(9 * turns)): b = -math.pi / 2 + t * turns * TAU; rr = R0 * (1 - .72 * t); q.append(ctr + d * math.cos(b) * rr + V(0, 0, math.sin(b) * rr))
    return q
TWIST = ('#3a1f78', '#7a2f9c', '#c04cb8', '#f286d6', '#ffc4ee')
def twisted_a():      # a corkscrew whose boughs roll up like ferns
    P = [(.6 * math.cos(t * 5.4) * (1 - t * .5), .6 * math.sin(t * 5.4) * (1 - t * .5), 6.3 * t) for t in np.linspace(0, 1, 9)]; w = Wood(221); w.limb([(.6, 0, -.6)] + P, [.60, .56, .48, .42, .37, .32, .27, .23, .18, .12], n=26); w.roots(6, .56, 1.7, 221, 1.1, at_=(.6, 0, 0)); C_, E = [], []
    for t, yaw, l, r, up in ((.40, 200, 2.5, .21, 24), (.55, 20, 2.6, .20, 26), (.70, 275, 2.1, .17, 30), (.80, 110, 2.0, .16, 32), (.95, 330, 1.7, .13, 44)): q = curl(along(P, t), yaw, l * 1.05, r, 1.3, up, 1.35); w.limb(q, [r, r * .88, r * .76, r * .66, r * .56, r * .48, r * .40], .12, 22); E.append(spark(q[-1], .11, (TEAL, PINK)[len(E) % 2], .05, .15)); C_ += [(*(np.array(q[1]) + [0, 0, .30]), .80, .72, .46)] if len(E) % 2 else []
    C_.append((P[-1][0], P[-1][1], 6.85, 1.45, 1.35, .80)); C_.append((P[-2][0] - .6, P[-2][1] + .5, 6.2, .95, .9, .55)); b = w.skin(1700, BARK, BLIGHT, BDARK, .055, 5, 1.2, .08, .12, MOSS, .4, .85); s = fuse([b, cloud(C_, TWIST, 520, .46, 221, tops=.1, hue=8, lit=.12, litcol=('#ffb0ec', '#ff8ade'), lita=.4), lamps(C_, 5, 221, .11, .5), E, fungi(b, 6, .7, 3.4, .22, 221)]); s.hand = dict(sun=.2); return s
MAKE['twisted_a'] = twisted_a
def twisted_b():      # it has turned right round to look behind it
    P = [(0, 0, 0), (-1.0, 0, 1.4), (-1.0, .1, 3.0), (.3, .2, 3.9), (1.3, .1, 5.0), (.7, 0, 6.5), (-.6, 0, 7.0)]; w = Wood(222); w.limb([(0, 0, -.6)] + P, [.66, .60, .50, .42, .36, .30, .23, .15], n=26); w.roots(6, .58, 1.8, 222, 1.1); C_, E = [], []
    for t, yaw, l, r, up in ((.32, 190, 2.4, .20, 16), (.50, 95, 2.0, .17, 30), (.62, 0, 2.5, .19, 18), (.70, 265, 2.0, .16, 26)): q = curl(along(P, t), yaw, l * 1.05, r, 1.3, up, 1.35); w.limb(q, [r, r * .88, r * .76, r * .66, r * .56, r * .48, r * .40], .12, 22); E.append(spark(q[-1], .11, (PINK, TEAL)[len(E) % 2], .05, .15)); C_ += [(*(np.array(q[1]) + [0, 0, .30]), .85, .76, .48)] if len(E) % 2 == 0 else []
    q = curl(P[-1], 180, 2.0, .15, 1.4, -4, 1.3); w.limb(q, [.15, .13, .11, .1, .09, .07, .06], .08, 20); C_ += [(.5, 0, 7.2, 1.35, 1.15, .72), (-.9, 0, 7.55, .9, .8, .5)]; b = w.skin(1700, BARK, BLIGHT, BDARK, .055, 5, 1.2, .10, .12, MOSS, .4, .85); s = fuse([b, cloud(C_, ('#2e2380', '#5a37ac', '#8f5cd6', '#c69af6', '#f0ccff'), 540, .46, 222, tops=.1, hue=8, lit=.12, litcol=('#ffb0ec', '#a8e8ff'), lita=.4), hangers(C_, 9, 1.1, 222, .12, ('#6a4ab8', '#ffa8e8'), PINK, lights=.8, r=.07), E, fungi(b, 6, .7, 3.4, .22, 222, (PINK, TEAL))]); s.hand = dict(sun=.2); return s
MAKE['twisted_b'] = twisted_b
# ---------------------------------------------------------------- mushrooms
def giant(h, r, top, rim, light, stem_='#d8ccf4', seed=0, tall=.55, bell=0.0, n=20, lean=(0, 0), gills=None, spots_=9, ring=True, foot=1.7):
    """a mushroom one stands under: fins of light beneath its cap. bell: how far the brim comes down (parts of the cap's height)"""
    g = rng(seed); H = r * tall; zc = h - H; t = V(lean[0] * h, lean[1] * h, zc); q = np.array([(0, 0, -.5), (0, 0, .1), (lean[0] * h * .12 - .1 * r, lean[1] * h * .1, zc * .35), (lean[0] * h * .55 + .06 * r, lean[1] * h * .55, zc * .72), t + V(0, 0, H * .30)]); st = pipe(q, [r * .22 * foot, r * .21 * foot, r * .17, r * .13, r * .17], 10, 12, stem_, ends=(None, None), bump=lambda u, a: .07 * np.cos(a * 5 + u * 3)); z = st.p[:, 2]; st.c = mix(np.broadcast_to(dusky(C(stem_), .75), st.p.shape), st.c, ss(0, zc * .8, z)); dye(st, light, ss(zc * .60, zc, z) * .55); st.a = 1 - .45 * ss(zc * .55, zc, z); st.w = np.clip(z / h, 0, 1) ** 2 * .10
    A = np.arange(n) / n * TAU; w = 1 + .045 * np.sin(A * 3 + seed) + .03 * np.sin(A * 5 + 2 * seed); dz = .05 * np.sin(A * 2 + seed) * H; ring_ = lambda k, zz: np.stack([np.cos(A) * r * k * w, np.sin(A) * r * k * w, zz * H + dz * k], 1); b = -bell
    prof = [(.98, b - .10), (1.0, b + .02), (.95 - bell * .10, b * .55 + .26), (.78 - bell * .16, b * .2 + .58), (.48 - bell * .10, .86), (.20, .985)]; c = loft(np.array([ring_(*q) for q in prof]), top, (None, (0, 0, H * 1.02))); m = len(prof); k = np.concatenate([np.repeat(np.linspace(0, 1, m), n), [1]]); c.c = unlab(np.stack([np.interp(k, [0, .18, .42, 1], [lab(C(v))[i] for v in (light, rim, top, sunny(C(top), .5))]) for i in range(3)], 1)); c.a = np.interp(k, [0, .12, .3, 1], [.25, .55, .9, 1.0])
    I = loft(np.array([ring_(.17, .18), ring_(.60, b * .3 + .16), ring_(.965, b - .08)]), light, (None, None)); I.c = mix(np.broadcast_to(C(gills or light), I.p.shape), np.broadcast_to(C(rim), I.p.shape), np.repeat([.1, .35, .1], n)); I.a = np.repeat([.12, .22, .10], n); F_ = []
    for i in range(n):      # the fins
        a = A[i] + .5 / n * TAU; d = V(math.cos(a), math.sin(a), 0) * r; x = V(-math.sin(a), math.cos(a), 0); p = [d * .17 + V(0, 0, H * .17), d * .60 + V(0, 0, (b * .3 + .15) * H), d * .95 + V(0, 0, (b - .06) * H), d * .56 + V(0, 0, (b * .45 - .06) * H), d * .20 + V(0, 0, -.02 * H)]; s = Skin(np.array(p), [(0, 1, 3), (0, 3, 4), (1, 2, 3)]); s.n = np.broadcast_to(x, (5, 3)).copy(); s.c = np.array([C(light), C(light), C(light), sunny(C(light), .8), sunny(C(light), .8)]); s.a[:] = .08; F_.append(s)
    L = [c, I] + F_; hit = onto(c)
    for i in range(spots_):
        a = i * 137.5 + g.uniform(-15, 15); u = .22 + .62 * ((i + .5) / spots_) ** .7; q = hit(pol(a, 0, r * u) + V(0, 0, H * 3), (0, 0, -1))
        if q is not None: e = r * g.uniform(.07, .13); s = turn([(e, -.01), (e * .8, e * .30), (0, e * .42)], 7, light); s.a[:] = .22; L.append(at(s, q[0], aim(q[1])))
    cap_ = at(fuse(L), t, R(-lean[1] * 70, lean[0] * 70, 0)); cap_.w[:] = .10; o = [st, cap_]
    if ring: k = .62; p = along(q0 := np.array([(0, 0, 0), t]), k); s = loft(np.array([np.stack([np.cos(A[::2]) * r * e, np.sin(A[::2]) * r * e, A[::2] * 0 + zz], 1) for e, zz in ((.12, .10 * H), (.25, -.02 * H + 0), (.30, -.22 * H))]) + p, stem_, (None, None)); s.c = mix(np.broadcast_to(C(stem_), s.p.shape), np.broadcast_to(C(light), s.p.shape), np.repeat([0, .3, .9], n // 2)); s.a = np.repeat([1, .8, .4], n // 2); o.append(s)
    return fuse(o)
def glowcap_a(): m = giant(5.9, 2.7, '#2b6cc0', '#38c8c8', TEAL, seed=1, tall=.52, lean=(.05, 0), n=22, spots_=11); return fuse([m, at(giant(1.7, .75, '#2b6cc0', '#38c8c8', TEAL, seed=2, tall=.6, lean=(-.12, -.1), n=12, spots_=4, ring=False), (-1.15, -.75, 0)), skirt(m, 6, 1, .34, TUFT)])
MAKE['glowcap_a'] = glowcap_a
def glowcap_b(): m = giant(4.4, 1.45, '#a83aa8', '#ff74cc', '#ffb0ec', '#ecd4f2', 3, 1.05, .55, 20, (-.06, .02), None, 10, False); return fuse([m, at(giant(2.5, .8, '#8a3ab0', '#ff74cc', '#ffb0ec', '#ecd4f2', 4, 1.1, .5, 13, (.14, -.04), None, 5, False), (1.05, -.35, 0)), skirt(m, 6, 2, .30, TUFT)])
MAKE['glowcap_b'] = glowcap_b
def glowcap_c(): m = giant(3.1, 1.5, '#5b3fc4', '#a07cff', '#a8f0ff', seed=5, tall=.62, lean=(.10, .02), n=16, spots_=7, ring=False); return fuse([at(m, (-.45, .25, 0)), at(giant(2.1, 1.05, '#4a50cc', '#8a90ff', '#a8f0ff', seed=6, tall=.6, lean=(.16, -.06), n=13, spots_=5, ring=False), (.75, -.25, 0)), at(giant(1.2, .62, '#6a3fc4', '#c08aff', '#a8f0ff', seed=7, tall=.6, lean=(-.18, -.14), n=10, spots_=3, ring=False), (-.95, -.95, 0)), skirt(m, 6, 3, .28, TUFT)])
MAKE['glowcap_c'] = glowcap_c
def gleam(L, seed, g_=5): return fuse([at(cap(h, r, c, '#cfd0f4', None, u, 7 if i < 2 else 6, (lx, ly), seed + i, t, .45, .10), (x, y, 0)) for i, (x, y, h, r, c, u, lx, ly, t) in enumerate(L)] + [blades((0, 0, 0), g_, .20, .045, TUFT, seed=seed, spread=.42)])
MAKE['gleamcaps_a'] = lambda: gleam([(0, 0, .42, .20, '#23a8c0', TEAL, .06, -.04, .6), (.26, .06, .30, .15, '#2fc4b8', TEAL, .14, 0, .6), (-.20, -.10, .24, .12, '#23a8c0', TEAL, -.12, -.1, .6), (.10, -.24, .15, .09, '#5fe8d0', TEAL, .05, -.12, .6)], 231)
MAKE['gleamcaps_b'] = lambda: gleam([(0, .04, .46, .12, '#d04cb8', PINK, .08, .02, 1.05), (-.15, .02, .36, .105, '#e860c4', PINK, -.14, 0, 1.05), (.15, -.12, .28, .09, '#d04cb8', PINK, .14, -.12, 1.05), (-.10, -.20, .18, .07, '#ff8ade', PINK, -.08, -.16, 1.05)], 232)
# ---------------------------------------------------------------- plants
def lit(s, k=.75, z0=.25, z1=.9): z = s.p[:, 2]; s.a = np.minimum(s.a, 1 - k * ss(z0, z1, z)); return s
def spiral(h, col, seed, yaw, r=.10, light=TEAL):
    """a young frond, still rolled, a light in its middle"""
    T = np.linspace(0, 1, 13); q = [V(.04 * math.sin(t * 5), 0, h * t / .5) if t < .5 else V(0, 0, h) + V(r - r * math.cos((t - .5) * 17) * (1.15 - t) / .65, 0, r * math.sin((t - .5) * 17) * (1.15 - t) / .65) for t in T]; s = pipe(q, [.030, .022, .020, .012], 3, 14, col, ends=(None, None)); z = s.p[:, 2]; dye(s, light, ss(h * .5, h, z)); s.a = 1 - .85 * ss(h * .5, h, z); s.w = np.clip(z / h, 0, 1) * .8; s.k[:] = (seed * .37) % 1; return at(s, pol(yaw, 0, .08) - V(0, 0, .1), (0, 0, yaw))
def glowfern(n, l, w, seed, cols, up, arch, curls, light): 
    g = rng(seed); L = []
    for i in range(n): s = frond(l * g.uniform(.85, 1.1), w, 6, cols, g.uniform(*arch), g.uniform(*up), i / n * 360 + g.uniform(-14, 14), g.rand(), seed + i); s.a = 1 - .82 * ss(.45, 1.0, s.w); L.append(s)
    return at(fuse(L + [spiral(l * g.uniform(.65, .95), cols[1], i, i * 140 + 200, l * .09, light) for i in range(curls)]), (0, 0, -.08))
MAKE['glowfern_a'] = lambda: glowfern(8, 1.25, .46, 241, ('#1c4a80', '#1fa0a0', '#8ffbe0'), (66, 80), (.6, .8), 0, TEAL)
MAKE['glowfern_b'] = lambda: glowfern(5, 1.1, .36, 242, ('#3a2f86', '#8a48b8', '#ffa0e8'), (60, 74), (.6, .8), 2, PINK)
def moonflower_a():      # great white stars, open to the moon
    H = [head('star', .26, '#a8d4ff', '#ffc83a', i, a=.45, n=6) for i in range(2)] + [head('star', .22, '#7ae8e0', '#ffc83a', 3, a=.45, n=6)]; return fuse([patch(H, 5, (.38, .66), .32, 251, '#1f6a80', .036, 34, .24)] + [ribbon([p, p + pol(a, 55, .2), p + pol(a, 28, .46)], [.04, .17, .02], '#1c4a78', '#2fb8a4', pol(a + 180, 40), (0, .7), .1 * i, True) for i, (p, a) in enumerate(zip(scatter(9, .26, 251), np.arange(9) * 100.0))])
MAKE['moonflower_a'] = moonflower_a
def moonflower_b():      # pink bells bowing under their own light
    g = rng(252); L = []; H = [head('bell', .11, c, a=.42) for c in ('#ff7cd4', '#ff9ce4')]
    for i, p in enumerate(scatter(4, .30, 252)):
        a = i * 97.0; h = g.uniform(.52, .74); k = g.rand(); d = pol(a); q = [p - V(0, 0, .1), p + V(0, 0, h * .65), p + d * .10 + V(0, 0, h), p + d * .30 + V(0, 0, h * .92)]; L.append(ribbon(q, [.04, .035, .02], '#2f3a86', '#8a5ac0', pol(a + 90), (0, .9), k, False, 5))
        for j, (u, s_) in enumerate(((1, 1.25), (.80, 1.0))): z = along(q, u); b = at(H[(i + j) % 2], z + pol(a + 90, 0, .03 * (j * 2 - 1)), R(0, 0, a) @ R(0, -14, 0) @ R(12 * (j * 2 - 1), 0, 0), s_); b.k[:] = k; b.w[:] = .9; L.append(b); L.append(spark(z - V(0, 0, .16 * s_), .035, '#fff2c0', .05, .9)); L[-1].k[:] = k
    return fuse(L + [ribbon([p, p + pol(a, 55, .18), p + pol(a, 25, .38)], [.04, .15, .02], '#2a2f78', '#6a5ac8', pol(a + 180, 40), (0, .7), .1 * i, True) for i, (p, a) in enumerate(zip(scatter(5, .28, 253), np.arange(5) * 100.0))])
MAKE['moonflower_b'] = moonflower_b
def moonflower_c():      # lanterns: a light shut up in five petals
    g = rng(254); L = []
    for i, p in enumerate(scatter(5, .30, 254)):
        a = g.uniform(0, 360); h = g.uniform(.34, .62); k = g.rand(); d = pol(a); e = p + d * .08 + V(0, 0, h); r = .115 * g.uniform(.85, 1.2); A = np.arange(6) / 6 * TAU; q = loft([np.stack([np.cos(A) * r * u, np.sin(A) * r * u, A * 0 + z * r], 1) for u, z in ((.35, 0), (1.0, .75), (.75, 1.5))], '#7a8cff', (True, (0, 0, r * 2.2))); z = q.p[:, 2] / r; q.c = unlab(np.stack([np.interp(z, [0, .75, 1.5, 2.2], [lab(C(c))[j] for c in ('#ffe08a', '#5cc4ff', '#6a68f0', '#a070f0')]) for j in range(3)], 1)); q.a = np.interp(z, [0, .75, 2.2], [.15, .35, .60]); q.w[:] = .9; q.k[:] = k; L += [ribbon([p - V(0, 0, .1), p + d * .02 + V(0, 0, h * .6), e], .036, '#1f4a80', '#4a8ac0', pol(a + 90), (0, .9), k, False), at(q, e, R(0, 0, a) @ R(0, 14, 0))]
    return fuse(L + [ribbon([p, p + pol(a, 50, .2), p + pol(a, 22, .42)], [.04, .17, .02], '#1f3f78', '#3a9ab8', pol(a + 180, 40), (0, .7), .1 * i, True) for i, (p, a) in enumerate(zip(scatter(9, .28, 255), np.arange(9) * 100.0))])
MAKE['moonflower_c'] = moonflower_c
def shine(r, col): s = ball((0, 0, 0), r * 1.1, col, 5, 3); s.a[:] = .08; return s
MAKE['bush_a'] = lambda: bush([(-.10, 0, .66, .78, .72, .74), (.62, -.10, .44, .56, .52, .52), (-.72, .12, .40, .52, .50, .46), (.10, -.52, .32, .46, .40, .38)], ('#1c2f74', '#1a6684', '#1f9a92', '#54d0b0', '#a4f0cc'), 160, .355, 261, heads=[shine(.055, TEAL), shine(.045, '#c8fff0')], nh=14)
MAKE['bush_b'] = lambda: bush([(0, 0, .82, .56, .54, .76), (.46, .05, .55, .48, .46, .56), (-.46, -.08, .52, .48, .46, .52), (.05, -.42, .36, .44, .38, .40)], ('#2a226e', '#4a3a9a', '#7a56c4', '#b48aea', '#e0bcfa'), 170, .34, 262, droop=-.4, aspect=.58, heads=[head('cup', .15, '#ff8ade', '#fff0b0', i, a=.35) for i in range(2)], nh=11)
def vines():      # a curtain from nought down to six metres
    g = rng(263); L = []
    for i in range(7):
        x, y = (i - 3) * .42 + g.uniform(-.10, .10), g.uniform(-.30, .30); l = (3.9, 5.5, 4.8, 6.0, 5.1, 5.7, 3.6)[i]; k = g.rand(); Q = [V(x + .16 * math.sin(z * 1.1 + i), y + .10 * math.cos(z * .9 + i), -z) for z in np.linspace(-.1, l, 8)]; L.append(ribbon(Q, [.13, .10, .05], '#34489a', '#2f9ab0', pol(g.uniform(200, 340)), (0, 1), k, True)); m = int(l * 2.1); T = (np.arange(m) + .6) / m; P = [along(Q, t) for t in T]; D = [pol(j * 137 + i * 40, -48) for j in range(m)]; f = kites(P, D, [unit(pol(j * 137 + i * 40, 42)) for j in range(m)], .40 * (1.15 - .4 * T), .52 * (1.15 - .4 * T), '#24689a', '#4fd4b8', .45, .12, 1, 1, k, .3); w = np.repeat(T, 5); f.w = w; f.c = mix(f.c, np.broadcast_to(C('#7ff5dc'), f.c.shape), w * .6 * np.tile([0, .6, 1, 1, .6], m)); f.a = 1 - .55 * w * np.tile([0, .6, 1, 1, .6], m); L.append(f)
        for j in range(3): t = (.38, .68, .97)[j]; p = along(Q, t); b = at(head('cup' if (i + j) % 2 else 'star', .18, ('#ff7cd8', '#8af0ec')[(i + j) % 2], '#ffe08a', j, a=.40, n=5), p + V(0, -.06, 0), R(0, 0, g.uniform(-60, 60)) @ R(105, 0, 0)); b.w[:] = t; b.k[:] = k; L.append(b)
    return fuse(L), dict(ground=None, ao=.4)
MAKE['vines_a'] = vines
def lily():
    b = waterlily(.30, '#7af0f0', '#fff0a0', 4, .30, .10); return fuse([at(pad(.46, 11, '#1c5a88', '#38b0a8'), (-.26, .10, 0)), at(pad(.34, 12, '#23508a', '#5a8ad8'), (.44, .22, .01)), at(pad(.24, 13, '#1c5a88', '#38b0a8'), (.30, -.42, 0)), at(b, (.02, -.10, .03)), at(waterlily(.15, '#ff9ce4', '#fff0a0', 5, .30, .10), (-.42, -.34, .01))]), dict(ao=.4, low=.1, sun=.25, edge=.15)
MAKE['lily_a'] = lily
# ---------------------------------------------------------------- roots, stones, wood
def root_a():      # an arch of three roots wound together
    w = Wood(271); T = np.linspace(0, 1, 9); arc = lambda t, o, k=1.0: V(-3.0 + 6.0 * t, .32 * math.sin(t * 9 + o) * k, -1.0 + 3.75 * math.sin(math.pi * (t * .96 + .02)) ** .62 + .20 * math.cos(t * 9 + o) * k); w.limb([arc(t, 0) for t in T], [.62, .50, .42, .38, .36, .38, .42, .48, .60], .1, 26); w.limb([arc(t, 2.1) for t in T], [.42, .34, .28, .26, .25, .26, .28, .32, .40], .08, 26); w.limb([arc(t, 4.2) for t in T], [.30, .25, .21, .19, .18, .19, .21, .24, .30], .08, 26)
    for a, y, l in (((-2.75, 0, .5), 210, 1.6), ((-2.7, -.1, .5), 285, 1.3), ((2.75, 0, .5), -30, 1.6), ((2.7, 0, .5), 60, 1.2), ((2.75, -.1, .3), 262, 1.2)): a = V(*a); w.limb([a, a + pol(y, 0, l * .5) - V(0, 0, .15), a + pol(y, 0, l) - V(0, 0, .95)], [.32, .24, .12], .2, 7)
    b = w.skin(1500, BARK, BLIGHT, BDARK, .055, gnarl=0, moss=MOSS, mossy=.95, k=.85, sway=0); hit = onto(b); L = [b]; g = rng(5)
    for i, x in enumerate((-1.7, -1.0, -.3, .5, 1.1, 1.8)): q = hit((x, 0, .4), (0, 0, 1)); h = g.uniform(.5, 1.05) * (1 if abs(x) > .8 else .55); L += [ribbon([q[0] + [0, 0, .1], q[0] - [.05, 0, h * .5], q[0] - [0, 0, h]], [.13, .15, .04], '#2a5a90', '#58d0c0', (0, -1, .1), (0, .9), g.rand(), True)] + ([spark(q[0] - [0, 0, h + .05], .07, (TEAL, PINK)[i % 2], .05, .9)] if i % 2 == 0 else []) if q is not None else []
    L += [fungi(b, 8, .5, 1.6, .24, 271, centre=(-2.6, 0), arc=(230, 330)), fungi(b, 4, .5, 1.6, .22, 272, centre=(2.6, 0), arc=(230, 330))]; return fuse(L)
MAKE['root_a'] = root_a
def root_b():      # one great root that dives, rises and dives again
    w = Wood(273); w.limb([(-3.2, .5, -1.0), (-2.85, .4, .4), (-2.0, .15, 1.95), (-.6, 0, 2.95), (.9, -.1, 2.75), (1.9, 0, 1.6), (2.5, .1, .5), (3.2, .3, -.9)], [.85, .72, .56, .48, .46, .48, .55, .62], n=26); w.limb([(-1.0, 0, 2.9), (.1, .45, 3.35), (1.1, .9, 2.4), (1.5, 1.2, .9), (1.6, 1.45, -.8)], [.26, .28, .25, .24, .26], .12, 14); w.limb([(-2.3, .2, 1.4), (-2.2, -.6, 1.2), (-1.9, -1.2, .3), (-1.7, -1.4, -.7)], [.28, .24, .20, .16], .14, 10); w.limb([(2.1, 0, 1.2), (2.7, -.6, .7), (3.0, -1.1, -.5)], [.24, .18, .12], .14, 7); w.limb([(-.2, 0, 3.1), (-.35, -.1, 3.65), (-.1, -.15, 4.05), (.25, -.1, 4.0)], [.16, .11, .08, .04], .1, 9)
    b = w.skin(1400, BARK, BLIGHT, BDARK, .055, gnarl=0, moss=MOSS, mossy=.95, k=.85, sway=0); hit = onto(b); L = [b, fungi(b, 9, .6, 1.8, .30, 273, centre=(-2.4, .3), arc=(220, 320)), fungi(b, 4, .4, 1.2, .24, 274, centre=(2.5, .1), arc=(230, 310))]
    for i, x in enumerate((-.9, -.5, -.05)): q = hit((x, 0, 9), (0, 0, -1)); L += [at(cap((.34, .24, .28)[i], (.16, .11, .13)[i], '#23a8c0', '#cfd0f4', None, TEAL, 7, (.1 * (i - 1), -.05), i, .6, .45, .10), q[0])] if q is not None and q[0][2] < 3.6 else []
    k = w.L[-1][0][-1]; L += [ribbon([k + V(0, 0, .02), k - V(0, 0, .55)], .035, '#2f4a90', '#6fd8d0', (0, -1, 0), (.2, .9), .4, False), spark(k - V(0, 0, .66), .12, '#ffe6b0', .05, .9)]; return fuse(L)
MAKE['root_b'] = root_b
STONE = '#938fd2'
def crystals_(n, h, seed, cols=(TEAL, '#8ab8ff', PINK)):
    """a few small crystals of 20 faces each, for a stone's foot"""
    g = rng(seed); L = []
    for i in range(n):
        k = (1, .72, .5, .4)[i % 4] * h; A = (np.arange(5) + g.uniform(-.15, .15, 5)) / 5 * TAU; q = np.stack([np.cos(A), np.sin(A)], 1) * k * .22; s = loft(np.array([np.concatenate([q * m, np.full((5, 1), z)], 1) for m, z in ((.7, -.12), (1, k * .55))]), cols[i % len(cols)], (False, (k * .05, 0, k))).facet(); s.normals(); z = np.clip(s.p[:, 2] / k, 0, 1); t = np.repeat(g.uniform(-.25, .25, len(s.p) // 3 + 1), 3)[:len(s.p)]; c = C(cols[i % len(cols)]); s.c = mix(np.broadcast_to(dusky(c, .9), s.p.shape), np.broadcast_to(sunny(c, .8), s.p.shape), np.clip(.25 + z * .6 + t, 0, 1)); s.a = np.clip(.62 - .45 * z, .1, 1); b = i * 2.3; L.append(at(s, pol(math.degrees(b), 0, .20 * h * (i > 0) * 1.6), aim((.35 * math.cos(b) * (i > 0), .35 * math.sin(b) * (i > 0), 1))))
    return fuse(L)
def stones(L, seed, col=STONE, moss=MOSS, t=9): return fuse([tones(at(rock(z, seed + i, C(col), t_, t, .07, moss, m, .25, edge=31, light='#d0ccff'), (*p, 0), r if isinstance(r, tuple) else (0, 0, r)), seed + i, .06) for i, (z, p, r, t_, m) in enumerate(L)])
def small(x, y, h, r, i): return at(cap(h, r, ('#23a8c0', '#d04cb8')[i % 2], '#cfd0f4', None, (TEAL, PINK)[i % 2], 7, (.1 * (-1) ** i, -.1), i, .6 + .4 * (i % 2), .45, .10), (x, y, 0))
def rock_a(): b = stones([((1.4, 1.15, 1.2), (0, 0), (9, -12, 0), 420, .5), ((.65, .55, .45), (-.80, -.35), 40, 150, .5)], 281); return fuse([b, small(.55, -.62, .26, .12, 0), small(.74, -.50, .17, .085, 2), at(crystals_(3, .42, 281), (-.28, -.66, -.05)), skirt(b, 6, 1, .28, TUFT)])
MAKE['rock_a'] = rock_a
def rock_b(): b = stones([((.9, .8, 1.8), (.1, .05), (5, 13, 10), 360, .4), ((.8, .7, .8), (-.6, -.1), (0, -10, 60), 240, .5)], 284); r = runes(b, [(.02, .75)], .42, PINK, .10, .16, seed=4); return fuse([b, r, small(-.35, -.62, .22, .10, 1), skirt(b, 6, 2, .30, TUFT)])
MAKE['rock_b'] = rock_b
def rock_c():      # flat; a glowing snail is on its way over it
    b = stones([((1.9, 1.4, .8), (0, 0), (0, 8, 0), 440, .5), ((.5, .45, .4), (.95, -.45), 70, 130, .5)], 287); p, n = onto(b)((.1, -.15, 9), (0, 0, -1)); s = snail(1.05, '#4fe0d8', '#b8a8f0'); s.a = np.where(s.c[:, 1] > .75, .30, 1.0); return fuse([b, at(s, p, aim(n) @ R(0, 0, 160)), skirt(b, 6, 3, .28, TUFT)])
MAKE['rock_c'] = rock_c
def boulder_a(): b = stones([((3.2, 2.7, 3.2), (0, 0), (0, 10, 0), 620, .6), ((1.4, 1.2, 1.2), (-1.7, -.6), 30, 190, .5)], 291); hit = onto(b); L = []; [L.append(at(cap(h, r, '#23a8c0', '#cfd0f4', None, TEAL, 7, (.05, -.08), i, .6, .45, .10), hit((x, y, 9), (0, 0, -1))[0])) for i, (x, y, h, r) in enumerate(((.3, -.1, .44, .20), (.65, .1, .30, .14), (0, .25, .24, .12)))]; return fuse([b, L, fungi(b, 5, .5, 1.5, .34, 291, (PINK,), arc=(250, 300)), small(1.35, -1.35, .42, .19, 0), small(1.62, -1.22, .28, .13, 2), at(crystals_(3, .55, 291), (-.95, -1.45, -.05)), skirt(b, 9, 5, .36, TUFT)])
MAKE['boulder_a'] = boulder_a
def log_a():
    w = Wood(293); w.limb([(-2.0, .1, .46), (-.8, -.08, .50), (.6, .06, .44), (2.0, -.10, .40)], [.52, .50, .46, .40], n=10); w.limb([(.9, 0, .7), (1.1, -.35, 1.15), (.95, -.5, 1.45)], [.16, .12, .08], .1, 6); w.limb([(-.9, .1, .3), (-1.1, .75, .10), (-1.2, 1.0, -.25)], [.15, .11, .07], .1, 5); w.limb([(-2.8, .14, .46), (-1.0, 0, .50)], [.38, .33], .02, 6, cut=True); b = w.skin(620, BARK, BLIGHT, BDARK, .048, gnarl=0, moss=MOSS, mossy=.85); glow(b, '#54e8d8', .35, ss(.44, .32, np.hypot(b.p[:, 1] - .08, b.p[:, 2] - .47)) * ss(-.8, -1.1, b.p[:, 0])); hit = onto(b); M = [at(cap(h, r, ('#d04cb8', '#23a8c0')[i % 2], '#cfd0f4', None, (PINK, TEAL)[i % 2], 7, (.06 * i, -.1), i, .7, .45, .10), hit((x, y, 5), (0, 0, -1))[0]) for i, (x, y, h, r) in enumerate(((-.3, -.05, .36, .17), (0, .12, .24, .11), (-.62, .08, .20, .10), (.4, -.08, .16, .08)))]; e = at(ends_of(0, .37, 3, '#b89ae0', '#6a4f9c', 9), (2.10, -.10, .40), aim((1, -.08, -.03))); return fuse([b, e, M, fungi(b, 5, .3, .7, .20, 293, (TEAL,), centre=(-.2, 0), arc=(255, 285)), skirt(b, 7, 7, .30, TUFT, arc=(185, 355))])
MAKE['log_a'] = log_a
def stump_a():
    w = Wood(295); w.limb([(0, 0, -.1), (0, 0, .3), (.03, 0, 1.3)], [.72, .64, .60], n=6); w.roots(7, .70, 1.0, 295, h=.5, down=.4, thick=.42); b = w.skin(480, BARK, BLIGHT, BDARK, .045, gnarl=.08, moss=MOSS, mossy=.55); b.p[:, 2] = np.where(b.p[:, 2] > .72, .72 + (b.p[:, 2] - .72) * .02 - .10 * b.p[:, 0], b.p[:, 2]); b.normals(); b = crisp(b, 50); t = at(ends_of(0, .57, 5, '#b89ae0', '#6a4f9c', 12), (0, 0, .755), (0, 5.7, 0)); return fuse([b, t, at(cap(.42, .20, '#23a8c0', '#cfd0f4', None, TEAL, 7, (.05, -.05), 1, .6, .45, .10), (.10, .05, .74)), at(cap(.26, .12, '#23a8c0', '#cfd0f4', None, TEAL, 7, (-.12, -.1), 2, .6, .45, .10), (-.18, -.05, .76)), fungi(b, 4, .25, .45, .20, 295, (PINK,), arc=(250, 290)), skirt(b, 6, 8, .26, TUFT)])
MAKE['stump_a'] = stump_a
def crystal(n, h, r, cols, seed): b = rock((h * .95, h * .8, h * .42), seed, STONE, 260, 9, .08, MOSS, .5, .35, light='#d0ccff'); return fuse([b, at(crystals(n, h, r, cols[0], .55, seed, 6, .30, .2, cols), (0, 0, .02)), skirt(b, 5, seed, .24, TUFT)])
MAKE['crystal_a'] = lambda: crystal(6, 1.15, .20, ['#4fe4e0', '#3fb4f0', '#7af5d8'], 301)
MAKE['crystal_b'] = lambda: crystal(7, 2.0, .32, ['#ff7ad8', '#c06af0', '#ff9ce8'], 306)
def fairy(blocks, tris, seed, places, h, col, heads=(), nh=0): b = hewn(blocks, tris, '#a09ce0', .055, .05, .04, '#dcd6ff', MOSS, .5, 32, None, seed, 8, -.7, (.80, .98)); return fuse([b, runes(b, places, h, col, .08, .17, .018, seed), skirt(b, 6, seed, .26, TUFT)]), b
def fairy_a(): s, b = fairy([((0, 0, .85), (.42, .26, 1.45), (0, 9, 8), 41, .35), ((.45, -.2, 0), (.28, .24, .35), (0, 0, 30), 42)], 420, 311, [(-.08, .55), (.0, 1.05), (.08, 1.55)], .34, PINK); return fuse([s, small(-.52, -.25, .24, .11, 1), small(-.68, -.12, .15, .08, 3)])
MAKE['fairy_stone_a'] = fairy_a
def fairy_b():      # somebody lives in it
    s, b = fairy([((0, 0, .62), (.62, .48, 1.15), (0, -5, 5), 43, .30)], 440, 312, [(.02, 1.30)], .30, TEAL); hit = onto(b); p, n = hit((-.05, -9, .34), (0, 1, 0)); M = facing(n); D = [turn([(.23, 0), (.23, .05), (.17, .06), (.17, .03), (0, .03)], 10, '#c07a4a')]; d = at(D[0], (0, 0, 0), R(90, 0, 0)); d.c = np.where((np.hypot(d.p[:, 0], d.p[:, 2]) < .19)[:, None], C('#a5503a'), C('#e2b373')); q = hit((.30, -9, .62), (0, 1, 0)); L = [at(d, p, M, (1, 1, 1.15)), at(ball((.08, -.06, 0), .025, 'gold', 5, 4), p, M)]
    if q is not None: v = turn([(.10, 0), (.10, .03), (0, .03)], 7, '#ffd86a'); v.a[:] = .06; L.append(at(at(v, (0, 0, 0), R(90, 0, 0)), q[0], facing(q[1])))
    return fuse([s, L, at(rock((.34, .22, .10), 5, '#b0a8e4', 70, 6, .1), (-.02, -.72, -.02)), small(.60, -.45, .30, .14, 0)])
MAKE['fairy_stone_b'] = fairy_b
def fairy_c(): s, b = fairy([((0, 0, 1.0), (.36, .30, 1.35), (0, -10, 0), 45, .25), ((-.50, .05, 1.95), (.55, .26, .28), (0, -24, 6), 46), ((.40, -.15, .1), (.30, .28, .5), (0, 0, 20), 47)], 520, 313, [(.10, .50), (.02, 1.0), (-.08, 1.5)], .34, TEAL); L = []; hit = onto(b); k = hit((-.85, 0, 1.2), (0, 0, 1)); L = [ribbon([k[0] + [0, 0, .03], k[0] - [0, 0, .42]], .03, '#2f4a90', '#6fd8d0', (0, -1, 0), (0, .8), .4, False), spark(k[0] - [0, 0, .50], .085, '#ffe6b0', .05, .8)] if k is not None else []; return fuse([s, L, small(.62, -.42, .22, .10, 1)])
MAKE['fairy_stone_c'] = fairy_c
def fairy_arch():      # two horns of stone that hold a light between their tips; flowers have climbed them
    B = []; n = 6
    for sd in (-1, 1):
        for i in range(n): t = i / (n - 1); a = math.radians(8 + 72 * t ** 1.1); x = sd * (2.1 * math.cos(a * .98) + .08); z = -.35 + 4.35 * math.sin(a) ** .92; q = .44 * (1 - .46 * t); B.append(((x, .05 * sd, z), (q, q * .9, .58 - .10 * t), (0, -sd * (math.degrees(a) * .95 - 6), 6 * sd * (i % 2)), 50 + i + (n if sd > 0 else 0)))
    b = hewn(B, 1100, '#a09ce0', .065, .05, .04, '#dcd6ff', MOSS, .5, 32, None, 321, 8, -.8, (.84, 1.0)); r = runes(b, [(-1.95, 1.0), (-1.78, 1.75), (1.95, 1.0), (1.78, 1.75), (-1.35, 2.75), (1.35, 2.75)], .34, TEAL, .08, .17, .018, 6); c = at(gem(.95, .22, 6, PINK, .4, .5, seed=3, a=.12, foot=.35), (0, 0, 3.75)); hit = onto(b); L = []; g = rng(4)
    for sd in (-1, 1):
        for i in range(13):
            t = i / 12; a = math.radians(6 + 64 * t); x = sd * (2.15 * math.cos(a) + .1); z = .1 + 4.0 * math.sin(a); q = hit((x + sd * .16 * math.sin(i * 1.4), -9, z), (0, 1, 0))
            if q is None: continue
            L.append(kites([q[0] + q[1] * .05] * 2, [V(sd * .4 * (-1) ** i, 0, .8), V(-.6 * (-1) ** i, 0, -.5)], [unit(q[1] + [0, 0, .3])] * 2, .26, .34, '#1c5a86', '#3fc4a8', .45, .15, .4, .1, g.rand(), .3))
            if i % 3 == 1: L.append(at(head('star', .15, ('#e8f4ff', '#ff9ce4')[i % 2], '#ffd86a', i, a=.28, n=6), q[0] + q[1] * .10, facing(q[1]) @ R(80, 0, 0)))
    return fuse([b, r, c, L, skirt(b, 8, 9, .32, TUFT)])
MAKE['fairy_arch_a'] = fairy_arch
SILK = '#dcd6ff'
def web(seed, n, rings, tilt, drop=.35, gap=()):
    """5 x 5, standing in the plane of x and z, its lowest threads at y 0"""
    g = rng(seed); c = V(tilt * .3, 0, 2.6 + tilt * .2); A = np.arange(n) / n * TAU + g.uniform(-.12, .12, n) + .2; R_ = np.minimum(2.45 / np.maximum(np.abs(np.cos(A)), 1e-3), 2.5 / np.maximum(np.abs(np.sin(A)), 1e-3)) * g.uniform(.94, 1.0, n); E = [V(math.cos(a), 0, math.sin(a)) for a in A]; L = []; bul = lambda u: V(0, .32 * (1 - u ** 2), 0)
    def thread(p, q, w, k=.5, a=.55): s = fuse([ribbon([p, q], w, SILK, SILK, (0, -1, 0), (0, 0), k, False), ribbon([p, q], w * .8, SILK, SILK, unit(np.cross(q - p, (0, 1, 0))), (0, 0), k, False)] if w > .055 else [ribbon([p, q], w, SILK, SILK, (0, -1, 0), (0, 0), k, False)]); s.a[:] = a; s.n = np.broadcast_to(V(0, -.8, .6), s.p.shape).copy(); return s
    for e, r in zip(E, R_): L.append(thread(c + bul(0), c + e * r, .062))
    for j in range(1, rings + 1):
        u = (j / (rings + .4)) ** .85
        for i in range(n):
            if (i, j) in gap: continue
            k = (i + 1) % n; p, q = c + E[i] * R_[i] * u + bul(u), c + E[k] * R_[k] * u + bul(u); m = (p + q) / 2 + (c - (p + q) / 2) * .10 + V(0, .02, 0); L += [thread(p, m, .042), thread(m, q, .042)]
            if g.rand() < .16: L.append(spark(m, .045, (TEAL, '#e8f0ff')[g.randint(2)], .05, 0))
    return fuse(L), c
def web_a(): s, c = web(331, 11, 6, 0); return s, dict(ground=None, ao=0, low=.1)
MAKE['web_a'] = web_a
def web_b():      # torn, and something small was wrapped up in it
    s, c = web(332, 10, 6, 1.0, gap=((1, 4), (1, 5), (2, 5), (2, 6), (1, 6), (0, 6), (7, 6), (6, 6), (6, 5))); q = turn([(.03, -.34), (.14, -.24), (.20, 0), (.15, .22), (.04, .34)], 8, SILK, bump=lambda A, z: .08 * np.sin(A * 3 + z * 20)); p = c + V(-1.05, .10, -.75); e = [at(kites([(0, 0, 0)], [(x, 0, .8)], [(0, -1, .2)], .12, .26, '#7a4fc0', '#ff9ce4', .5), p + V(0, -.04, .28)) for x in (.7, -.7)]; [z.w.__setitem__(slice(None), 0) for z in e]; return fuse([s, at(q, p, (0, 24, 0))] + e), dict(ground=None, ao=.2, low=.1)
MAKE['web_b'] = web_b
def cocoon():      # a boot sticks out; whoever wore it was tall
    q = turn([(.10, -.12), (.30, .05), (.44, .45), (.47, .85), (.40, 1.25), (.24, 1.58), (.10, 1.80)], 12, '#d6cef8', bump=lambda A, z: .07 * np.sin(A * 3 + z * 7)); q = bend(q, lambda p: p + np.stack([.12 * np.sin(p[:, 2] * 1.7), 0 * p[:, 0], 0 * p[:, 0]], 1)); q.a[:] = .85; hit = onto(q); L = [q]; g = rng(4)
    for i in range(7):      # bands of silk wound about it
        z0 = .15 + i * .22; t = (-1) ** i * 24; P = []
        for a in np.linspace(0, 330, 10): h = hit(V(.05, 0, z0 + .14 * math.sin(math.radians(a) + i)) + pol(a, 0, 3), -pol(a)); P.append(h[0] + h[1] * .015) if h is not None else None
        if len(P) > 3: s = pipe(P, [.02, .036, .036, .02], 3, 9, '#f4f0ff', ends=(None, None)); s.a[:] = .6; s.w[:] = 0; L.append(s)
    for a, z, l in ((20, .1, 1.0), (160, .15, 1.1), (265, .1, .9), (100, .1, .9)): L.append(ribbon([V(.05, 0, z + .35) + pol(a, 0, .25), pol(a, 0, .25 + l) - V(0, 0, .15)], [.16, .05], SILK, SILK, (0, 0, 1), (0, 0), .5, False)); L[-1].a[:] = .7
    for a, l in ((40, .55), (200, .5), (300, .5)): L.append(ribbon([V(.10, 0, 1.55) + pol(a, 0, .05), V(.12, 0, 1.75) + pol(a, 62, l)], [.10, .04], SILK, SILK, pol(a + 90), (0, 0), .5, False)); L[-1].a[:] = .7
    h = hit((.05, -4, .62), (0, 1, 0))
    c = fuse([pipe([(0, .15, .02), (0, -.12, 0), (0, -.24, -.02)], [.085, .08, .085], 7, 4, '#a5503a', ends=(None, 'flat')), pipe([(0, -.24, -.10), (0, -.27, .05), (0, -.29, .24)], [.075, .07, .055], 7, 4, '#8a3f34', .7, (0, -1, 0))]); L.append(at(c, h[0], (-8, 12, 14), 1.25)); L.append(at(at(turn([(.105, 0), (.115, .035), (.10, .07)], 8, 'amber'), (0, 0, 0), R(90, 0, 0)), h[0] + V(0, -.06, 0), (-8, 12, 14), 1.25)); s = fuse(L); s.w[:] = 0; return s
MAKE['cocoon_a'] = cocoon
for q in ('gleamcaps_a gleamcaps_b glowfern_a glowfern_b moonflower_a moonflower_b moonflower_c').split(): MAKE[q] = (lambda f: lambda: (f(), {**BLOOM, 'ao': .5}))(MAKE[q])
if __name__ == '__main__': run('moonwhisper', MAKE)
