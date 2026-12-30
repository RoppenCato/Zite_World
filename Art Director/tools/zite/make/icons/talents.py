"""The icons of the talents, six trees. The seven that teach a skill use the skill's own icon (w_... m_...)."""
from paint import *
from abilities import METALWARM, METALCOLD, cracks, ground, rocks, burst, dome, orbglow, plasma, wing, firebird
ICONS = {}
def icon(*names):
    def f(fn):
        for n in names: ICONS[n] = fn
        return fn
    return f
EMB = dict(key=('#fff0dc', .75), rl=('#ff7a2a', 1.7), rr=('#ffb04a', 1.7), amb=('#b88ac0', .65))
ICE = dict(key=('#ffffff', .9), rl=('#6ae0ff', 1.7), rr=('#8ab8ff', 1.7), amb=('#7ab0ff', .85))
VIO = dict(key=('#f4e8ff', .8), rl=('#c08aff', 1.6), rr=('#ffd45a', 1.6), amb=('#8a6ae0', .8))
def funnel(p, x=0, y=-.92, h=1.85, w=.86, cols=(('#2a1a3a'), '#c8a07a', '#fff0d0'), n=11, seed=4, glow=None, lean=.16):
    """a whirlwind: rings stacked wider and wider"""
    for i in range(n * 3):
        t = (i + .5) / (n * 3); r = w * (.08 + .92 * t ** 1.35); cx = x + math.sin(t * 5.2) * lean * t; cy = y + h * t; q = np.hypot((X - cx) / r, (Y - cy) / (r * .30)); a = np.arctan2((Y - cy) / .30, X - cx); s = .5 + .5 * np.sin(a * 2 + t * 26 + seed); nn = noise(a * 2.4 + seed, q * 3 + t * 30, i % 7); b = ss(.62, .86, q) * ss(1.06, .94, q); c = np.clip(s * .55 + nn * .6 - .12 + ss(.4, -.7, Y - cy) * 0, 0, 1); front = ss(.35, -.2, (Y - cy) / (r * .30)); p.over(b * (.30 + .65 * front) * (.5 + nn * .6), ramp(c, [(0, cols[0]), (.55, cols[1]), (1, cols[2])]))
        if glow and i % 3 == 0: p.add(b * front * ss(.6, .95, s), glow, .5)
    return p
def cloud(p, L, cols=('#1a1240', '#5a4ab8', '#e8e0ff'), light=(-.4, .7), seed=2, k=1.0):
    """a heap of cloud from balls (x, y, r)"""
    h = np.full((N, N), -1., F)
    for x, y, r in L: h = np.maximum(h, np.sqrt(np.clip(1 - ((X - x) ** 2 + (Y - y) ** 2) / r ** 2, 0, 1)) * r - r * .12)
    n = fbm(X * 4.5, Y * 4.5, seed, 4) - .5; m = ss(0, .06, h + n * .16); hh = blur(np.maximum(h, 0), .014) + n * .055; nn = normal(hh, 1.0); l = nn[0] * light[0] + nn[1] * light[1] + nn[2] * .35; p.dark(samp(blur(m, .06), X, Y + .07), .6); p.over(m, ramp(np.clip(l * .62 + .30 + n * .35, 0, 1), [(0, cols[0]), (.5, cols[1]), (1, cols[2])]), k); return p
def snowflake(x, y, r, w=.05, a=90, arms=6):
    m = np.zeros((N, N), F)
    for i in range(arms):
        t = math.radians(a + 360 / arms * i); u = np.array([math.cos(t), math.sin(t)]); c = np.array([x, y]); m = np.maximum(m, cover(stroke([c, c + u * r], [w, w * .55])[0]))
        for f, l in ((.42, .30), (.68, .24)):
            for s in (1, -1): b = t + s * math.radians(52); m = np.maximum(m, cover(stroke([c + u * r * f, c + u * r * f + np.array([math.cos(b), math.sin(b)]) * r * l], [w * .7, w * .35])[0]))
    return m
WOLF = [(-.98, .10), (-.90, .30), (-.62, .42), (-.44, .60), (-.36, .98), (-.14, .72), (.02, .66), (.12, .96), (.30, .62), (.50, .44), (.46, .30), (.72, .22), (.62, .06), (.88, -.06), (.72, -.20), (1.0, -.42), (.78, -.48), (1.02, -.80), (.80, -.80), (.95, -1.1), (-.16, -1.1), (-.22, -.74), (-.10, -.46), (-.22, -.34), (-.52, -.40), (-.70, -.30), (-.62, -.22), (-.44, -.16), (-.36, -.06), (-.60, -.08), (-.84, -.06), (-.94, .0)]
def wolf(p, x=0, y=0, s=1.0, rot=0, col='#3a2a58', shade='#0a0414', top='#8a6aa8', rim='#ff3a2a', eye='#ffcf3a', teeth='#fff2e0'):
    """a snarling wolf's head from the side, drawn"""
    m = poly(place(WOLF, x, y, s, rot)); u, v = turned(X, Y, 0, x, y); u, v = u / s, v / s; f = ridge(u * 2.2 + v * 1.6, v * 5 - u * 3.0, 6, 3); p.add(blur(m, .07), rim, .7); p.shape(m, col, shade=shade, top=top, bevel=.16 * s, relief=1.3, gloss=.25, tex=.5, shadow=.6, rim=rim, bump=(blur(f, .012) - .5) * .020 * s)
    for a, b, w in ((-.84, -.05, -.17), (-.66, -.07, -.12), (-.50, -.08, -.12)): p.over(poly(place([(a - .055, b + .02), (a + .055, b + .02), (a + .01, b + w)], x, y, s, rot)), C(teeth) * 1.1)
    for a, b, w in ((-.62, -.24, .13), (-.46, -.20, .09)): p.over(poly(place([(a - .045, b - .03), (a + .045, b - .02), (a - .01, b + w)], x, y, s, rot)), C(teeth) * .9)
    p.over(poly(place([(-.99, .10), (-.93, .22), (-.80, .20), (-.84, .06)], x, y, s, rot)), '#05020a'); q = poly(place([(-.52, .34), (-.36, .28), (-.24, .36), (-.38, .40)], x, y, s, rot)); (ex, ey), = place([(-.38, .34)], x, y, s, rot); p.over(q, C(eye) * 2.2); p.glow(ex, ey, .20 * s, eye, 1.6); p.over(poly(place([(-.56, .38), (-.38, .43), (-.20, .40), (-.30, .52)], x, y, s, rot)), shade, .8); return p
def zbolt(x=0, y=0, s=1.0, a=0): return place([(.24, 1.0), (-.42, -.04), (-.02, .02), (-.24, -1.0), (.42, .16), (.02, .10), (.50, 1.0)], x, y, s, a)
def goldbolt(p, *a, col='#ffd01e', shade='#ff7a0e', top='#fff27a', gl='#ffc02a', **k): m = poly(zbolt(*a)); p.add(blur(m, .09), gl, 1.1); p.shape(m, col, shade=shade, top=top, bevel=.08, inner=('#fff8c0', .9), gloss=.7, rim='#ffffff', shadow=.5); return p
# ================================================================ warlord
@icon('heavy_hand')
def _(): p = P('#200608', '#a82a1a', at=(0, .2), k=.85); p.obj('greatsword', 0, .30, 1.12, rot=45, **METALCOLD); p.obj('fist_iron', 0, -.40, .82, key=('#fff0dc', .85), rl=('#ff7a3a', 1.7), rr=('#ff9a5a', 1.7)); return p
@icon('deep_cuts')
def _(): p = P('#0a0410', '#4a0a2a', k=.8); p.cut((-.98, .56), (.98, -.10), .20, '#ff1226', '#ff9a8a', .9, -.12, dark='#1a0008', glow=.14); p.obj('dagger', .08, .02, 1.22, rot=182, **METALCOLD); p.drops([(-.70, .02, .13, 270), (-.40, -.32, .10, 270), (.72, -.52, .14, 270)], '#d80c20'); return p
@icon('quick_study')
def _(): p = P('#0a1a2a', '#c87a1a', at=(0, .1), k=.75); p.rays(0, .05, 15, '#ffe08a', .8, .2, 1.7); p.obj('book', 0, -.05, 1.18, **METALWARM, aura=('#ffcf5a', .9, .08)); p.sparks(36, '#ffe6a0', 1.6, 0, .3, .9); return p
@icon('bloodscent')
def _():
    p = P('#120206', '#8a0c1a', at=(-.1, 0), k=.85); p.over(disc(.30, .34, .56, .02), ramp(np.clip(.5 + Y * .4 + (fbm(X * 3, Y * 3, 5) - .5) * .5, 0, 1), [(0, '#8a0a1a'), (1, ('#ff5a4a', 1.2))])); wolf(p, .02, -.04, 1.0); p.drops([(-.62, -.56, .13, 270), (-.44, -.82, .10, 270)], '#e01020'); return p
@icon('long_stride')
def _():
    p = P('#241004', '#e89a2a', at=(0, .3), k=.8); p.speed(12, 18, '#fff0b0', .7, w=(.01, .04), L=(.6, 1.4), x=.3); p.obj('boot', .24, -.20, .92, rot=8, flip=True, **METALWARM); m = poly(place(wing(0, 0, 1.0, -1, 7), .22, .06, 1.02, -22)); p.shape(m, '#ffd86a', shade='#c86a1a', top='#fffbe0', bevel=.05, relief=1.0, rim='#fff6c8', tex=.4, shadow=.8); return p
@icon('tactician')
def _(): p = P('#2a1408', '#d8902a', at=(.1, .2), k=.8); p.rays(0, .2, 13, '#ffe08a', .5, .2, 1.7); p.obj('banner_', .02, -.02, 1.22, rot=-6, key=('#fff0dc', .85), rl=('#ff8a4a', 1.4), rr=('#ffb06a', 1.4)); p.shape(poly(star(8, .27, .12, .02, .10)), '#ffc83a', shade='#a8501a', top='#fff6c0', bevel=.06, shadow=.5); return p
@icon('rolling_blows')
def _():
    p = P('#1a0a08', '#9a3a12', k=.75)
    for i, x in enumerate((-.95, -.42, .11)): p.slash(x, -.30 + i * .06, .92, 68, -64, .34, ('#c83a12', '#ff6a1a', '#ffb02a')[i], ('#ffb07a', '#fff0b0', '#ffffff')[i], .7 + .25 * i, seed=i + 2)
    p.sparks(30, 'amber', 1.6, .5, 0, .8, tail=.1, vel=(1, .1)); return p
@icon('opened_guard')
def _(): p = P('#0c1420', '#3a7a8a', k=.75); p.obj('shield_round', -.06, .02, 1.14, **METALWARM); p.line([(.44, .95), (.20, .50), (.30, .22), (.02, -.02), (.08, -.40), (-.18, -.70), (-.10, -.98)], [.0, .05, .06, .07, .05, .04, 0], '#1a0a14', 1, .001); p.line([(.44, .95), (.20, .50), (.30, .22), (.02, -.02), (.08, -.40), (-.18, -.70), (-.10, -.98)], [.0, .025, .03, .035, .025, .02, 0], ('#fff0b0', 2), 1, .10, '#ffb03a'); p.obj('sword', .44, -.40, 1.05, rot=92, **METALCOLD); burst(p, .04, -.02, .44, 10, '#ffd86a', seed=5); return p
@icon('weapon_lore')
def _():
    p = P('#081c1c', '#2a8a7a', k=.8); p.rays(0, -.3, 13, '#c8fff0', .5, .2, 1.8); p.obj('battleaxe', -.34, .08, .98, rot=74, flip=False, **METALWARM); p.obj('mace', .36, .08, 1.02, rot=14, **METALWARM); p.obj('sword', .0, -.08, 1.02, rot=45, **METALCOLD); return p
@icon('ruin')
def _():
    p = P('#1a0406', '#c83a12', at=(0, .1), r=1.0, k=.9); p.over(disc(.10, .22, .66, .02), ramp(np.clip(.6 + (Y - .2) * .6 + (fbm(X * 3, Y * 3) - .5) * .4, 0, 1), [(0, '#e0420e'), (1, ('#ffc84a', 1.4))])); p.glow(.10, .22, .95, '#ff6a1a', .6); ground(p, -.72, '#1a0a18', '#7a2a1a')
    for q in ([(-.46, -.95), (-.40, .30), (-.50, .34), (-.50, .60), (-.36, .60), (-.34, .48), (-.20, .52), (-.16, .22), (.02, .30), (.06, -.05), (.24, -.12), (.30, -.95)],): m = poly(q); p.over(m, ramp(np.clip(.15 + (X + .1) * -.35 + (fbm(X * 6, Y * 9, 4) - .5) * .5, 0, 1), [(0, '#0c0614'), (.6, '#3a1a34'), (1, '#8a4a5a')])); e = dist(m); p.add(m * ss(.03, 0, e) * ss(-.2, .3, X), '#ffb04a', 1.6)
    p.over(poly([(-.22, -.10), (-.08, -.10), (-.08, .10), (-.15, .18), (-.22, .10)]), ('#ffb03a', 1.6)); rocks(p, [(.34, .30, .15, 20), (.60, .02, .12, 60), (.20, .58, .10, 5), (.70, .44, .07, 9), (.52, -.40, .13, 33)], ('#0c0614', '#4a2238', '#d87a4a')); return p
@icon('merciless')
def _():
    p = P('#080206', '#7a0a10', k=.9); p.obj('helm_horned', 0, 0, 1.06, key=('#a89ab8', .45), rl=('#ff2a1a', 2.0), rr=('#ff3a2a', 2.0), amb=('#3a2a4a', .7), glow=('#ff2a1a', 4.5), aura=('#ff2a1a', .5)); [p.glow(x, -.18, .18, '#ff2a12', 1.2) for x in (-.14, .16)]; return p
@icon('gorestorm')
def _():
    p = P('#12020a', '#7a0a22', k=.75)
    for i in range(3): p.slash(0, 0, .98 - i * .22, 120 * i, 120 * i + 190, .30, '#e8122a', '#ffc0a8', .9, seed=i + 4)
    L = [(math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, s, a - 60) for a, r, s in ((20, .72, .12), (80, .80, .10), (150, .70, .13), (215, .82, .10), (285, .74, .13), (335, .86, .09))]; p.drops(L, '#d80c20'); p.drops([(0, -.04, .30, 270)], '#e8122a', '#ffc0b0'); return p
@icon('executioner')
def _(): p = P('#180a04', '#b8701a', at=(0, .1), k=.8); p.obj('crossed_axes', 0, .06, 1.30, **METALWARM); p.obj('skull', 0, -.18, .82, key=('#fff0d8', .85), rl=('#ff8a3a', 1.5), rr=('#ffb05a', 1.4)); [p.glow(x, -.20, .10, '#ff3a12', 2.0) for x in (-.15, .13)]; return p
@icon('red_harvest')
def _():
    p = P('#140208', '#9a0c1e', at=(.1, .2), k=.8); p.over(disc(.18, .20, .62, .02), ramp(np.clip(.55 + Y * .4 + (fbm(X * 3, Y * 3, 5) - .5) * .5, 0, 1), [(0, '#8a0a1a'), (1, ('#ff5a4a', 1.2))])); p.glow(.18, .20, .95, '#ff2a2a', .5); h = [(.62, -1.05), (.30, -.30), (.02, .30), (-.10, .72)]; m = cover(stroke(smooth(h, 6), .058)[0]); p.shape(m, '#7a4a2a', shade='#2a1018', top='#d89a5a', bevel=.06, shadow=.7)
    q = arc(-.30, -.16, 1.02, 80, 178, 26) + arc(-.10, -.34, .98, 168, 82, 26); p.shape(poly([(x + .16, y - .02) for x, y in q]), '#c8d4f0', shade='#4a5a9a', top='#ffffff', bevel=.10, relief=1.1, rim='#ffffff', shadow=.7, gloss=.8); p.drops([(-.86, -.40, .13, 270), (-.72, -.72, .09, 270)], '#d80c20'); p.obj('nugget', -.08, .72, .16, tint='#ffc04a') if os.path.exists(os.path.join(OBJ, 'nugget.npz')) else None; return p
# ================================================================ berserker
@icon('fury')
def _():
    p = P('#1c0402', '#c8300a', k=.8); p.obj('eye_', 0, 0, 1.30, key=('#fff0d8', .9), rl=('#ff8a2a', 1.6), rr=('#ff6a2a', 1.6), amb=('#ff8a5a', .9), tint='#ffb08a'); m = np.clip(1 - poly(smooth([(-1.04, .22), (-.40, .30), (.20, .16), (1.0, -.22), (.36, -.52), (-.44, -.42)], 8, True)), 0, 1); p.shape(m, '#8a1a12', shade='#1c0408', top='#ff6a2a', bevel=.14, relief=1.3, tex=1.0, shadow=.9); p.fire(cover(stroke([(-1.0, .34), (-.36, .46), (.24, .32), (1.0, -.06)], .07)[0]), 90, .75, 3.6, seed=4, core=.45); p.sparks(26, 'amber', 1.8, 0, .5, .9, tail=.07, vel=(0, 1)); return p
@icon('quick_hands')
def _():
    p = P('#1c1206', '#c88a1a', at=(-.2, -.2), k=.8)
    for i, a in enumerate((58, 38, 18)): p.obj('sword', -.30 + i * .03, -.26, 1.20, rot=a - 10, alpha=.22 + .16 * i, key=('#ffe08a', 1.0), amb=('#ffb03a', 1.0), rl=('#ffb03a', 1), rr=('#ffb03a', 1), low=None, shadow=0, tint='#ffd07a')
    p.slash(-.80, -.76, 1.62, 72, 8, .40, '#ffb02a', '#fff6d0', .7, seed=4); p.obj('sword', -.06, -.38, 1.24, rot=-22, **METALWARM); return p
@icon('thick_blood')
def _(): p = P('#1a0206', '#a8101a', at=(0, 0), k=.7); [p.ring(0, -.66, r, .05, '#ff3a3a', .8, ry=r * .26, glow=.05) for r in (.90, .56)]; p.obj('drop_', 0, .08, 1.02, tint='#d8101e', key=('#fff0e8', .9), rl=('#ff5a3a', 1.4), rr=('#ff3a5a', 1.4), amb=('#ff7a7a', .7), glow='#6a0010', aura=('#ff2a2a', .6)); return p
def fangs(p, col='#fff2d8', shade='#a8784a', top='#ffffff', lip='#7a1020'):
    g = cover(-(Y - .52 - .10 * np.cos(X * 4.2)) * -1, .02); p.shape(g, lip, shade='#2a0410', top='#e84a5a', bevel=.20, relief=1.2, gloss=.9, shadow=.8)
    for x, w, l, b in ((-.46, .19, 1.10, .06), (.46, .19, 1.10, -.06), (-.14, .10, .42, 0), (.14, .10, .42, 0)): p.shape(poly(smooth([(x - w, .60), (x - w * .75, .60 - l * .45), (x + b, .60 - l), (x + w * .75, .60 - l * .45), (x + w, .60)], 8)), col, shade=shade, top=top, bevel=.14, relief=1.2, gloss=.9, shadow=.8)
    return p
@icon('bloodthirst')
def _(): p = P('#080206', '#5a0612', at=(0, -.2), k=.8); fangs(p); p.drops([(-.40, -.66, .16, 270), (.41, -.60, .12, 270), (.40, -.86, .09, 270)], '#e8101e', '#ffc0b0'); return p
@icon('battle_trance')
def _(): p = P('#1a0806', '#c85a1a', at=(0, .1), k=.75); [p.ring(0, .10, r, .03, '#ffb04a', .7, glow=.06) for r in (.62, .82, 1.02)]; p.obj('head_front', 0, -.16, 1.30, key=('#ffc89a', .5), rl=('#ff6a2a', 1.8), rr=('#ffa03a', 1.8), amb=('#7a2a3a', .8), tint='#d88a6a'); [(p.glow(x, .235, .11, '#ffc23a', 2.6), p.flare(x, .235, .34, '#fff0b0', 1.0, 2, 0)) for x in (-.15, .13)]; return p
@icon('wild_swings')
def _(): p = P('#200a04', '#c8501a', k=.75); p.slash(.05, -.05, .95, 210, -30, .40, '#ff7a1a', '#fff0b8', 1.0, seed=3); p.slash(-.1, -.1, .80, 20, -150, .22, '#e8301a', '#ffd0a0', .7, seed=6); p.obj('battleaxe', .02, -.04, 1.10, rot=-14, **METALWARM); return p
@icon('frenzy')
def _():
    p = P('#240a02', '#e0541a', at=(0, 0), k=.8)
    for d in (.34, -.34): p.cut((-1.0 + d, -.86), (.86 + d, 1.0), .05, '#ff6a1a', '#fff0c0', .8, .04, glow=.08); p.cut((1.0 + d, -.86), (-.86 + d, 1.0), .05, '#ff6a1a', '#fff0c0', .8, -.04, glow=.08)
    p.obj('dagger', .03, .02, 1.12, flip=True, **METALWARM); p.obj('dagger', -.03, .02, 1.12, **METALCOLD); burst(p, 0, .06, .34, 9, '#ffc03a', seed=3, k=.9); p.sparks(34, 'amber', 1.8, 0, .06, 1.0, tail=.12, vel='out'); return p
@icon('whirl')
def _(): p = P('#101a24', '#7a8a9a', at=(0, .2), k=.7); funnel(p, 0, -.95, 1.80, .92, ('#2a3044', '#a8b4c8', '#ffffff'), seed=5); rocks(p, [(-.72, -.30, .10, 12), (.66, -.46, .12, 40), (.78, .02, .08, 70), (-.50, -.70, .08, 5)], ('#2a2030', '#8a6a5a', '#ffd8a0')); return p
@icon('pain_is_fuel')
def _():
    p = P('#1a0406', '#a8280e', at=(0, .2), k=.75); p.flame(0, -.9, .95, 1.95, seed=12, k=1.0); p.obj('heart_real', 0, -.16, .92, key=('#ffc8b0', .55), rl=('#ff8a2a', 2.0), rr=('#ffb03a', 2.0), amb=('#8a1a3a', .7), sat=1.3); p.flame(-.36, -.95, .26, .75, seed=3, k=.9); p.flame(.38, -.98, .28, .80, seed=8, k=.9); return p
@icon('rampage')
def _():
    p = P('#200804', '#e0601a', at=(.3, .1), k=.8); p.speed(4, 22, '#ffc07a', .7, w=(.01, .04), L=(.6, 1.6), x=-.3)
    for i, x in enumerate((-.92, -.68, -.42, -.14)): p.sil('fig_run', x, -.02, 1.06, 0, ('#ff4a1a', .8 + i * .15), flip=True, alpha=.20 + i * .13)
    p.obj('fig_run', .24, -.02, 1.12, flip=True, key=('#ffd0a0', .45), rl=('#ff7a2a', 1.8), rr=('#ffd06a', 2.6), amb=('#6a2a3a', .7), aura=('#ff6a1a', .8)); return p
@icon('unstoppable')
def _(): p = P('#1c1404', '#e8b02a', at=(0, 0), k=.75); burst(p, 0, .02, .80, 13, '#ffc02a', seed=4); p.obj('chain_broken', 0, 0, 1.24, **METALCOLD); p.sparks(36, 'gold', 1.8, 0, 0, 1.0, tail=.12, vel='out'); return p
@icon('steel_tempest')
def _():
    p = P('#200c06', '#d86a1a', at=(.4, .4), k=.75); p.speed(45, 26, '#ffd89a', .8, w=(.01, .035), L=(.6, 1.5))
    for x, y, s in ((-.42, .34, .84), (.36, -.44, .84), (.06, .04, 1.16)): p.obj('sword', x, y, s, key=('#eef0ff', .85), rl=('#ff9a3a', 1.8), rr=('#ffb04a', 1.6), amb=('#a8b0e8', .8))
    return p
@icon('savage')
def _(): p = P('#1a0a02', '#8a4a12', k=.8); [p.cut((x + .30, .95), (x - .30, -.80), .07, '#ff8a1a', '#fff0c0', .9, .05, dark='#200804', glow=.09) for x in (-.62, -.26, .10, .46)]; p.obj('claw', .20, -.18, 1.12, key=('#fff0d8', .8), rl=('#ff8a2a', 1.7), rr=('#ffb84a', 1.7), amb=('#c89ab0', .7)); return p
@icon('endless_rage')
def _():
    p = P('#1c0604', '#8a1e0a', k=.75); t = np.linspace(0, TAU, 90); q = [(math.sin(a) * .74, math.sin(a) * math.cos(a) * .98) for a in t]; d, _ = stroke(q, .12); m = cover(d); p.fire(m, 90, .55, 4.0, seed=6, core=.35); p.over(m, ramp(ss(0, .10, d) + (fbm(X * 7, Y * 7) - .5) * .35, [(0, '#d82a06'), (.5, ('#ff8a1a', 1.4)), (1, ('#fff0a8', 2.2))])); p.sparks(30, 'orange', 1.8, 0, .2, 1.1, tail=.08, vel=(0, 1)); return p
# ================================================================ guardian
@icon('toughness')
def _(): p = P('#0a1424', '#3a6aa8', at=(0, .3), k=.8); p.obj('anvil', 0, -.10, 1.16, **METALCOLD); burst(p, .10, .46, .46, 11, '#ffc84a', seed=5); p.sparks(40, 'amber', 2.0, .10, .46, .9, tail=.14, vel='out'); return p
@icon('shield_mastery')
def _(): p = P('#08182e', '#3a8ad8', k=.8); p.rays(0, 0, 14, '#c8e8ff', .4, .2, 1.6); p.obj('crossed_swords', 0, .08, 1.36, **METALCOLD); p.obj('shield_round', 0, -.06, .86, **METALWARM); return p
@icon('taunting_blows')
def _(): p = P('#1a0c14', '#b8482a', at=(0, .1), k=.75); p.obj('breastplate', -.06, .02, 1.22, rot=2, key=('#c8d0f0', .6), rl=('#6a9aff', 1.2), rr=('#ff8a4a', 1.2), dim=.8); [p.ring(.04, -.06, r, .04, '#ffd04a', .9, glow=.08) for r in (.62, .86)]; p.obj('fist', .10, -.24, .84, rot=38, key=('#ffe8d0', .85), rl=('#ff9a4a', 1.5), rr=('#ffb05a', 1.5)); return p
def thorns(p, r=.72, col='#5a8a2a', shade='#1a2a14', top='#c8e86a', w=.075, n=13, seed=3, th='#ffe8b0'):
    g = rng(seed); q = [(math.cos(a) * r * (1 + .05 * math.sin(a * 5)), math.sin(a) * r * (1 + .05 * math.sin(a * 5))) for a in np.linspace(0, TAU, 70)]
    for i in range(n): a = TAU * i / n + g.uniform(-.1, .1); s = 1 if i % 3 else -1; b = a + .55 * g.choice([-1, 1]); c = np.array([math.cos(a), math.sin(a)]) * r; e = c + np.array([math.cos(b), math.sin(b)]) * .30 * s; o = np.array([-math.sin(a), math.cos(a)]) * .075; p.shape(poly([c - o, e, c + o]), th, shade='#8a5a2a', top='#ffffff', bevel=.05, shadow=.6)
    d1, _ = stroke(q, w); p.shape(cover(d1), col, shade=shade, top=top, bevel=w, relief=1.2, shadow=.7, tex=.5); return p
@icon('thorns')
def _(): p = P('#081610', '#2a7a5a', k=.75); p.obj('shield_round', 0, 0, .74, **METALCOLD); thorns(p, .74); p.drops([(.62, -.72, .10, 270), (-.80, -.44, .08, 270)], '#e01020'); return p
@icon('steady')
def _():
    p = P('#04142e', '#2a78c8', at=(0, .3), k=.8); m = np.maximum.reduce([cover(stroke([(0, .50), (0, -.72)], .085)[0]), cover(stroke([(-.36, .36), (.36, .36)], .070)[0]), cover(stroke(arc(0, -.12, .64, 200, 340, 40), [.07, .10, .115, .10, .07])[0]), poly([(-.86, -.42), (-.48, -.10), (-.44, -.50)]), poly([(.86, -.42), (.48, -.10), (.44, -.50)]), np.clip(disc(0, .70, .20) - disc(0, .70, .095), 0, 1), disc(-.36, .36, .10), disc(.36, .36, .10)])
    for i, y in enumerate((-.30, -.60, -.88)): p.shape(ss(.02, -.02, Y - (y + .05 * np.sin(X * 6 + i * 2))), ('#1a5ab0', '#1a6ac8', '#2a8ae0')[i], shade='#0a2a6a', top='#8ad8ff', bevel=.10, shadow=.0, k=.55)
    p.shape(m, '#ffc23a', shade='#a84a1a', top='#fff4b8', bevel=.07, relief=1.3, gloss=1.0, rim='#fff2c0', shadow=.8); return p
@icon('firm_grip')
def _(): p = P('#0c1826', '#4a7a9a', k=.75); p.obj('chain', 0, 0, 1.36, **METALCOLD); p.obj('fist', .02, -.30, 1.02, key=('#ffe8d4', .82), rl=('#6ab0ff', 1.5), rr=('#ffb06a', 1.4)); return p
@icon('vitality')
def _(): p = P('#2a0410', '#ff5a5a', at=(0, 0), k=.7); p.rays(0, 0, 18, '#ffd0b0', .8, .3, 1.7); p.obj('heart', 0, -.02, 1.12, key=('#fff0e8', .85), rl=('#ff9a5a', 1.6), rr=('#ff7a8a', 1.6), aura=('#ffd08a', 1.0, .08)); return p
@icon('reprisal')
def _():
    p = P('#0a1430', '#a82a2a', at=(.5, .4), k=.8); p.slash(-.3, -.5, 1.36, 104, 0, .34, '#ff5a2a', '#fff0c8', 1.0, seed=3); p.obj('sword', .26, .26, 1.00, **METALWARM); p.obj('shield_tower', -.34, -.26, .84, rot=6, **METALCOLD); return p
@icon('living_wall')
def _():
    p = P('#0c1a1a', '#4a9a7a', at=(0, .2), k=.8); g = rng(4); k = 0
    for r in range(5):
        y0 = -1.0 + r * .40; off = .22 if r % 2 else 0
        for c in range(-1, 5):
            x0 = -1.12 + c * .50 + off; w = poly([(x0 + .025 + g.uniform(0, .02), y0 + .03), (x0 + .475, y0 + .025 + g.uniform(0, .02)), (x0 + .47, y0 + .375), (x0 + .03, y0 + .37 - g.uniform(0, .02))]); t = g.uniform(.75, 1.1)
            if r == 4 and c in (1, 2): continue
            p.shape(w, C('#6a7a9a') * t, shade=C('#22284a') * t, top='#d8e4ff', bevel=.05, relief=1.2, gloss=.15, tex=.9, seed=k, shadow=.35); k += 1
    n = fbm(X * 5, Y * 5, 8, 4); p.over(ss(.56, .62, n) * ss(1.0, -.1, Y + .2), ramp(np.clip(n * 1.8 - .7, 0, 1), [(0, '#1a4a22'), (1, '#9ae06a')]), .85)
    for x in (-.26, .26): p.shape(poly(smooth([(x - .19, .06), (x, .20), (x + .19, .06), (x, -.06)], 6)), ('#aaffc8', 1.6), top='#ffffff', bevel=.05, inner=('#e8fff0', 1.6), shadow=.8); p.glow(x, .07, .34, '#4affa0', .9)
    return p
@icon('aftershock')
def _():
    p = P('#1a0c0a', '#8a4a2a', at=(0, .8), k=.8); ground(p, .30, '#4a3038', '#b87a5a'); q = [(-1.1, -.86), (-.62, -.52), (-.30, -.62), (.06, -.22), (.34, -.30), (.62, .06), (.74, .26)]; d, u = stroke(q, [.16, .15, .13, .11, .09, .05, .01]); m = cover(d); p.dark(blur(m, .03) * 1.4, .8); p.heat(m * (.62 + ss(0, .09, d) * .5), FIRE, 1.3, 1.0); p.add(np.exp(np.minimum(d, 0) / .06) * (d < 0), '#ff6a12', 1.0)
    for x, y, s in ((-.62, -.52, .85), (.06, -.22, .60), (.62, .06, .38)): p.flame(x, y - .06, .20 * s, .95 * s, seed=int(s * 20), k=.95)
    rocks(p, [(-.20, .30, .13, 10), (.34, .52, .10, 40), (-.76, .56, .15, 70), (.80, .62, .08, 5), (.44, -.72, .16, 20), (-.02, .78, .08, 11)], ('#241430', '#7a5a5a', '#ffb87a')); return p
@icon('second_skin')
def _(): p = P('#04201a', '#2a9a6a', k=.75); [p.sil('breastplate', 0, -.02, s, 0, ('#4affa0', .7), alpha=a) for s, a in ((1.36, .22), (1.24, .34))]; p.obj('breastplate', 0, -.02, 1.02, key=('#f0fff4', .75), rl=('#5affa0', 1.8), rr=('#8affc8', 1.8), amb=('#8ac8c0', .8), aura=('#4affa0', 1.0, .05)); p.sparks(34, '#b8ffd0', 1.6, 0, 0, 1.1, tail=.05, vel=(0, 1)); return p
@icon('bulwark')
def _(): p = P('#1a1206', '#d8a02a', at=(0, .1), k=.75); p.rays(0, .1, 16, '#fff0b0', .7, .2, 1.7); p.obj('shield_tower', 0, 0, 1.22, key=('#fff6e8', .85), rl=('#ffc04a', 2.0), rr=('#ffd86a', 2.0), amb=('#a8b0e0', .85), aura=('#ffd25a', 1.0, .08)); return p
@icon('colossus')
def _():
    p = P('#0a1a3a', '#7ab0f0', at=(0, .4), k=.8); p.rays(0, .3, 14, '#ffffff', .35, .4, 1.8); p.obj('head_front', 0, .02, 1.30, mono=1, tint='#8a7a78', key=('#fff0d8', .55), cap=1.2, rl=('#7ac0ff', 1.6), rr=('#ffc88a', 1.6), amb=('#6a74a8', .8)); m = p.m; n = ridge(X * 2.4 + 2, Y * 2.4, 13, 3); p.over(m * ss(.86, .97, n), '#241c2c', .85); g = fbm(X * 4, Y * 4, 9, 4); p.over(m * ss(.56, .64, g) * ss(-.2, .6, Y + X * .3), '#5a8a3a', .6); [(p.glow(x, .30, .12, '#7ae8ff', 2.6), p.flare(x, .30, .26, '#d8ffff', .8, 2, 0)) for x in (-.16, .14)]
    cloud(p, [(-.95, -.70, .42), (-.50, -.84, .38), (0, -.92, .36), (.48, -.84, .38), (.95, -.70, .44)], ('#2a4a8a', '#a8ccf0', '#ffffff')); [p.line(smooth([(x - s, y + s * .4), (x - s * .4, y + s * .5), (x, y), (x + s * .4, y + s * .5), (x + s, y + s * .4)], 5), .012, '#10142a', 1, .001) for x, y, s in ((-.70, .52, .09), (.72, .34, .08), (.60, .60, .06))]; return p
# ================================================================ pyromancer
def log(p, a, b, w=.085, seed=1): d, t = stroke([a, b], w); p.shape(cover(d), '#7a4a2a', shade='#2a1018', top='#d8a06a', bevel=w, relief=1.2, tex=1.2, seed=seed, shadow=.7, gloss=.1); p.over(disc(b[0], b[1], w * .82), ramp(np.sin(np.hypot(X - b[0], Y - b[1]) * 130) * .5 + .5, [(0, '#8a4a22'), (1, '#e8b070')])); return p
@icon('kindling')
def _(): p = P('#1a0a08', '#8a3a12', at=(0, 0), k=.75); log(p, (.72, -.86), (-.56, -.46), seed=2); log(p, (-.72, -.86), (.56, -.46), seed=3); p.flame(0, -.66, .46, 1.40, seed=5, k=1.05); p.glow(0, -.30, .6, '#ff8a2a', .6); p.sparks(26, 'amber', 1.8, 0, .4, .9, tail=.06, vel=(0, 1)); return p
@icon('slow_burn')
def _():
    p = P('#180a1c', '#7a2a4a', k=.7); t = np.linspace(0, 1, 60); q = [(math.cos(a * 11.5 + 1.0) * (.18 + .62 * a), math.sin(a * 11.5 + 1.0) * (.18 + .62 * a)) for a in t]; d, u = stroke(q, .085); m = cover(d); s = .5 + .5 * np.sin(u * 150 + d * 40); p.shape(m, mix('#a87a4a', '#e8c08a', s[..., None]) if False else '#c89a5a', shade='#4a2a2a', top='#ffe8b8', bevel=.08, relief=1.0, shadow=.7, tex=.3); p.over(m * ss(.4, .1, s), '#5a3222', .6); e = q[-1]; p.over(m * ss(.86, .97, u), ('#ff6a1a', 1.8)); p.flame(e[0], e[1] - .10, .24, .62, seed=3); p.flare(e[0], e[1], .55, '#ffd08a', 1.2, 4, 20); p.sparks(34, 'amber', 2, e[0], e[1], .5, tail=.10, vel='out'); return p
@icon('quick_spark')
def _(): p = P('#1c0a04', '#c85a12', at=(.3, .2), k=.75); p.speed(28, 22, '#ff9a3a', 1.0, w=(.01, .05), L=(.6, 1.5), x=-.45, y=-.3); p.line([(-1.0, -.62), (.32, .18)], [.0, .10], ('#ffb03a', 1.6), 1, .14, '#ff5a12'); burst(p, .34, .20, .62, 8, '#ff9a1e', seed=2, inner=.22); p.flare(.34, .20, 1.05, '#fff0b0', 1.4, 4, 0, .05); p.glow(.34, .20, .22, '#ffffff', 2.2); return p
@icon('scorched_earth')
def _():
    p = P('#1a0404', '#c8360a', at=(0, .1), k=.8); m = ss(-.10, -.16, Y + .05 * np.sin(X * 5)) * ss(-.5, -.3, Y); p.fire(m, 90, 1.0, 3.0, seed=7, core=.3); ground(p, -.34, '#1c0c12', '#5a2a22'); cracks(p, -.1, -.95, 9, 1.4, '#ff6a12', 5, .42, .035, a0=10, a1=170)
    for x, s in ((-.52, 1.0), (.56, .82)):
        for q, w in (([(x, -.46), (x + .03, .0), (x - .02, .46 * s)], [.07, .045, .012]), ([(x + .02, -.05), (x + .24, .20), (x + .26, .42)], [.03, .02, .004]), ([(x + .02, .06), (x - .20, .30), (x - .22, .52)], [.03, .02, .004]), ([(x, .24), (x + .14, .46), (x + .12, .62)], [.022, .015, .003])): p.over(cover(stroke(smooth([(a, b if b < -.4 else b * s + (s - 1) * .3) for a, b in q], 5), w)[0]), '#0a0208')
    return p
@icon('ember_heart')
def _():
    p = P('#120406', '#7a1a0a', k=.75); m = poly(place(HEART, 0, -.04, .86)); p.glow(0, 0, .95, '#ff4a12', .7); p.shape(m, '#4a2426', shade='#120610', top='#8a4a42', bevel=.30, relief=1.2, tex=1.6, gloss=.1, shadow=.7); n = ridge(X * 2.0 + 1, Y * 2.0, 11, 3); c = m * ss(.76, .94, n); p.add(c, '#ff6a12', 2.6); p.add(m * ss(.88, .99, n), '#fff0a0', 2.4); p.add(m * np.exp(-(RR / .42) ** 2), '#ff7a1a', .9); p.flame(0, .30, .30, .62, seed=6, k=.9); p.sparks(34, 'orange', 1.8, 0, .3, 1.0, tail=.05, vel=(0, 1)); return p
@icon('singe')
def _(): p = P('#1c0a0a', '#a84a1a', at=(.2, .2), k=.75); p.obj('feather_gold', -.06, -.06, 1.22, key=('#ffe8c8', .7), rl=('#ff7a2a', 1.6), rr=('#ffa03a', 1.6), amb=('#a86a7a', .7), tint='#d8a07a'); p.fire(cover(stroke([(.10, .16), (.62, .74)], .16)[0]) , 70, .8, 3.6, seed=5, core=.45); p.fire(cover(stroke([(-.10, -.20), (.30, .10)], .05)[0]), 80, .5, 4.6, seed=8, core=.3); p.sparks(34, 'amber', 1.8, .4, .5, .8, tail=.06, vel=(0, 1)); return p
@icon('cinderstorm')
def _(): p = P('#1a0404', '#9a200a', at=(0, .1), k=.8); funnel(p, 0, -.95, 1.80, .92, ('#8a1206', '#ff7a14', '#ffe89a'), seed=9, glow='#ff5a12', lean=-.18); p.glow(0, -.7, .5, '#ff8a2a', .7); p.sparks(70, 'amber', 2.0, 0, .1, 1.2, (.008, .028), tail=.10, vel='out'); return p
@icon('pyre')
def _():
    p = P('#100616', '#7a2a2a', at=(0, .2), k=.75); p.flame(0, -.42, .62, 1.50, seed=9, k=1.05); m = poly([(-.62, -.34), (.62, -.34), (.50, -.56), (.24, -.70), (.18, -.98), (-.18, -.98), (-.24, -.70), (-.50, -.56)]); p.shape(m, '#7a7a9a', shade='#1c1830', top='#ffd8a8', bevel=.10, relief=1.2, tex=.7, shadow=.7); p.shape(poly([(-.70, -.28), (.70, -.28), (.66, -.40), (-.66, -.40)]), '#ffb84a', shade='#8a3a1a', top='#fff0b8', bevel=.05); return p
@icon('hot_streak')
def _():
    p = P('#200806', '#c8501a', at=(.3, .3), k=.75)
    for x, y, r, s in ((-.28, .42, .17, 3), (.40, -.46, .17, 6), (.30, .28, .27, 9)): p.fire(disc(x, y, r, .05), 225, 1.45, 3.8, seed=s, core=.6, k=1.05); p.glow(x + .04, y + .04, r * .9, '#ffd05a', 1.0); p.glow(x + .06, y + .06, r * .5, '#ffffff', 2.0)
    return p
@icon('backdraft')
def _():
    p = P('#140c14', '#5a2a2a', k=.8); r = ridge(X * 3, Y * 4, 5, 3); p.over(np.ones((N, N), F), ramp(np.clip(r * .7 + .1, 0, 1), [(0, '#120a16'), (.7, '#4a3444'), (1, '#8a6a6a')]), .9); d = poly([(-.52, -1.1), (-.52, .22)] + arc(0, .22, .52, 180, 0, 20) + [(.52, -1.1)]); fr = poly([(-.74, -1.1), (-.74, .22)] + arc(0, .22, .74, 180, 0, 20) + [(.74, -1.1)]); p.shape(fr, '#8a88a8', shade='#1c1830', top='#ffd0a0', bevel=.12, tex=.9, shadow=.8); p.over(d, '#0c0208'); p.glow(0, -.9, .9, '#ff5a12', .9)
    p.flame(-.30, -1.05, .40, 1.45, seed=3, k=1.0); p.flame(.32, -1.05, .40, 1.60, seed=7, k=1.0); p.flame(0, -1.05, .56, 2.10, seed=11, k=1.05); p.sparks(50, 'amber', 2, 0, .3, 1.0, tail=.08, vel=(0, 1)); return p
@icon('flameskin')
def _():
    p = P('#1a0404', '#a8280a', k=.75); p.flame(0, -.55, 1.0, 1.62, seed=14, k=1.0); p.obj('head_front', 0, -.22, 1.12, key=('#ff9a5a', .45), rl=('#ff8a1a', 2.2), rr=('#ffb03a', 2.2), amb=('#7a1a1a', .9), mono=.8, tint='#a83a2a'); n = ridge(X * 3.0, Y * 3.0, 21, 3); p.add(p.m * ss(.80, .96, n), '#ff7a14', 2.2); [p.glow(x, .12, .10, '#fff0a0', 2.8) for x in (-.13, .11)]; p.flame(0, .42, .42, .62, seed=5, k=1.0); return p
@icon('conflagration')
def _(): p = P('#260602', '#ff6a12', k=.8); burst(p, 0, 0, 1.15, 15, '#ff7a12', seed=7, inner=.5); [p.fire(disc(math.cos(a) * .42, math.sin(a) * .42, .26, .06), math.degrees(a), .6, 3.2, seed=i, core=.35) for i, a in enumerate(np.arange(7) / 7 * TAU)]; p.obj('skull', 0, -.02, .86, key=('#ffe0a8', .45), rl=('#ff6a1a', 1.8), rr=('#ff8a2a', 1.8), amb=('#5a1420', .8), low=('#ff8a2a', 1.0), sat=1.1); [p.glow(x, -.01, .11, '#ffe05a', 2.4) for x in (-.16, .14)]; return p
@icon('sunfire')
def _():
    p = P('#2a0e02', '#ffb02a', k=.7); a = np.arctan2(Y, X); n = fbm(np.cos(a) * 3 + 5, np.sin(a) * 3 + 5, 4, 4); r = .62 + (n - .5) * .9 * 1.0; p.add(np.exp(-np.clip(RR - .5, 0, 9) / (.10 + n * .22)), '#ff8a1a', 1.2); q = []; [q.append((math.cos(t) * R, math.sin(t) * R)) for i in range(24) for t, R in [(TAU * i / 24 + (.12 if i % 2 else 0), (1.0 if i % 4 == 0 else .86) if i % 2 == 0 else .56)]]; m = poly(q); p.heat(m * (1.05 - RR * .55), FIRE, 1.2, 1.0); d = disc(0, 0, .52); g = ridge(X * 3.4, Y * 3.4, 8, 4); p.over(d, ramp(np.clip(.35 + g * .55 + (1 - RR / .52) * .3, 0, 1), [(0, '#e8420a'), (.5, ('#ffb02a', 1.4)), (1, ('#fff6c0', 2.0))])); p.add(np.exp(-((RR - .52) / .04) ** 2), '#ffe08a', 1.4); p.glow(0, 0, .8, '#ffa02a', .5); return p
@icon('heart_of_the_phoenix')
def _():
    p = P('#200408', '#c8281a', k=.75); m = np.maximum(poly(wing(.12, -.06, 1.16, 1)), poly(wing(-.12, -.06, 1.16, -1))); p.add(blur(m, .09), '#ff5a12', .9); p.fire(m * .7, 90, .40, 4.4, seed=4, core=.4); d = dist(m); p.heat(m * (.46 + ss(0, .10, d) * .40 + (fbm(X * 7, Y * 7) - .5) * .3), FIRE, 1.15, .95); p.obj('heart', 0, -.22, .62, key=('#ffe8c8', .85), rl=('#ffc03a', 2.0), rr=('#ffc03a', 2.0), aura=('#ffb03a', 1.2, .07)); p.sparks(36, 'amber', 1.8, 0, .1, 1.2, tail=.06, vel=(0, 1)); return p
# ================================================================ cryomancer
@icon('deep_cold')
def _(): p = P('#020a30', '#1a4ad8', k=.8); m = snowflake(0, 0, .88, .072); p.add(blur(m, .07), '#4ac8ff', 1.0); p.shape(m, '#a8ecff', shade='#2a6ae0', top='#ffffff', bevel=.05, relief=1.1, inner=('#ffffff', .8), rim='#ffffff', shadow=.6); p.glow(0, 0, .22, '#ffffff', 1.4); p.sparks(40, 'ice', 1.4); return p
@icon('bitter_wind')
def _():
    p = P('#0a2438', '#4aa0c8', at=(-.3, .2), k=.8); p.speed(4, 18, '#e8fbff', .5, L=(.6, 1.5))
    for i, (x, y, r, L) in enumerate(((.34, .40, .30, 1.4), (.52, -.14, .24, 1.6), (.10, -.52, .27, 1.2))): q = [(x - L, y + r + .02)] + arc(x, y, r, 90, -190, 34); q = [(a, b) if k == 0 else (x + (a - x) * (1 - .45 * k / 34), y + (b - y) * (1 - .45 * k / 34)) for k, (a, b) in enumerate(q)]; d, u = stroke(q, [.02, .07, .085, .08, .06, .02]); m = cover(d); p.dark(blur(m, .02), .5); p.add(blur(m, .05), '#5ad8ff', .7); p.over(m, ramp(ss(0, .07, d) + (noise(u * 40, d * 30) - .5) * .4, [(0, '#5ac0e8'), (.5, '#c8f4ff'), (1, ('#ffffff', 1.4))]))
    p.shards([(-.62, -.10, .40, .07, 8), (-.80, .22, .30, .05, 5), (-.70, -.80, .36, .06, 10)]); return p
@icon('thin_ice')
def _():
    p = P('#04102e', '#3a78c8', at=(0, .75), k=.8); p.glow(0, .70, .26, '#e8f8ff', 1.4); m = ss(.02, -.02, Y - .46); r = fbm(X * 3, Y * 9, 3, 4); p.over(m, ramp(np.clip(.10 + r * .45 + ss(-1, .46, Y) * .28, 0, 1), [(0, '#0c3a80'), (.5, '#3a90d0'), (1, '#c8f0ff')])); g = rng(4); h = np.zeros((N, N), F)
    q = [(math.cos(a) * .66 * g.uniform(.80, 1.12), -.34 + math.sin(a) * .40 * g.uniform(.80, 1.12)) for a in np.arange(11) / 11 * TAU]; h = poly(q); cracks(p, 0, -.34, 11, 1.5, '#c8f4ff', 9, .55, .03, core='#ffffff', k=.6); p.shape(poly([(x * 1.09, (y + .34) * 1.12 - .32) for x, y in q]), '#d8f6ff', shade='#4a9ad8', bevel=.03, shadow=.3); p.over(h, ramp(np.clip(.5 + (Y + .34) * .9, 0, 1), [(0, '#0a3a8a'), (.6, '#020a24'), (1, '#01040e')])); e = dist(h); p.add(h * ss(.05, 0, e), '#4ac8ff', 1.0)
    for x, y, s in ((-.20, -.42, .20), (.26, -.28, .16)): p.shape(poly([(x + math.cos(a) * s * g.uniform(.7, 1.1), y + math.sin(a) * s * .55 * g.uniform(.7, 1.1)) for a in np.arange(6) / 6 * TAU]), '#c8f0ff', shade='#2a7ac8', top='#ffffff', bevel=.03, shadow=.3)
    return p
@icon('shatter')
def _(): p = P('#04143c', '#3a90ff', k=.8); burst(p, 0, 0, .95, 14, '#6ad8ff', core='#ffffff', seed=6); rocks(p, [(-.58, .52, .25, 10), (.62, .56, .22, 40), (.66, -.44, .27, 70), (-.56, -.56, .24, 5), (.02, .78, .15, 33), (-.86, -.02, .15, 60), (.10, -.84, .17, 20), (.90, .06, .12, 9), (-.22, .20, .15, 9), (.26, -.12, .13, 9)], ('#0c44c0', '#6ad0ff', '#ffffff'), seed=6); p.glow(0, 0, .26, '#ffffff', 1.5); p.sparks(46, 'ice', 1.6, 0, 0, 1.2, tail=.10, vel='out'); return p
def fern(a, b, w, deep, curl=.18, out=None):
    out = [] if out is None else out; a, b = np.asarray(a, float), np.asarray(b, float); u = b - a; o = np.array([-u[1], u[0]]); q = [a + u * t + o * curl * math.sin(t * 2.4) for t in np.linspace(0, 1, 8)]; out.append((q, [w, w * .6, .002]))
    if deep:
        for i in range(1, 8):
            for s in (1, -1): t = math.atan2(*(q[i] - q[i - 1])[::-1]) + s * .85; L = np.hypot(*u) * .40 * (1 - i / 9.5); fern(q[i], q[i] + np.array([math.cos(t), math.sin(t)]) * L, w * .5, deep - 1, curl * -s * .8, out)
    return out
@icon('hoarfrost')
def _():
    p = P('#0a2850', '#5aa8e0', at=(.4, .4), k=.8); far = np.zeros((N, N), F)
    for a, b, w in (((-1.0, -1.0), (.62, .72), .050), ((1.0, -1.0), (.34, .10), .036), ((-1.0, 1.0), (-.36, .22), .036)): far = np.maximum.reduce([far] + [cover(stroke(q, v)[0], .010) for q, v in fern(a, b, w, 2 if w > .04 else 1)])
    p.add(blur(far, .05), '#8ae0ff', .7); p.over(far, ramp(np.clip(.75 + (fbm(X * 6, Y * 6) - .5), 0, 1), [(0, '#9ae0ff'), (1, ('#ffffff', 1.5))])); p.flare(.62, .72, .5, '#ffffff', .8); p.sparks(50, 'white', 1.3); return p
@icon('cold_blood')
def _(): p = P('#02142a', '#1a6a9a', k=.7); p.obj('eye_', 0, 0, 1.36, key=('#ffffff', .9), rl=('#4ae0ff', 1.6), rr=('#4a9aff', 1.6), amb=('#6ac8ff', .9), tint=('#4ac8ff', 1.0), shadow=.8); m = np.clip(1 - poly(smooth([(-1.04, -.06), (-.40, .52), (.30, .54), (1.04, .10), (.30, -.50), (-.40, -.50)], 8, True)), 0, 1); s = ridge(X * 5, Y * 5, 7, 2); p.shape(m, '#1f4a78', shade='#04122a', top='#7ad0f0', bevel=.12, relief=1.2, tex=1.0, shadow=.8); p.glow(-.24, .26, .16, '#ffffff', 1.2); return p
@icon('ice_barrier')
def _(): p = P('#04183c', '#3a9ae8', at=(0, .4), k=.8); g = rng(6); p.shards([(x, -1.08 + abs(x) * .05, (1.70 - abs(x) * .55) * g.uniform(.9, 1.06), .19, 90 - x * 9) for x in (-.78, .78, -.46, .46, -.14, .20)], ('#0c44c0', '#5ac8ff', '#f4ffff')); p.shards([(x, -1.12, .82 * g.uniform(.85, 1.1), .15, 90 - x * 16) for x in (-.92, -.60, -.28, .04, .36, .66, .95)], ('#1a5ad8', '#9ae8ff', '#ffffff')); p.flare(-.14, .52, .5, '#ffffff', .8); return p
@icon('icicles')
def _(): p = P('#061a3a', '#2a7ac8', at=(0, -.2), k=.8); p.shards([(x, .74, L, w, 270) for x, L, w in ((-.62, 1.10, .16), (.02, 1.62, .20), (.64, 1.24, .17), (-.32, .62, .11), (.34, .66, .11), (-.92, .60, .11), (.94, .60, .11))], ('#1450d0', '#8ae4ff', '#ffffff')); p.shape(ss(-.02, .02, Y - .66 - .07 * np.sin(X * 6 + 1) - .03 * np.sin(X * 13)), '#e8f6ff', shade='#6a9ad8', top='#ffffff', bevel=.14, relief=1.2, shadow=.7); p.drops([(.02, -.96, .06, 270)], '#8ae0ff', '#ffffff'); return p
@icon('permafrost')
def _(): p = P('#0a2440', '#7ab8d8', at=(0, .4), k=.75); p.obj('boot', .04, .16, 1.10, flip=True, key=('#d8f0ff', .7), rl=('#6ad8ff', 1.7), rr=('#a8f0ff', 1.7), amb=('#5a90d8', .9), tint='#a8d0f0', sat=.5); p.shards([(-.78, -1.05, .86, .15, 74), (-.44, -1.08, .74, .14, 98), (-.10, -1.08, .66, .14, 82), (.26, -1.08, .72, .14, 100), (.60, -1.06, .90, .16, 96), (.92, -1.0, .80, .13, 112), (-1.0, -.9, .8, .12, 62)], ('#1a5ad0', '#8ae4ff', '#ffffff')); return p
@icon('winters_reach')
def _(): p = P('#04122e', '#2a80d0', at=(.5, .4), k=.8); p.fire(cover(stroke([(-.6, -.6), (.2, .2)], .20)[0]), 225, .8, 3.0, FROST, .8, seed=5, core=.1); p.obj('hand_claw', .06, .06, 1.24, rot=-42, key=('#e8fbff', .8), rl=('#5ae0ff', 2.0), rr=('#8ac8ff', 2.0), amb=('#3a78d8', 1.0), tint='#8ad4ff', aura=('#4ac8ff', .8)); p.sparks(50, 'ice', 1.6, .5, .5, 1.0, tail=.08, vel=(1, 1)); return p
@icon('frozen_heart')
def _(): p = P('#040c34', '#3a6ae8', k=.8); g = rng(3); p.shards([(math.cos(math.radians(a)) * .34, math.sin(math.radians(a)) * .34 - .02, g.uniform(.56, .74), .15, a) for a in range(8, 368, 40)], ('#0c3cc0', '#5ac8ff', '#f4ffff')); p.obj('heart', 0, -.04, .88, mono=1, tint='#5ab8ff', key=('#ffffff', .9), rl=('#8af0ff', 1.8), rr=('#a8d8ff', 1.8), amb=('#7ab0ff', .9), aura=('#8ae8ff', .9, .06)); p.flare(-.20, .24, .5, '#ffffff', .9); return p
@icon('avalanche')
def _():
    p = P('#0c2a5a', '#6ab0f0', at=(.2, .7), k=.85); p.shape(poly([(-1.3, -1.1), (.30, .92), (1.4, -1.1)]), '#4a6aa8', shade='#142a5a', top='#e8f4ff', bevel=.9, relief=.9, tex=1.6, gloss=0, shadow=.4); p.shape(poly([(.30, .92), (-.06, .47), (.10, .40), (.20, .50), (.34, .36), (.46, .52), (.56, .56)]), '#f0f8ff', shade='#8ab0e8', top='#ffffff', bevel=.15, shadow=0); cloud(p, [(-.90, -.40, .36), (-.52, -.30, .30), (-.20, -.52, .36), (.20, -.44, .30), (.52, -.66, .36), (.92, -.56, .32), (-.70, -.80, .42), (-.05, -.92, .40), (.45, -1.0, .4)], ('#5a80c0', '#c8e0ff', '#ffffff')); rocks(p, [(-.66, .02, .12, 40), (.74, -.16, .10, 20), (-.34, -.06, .08, 5)], ('#6a90d0', '#d8ecff', '#ffffff')); p.sparks(60, 'white', 1.2); return p
@icon('orbiter')
def _():
    p = P('#060a30', '#3a4ac8', k=.75); p.stars(70); p.ring(0, 0, .92, .045, '#5ad8ff', 1.0, ry=.30, tilt=24, glow=.07, a0=0, a1=180); m = disc(0, 0, .46); p.shape(m, '#4aa8ff', shade='#0c2aa0', top='#e8ffff', bevel=.46, relief=1.0, gloss=1.2, rim='#a8f0ff', tex=.5, inner=('#ffffff', .2)); p.glow(0, 0, .8, '#3a9aff', .4); p.ring(0, 0, .92, .055, '#8aeaff', 1.4, ry=.30, tilt=24, glow=.08, a0=180, a1=360)
    for a, s in ((205, .17), (318, .12), (75, .10)): t = math.radians(a); x, y = math.cos(t) * .92, math.sin(t) * .30; c, k = math.cos(math.radians(24)), math.sin(math.radians(24)); x, y = x * c - y * k, x * k + y * c; p.shape(disc(x, y, s), '#b8f0ff', shade='#2a6ae0', top='#ffffff', bevel=s, gloss=1, shadow=.4); p.glow(x, y, s * 2, '#6ae0ff', .7)
    return p
@icon('absolute_zero')
def _(): p = P('#01040e', '#1a3a8a', k=.7); p.rays(0, 0, 22, '#8ae8ff', .9, .42, 1.6); a = np.arctan2(Y, X); n = fbm(np.cos(a) * 4 + 3, np.sin(a) * 4 + 3, 3, 3); p.add(np.exp(-np.clip(RR - .56, 0, 9) / (.05 + n * .13)), '#8ae8ff', 1.5); p.over(disc(0, 0, .56), '#01030c'); p.add(np.exp(-((RR - .56) / .025) ** 2), '#ffffff', 2.2); m = snowflake(0, 0, .40, .036); p.add(blur(m, .03), '#5ad0ff', .8); p.over(m, ('#d8fbff', 1.4)); p.flare(.40, .40, .75, '#ffffff', 1.2); return p
# ================================================================ stormweaver
@icon('charged_air')
def _():
    p = P('#120a30', '#6a4ad0', k=.8)
    for i, (r, a) in enumerate(((.92, 20), (.70, 150), (.48, 280))): p.slash(0, 0, r, a, a + 250, .20, '#a88aff', '#ffffff', .55, seed=i + 3, ry=r * .8, tilt=20 * i)
    [p.bolt([(x, y), (x + dx, y + dy)], .022, '#ffd03a', '#ffffff', .9, .25, seed=i + 5, branch=2) for i, (x, y, dx, dy) in enumerate(((-.34, .46, .30, -.34), (.40, .20, -.20, -.44), (-.46, -.30, .40, -.20), (.02, .10, .10, -.22)))]; p.sparks(40, 'volt', 1.8); return p
@icon('static_field')
def _(): p = P('#0a0a2c', '#4a3ad0', at=(0, -.3), k=.75); dome(p, 0, -.72, .92, '#8a7aff', .9, squash=1.55); [p.bolt([(math.cos(math.radians(a)) * .88, -.70 + math.sin(math.radians(a)) * 1.30), (math.cos(math.radians(a + 14)) * .45, -.70 + math.sin(math.radians(a + 14)) * .7), (0, -.62)], .022, '#ffd03a', '#ffffff', .85, .2, seed=a, branch=2) for a in (22, 62, 100, 140, 168)]; orbglow(p, 0, -.60, .16, '#ffe07a'); p.ring(0, -.72, .92, .035, '#b8a8ff', 1.0, ry=.16); return p
@icon('quicksilver')
def _(): p = P('#14122e', '#6a6ab0', at=(.2, 0), k=.75); p.speed(0, 24, '#d8e0ff', .8, w=(.01, .04), L=(.6, 1.5), x=-.35); p.obj('drop_', .16, -.02, .98, rot=90, mono=1, tint='#8a94b8', key=('#ffffff', 1.0), rl=('#c8a0ff', 2.2), rr=('#a8e0ff', 2.2), amb=('#5a5ab0', .8), glow=None); [p.obj('drop_', x, y, s, rot=90, mono=1, tint='#8a94b8', key=('#ffffff', 1.0), rl=('#c8a0ff', 2.0), amb=('#5a5ab0', .8), glow=None) for x, y, s in ((-.62, .42, .30), (-.52, -.50, .36))]; p.flare(.40, .24, .5, 'white', .9); return p
@icon('arc')
def _():
    p = P('#0c0c30', '#3a4ae0', at=(0, .1), k=.75)
    for i, (r, w) in enumerate(((.86, .036), (.60, .026), (.36, .018))): p.bolt([(math.cos(math.radians(a)) * r * .94, -.62 + math.sin(math.radians(a)) * r * 1.6) for a in (178, 150, 120, 90, 60, 30, 2)], w, ('#ffcf3a', '#c090ff', '#6ab8ff')[i], '#ffffff', 1.0, .12, seed=i + 3, branch=3, taper=False, fork=.2)
    for x in (-.80, .80): p.shape(poly([(x - .16, -1.1), (x - .10, -.74), (x + .10, -.74), (x + .16, -1.1)]), '#c8803a', shade='#4a1a2a', top='#ffe0a0', bevel=.06); p.shape(disc(x, -.62, .16), '#d8e0ff', shade='#4a4a9a', top='#ffffff', bevel=.16, gloss=1.2); p.glow(x, -.60, .26, '#ffe08a', 1.2)
    return p
@icon('conductor')
def _(): p = P('#0a0822', '#4a3a9a', at=(0, .5), k=.8); p.bolt([(.70, 1.1), (.34, .80), (.42, .62), (0, .40)], .045, '#ffcf3a', '#fffce0', 1.1, .14, seed=7, branch=4); p.bolt([(-.66, 1.1), (-.30, .72), (0, .40)], .024, '#a88aff', '#ffffff', .9, .18, seed=3, branch=3); p.shape(poly([(-.055, .42), (.055, .42), (.11, -1.1), (-.11, -1.1)]), '#e08a3a', shade='#5a1f22', top='#ffe8b0', bevel=.07, gloss=1, shadow=.7); [p.shape(poly([(x * 1.0 - w, y - .05), (x - w * .8, y + .05), (x + w * .8, y + .05), (x + w, y - .05)]), '#ffb04a', shade='#7a2a1a', top='#fff0c0', bevel=.05) for x, y, w in ((0, .02, .22), (0, -.30, .30), (0, -.64, .38))]; p.shape(disc(0, .42, .15), '#ffd87a', shade='#a8501a', top='#ffffff', bevel=.15, gloss=1.2); burst(p, 0, .42, .44, 10, '#ffe06a', seed=4); return p
@icon('grounded')
def _():
    p = P('#0c1420', '#4a4a9a', at=(0, .6), k=.75); m = ss(.02, -.02, Y - .06 - .03 * np.sin(X * 7)); n = fbm(X * 5, Y * 5, 6, 4); p.over(m, ramp(np.clip(n * .9 + (Y + 1) * .15 - .05, 0, 1), [(0, '#120a0e'), (.6, '#5a3a28'), (1, '#a8784a')])); p.over(m * ss(-.05, .03, Y - .02), '#4a9a3a', .9); goldbolt(p, .04, .56, .52, 6); g = rng(4)
    for i, a in enumerate((205, 232, 258, 285, 310, 338)): t = math.radians(a); p.bolt([(0, .04), (math.cos(t) * .45, .02 + math.sin(t) * .5), (math.cos(t + .15) * .95, .02 + math.sin(t + .1) * 1.05)], .026, '#ffc02a', '#fffbe0', .8, .2, seed=i + 5, branch=3, fork=.4)
    p.glow(0, .05, .30, '#fff0a0', 1.6, sy=.5); return p
@icon('surge')
def _():
    p = P('#160a34', '#7a3ae0', at=(0, 0), k=.8); p.speed(90, 20, '#c8a0ff', .7, w=(.008, .03), L=(.4, 1.0))
    for i, y in enumerate((-.62, -.12, .38)): m = poly([(0, y + .46), (.72, y - .10), (.72, y - .36), (0, y + .16), (-.72, y - .36), (-.72, y - .10)]); p.add(blur(m, .06), '#ffb82a', .5 + .3 * i); p.shape(m, ('#a85ae8', '#e88a5a', '#ffd02a')[i], shade=('#3a1a9a', '#a02a6a', '#ff7a1a')[i], top='#ffffff', bevel=.07, inner=('#fff0c0', .3 + .4 * i), rim='#ffffff', shadow=.5)
    p.bolt([(-.9, -.9), (-.84, 0), (-.9, .9)], .012, '#ffd03a', branch=2, seed=3); p.bolt([(.9, -.9), (.84, 0), (.9, .9)], .012, '#ffd03a', branch=2, seed=5); return p
@icon('flashover')
def _(): p = P('#1a1238', '#b8a0ff', at=(0, .1), r=1.1, k=1.0); burst(p, 0, -.05, 1.15, 16, '#e8d8ff', core='#ffffff', seed=4, inner=.55, k=.9); p.bolt([(.12, 1.15), (-.10, .72), (.06, .45)], .07, '#ffd03a', '#ffffff', 1.1, .14, seed=4, branch=4); p.sil('fig_mage', 0, -.16, 1.02, 0, '#0c0620', rim='#ffe07a', k=1.4, w=.03, a=90); [p.bolt([(0, -.95), (x * .5, -.85), (x, -.95)], .018, '#ffd03a', branch=2, seed=i + 3) for i, x in enumerate((-.95, .95))]; return p
@icon('high_voltage')
def _():
    p = P('#04102a', '#2a6ae0', at=(0, .4), k=.8)
    for i, (a, b) in enumerate(((-1.05, .90), (1.05, .78), (-1.0, .05), (1.02, -.10), (.25, 1.1))): p.bolt([(.30 * np.sign(a) if i < 4 else .08, .46), ((a + .3 * np.sign(a)) * .5, (b + .46) * .5 + .10), (a, b)], .042 if i < 2 else .026, '#3ab0ff', '#ffffff', 1.05, .18, seed=i + 13, branch=4, fork=.5)
    p.shape(poly([(-.20, -.86), (.20, -.86), (.13, .36), (-.13, .36)]), '#c8703a', shade='#4a1a22', top='#ffcf9a', bevel=.16, gloss=1.0, shadow=.8, bump=.012 * np.sin(Y * 62)); p.shape(poly([(-.44, -1.1), (.44, -1.1), (.36, -.84), (-.36, -.84)]), '#6a6a8a', shade='#1c1a34', top='#d8e0ff', bevel=.08); m = np.clip(1 - np.hypot(X / .46, (Y - .46) / .17), 0, 1); p.shape(ss(0, .06, m), '#d8e8ff', shade='#3a4a9a', top='#ffffff', bevel=.17, gloss=1.4, rim='#8ad8ff', shadow=.8); p.glow(0, .50, .55, '#5ac8ff', .8); p.flare(-.16, .52, .5, '#ffffff', 1.0); return p
@icon('storm_cell')
def _():
    p = P('#0e1026', '#4a5a9a', k=.7); m = poly(smooth([(-.34, .58), (-.34, .44), (-.62, .22), (-.66, -.40), (-.48, -.82), (.48, -.82), (.66, -.40), (.62, .22), (.34, .44), (.34, .58)], 6)); p.dark(samp(blur(m, .05), X - .03, Y + .05), .6); p.over(m, ramp(np.clip(.2 + ridge(X * 2.6, Y * 2.6, 4, 4) * .7 - RR * .2, 0, 1), [(0, '#0c0834'), (.6, '#4a2ac0'), (1, '#b090ff')])); q = np.zeros_like(X); s = P('#000000', '#000000', cloud=0) if False else None
    p.bolt([(-.10, .48), (.12, .14), (-.14, -.12), (.04, -.70)], .040, '#ffcf3a', '#fffce0', 1.1, .14, seed=3, branch=3, fork=.3); p.bolt([(.30, .30), (.40, -.10), (.28, -.55)], .018, '#c8a0ff', '#ffffff', .9, .2, seed=6, branch=2, fork=.2); p.bolt([(-.40, .16), (-.36, -.22), (-.44, -.60)], .018, '#c8a0ff', '#ffffff', .9, .2, seed=9, branch=2, fork=.2); d = dist(m); p.add(m * np.exp(-d / .05), '#c8e8ff', .8); p.add(np.exp(-(((X + .44) / .05) ** 2 + ((Y + .15) / .34) ** 2)), '#ffffff', .8); p.shape(poly([(-.42, .56), (.42, .56), (.40, .86), (-.40, .86)]), '#e09a3a', shade='#6a2a1a', top='#fff0b8', bevel=.07, gloss=1); p.shape(poly([(-.52, -.78), (.52, -.78), (.58, -.96), (-.58, -.96)]), '#e09a3a', shade='#6a2a1a', top='#fff0b8', bevel=.06, gloss=1); return p
@icon('live_wire')
def _():
    p = P('#10141c', '#2a7a7a', k=.75); t = np.linspace(0, 1, 90); q = [(-.95 + a * 1.30 + math.sin(a * 26) * .20, -.70 + a * .95 + math.cos(a * 26) * .26) for a in t]; d, u = stroke(q, .055); p.shape(cover(d), '#e8803a', shade='#5a1f2a', top='#ffe0a8', bevel=.055, relief=1.2, gloss=1, shadow=.8, rim='#ffd8a0'); e = q[-1]; [p.bolt([e, (e[0] + math.cos(math.radians(a)) * .55, e[1] + math.sin(math.radians(a)) * .55)], .028, '#ffd03a', '#ffffff', .9, .25, seed=a + 99, branch=2) for a in (-60, 5, 60, 118)]; burst(p, e[0], e[1], .42, 11, '#ffe05a', seed=4); return p
@icon('thunderhead')
def _(): p = P('#0a0c2a', '#5a4ab8', at=(0, -.2), k=.75); goldbolt(p, .06, -.44, .66, 4); cloud(p, [(-.62, .30, .36), (-.24, .50, .42), (.24, .54, .44), (.66, .30, .36), (0, .24, .40), (-.88, .18, .24), (.92, .20, .24), (.36, .20, .3), (-.36, .18, .3)], ('#1a1244', '#6a5ac8', '#f4ecff')); p.glow(.05, .06, .40, '#ffd86a', .7, sy=.5); return p
@icon('superconductor')
def _(): p = P('#081434', '#3a5ae0', k=.75); p.shards([(-.06, -1.02, 1.95, .27, 88), (-.40, -.98, 1.15, .18, 104), (.38, -.98, 1.25, .19, 76)], ('#0c44c0', '#6ad4ff', '#ffffff')); [p.bolt([(-.90, y), (-.40, y - .12), (.05, y + .10), (.45, y - .08), (.92, y + .10)], .030, '#ffcf2a', '#fffce0', .95, .16, seed=i + 4, branch=3, fork=.3, taper=False) for i, y in enumerate((.42, -.04, -.50))]; return p
@icon('eye_of_the_storm')
def _():
    p = P('#080626', '#3a2a9a', k=.7); a = np.arctan2(Y, X); u = np.log(np.maximum(RR, .02)); s = .5 + .5 * np.sin(a * 3 + u * 6.0); n = fbm(np.cos(a + u * 1.6) * RR * 4, np.sin(a + u * 1.6) * RR * 4, 5, 5); c = np.clip(s * .62 + n * .75 - .32, 0, 1); m = ss(1.15, .80, RR) * ss(.20, .30, RR); p.over(m, ramp(c, [(0, '#120a40'), (.45, '#4a3ac0'), (.75, '#a898ff'), (1, '#ffffff')])); p.over(disc(0, 0, .25, .05), ('#1a0c4a', 1.0)); p.add(np.exp(-((RR - .27) / .045) ** 2), '#ffe07a', 1.5); p.glow(0, 0, .16, '#fff6c0', 2.4); [p.bolt([(math.cos(t) * .34, math.sin(t) * .34), (math.cos(t + .7) * .62, math.sin(t + .7) * .62), (math.cos(t + 1.1) * .95, math.sin(t + 1.1) * .95)], .020, '#ffcf3a', '#ffffff', .8, .2, seed=i + 2, branch=2, fork=.3) for i, t in enumerate((0, 2.1, 4.2))]; return p
