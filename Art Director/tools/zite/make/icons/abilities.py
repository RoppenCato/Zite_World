"""The icons of all skills: w_* the warrior's, m_* the magician's. See paint.py; run by make.py."""
from paint import *
ICONS = {}
def icon(*names):
    def f(fn):
        for n in names: ICONS[n] = fn
        return fn
    return f
METALWARM = dict(key=('#fff0dc', .85), rl=('#ff9a4a', 1.5), rr=('#ff6a2a', 1.2), amb=('#c8b0ff', .75))
METALCOLD = dict(key=('#eef4ff', .85), rl=('#6ab8ff', 1.5), rr=('#4a7aff', 1.3), amb=('#a8c0ff', .8))
def cracks(p, x, y, n=7, r=1.3, col='amber', seed=3, squash=.45, w=.05, core='#fff4c8', k=1.0, a0=0, a1=360):
    """the ground breaking open from a point: jagged lines that glow"""
    g = rng(seed); m = np.zeros((N, N), F); far = np.zeros((N, N), F)
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + g.uniform(.2, .8)) / n); q = [(x, y)]; L = r * g.uniform(.6, 1.1); s = 7
        for j in range(1, s + 1): t = j / s; b = a + g.uniform(-.38, .38); q.append((x + math.cos(b) * L * t, y + math.sin(b) * L * t * squash))
        d, _ = stroke(q, [w, w * .7, w * .35, .001]); m = np.maximum(m, cover(d, .006)); far = np.maximum(far, np.exp(np.minimum(d, 0) / .05))
        if g.rand() < .7: j = g.randint(2, 5); c = np.array(q[j]); e = c + np.array([math.cos(a + g.choice([-1, 1]) * .8), math.sin(a + g.choice([-1, 1]) * .8) * squash]) * L * .35; d, _ = stroke([c, (c + e) / 2 + g.uniform(-.04, .04, 2), e], [w * .5, w * .3, .001]); m = np.maximum(m, cover(d, .006)); far = np.maximum(far, np.exp(np.minimum(d, 0) / .035))
    p.dark(blur(m, .02) * 1.5, .7); p.add(far, col, .9 * k); p.over(m, C(col) * 1.6 * k); p.add(blur(m, .004) ** 3, core, 1.8 * k); return p
def ground(p, y, col='#3a2434', lit='#a8602a', seed=4, rough=.05):
    """broken ground below y"""
    n = fbm(X * 3, X * 0 + seed, seed, 3); m = ss(.01, -.01, Y - (y + (n - .5) * rough * 4)); r = ridge(X * 2.4, Y * 6, seed, 4); p.over(m, ramp(np.clip(r * .9 - .25 + ss(-1.1, y, Y) * .25, 0, 1), [(0, (.004, .002, .01)), (.55, col), (1, lit)])); return p
def rocks(p, L, cols=('#241430', '#6a4a6a', '#d8a07a'), seed=3):
    """stones thrown about: (x, y, size, turn)"""
    for i, (x, y, s, a) in enumerate(L):
        g = rng(seed + i); n = 7; q = [(math.cos(t) * g.uniform(.75, 1.1), math.sin(t) * g.uniform(.65, 1.0)) for t in np.arange(n) / n * TAU]; q = place(q, x, y, s, a); c = np.array([x, y]) + np.array([-.25, .3]) * s * .8; w = poly(q); p.dark(samp(blur(w, .03), X - .03, Y + .04), .5)
        for j in range(n):
            f = poly([q[j], q[(j + 1) % n], c]); m = (q[j] + q[(j + 1) % n]) / 2 - [x, y]; l = np.clip((-m[0] * .55 + m[1] * .8) / s * .8 + .45, 0, 1); p.over(f, ramp(np.full((N, N), l) + (fbm(X * 9, Y * 9, j) - .5) * .3, [(0, cols[0]), (.5, cols[1]), (1, cols[2])]))
    return p
def bust(p, *a, **k): return p.obj(*a, **k)
def burst(p, x, y, r=.8, n=12, col='amber', core='#fffbe0', k=1.0, seed=3, inner=.32):
    """the star of a blow"""
    g = rng(seed); q = []
    for i in range(n): a = 360 * i / n + g.uniform(-7, 7); L = r * g.uniform(.55, 1.1); q += [(x + math.cos(math.radians(a)) * L, y + math.sin(math.radians(a)) * L), (x + math.cos(math.radians(a + 180 / n)) * r * inner, y + math.sin(math.radians(a + 180 / n)) * r * inner)]
    m = poly(q); d = np.hypot(X - x, Y - y) / r; p.add(blur(m, .06), col, 1.0 * k); p.over(blur(m, .004), ramp(np.clip(1.15 - d * 1.05, 0, 1), [(0, C(col) * .7), (.5, C(col) * 1.5), (.9, C(core) * 2.4)]), min(1, k)); return p
# ================================================================ warrior
@icon('w_attack')
def _(p=None):
    p = P('#0e1428', '#5a7ab8', at=(.1, .1), k=.9); p.slash(-.55, -.62, 1.62, 4, 96, .62, '#6a9ae8', '#ffffff', .8, seed=3); p.obj('sword', -.04, -.02, 1.22, **METALCOLD); p.flare(.52, .56, .5, '#cfe4ff', .8, thin=.04); return p
@icon('w_crushing_blow')
def _():
    p = P('#1e0806', '#b8440e', at=(-.15, -.35), k=.9); burst(p, -.28, -.52, 1.05, 13, '#ff8a1e', seed=5); p.obj('warhammer', .12, .10, 1.28, rot=93, **METALWARM); rocks(p, [(-.80, -.05, .10, 20), (.40, -.80, .12, 50), (-.15, -.93, .09, 5), (-.86, .38, .07, 5)]); p.sparks(46, 'amber', 1.8, -.28, -.52, 1.2, tail=.10, vel='out'); return p
@icon('w_war_cry')
def _():
    p = P('#260604', '#c83a0c', at=(.5, .15), k=.9); p.rays(.30, .10, 9, '#ffb42e', .9, .25, 1.6, a0=-50, a1=62)
    for i, r in enumerate((.36, .60, .86, 1.14)): p.ring(.10, .06, r, .066 - i * .008, '#ffc03a', 1.5 - i * .14, a0=-46, a1=60, glow=.12)
    p.obj('horn_war', -.34, -.14, .90, rot=14, **METALWARM); return p
@icon('w_charge')
def _():
    p = P('#1c0c06', '#d8741a', at=(.35, .1)); p.speed(8, 26, '#ffb85a', .9, w=(.01, .045), L=(.7, 1.7), x=-.35); p.obj('fig_charge', .10, -.02, 1.08, flip=True, rot=-8, key=('#ffe0b8', .5), rl=('#ff9a3a', 1.6), rr=('#ffd88a', 2.4), amb=('#8a4a6a', .6), aura=('#ff8a1e', .8, .08), sat=1.1); p.sparks(30, 'amber', 1.4, -.5, -.6, .7, tail=.12, vel=(-1, .1)); return p
@icon('w_open_wounds')
def _():
    p = P('#14040a', '#5a0c1a', k=.8)
    for i, (x, w) in enumerate(((-.42, .115), (.04, .145), (.50, .115))): p.cut((x + .30, .93 - abs(i - 1) * .10), (x - .34, -.72 + abs(i - 1) * .10), w, '#ff1a2a', '#ffb09a', .9, .06, dark='#1a0008', glow=.12)
    p.drops([(-.72, -.70, .13, 270), (-.33, -.86, .11, 270), (.20, -.74, .15, 270), (-.24, -.52, .08, 270)], '#d80c20', '#ffb0a0'); return p
@icon('w_hamstring')
def _():
    p = P('#0c0a1c', '#4a4a7a', at=(0, .3), k=.75); p.obj('boot', .06, .10, 1.16, flip=True, key=('#eef0ff', .7), rl=('#8aa0ff', 1.2), rr=('#ff4a3a', 1.4), amb=('#a8a0e0', .7)); p.cut((-1.0, .02), (1.0, -.30), .125, '#ff1e2a', '#fff0e0', 1.2, -.10, dark='#2a0008', glow=.13); p.drops([(-.22, -.42, .12, 270), (.18, -.55, .15, 270), (.52, -.60, .10, 270), (-.02, -.76, .08, 270)], '#e01020'); return p
@icon('w_cyclone')
def _():
    p = P('#200610', '#a8241a', k=.8); p.slash(0, -.02, .92, 20, 190, .42, '#ff5a1e', '#fff2c8', .75, ry=.50, tilt=16, seed=4); p.obj('greatsword', .0, .0, 1.10, rot=-62, key=('#fff0e0', .85), rl=('#ff8a3a', 1.6), rr=('#ff4a2a', 1.4)); p.slash(0, -.02, .95, 185, 372, .46, '#ff6a22', '#fff6d8', 1.1, ry=.54, tilt=16, seed=7); p.sparks(34, 'orange', 1.4, 0, 0, 1.1, tail=.08, vel='out'); return p
@icon('w_pommel')
def _():
    p = P('#140c1e', '#6a4a9a', at=(.35, .3), k=.7); burst(p, .36, .44, 1.02, 11, '#ffc81e', seed=9); p.obj('pommel', -.14, -.20, 1.22, rot=6, **METALWARM); [p.shape(poly(star(5, .125 * k, .055 * k, x, y, a)), '#ffe04a', top='#fff6b0', bevel=.04, shadow=.6, rim='#ffffff') for x, y, k, a in ((-.66, .74, 1.5, 100), (.80, -.34, 1.5, 80), (-.12, .84, 1.1, 95), (.86, .08, 1.0, 70))]; return p
@icon('w_earthshaker')
def _():
    p = P('#1c0e0a', '#c87a1a', at=(0, -.25), k=.9); ground(p, -.42, '#4a2a2a', '#d8883a'); cracks(p, .02, -.62, 11, 1.35, '#ff9a1e', 4, .34, .05); p.obj('boot', -.02, .16, 1.06, flip=True, **METALWARM); p.ring(.02, -.62, 1.0, .05, '#ffc04a', 1.0, ry=.27, glow=.12); rocks(p, [(-.78, -.02, .13, 10), (.80, .10, .12, 40), (-.60, -.42, .09, 70), (.66, -.38, .10, 5), (.86, -.56, .08, 0)]); return p
@icon('w_headsman')
def _():
    p = P('#120206', '#7a0a12', at=(0, .1), k=.95); p.glow(0, .15, .7, '#ff2a1a', .5); p.obj('headsman_axe', .02, -.02, 1.22, rot=20, key=('#ffe0e0', .75), rl=('#ff3a2a', 1.8), rr=('#ff2a3a', 1.5), amb=('#b09ac8', .7)); p.drops([(-.62, -.28, .13, 270), (.60, -.34, .15, 270), (.44, -.70, .09, 270), (-.50, -.62, .07, 270)], '#d80c1c'); return p
@icon('w_skyfall')
def _():
    p = P('#0a2a6a', '#5ac0ff', at=(.1, .5), r=1.2, k=.9); p.rays(.2, .95, 16, '#fff0a8', .8, .1, 2.0, a0=190, a1=350); p.glow(.25, .85, .6, '#fff4c0', 1.6); p.speed(80, 16, '#ffffff', .6, w=(.01, .03), L=(.6, 1.4), y=.3); p.obj('fig_leap', -.04, -.02, 1.10, rot=-14, key=('#fff0d0', .5), rl=('#ffd86a', 1.8), rr=('#fff0c0', 2.2), amb=('#3a4a9a', .7), aura=('#ffe08a', .5, .07)); p.ring(-.1, -.95, .8, .05, '#ffd24a', 1, ry=.16); return p
@icon('w_second_wind')
def _():
    p = P('#04200e', '#2aa04a', k=.75)
    for i, (a0, a1, r, w, x, y) in enumerate(((200, 20, .88, .24, 0, -.02), (20, -160, .88, .24, 0, .02))): p.slash(x, y, r, a0, a1, w, '#6aff8a', '#f4ffd8', .9, tail=.8, seed=i + 3)
    p.obj('heart', 0, -.02, .60, key=('#fff0d8', .8), rl=('#aaff6a', 1.6), rr=('#6affb0', 1.6), aura=('#ffe06a', 1.2, .10)); p.sparks(40, '#d8ff8a', 1.6, 0, 0, 1.2); return p
@icon('w_armorbreaker')
def _():
    p = P('#1a0c08', '#c8561a', at=(.1, .1), k=.9); p.obj('breastplate', 0, -.02, 1.12, **METALWARM); q = [(.62, 1.05), (.30, .52), (.42, .30), (.04, .06), (.16, -.20), (-.22, -.50), (-.14, -.72), (-.42, -1.05)]; m = cover(stroke(q, [.02, .10, .12, .13, .11, .08, .02])[0], .008); p.dark(blur(m, .02), .9); p.over(m, '#1a0408'); p.line(q, [.0, .04, .055, .06, .05, .03, .0], ('#ffb03a', 2.0), 1.2, .14, '#ff5a0e'); [p.line(L, [.03, .001], ('#ff9a2a', 1.6), 1, .08, '#ff5a0e') for L in ([(.42, .30), (.80, .16)], [(.04, .06), (-.40, .20), (-.52, .42)], [(.16, -.20), (.50, -.40)])]; burst(p, .10, .04, .42, 9, '#ffd05a', k=.95, seed=2); return p
@icon('w_steelstorm')
def _():
    p = P('#0a1230', '#4a78d8', k=.8); [p.slash(0, 0, .97, a, a + 78, .52, '#5a9aff', '#ffffff', .55, seed=i, tail=.6) for i, a in enumerate((20, 110, 200, 290))]
    for i in range(4): t = math.radians(45 + 90 * i); p.obj('sword', math.cos(t) * .47, math.sin(t) * .47, .72, rot=90 * i, shadow=.5, **METALCOLD)
    p.glow(0, 0, .30, '#ffffff', 1.6); p.flare(0, 0, .55, '#bcd8ff', .8, 4, 0); return p
@icon('w_iron_skin')
def _():
    p = P('#10141e', '#5a7894', k=.8); p.obj('head_iron', .02, -.16, 1.35, key=('#ffffff', .85), rl=('#9ad0ff', 1.7), rr=('#ffc88a', 1.3), amb=('#b0c0e8', .9), glow=2.0); return p
@icon('w_titan')
def _():
    p = P('#2a0c02', '#ffa01e', at=(0, .25), r=1.1, k=.85); p.rays(0, .25, 18, '#ffe08a', .8, .2, 1.8); p.obj('fist_iron', 0, -.02, 1.22, key=('#fff0d8', .85), rl=('#ffc04a', 2.0), rr=('#ff8a2a', 2.0), amb=('#c8a0d0', .7), aura=('#ffd24a', 1.0, .10)); p.bolt([(-.95, .55), (-.55, .20), (-.62, -.15), (-.30, -.55)], .018, '#ffb02a', '#fffbd0', .8, branch=3, seed=4); p.bolt([(.95, .75), (.58, .35), (.68, .0), (.36, -.45)], .018, '#ffb02a', '#fffbd0', .8, branch=3, seed=8); return p
@icon('w_faultline')
def _():
    p = P('#180818', '#8a2a3a', at=(.0, .55), r=.9, k=.9); ground(p, .42, '#3a2238', '#8a5a5a'); q = [(-.05, -1.1), (.22, -.62), (-.16, -.28), (.10, .02), (-.06, .22), (.04, .44)]; d, t = stroke(q, [.40, .30, .20, .12, .07, .01]); m = cover(d, .01); p.dark(blur(m, .04) * 1.5, .8); p.heat(m * (.52 + .55 * ss(.0, .20, d)) + m * (fbm(X * 6, Y * 6) - .5) * .3, FIRE, 1.3, 1.0); p.add(np.exp(np.minimum(d, 0) / .07) * (d < 0), '#ff6a12', 1.1); p.flame(-.12, -.42, .12, .62, seed=2); p.flame(.16, -.50, .10, .50, seed=5)
    for x, y, L, w, a in ((-.62, -.95, .95, .17, 100), (.66, -.95, 1.0, .18, 80), (-.44, -.32, .62, .11, 104), (.46, -.30, .66, .11, 74), (-.28, .14, .40, .07, 100), (.28, .16, .42, .07, 78), (-.92, -.6, .6, .12, 112), (.95, -.5, .6, .12, 66)): p.shards([(x, y, L, w, a)], ('#1e0c26', '#7a4a5e', '#ffb07a'), rim='#ff8a3a', glow=.1, seed=int(a))
    return p
@icon('w_ancestors')
def _():
    p = P('#041a26', '#1a8a9a', at=(0, .2), k=.8); g = dict(key=('#8afff0', .55), amb=('#2ab8c8', 1.2), rl=('#6affea', 1.6), rr=('#aaffff', 1.6), low=None, tint='#9af0ff', sat=.2, shadow=.2, line=.2)
    for x, s, y in ((-.60, .92, .02), (.60, .92, .02)): p.obj('fig_stand', x, y, s, aura=('#2ae0d0', .5, .06), fade=(0, -.15, 0, -1.0), alpha=.75, **g)
    p.obj('fig_stand', 0, -.22, 1.32, aura=('#5affe8', .8, .07), fade=(0, -.35, 0, -1.15), alpha=.95, **g); p.smoke(ss(-.25, -.85, Y), '#3ad8d0', .55, 2.0, lit='#aaffff'); return p
@icon('w_unbroken')
def _():
    p = P('#1a0a06', '#ffb42a', at=(0, .12), r=.95, k=1.0); p.rays(0, .10, 20, '#fff0b0', .7, .2, 1.8); p.glow(0, .12, .42, '#fff8d8', 1.6); p.obj('sword', .50, .12, 1.12, rot=225, key=('#4a3a5a', .6), rl=('#ffd06a', 1.5), rr=('#ffe8a0', 1.5), amb=None, aura=('#ffd86a', .4, .05)); p.obj('fig_kneel', -.12, -.14, .98, flip=True, key=('#5a3a5a', .5), rl=('#ffb83a', 2.2), rr=('#ffe08a', 2.6), amb=('#5a2a5a', .5), low=None, aura=('#ffe08a', .6, .06)); ground(p, -.86, '#2a1420', '#c87a2a'); return p
@icon('w_worldbreaker')
def _():
    p = P('#14103a', '#6a4ae0', at=(0, .3), k=.8); p.glow(0, .2, .95, '#ffe08a', 1.1, sx=.5, sy=1.3); ground(p, -.50, '#3a2a4a', '#c8a06a'); p.obj('greatsword', 0, .20, .84, rot=225, key=('#fff0c0', .9), rl=('#ffd04a', 2.0), rr=('#ffe08a', 2.0), amb=('#ffc86a', .9), tint='#ffe0a0', glow=('#fff0b0', 2.5), aura=('#ffcf4a', 1.4, .10)); cracks(p, 0, -.66, 11, 1.25, '#ffd24a', 5, .32, .05); burst(p, 0, -.68, .62, 13, '#ffe06a', seed=3); p.ring(0, -.68, .92, .05, '#fff0a0', 1.1, ry=.24, glow=.12); rocks(p, [(-.72, -.18, .12, 10), (.74, -.10, .13, 40), (-.52, .16, .07, 70), (.58, .30, .07, 5)]); return p
@icon('w_mortal_wound')
def _():
    p = P('#16020a', '#8a0a2a', k=.9); p.glow(0, 0, .8, '#ff1a2a', .5); p.obj('greatsword', .02, .04, 1.42, rot=182, key=('#ffe8e8', .85), rl=('#ff4a4a', 1.5), rr=('#ff6a5a', 1.4)); p.obj('heart_real', -.06, -.02, .96, rot=-6, key=('#ffe0d0', .8), rl=('#ff6a4a', 1.4), rr=('#ff3a5a', 1.6), aura=('#ff2a3a', .5)); p.cut((.30, .42), (-.34, -.34), .10, '#ffd0a0', '#ffffff', 1.0, .05, glow=.12); p.drops([(-.40, -.72, .16, 270), (-.10, -.86, .10, 270), (-.68, -.66, .09, 260)], '#e01020'); return p
@icon('w_blood_frenzy')
def _():
    p = P('#1a0006', '#a80a1a', k=.85)
    for i, (a, b) in enumerate((((-.92, .60), (.92, -.56)), ((-.60, -.90), (.62, .92)), ((-.98, -.20), (.98, .22)), ((-.14, .98), (.20, -.98)))): p.cut(a, b, .115 - .012 * i, '#ff1a2a', '#fff0d0', 1.1, .05 * (-1) ** i, glow=.13)
    p.glow(0, .02, .32, '#ffe0b0', 1.8); p.sparks(46, '#ff3a2a', 1.6, 0, 0, 1.15, (.008, .028), tail=.14, vel='out'); return p
@icon('w_shield_slam')
def _():
    p = P('#0a1230', '#3a6ad8', at=(-.3, 0), k=.85); p.speed(12, 18, '#a8d0ff', .7, w=(.01, .04), L=(.6, 1.2), x=-.5); p.obj('shield_kite', -.26, -.08, 1.08, rot=-18, key=('#ffffff', .8), rl=('#7ab8ff', 1.4), rr=('#ffd86a', 2.2)); burst(p, .52, .22, .78, 12, '#ffb82a', seed=6); p.flare(.52, .22, .8, '#fff2b0', .9, 4, 15); p.sparks(34, 'gold', 1.8, .52, .22, .9, tail=.12, vel='out'); return p
def dome(p, x, y, r, col='#ffc83a', k=1.0, core='#fff8d8', hexes=True, squash=1.0):
    """a dome of light"""
    q = np.hypot(X - x, (Y - y) / squash) / r; up = ss(-.03, .03, Y - y); e = np.clip(q, 0, 1); f = (q < 1) * up; p.add(e ** 4 * f, col, 1.5 * k); p.add(np.full((N, N), .16, F) * f, col, k); p.add(np.exp(-(np.abs(q - 1) * r / .022) ** 1.3) * up, core, 1.8 * k); p.add(np.exp(-(np.abs(q - 1) * r / .11)) * up, col, .9 * k)
    if hexes:
        z = np.sqrt(np.clip(1 - e ** 2, 0, 1)) + .35; u, v = (X - x) / r / z * 2.4, (Y - y) / r / z * 2.4; a, b = u, v / .866; i = np.round(b); u2 = np.abs(((a - .5 * (i % 2)) + .5) % 1 - .5); v2 = np.abs(b - i) * .866; h = np.maximum(u2, u2 * .5 + v2 * .866); p.add(ss(.40, .49, h) * f * (.25 + e), core, .55 * k)
    p.add(np.exp(-(((X - x + r * .45) / (r * .22)) ** 2 + ((Y - y - r * .62 * squash) / (r * .10)) ** 2)), 'white', .8 * k); return p
@icon('w_aegis')
def _():
    p = P('#1c1004', '#c8861a', at=(0, -.1), k=.7); p.glow(0, -.6, .9, '#ffd25a', .9, sy=.6); p.obj('shield_kite', 0, -.24, .86, rot=0, key=('#ffe8c0', .7), rl=('#ffd05a', 1.6), rr=('#ffe8a0', 1.6), amb=('#8a7ac0', .7), shadow=.6); dome(p, 0, -.78, .93, k=.9, squash=1.72); p.ring(0, -.78, .93, .03, '#ffd24a', 1.0, ry=.16); return p
# ================================================================ magician
def orbglow(p, x, y, r, col, core='white', k=1.0): p.glow(x, y, r * 2.2, col, .7 * k); p.glow(x, y, r, col, 1.6 * k); p.glow(x, y, r * .5, core, 2.4 * k); return p
@icon('m_wand')
def _():
    p = P('#180a30', '#8a3ad8', at=(.35, .35), k=.85); p.obj('wand', -.24, -.24, 1.05, key=('#ffe8f8', .8), rl=('#ff8ae0', 1.5), rr=('#c08aff', 1.5), glow=1.5); p.flare(.48, .48, .95, '#ff9af0', 1.0, 4, 0, .045); orbglow(p, .48, .48, .17, '#ff7ae8'); p.sparks(46, '#ffb0f4', 1.6, .48, .48, .85); p.ring(.48, .48, .40, .02, '#e0a0ff', .7, glow=.05); return p
@icon('m_fireball')
def _():
    p = P('#1e0604', '#a82a06', at=(.25, -.2), k=.8); m = disc(.30, -.28, .44, .06); p.fire(m, 137, 1.75, 3.6, seed=5, core=.55, k=1.1); p.glow(.36, -.34, .42, '#ffb03a', .9); p.glow(.42, -.40, .20, '#fff4c8', 2.0); d = np.hypot(X - .30, Y + .28); p.add(np.exp(-((d - .44) / .05) ** 2) * ss(-.3, .8, (X - .3) * .7 - (Y + .28) * .7), '#ffd86a', 1.2); p.sparks(40, 'orange', 1.8, .0, .1, 1.1, tail=.10, vel=(-1, 1)); return p
@icon('m_frostbolt')
def _():
    p = P('#04123a', '#1a6ae0', at=(.2, -.1), k=.75); p.fire(disc(.26, -.24, .30, .08), 137, 1.7, 3.2, FROST, .9, seed=7, core=.25); p.shards([(-.36, .30, 1.42, .19, -43), (-.16, .42, .92, .12, -52), (-.44, .06, .88, .11, -33)], ('#0c3ab0', '#58c8ff', '#f0ffff')); p.flare(.66, -.68, .55, '#aef0ff', 1.0); p.sparks(40, 'ice', 1.5, 0, 0, 1.2, tail=.06, vel=(-1, 1)); return p
@icon('m_thunderbolt')
def _():
    p = P('#140830', '#5a2ad0', at=(0, .1), k=.8); p.smoke(ss(.35, 1.0, Y), '#3a1a7a', .9, 2.0, lit='#c8a0ff'); z = [(.30, 1.1), (-.36, .02), (.06, .06), (-.22, -1.02), (.52, .24), (.10, .20), (.62, 1.1)]; m = poly(z); p.add(blur(m, .10), '#ffcf2a', 1.3); p.add(blur(m, .03), '#ffd84a', .9); p.shape(m, '#ffd01e', shade='#ff8a0e', top='#fff27a', bevel=.09, inner=('#fff8c0', 1.0), gloss=.8, rim='#ffffff', shadow=.5); p.bolt([(-.95, .85), (-.60, .35), (-.80, .0), (-.58, -.6)], .014, '#a07aff', branch=3, seed=3); p.bolt([(.98, .5), (.72, .1), (.86, -.3), (.6, -.9)], .014, '#a07aff', branch=3, seed=6); p.flare(-.20, -.90, .45, '#fff0a0', .9); return p
@icon('m_kindled_mind')
def _():
    p = P('#1c0a3a', '#7a3ae0', at=(.1, .25), k=.8); p.rays(.10, .34, 18, '#ff9af0', .55, .3, 1.6); p.obj('head_side', -.04, -.16, 1.30, key=('#d8b0ff', .55), rl=('#ff8ae8', 1.5), rr=('#7a8aff', 1.6), amb=('#6a3ad0', .8), tint='#d0b0ff', aura=('#ff7ae8', .5)); p.glow(.12, .42, .42, '#ff7ae8', 1.1); p.glow(.12, .42, .20, '#fff0ff', 2.0); p.flame(.12, .26, .17, .62, ARCANE, seed=4, k=1.2); p.flare(.12, .42, .75, '#ffc0ff', .7, 4, 0); return p
@icon('m_frost_ring')
def _():
    p = P('#04163a', '#1a7ae0', at=(0, -.1), k=.7); p.ring(0, -.16, .70, .05, '#6ae4ff', 1.0, ry=.36, glow=.14); g = rng(3); L = []
    for i in range(15): t = i / 15 * 360 + g.uniform(-6, 6); c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); L.append((c * .66, -.20 + s * .33, (.52 - s * .10) * g.uniform(.75, 1.15), .085, 90 - c * 58 + g.uniform(-5, 5)))
    p.shards(sorted(L, key=lambda q: -q[1]), ('#0c3cb8', '#5ad0ff', '#f4ffff')); p.glow(0, -.16, .30, '#d8fbff', .9, sy=.45); p.sparks(34, 'ice', 1.4, 0, .2, 1.1); return p
@icon('m_blink')
def _():
    p = P('#16062e', '#8a2ae0', at=(.3, 0), k=.75); p.speed(0, 24, '#ff8af0', .9, w=(.01, .04), L=(.5, 1.5), x=-.35)
    for i, (x, a) in enumerate(((-.70, .22), (-.42, .38), (-.12, .55))): p.sil('fig_mage_run', x, 0, 1.02, 0, ('#c03aff', 1.1), flip=True, alpha=a)
    p.obj('fig_mage_run', .24, 0, 1.06, flip=True, key=('#e8c0ff', .5), rl=('#ff7af0', 1.6), rr=('#d8b0ff', 2.6), amb=('#5a2ac0', .8), aura=('#e06aff', 1.0, .08), low=None); p.flare(.62, .30, .5, '#ffb8ff', .8); p.sparks(40, 'pink', 1.6, -.4, 0, .9, tail=.1, vel=(-1, 0)); return p
@icon('m_chain_lightning')
def _():
    p = P('#080c34', '#2a4ae0', k=.7); Q = [(-.74, .66), (.52, .60), (-.34, -.06), (.70, -.26), (-.30, -.76)]
    for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])): p.bolt([a, b], .032, '#5a9aff', 'white', .95, .13, seed=i + 3, branch=2, taper=False, fork=.35)
    for i, (x, y) in enumerate(Q): r = .17 - .012 * i; p.shape(disc(x, y, r), '#4a8aff', shade='#1a2ac0', top='#c8f0ff', bevel=r, inner=('#ffffff', 1.4), gloss=1, shadow=0); orbglow(p, x, y, r * .75, '#6ab8ff', k=.8)
    return p
@icon('m_cinderbrand')
def _():
    p = P('#140404', '#6a1206', k=.8); n = ridge(X * 3, Y * 3, 4, 4); p.over(ss(1.0, .6, RR), ramp(n, [(0, '#1c0806'), (.6, '#3a1410'), (1, '#6a2a1a')]), .7); q = [[(0, .88), (.62, .12), (0, -.62), (-.62, .12), (0, .88)], smooth([(-.80, -.34), (-.52, -.72), (0, -.88), (.52, -.72), (.80, -.34)], 6), smooth([(.04, .46), (-.20, .16), (.10, .02), (-.06, -.28)], 6)]; far = np.full((N, N), -9., F)
    for i, L in enumerate(q): far = np.maximum(far, stroke(L, .070 if i != 2 else [.02, .08, .08, .02])[0])
    m = cover(far, .01); p.dark(blur(m, .03), .7); p.fire(m * .9, 90, .42, 5.0, seed=3, core=.35, k=1.0); p.over(m, ramp(ss(-.01, .055, far) + (fbm(X * 8, Y * 8) - .5) * .5, [(0, '#c81e06'), (.5, ('#ff7a14', 1.3)), (1, ('#ffe89a', 2.0))])); p.add(np.exp(np.minimum(far, 0) / .08), '#ff4a0a', .55); p.sparks(36, 'orange', 1.6, 0, .2, 1.1, tail=.06, vel=(0, 1)); return p
@icon('m_discharge')
def _():
    p = P('#1a0c34', '#8a5aff', k=.8); g = rng(6)
    for i, t in enumerate((8, 66, 118, 163, 214, 262, 317)): t = math.radians(t); r = g.uniform(.9, 1.3); p.bolt([(math.cos(t) * .10, math.sin(t) * .10), (math.cos(t + .22) * .5, math.sin(t + .22) * .5), (math.cos(t - .05) * r, math.sin(t - .05) * r)], g.uniform(.026, .042), '#ffc42a', '#fffce0', .8, .2, seed=i + 40, branch=4, fork=.55)
    p.glow(0, 0, .75, '#b88aff', .7); burst(p, 0, 0, .50, 9, '#ffe04a', seed=8); p.glow(0, 0, .28, '#ffffff', 2.2); return p
@icon('m_frost_ward')
def _():
    p = P('#041a3e', '#2a8ae8', k=.75); o = [(math.cos(math.radians(a)) * .86, math.sin(math.radians(a)) * .92) for a in range(30, 390, 60)]; i_ = [(x * .56, y * .56) for x, y in o]; c = [.55, 1.0, .85, .42, .22, .34]; w = poly(o); p.add(blur(w, .09), '#4ad8ff', .9); p.dark(samp(blur(w, .05), X - .03, Y + .05), .5)
    for k in range(6): a, b = k, (k + 1) % 6; f = poly([o[a], o[b], i_[b], i_[a]]); p.over(f, ramp(np.clip(c[k] + (fbm(X * 4, Y * 4, k) - .5) * .4, 0, 1), [(0, '#0c3ab0'), (.5, '#4ab8ff'), (1, ('#eaffff', 1.2))]))
    p.over(poly(i_), ramp(np.clip(.45 + Y * .35 - X * .25 + (fbm(X * 3, Y * 3) - .5) * .5, 0, 1), [(0, '#1a5ad8'), (.5, '#6ad4ff'), (1, ('#ffffff', 1.3))])); p.shards([(0, -.44, .92, .15, 90), (-.05, -.36, .62, .09, 122), (.05, -.36, .62, .09, 58)], ('#1a5ae0', '#a8f0ff', '#ffffff'), shadow=.4)
    for L in (o + o[:1], i_ + i_[:1], *[[o[k], i_[k]] for k in range(6)]): p.line(L, .012, ('#e8ffff', 1.3), .9, .05, '#8aeaff')
    p.flare(-.36, .56, .5, '#ffffff', .8); return p
@icon('m_hush')
def _():
    p = P('#1a0628', '#8a2a9a', k=.75); p.obj('head_front', .0, -.18, 1.36, key=('#e0b8f0', .60), rl=('#ff7ad8', 1.5), rr=('#8a7aff', 1.5), amb=('#6a3aa8', .8), tint='#c8a0e8'); m = cover(stroke(smooth([(-.98, -.08), (-.42, -.20), (-.02, -.23), (.40, -.18), (.98, -.02)], 8), .15)[0], .01); p.over(m, '#3a0a5a', .8); p.ring(-.02, -.21, 1.6, .02, '#ff6af0', .0); p.add(m, '#ff3ae8', .8); e = np.abs(stroke(smooth([(-.98, -.08), (-.42, -.20), (-.02, -.23), (.40, -.18), (.98, -.02)], 8), .15)[0]); p.add(np.exp(-(e / .016) ** 2), '#ffc8ff', 2.0); p.add(np.exp(-e / .06), '#ff4ae8', .7)
    for x in (-.52, -.26, 0, .26, .52): y = -.215 + x * x * .24 + x * .03; p.line([(x - .055, y - .055), (x + .055, y + .055)], .016, ('#ffe0ff', 2), 1, .04, '#ff6af0'); p.line([(x - .055, y + .055), (x + .055, y - .055)], .016, ('#ffe0ff', 2), 1, .04, '#ff6af0')
    return p
@icon('m_blizzard')
def _():
    p = P('#08204a', '#3a8ae0', at=(-.2, .5), k=.8); p.smoke(ss(.10, .85, Y + X * .1), '#8ab8f0', .95, 1.8, lit='#ffffff'); g = rng(5); p.speed(248, 22, '#d8f6ff', .5, w=(.006, .02), L=(.3, .9)); L = [(-.42, .52, .88, .12), (.10, .70, 1.05, .145), (.62, .60, .92, .12), (-.10, -.02, .74, .10), (.42, -.10, .72, .10), (.92, .10, .7, .09), (-.72, .02, .72, .10)]; p.shards([(x, y, l, w, 248) for x, y, l, w in L], ('#1450d0', '#7ae0ff', '#ffffff')); p.sparks(90, 'white', 1.2, 0, 0, 1.4, (.008, .026)); return p
@icon('m_wellspring')
def _():
    p = P('#021c34', '#0c7ab0', at=(0, -.3), k=.8)
    for i, r in enumerate((.92, .64, .36)): p.ring(0, -.66, r, .035, '#4affe8', .9 - i * .1, ry=r * .24, glow=.07)
    p.rays(0, -.6, 9, '#6affe8', .45, .1, 1.7, a0=45, a1=135); p.obj('drop_', 0, .10, .80, tint='#2ab8ff', key=('#ffffff', 1.0), rl=('#4affd8', 1.6), rr=('#8ad8ff', 1.6), amb=('#6ab8ff', .9), glow='#1a8aff', aura=('#3ae8ff', 1.0, .10)); p.flare(-.10, .22, .30, 'white', .8); p.sparks(36, '#8affea', 1.5, 0, .1, 1.0, tail=.05, vel=(0, 1)); return p
@icon('m_wildfire')
def _():
    p = P('#200602', '#b8300a', k=.7)
    for i in range(5): a = 90 + i * 72; t = math.radians(a); p.fire(disc(math.cos(t) * .30, math.sin(t) * .30, .19, .06), a - 38, .95, 3.6, seed=i * 3 + 1, core=.5)
    p.glow(0, 0, .40, '#ffb03a', .9); p.glow(0, 0, .20, '#fff6d0', 2.0); p.sparks(54, 'orange', 1.8, 0, 0, 1.2, tail=.12, vel='out'); return p
@icon('m_meteor')
def _():
    p = P('#120616', '#7a1a2a', at=(-.2, -.3), k=.8); p.fire(disc(-.14, -.16, .50, .05), 52, 1.6, 2.8, seed=9, core=.4, k=1.05); g = rng(4); c = (-.18, -.20); q = [(c[0] + math.cos(t) * .46 * g.uniform(.86, 1.08), c[1] + math.sin(t) * .46 * g.uniform(.86, 1.08)) for t in np.arange(13) / 13 * TAU]; m = poly(q); p.shape(m, '#5a2a32', shade='#1a0818', top='#8a4a3a', bevel=.30, relief=1.2, gloss=.1, tex=1.4, light=(.6, .55), rim=('#ff5a1a', .8)); n = ridge(X * 2.6 + 3, Y * 2.6, 7, 3); p.add(m * ss(.80, .95, n), '#ff7a14', 2.4); p.add(m * ss(.90, .99, n), '#fff0a0', 2.0); d = np.hypot(X - c[0], Y - c[1]); p.add(m * np.exp(-((d - .46) / .07) ** 2) * ss(.2, -.8, (X - c[0]) + (Y - c[1])), '#ffb03a', 2.0); p.sparks(44, 'orange', 1.8, .1, .1, 1.2, tail=.14, vel=(1, 1)); return p
@icon('m_crystal_tomb')
def _():
    p = P('#061c48', '#3a9af0', at=(0, .1), k=.75); p.rays(0, .1, 12, '#a8f0ff', .4, .3, 1.6); o = [(-.42, -.92), (-.58, -.30), (-.50, .48), (-.10, .98), (.34, .66), (.58, .10), (.50, -.62), (.28, -.94)]; w = poly(o); p.add(blur(w, .09), '#5ae0ff', .8); p.over(w, ramp(np.clip(.38 + Y * .25 - X * .3, 0, 1), [(0, '#0c3aa8'), (.6, '#3aa0f0'), (1, '#a8ecff')])); p.sil('fig_mage', .02, -.12, .82, 0, '#0c1c5a', rim='#8ae8ff', w=.03, a=140)
    F_ = [([(-.42, -.92), (-.58, -.30), (-.50, .48), (-.30, .30), (-.28, -.50)], .75, .50), ([(-.50, .48), (-.10, .98), (.06, .60), (-.30, .30)], 1.0, .75), ([(-.10, .98), (.34, .66), (.06, .60)], .8, .6), ([(.34, .66), (.58, .10), (.50, -.62), (.34, -.40), (.36, .16), (.06, .60)], .35, .45), ([(-.30, .30), (.06, .60), (.36, .16), (.34, -.40), (.28, -.94), (-.42, -.92), (-.28, -.50)], .62, .16)]
    for q, s, a in F_: p.over(poly(q), ramp(np.clip(np.full((N, N), s) + (fbm(X * 5, Y * 5, 3) - .5) * .5, 0, 1), [(0, '#0c3ab8'), (.5, '#4ac0ff'), (1, '#f4ffff')]), a); p.line(list(q) + [q[0]], .008, ('#d8fbff', 1.2), .7, .03, '#8aeaff')
    p.flare(-.28, .52, .55, '#ffffff', .9); return p
def plasma(p, x, y, r, col='#8a6aff', core='#f0e8ff', seed=3, n=6, k=1.0):
    """a ball of lightning"""
    q = np.hypot(X - x, Y - y) / r; m = ss(1.02, .98, q); p.glow(x, y, r * 1.9, col, .9 * k); n1 = ridge(X * 2.6 / r * .6, Y * 2.6 / r * .6, seed, 4); p.over(m, ramp(np.clip(n1 * .85 - .30 + q ** 3 * .55, 0, 1), [(0, '#140a4a'), (.4, C(col) * .5), (.7, C(col) * 1.4), (1, C(core) * 2.2)])); p.add(np.exp(-(np.abs(q - 1) * r / .035)), col, 1.3 * k); g = rng(seed)
    for i in range(n): a = math.radians(360 * i / n + g.uniform(-20, 20)); b = a + g.uniform(-.7, .7); p.bolt([(x, y), (x + math.cos(a) * r * .6, y + math.sin(a) * r * .6), (x + math.cos(b) * r * 1.25, y + math.sin(b) * r * 1.25)], .016, col, 'white', .7 * k, .2, seed=seed * 7 + i, branch=1, fork=.2)
    p.glow(x, y, r * .45, core, 1.8 * k); return p
@icon('m_ball_lightning')
def _():
    p = P('#0c0834', '#4a2ad8', k=.75); plasma(p, .02, 0, .62, '#7a6aff', seed=5, n=9); p.flare(-.26, .34, .4, '#ffffff', .6); return p
@icon('m_stormcaller')
def _():
    p = P('#0c0a2a', '#4a3ab8', at=(0, .2), k=.8)
    for i, (x, b) in enumerate(((-.52, -.9), (.02, -1.02), (.56, -.85))): p.bolt([(x * .5, .25), (x * .9 + .08, -.25), (x, b)], .034 if i == 1 else .024, '#ffc83a', '#fffce0', .9, .15, seed=i + 11, branch=3, fork=.35)
    sw = np.hypot(X, (Y - .38) * 2.0); a = np.arctan2((Y - .38) * 2.0, X); s = .5 + .5 * np.sin(a * 3 + sw * 9 - 1); n = fbm(X * 3 + np.cos(a) * .5, Y * 4, 3, 5); m = ss(1.02, .72, sw + (n - .5) * .35); c = np.clip(s * .45 + n * .75 - .25 + (Y - .38) * .5, 0, 1); p.dark(samp(blur(m, .06), X, Y + .08), .7); p.over(m, ramp(c, [(0, '#120a34'), (.45, '#4a3ab0'), (.75, '#9a8af8'), (1, '#f0e8ff')])); p.glow(0, .38, .26, '#ffe88a', 1.5, sy=.5); p.glow(0, .38, .13, '#ffffff', 2.0, sy=.5); return p
@icon('m_glacier_orb')
def _():
    p = P('#04163e', '#1f74e8', k=.75); L = [(math.cos(math.radians(a)) * .38, math.sin(math.radians(a)) * .38, .56 * k, .12, a) for a, k in zip(range(12, 372, 36), (1, .8, 1.05, .75, 1, .85, 1.05, .8, .95, .75))]; p.shards(L, ('#0c40c0', '#54ccff', '#f4ffff')); m = disc(0, 0, .50); p.shape(m, '#4ab8ff', shade='#0c3ab8', top='#d8fbff', bevel=.5, relief=1.0, gloss=1.2, rim='#a8f4ff', inner=('#e8ffff', .5), tex=.6); f = ridge(X * 3.2, Y * 3.2, 9, 3); p.add(m * ss(.82, .97, f), '#ffffff', .9); p.flare(-.20, .24, .45, '#ffffff', .9); p.sparks(30, 'ice', 1.4, 0, 0, 1.2, tail=.05, vel='out'); return p
def wing(cx, cy, s, flip=1, n=9, lift=0.0, long=1.0):
    """an outline of a wing with feathers, spread to the side and up"""
    o = []
    for i in range(n): t = i / (n - 1); a = math.radians(lerp_(82, -34, t) + lift); L = lerp_(1.10, .46, t ** .8) * long; o.append(((cx + flip * math.cos(a) * L * s, cy + math.sin(a) * L * s), a))
    P_ = [(cx, cy + .16 * s)]
    for i, ((x, y), a) in enumerate(o):
        w = .070 * s; nx, ny = -math.sin(a), math.cos(a); P_ += [(x * .84 + cx * .16 + flip * nx * w, y * .84 + cy * .16 + ny * w), (x, y), (x * .84 + cx * .16 - flip * nx * w, y * .84 + cy * .16 - ny * w)]
        if i < n - 1: (x2, y2), _ = o[i + 1]; P_.append(((x + x2) / 2 * .72 + cx * .28, (y + y2) / 2 * .72 + cy * .28))
    P_.append((cx, cy - .22 * s)); return P_
def lerp_(a, b, t): return a + (b - a) * t
def firebird(p, x=0, y=0, s=1.0, seed=3, ramp_=FIRE, long=.45, core=.65):
    """a bird of flame with its wings spread"""
    m = np.zeros((N, N), F)
    for f in (1, -1): m = np.maximum(m, poly(wing(x + f * .10 * s, y + .05 * s, s, f)))
    body = cover(stroke(smooth([(x, y + .46 * s), (x + .02 * s, y + .22 * s), (x, y - .10 * s), (x, y - .40 * s)], 6), [.075 * s, .10 * s, .16 * s, .05 * s])[0]); hd = disc(x, y + .52 * s, .095 * s); bk = poly([(x + .05 * s, y + .60 * s), (x + .24 * s, y + .50 * s), (x + .04 * s, y + .44 * s)]); tl = np.zeros((N, N), F)
    for i, dx in enumerate((-.42, -.20, 0, .20, .42)): tl = np.maximum(tl, cover(stroke(smooth([(x, y - .34 * s), (x + dx * .5 * s, y - .66 * s), (x + dx * 1.15 * s, y - (1.02 - abs(dx) * .5) * s)], 6), [.05 * s, .06 * s, .045 * s, .004])[0]))
    cr = np.zeros((N, N), F)
    for a in (60, 95, 130): t = math.radians(a); cr = np.maximum(cr, cover(stroke([(x, y + .56 * s), (x + math.cos(t) * .24 * s, y + .56 * s + math.sin(t) * .24 * s)], [.03 * s, .003])[0]))
    whole = np.clip(m + body + hd + bk + tl + cr, 0, 1); p.add(blur(whole, .10), '#ff5a12' if ramp_ is FIRE else ramp_[3][1], .9); p.fire(whole * .72, 90, long * s, 4.2, ramp_, 1.0, seed, core=.45); hot = np.clip(blur(np.clip(body + hd, 0, 1), .02) + m * .35 * ss(.95 * s, .1, np.hypot(X - x, Y - y)), 0, 1)
    d = dist(np.clip(whole, 0, 1)); p.heat(np.clip(whole * (.50 + ss(0, .10, d) * .34 + hot * .30 + (fbm(X * 7, Y * 7, seed) - .5) * .35), 0, 1.1), ramp_, 1.15, .95); p.over(disc(x + .035 * s, y + .545 * s, .022 * s), '#3a0408'); return p
@icon('m_phoenix')
def _(): p = P('#22040a', '#c83a12', at=(0, .1), k=.75); p.rays(0, .1, 14, '#ffb04a', .45, .2, 1.7); firebird(p, 0, .10, .92); p.sparks(46, 'amber', 1.8, 0, .1, 1.2, tail=.06, vel=(0, 1)); return p
@icon('m_time_warp')
def _():
    p = P('#160a34', '#6a3ad8', k=.75); a = np.degrees(np.arctan2(Y, X)); sp = np.exp(-(((RR * 3.2 - a / 360) % 1 - .5) / .22) ** 2) * ss(1.25, .5, RR); p.add(sp, '#b86aff', .7); m = disc(0, 0, .66); p.dark(samp(blur(m, .05), X - .03, Y + .05), .6); p.over(m, ramp(np.clip(.75 - RR * .6 + Y * .2, 0, 1), [(0, '#2a1058'), (.5, '#5a2ab0'), (1, '#b88aff')])); r = np.clip(1 - np.abs(RR - .70) / .085, 0, 1); p.shape(ss(0, .1, r), '#ffc23a', shade='#a8501a', top='#fff0a0', bevel=.08, gloss=1, shadow=.4)
    for i in range(12): t = math.radians(i * 30); l = .13 if i % 3 == 0 else .06; p.line([(math.cos(t) * .58, math.sin(t) * .58), (math.cos(t) * (.58 - l), math.sin(t) * (.58 - l))], .020 if i % 3 == 0 else .012, ('#fff0c0', 1.6), 1, .05, '#ffb0ff')
    for i in range(5): p.slash(0, 0, .56, 62 - i * 6, 62 + 118 - i * 6, .56, '#e07aff', '#ffffff', .12, streak=.4, hot=.4, seed=i) if i == 0 else None
    p.line([(-.06, -.05), (.30, .40)], [.05, .04, .005], ('#fff4d0', 1.9), 1, .09, '#ff9af0'); p.line([(.05, -.04), (-.34, .12)], [.055, .04, .005], ('#fff4d0', 1.9), 1, .09, '#ff9af0'); orbglow(p, 0, 0, .10, '#ffd05a'); p.sparks(44, '#e8b0ff', 1.5, 0, 0, 1.25, tail=.05, vel='out', from_=.75); return p
@icon('m_cataclysm')
def _():
    p = P('#180620', '#a82a5a', k=.75); p.fire(disc(-.86, .10, .55, .25) * .9, 60, 1.0, 2.6, seed=3, core=.4); L = [(.98, -.30, 1.0, .17, 158), (.92, -.72, 1.05, .15, 144), (1.02, .16, .92, .14, 172), (.62, -1.0, .8, .12, 122)]; p.glow(.8, -.4, .8, '#2a9aff', 1.0); p.shards(L, ('#0c3cc0', '#54ccff', '#f4ffff')); p.obj('nugget', -.52, -.42, .55, tint='#7a4a5a', key=('#ffb07a', .8), rl=('#ff7a1a', 2.2), rr=('#ff9a3a', 1.6), aura=('#ff5a12', 1.0, .10)) if os.path.exists(os.path.join(OBJ, 'nugget.npz')) else None; p.bolt([(.30, 1.15), (.02, .55), (.18, .30), (-.06, -.05)], .055, '#c08aff', 'white', 1.0, .14, seed=4, branch=4, fork=.4); burst(p, -.02, -.10, .62, 13, '#ffd86a', seed=4); p.flare(-.02, -.10, .9, '#ffffff', .8, 4, 22); return p
@icon('m_combustion')
def _():
    p = P('#260402', '#ff5a0e', k=.8); g = rng(8)
    for i in range(9): t = math.radians(i * 40 + g.uniform(-8, 8)); r = g.uniform(.40, .52); p.fire(disc(math.cos(t) * r, math.sin(t) * r, g.uniform(.24, .32), .07), math.degrees(t), .55, 3.4, seed=i + 4, core=.35)
    p.over(disc(0, 0, .30, .12), C('#fff2b0') * 2.2, .9); p.glow(0, 0, .5, '#ffc23a', 1.2); p.obj('hand_open', .0, -.26, 1.0, key=('#ff9a5a', .30), amb=('#a02a2a', .8), rl=('#ffb03a', 2.6), rr=('#ffd86a', 2.6), low=('#ff5a1a', 1.0), tint='#c86a5a', shadow=.0); p.sparks(50, 'amber', 1.8, 0, .1, 1.2, tail=.12, vel='out'); return p
@icon('m_ice_lance')
def _():
    p = P('#041e4a', '#2aa0f0', at=(.2, .2), k=.7); p.speed(45, 26, '#a8f0ff', .8, w=(.008, .035), L=(.6, 1.6)); p.fire(cover(stroke([(-.9, -.9), (.3, .3)], .07)[0]), 225, .5, 4, FROST, .7, seed=3); p.shards([(-.92, -.92, 2.62, .145, 45)], ('#1048d0', '#8ae8ff', '#ffffff'), k=1.15); p.ring(.34, .34, .32, .035, '#8af0ff', 1.0, ry=.11, tilt=-45, glow=.08); p.ring(-.06, -.06, .42, .03, '#5ad0ff', .8, ry=.14, tilt=-45, glow=.08); p.flare(.88, .88, .7, '#ffffff', 1.1); return p
@icon('m_overload')
def _():
    p = P('#1c0a3a', '#9a4aff', at=(0, .1), k=.8); p.obj('hand_claw', .02, -.22, 1.18, key=('#c8a8ff', .55), rl=('#ffc83a', 1.7), rr=('#ffe06a', 1.7), amb=('#6a3ac8', .9), tint='#d8b8ff', low=None); T = [(-.44, .60), (-.16, .82), (.14, .84), (.42, .62), (.66, .22)]
    for i in range(4): p.bolt([T[i], ((T[i][0] + T[i + 1][0]) / 2 * .8, (T[i][1] + T[i + 1][1]) / 2 * .8 - .12), T[i + 1]], .020, '#ffc02a', '#fffde0', .8, .2, seed=i + 5, branch=1, fork=.25)
    for i, t in enumerate(T): p.bolt([t, (t[0] * .5, .30), (.05, .02)], .014, '#c090ff', 'white', .7, .2, seed=i + 15, branch=1, fork=.2); orbglow(p, *t, .085, '#ffd04a', k=.9)
    orbglow(p, .05, .06, .20, '#ffd86a'); return p
@icon('m_dragon')
def _():      # the dawnling before the rising light it was born from
    p = P('#120838', '#5a3ae0', at=(.05, -.05), k=.8, r=1.1); p.rays(.02, .02, 18, '#ffd07a', .42, .2, 1.8); p.glow(.02, .06, .85, '#7a6aff', .35); p.stars(26); p.obj('dawnling_head', .46, .10, 1.62, key=('#ffd6b4', .66), rl=('#ff6ab0', .8), rr=('#ffc060', 1.0), amb=('#b89cf4', .52), aura=('#fff0b0', .8, .05)); return p
