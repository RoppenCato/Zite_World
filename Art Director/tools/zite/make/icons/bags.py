"""Bags, scrolls and elixirs (Robin, 2026-12-30). The things are in things_bags.py. The six strengths have one sign each, the same on scroll and bottle."""
import goods
from goods import *
ICONS = {}
def icon(*names):
    def w(f):
        for n in names: ICONS[n] = f
        return f
    return w
def put(id, *a, **k): goods.put(id, *a, **k); ICONS[id] = goods.ICONS.pop(id)
# ---------------------------------------------------------------- the six signs: (colour, shade, top, ribbon tint, ground)
def g_might(x, y, s):      # a raised fist
    f = np.maximum.reduce([poly(place(smooth(P_, 6, True), x, y, s, 0)) for P_ in ([(-.60, .62), (-.34, .74), (-.28, .10), (-.62, .10)], [(-.30, .74), (-.04, .82), (.0, .10), (-.32, .10)], [(.0, .80), (.26, .74), (.28, .10), (-.02, .10)], [(.30, .66), (.56, .54), (.58, .08), (.28, .08)])]); b = poly(place(smooth([(-.64, .30), (.60, .30), (.62, -.16), (.40, -.42), (.40, -.92), (-.36, -.92), (-.36, -.46), (-.66, -.12)], 5, True), x, y, s, 0)); t = poly(place(smooth([(-.70, .10), (-.30, .14), (.22, .06), (.26, -.16), (-.10, -.22), (-.60, -.16)], 6, True), x, y, s, 0)); return np.clip(np.maximum(f, b) * (1 - .55 * cover(stroke(place([(-.66, .16), (-.20, .20), (.28, .12), (.34, -.12), (.10, -.26)], x, y, s, 0), .035 * s)[0], .008)), 0, 1)
def g_fortune(x, y, s):      # a clover of four leaves: luck
    o = np.zeros_like(X)
    for a in (45, 135, 225, 315): t = math.radians(a); q = [(0, 0), (.22, .52), (.62, .66), (.78, .34), (.66, .08)]; L = smooth([(0, .06), (-.36, .34), (-.40, .72), (-.18, .86), (0, .72), (.18, .86), (.40, .72), (.36, .34)], 6, True); o = np.maximum(o, poly(place(L, x, y + .12 * s, s * .98, a - 90)))
    st = cover(stroke(place(smooth([(.0, .0), (.10, -.55), (.36, -.96)], 8), x, y + .12 * s, s, 0), .075 * s)[0]); return np.maximum(o * (1 - .45 * np.maximum.reduce([cover(stroke(place([(0, .10), (0, .56)], x, y + .12 * s, s, a - 90), .03 * s)[0], .008) for a in (45, 135, 225, 315)])), st)
def g_heart(x, y, s): return poly(place(smooth([(0, -.86), (-.62, -.24), (-.88, .24), (-.70, .66), (-.34, .74), (0, .44), (.34, .74), (.70, .66), (.88, .24), (.62, -.24)], 7, True), x, y, s, 0))
def g_vigour(x, y, s):      # a tree with roots: it stands and lasts
    c = np.maximum.reduce([disc(x + a * s, y + b * s, r * s) for a, b, r in ((0, .46, .44), (-.42, .22, .34), (.42, .22, .34), (-.22, .56, .32), (.24, .58, .30))]); t = poly(place([(-.13, .2), (.13, .2), (.12, -.42), (.52, -.86), (.30, -.88), (.06, -.62), (.08, -.96), (-.08, -.96), (-.06, -.62), (-.30, -.88), (-.52, -.86), (-.12, -.42)], x, y, s, 0)); return np.maximum(c * (1 - .5 * np.maximum.reduce([cover(stroke(place(L, x, y, s, 0), .03 * s)[0], .008) for L in ([(0, .1), (0, .56)], [(0, .16), (-.34, .36)], [(0, .2), (.34, .40)])])), t)
def g_stone(x, y, s):      # a shield with a boss
    o = poly(place(smooth([(-.74, .72), (0, .86), (.74, .72), (.72, .0), (.40, -.60), (0, -.92), (-.40, -.60), (-.72, .0)], 5, True), x, y, s, 0)); i = np.maximum(cover(stroke(place([(0, .84), (0, -.90)], x, y, s, 0), .045 * s)[0], .008), cover(stroke(place([(-.74, .20), (.74, .20)], x, y, s, 0), .045 * s)[0], .008)); b = disc(x, y + .20 * s, .20 * s); return np.maximum(o * (1 - .6 * i), b)
def g_wind(x, y, s):
    o = np.zeros_like(X)
    for z, l, r_, sg in ((.34, .62, .26, 1), (-.02, .80, .30, 1), (-.40, .46, .24, -1)):
        A = np.linspace(-90, 175, 20) if sg > 0 else np.linspace(90, -175, 20); c = (l - .28, z + sg * r_); L = [(-.92 + .2 * (z < -.2), z), (-.3, z)] + [(c[0] + math.cos(math.radians(a)) * r_, c[1] + math.sin(math.radians(a)) * r_) for a in A]; o = np.maximum(o, cover(stroke(place(L, x, y, s, 0), .080 * s)[0], .010))
    return o
def g_star(x, y, s):      # Intellect: the star of her sheet (ui/signs/star)
    return poly(place([(math.sin(i * math.pi / 5) * (1.0 if i % 2 == 0 else .47), math.cos(i * math.pi / 5) * (1.0 if i % 2 == 0 else .47)) for i in range(10)], x, y, s, 0))
BLADE = dict(blade=[(-.29, -.30), (-.32, .62), (0, 1.10), (.32, .62), (.29, -.30)], guard=[(-.66, -.18), (-.72, -.44), (-.20, -.56), (.20, -.56), (.72, -.44), (.66, -.18), (.20, -.28), (-.20, -.28)], grip=[(-.14, -.46), (-.14, -.92), (.14, -.92), (.14, -.46)])
def g_part(k, x, y, s, r=-45): return poly(place(BLADE[k], x, y, s, r))
def g_blade(x, y, s): return np.maximum.reduce([g_part(k, x, y, s) for k in BLADE])
SIGN = dict(might=(g_might, '#f0482a', '#8a1010', '#ffb06a'), fortune=(g_fortune, '#e8a010', '#8a4a06', '#ffe88a'), heart=(g_heart, '#ff4a8a', '#8a1048', '#ffb0cc'), vigour=(g_vigour, '#3aa830', '#0e5418', '#b0f07a'), stone=(g_stone, '#5a7ab8', '#243a6a', '#c8dcff'), wind=(g_wind, '#18a8d8', '#0a4a8a', '#a8f4ff'), intellect=(g_star, '#8a3af0', '#34108a', '#dcb4ff'))
GR = dict(might=('#2a0604', '#d8502a'), fortune=('#2a1804', '#e8b83a'), heart=('#2a0420', '#e85a9a'), vigour=('#04200c', '#5ac84a'), stone=('#0c1430', '#7a9ad8'), wind=('#04203a', '#4ac8f0'), intellect=('#16063a', '#9a6af0'))
def scroll(k):
    def f():
        fn, c, d, t = SIGN[k]; p = P(*GR[k], k=.85, cloud=.4); p.rays(0, 0, 16, t, .65, .3, 1.7); p.obj('scroll_', 0, 0, 1.17, **WARM, aura=(t, .8, .07)); m = fn(-.02, 0, .56); p.dark(blur(m, .05) * .8, .55, d); p.shape(m, c, shade=d, top=c, bevel=.05, relief=.9, gloss=.45, rim=t, shadow=.5, tex=.08, k=.86); p.sparks(20, t, 1.5, 0, 0, 1.2); p.flare(.66, .52, .20, '#ffffff', .8); return p
    return f
for k_ in SIGN: ICONS['scroll_' + k_] = scroll(k_)
@icon('scroll_blade')
def _():      # for weapons: dark iron with a glowing edge, so that no armour's scroll looks like it, small or large
    p = P('#1c0a08', '#ff8a3a', k=.85, cloud=.4); p.rays(0, 0, 16, '#ffc07a', .7, .3, 1.7); p.obj('scroll_', 0, 0, 1.17, **WARM, aura=('#ffb060', .9, .07)); x, y, s = -.05, -.03, .70; m = g_blade(x, y, s); p.dark(blur(m, .05) * .8, .55, '#5a1a10')
    b = g_part('blade', x, y, s); p.shape(b, '#ff6a2a', shade='#c8301a', top='#ffa040', bevel=.03, relief=.4, gloss=.2, rim='#ffd08a', shadow=.5, tex=.0); q = poly(place([(-.20, -.30), (-.22, .58), (0, .92), (.22, .58), (.20, -.30)], x, y, s, -45)); p.shape(q, '#3a3262', shade='#140c2c', top='#5a5488', bevel=.05, relief=.9, gloss=.45, rim='#9a94d8', shadow=.0, tex=.05)
    p.shape(g_part('grip', x, y, s), '#a8283a', shade='#4a0a1c', top='#d84a50', bevel=.03, relief=.8, gloss=.3, rim='#ff9a8a', shadow=.3, tex=.1); p.shape(np.maximum(g_part('guard', x, y, s), disc(x - .70 * s, y - .70 * s, .20 * s)), '#f0a820', shade='#8a4a06', top='#ffe07a', bevel=.04, relief=.9, gloss=.6, rim='#fff0b0', shadow=.4, tex=.05)
    p.sparks(20, '#ffb060', 1.5, 0, 0, 1.2); p.flare(.66, .52, .20, '#ffffff', .8); return p
@icon('scroll_clean')
def _():
    p = P('#0a1038', '#8ab8ff', k=.85, cloud=.4); p.rays(0, 0, 18, '#ffffff', .8, .3, 1.7); p.obj('scroll_pure', 0, 0, 1.17, **COOL, aura=('#e8f8ff', 1.0, .08)); g = rng(4)
    for x, y, r in ((-.22, .24, .34), (.16, -.04, .46), (-.20, -.30, .28), (.34, .34, .20)): p.glow(x, y, r * .6, '#8ae0ff', .5); p.flare(x, y, r, '#ffffff', 1.1)
    p.sparks(26, '#e8fbff', 1.7, 0, 0, 1.2); return p
def flask(k, obj, bg):
    def f():
        fn, c, d, t = SIGN[k]; p = P(*bg, k=.8, cloud=.45); p.rays(0, -.1, 14, t, .5, .3, 1.6); p.obj(obj, 0, .0, 1.12, glow=1.0, aura=(t, .9, .08), key=('#ffffff', .78), rl=('#ffe0b0', 1.1), rr=('#c8d8ff', 1.0)); m = fn(-.05, -.36, .31); p.dark(blur(m, .05), .7, d); p.shape(m, '#fff4d8', shade=d, top='#ffffff', bevel=.05, relief=.9, gloss=.5, rim='#ffffff', shadow=.4, tex=.04); p.sparks(16, t, 1.5, 0, 0, 1.2); p.flare(-.34, .16, .22, '#ffffff', .8); return p
    return f
for k_, o_, bg in (('might', 'flask_red', ('#1a0424', '#a83a7a')), ('vigour', 'flask_green', ('#04142a', '#2a7a9a')), ('fortune', 'flask_gold', ('#14062a', '#7a4ac8')), ('wind', 'flask_sky', ('#0a0a3a', '#4a5ad8'))): ICONS['elixir_' + k_] = flask(k_, o_, bg)
def bubbles(p, L, col='#c8fbff'):
    for x, y, r in L: p.ring(x, y, r, .016, col, .9, glow=.02); p.glow(x - r * .35, y + r * .35, r * .30, '#ffffff', 1.2)
put('elixir_gills', 'flask_gills', '#021a3a', '#1a9ad8', size=1.16, y=-.02, rays='#8af0ff', aura=('#6affe8', .9, .08), pre=lambda p: p.smoke(ss(-1, .9, Y), '#0a5ab8', .5, 2.0, lit='#6ae8ff'), post=lambda p: bubbles(p, ((-.70, .62, .12), (.74, .50, .09), (-.82, .20, .07), (.62, .80, .06), (-.44, .86, .05))), **COOL)
put('elixir_lightfoot', 'flask_light', '#14308a', '#8ad8ff', size=1.14, rays='#ffffff', aura=('#ffffff', .8, .07), sparks='#ffffff', pre=lambda p: p.smoke(ss(.2, -1, Y), '#ffffff', .75, 1.8, lit='#ffffff'), post=lambda p: [p.speed(90, 9, '#ffffff', .5, 5, (.004, .012), (.3, .7), 0, -.7, .8, .2), p.flare(.22, .42, .22, '#ffffff', .9)], **COOL)
put('elixir_bigly', 'flask_big', '#2a0c3a', '#e88a2a', size=1.26, y=.0, rays='#ffd080', aura=('#ffb04a', .9, .08), post=lambda p: [p.flare(-.44, .24, .30, '#ffffff', .9)] + [p.over(poly(place([(0, .16), (.12, -.02), (.045, -.02), (.045, -.18), (-.045, -.18), (-.045, -.02), (-.12, -.02)], x, y, 1.0, a)), ('#fff0b0', 1.4)) for x, y, a in ((-.80, .74, 45), (.80, .74, -45))], **WARM)
def tiny(p):      # small arrows in, a large flower beside: so small is the cup
    [p.over(poly(place([(0, .16), (.12, -.02), (.045, -.02), (.045, -.18), (-.045, -.18), (-.045, -.02), (-.12, -.02)], x, y, 1.0, a)), ('#fff0fa', 1.3)) for x, y, a in ((-.52, .70, 215), (.56, .70, 145))]; p.smoke(ss(.16, .0, np.abs(X - .02 - .10 * np.sin(Y * 7))) * ss(.28, .5, Y) * ss(1.0, .6, Y), '#ffffff', .9, 3.0, lit='#ffffff'); p.flare(.02, .30, .18, '#ffffff', .8)
put('elixir_tiny', 'cup_tiny', '#2a0a3a', '#b86ad8', size=1.06, y=-.04, rays='#ffe0ff', aura=('#fff0fa', .4, .06), post=tiny, **WARM)
put('elixir_firefly', 'flask_firefly', '#04102a', '#2a4a8a', size=1.10, aura=('#ffd84a', .7, .10), pre=lambda p: [p.stars(40), p.glow(0, -.1, 1.0, '#ff9a1a', .5)], post=lambda p: [p.glow(x, y, .26, '#e8ff6a', 1.0) for x, y in ((-.66, .72), (.70, .40), (-.70, .02), (.68, -.68))] + [p.sparks(18, '#ffe86a', 1.8, 0, 0, 1.1)], **WARM)
put('elixir_feather', 'flask_feather', '#1a0a4a', '#8a4ad8', size=1.06, y=-.04, rays='#ffe0ff', aura=('#ffd0ff', .9, .08), post=lambda p: [bubbles(p, ((.56, .80, .08), (-.24, .88, .06), (.72, .52, .05), (-.60, .50, .07), (-.72, -.10, .05)), '#ffe8ff'), p.flare(-.30, .28, .20, '#ffffff', .8)], **COOL)
# ---------------------------------------------------------------- bags
put('bag_1', 'bag_flour', '#1c2a0c', '#a8c84a', size=1.05, y=-.02, rays='#fff0b0', aura=('#fff0c0', .6, .06), pre=lambda p: p.smoke(ss(.3, -1, Y), '#fff8e8', .5, 2.2, lit='#ffffff'), **WARM)
put('bag_2', 'bag_moon', '#0a0830', '#6a6ae0', size=1.16, rays='#d8e0ff', aura=('#b8c8ff', .8, .08), pre=lambda p: p.stars(60), post=lambda p: [p.glow(-.10, -.10, .34, '#fff0b0', .30), p.flare(.52, .60, .18, '#ffffff', .8)], **COOL)
put('bag_3', 'bag_saddle', '#0a2a30', '#4ab8a0', size=1.05, rays='#e8ffd8', aura=('#ffe0b0', .6, .06), **WARM)
put('bag_4', 'bag_carpet', '#1a0a3a', '#8a5ad8', size=1.14, rays='#ffd8a0', aura=('#ffc87a', .7, .07), sparks='gold', **WARM)
put('bag_5', 'bag_sailor', '#2a1006', '#e8a05a', size=1.05, rays='#fff0c8', aura=('#c8f0ff', .6, .06), key=('#ffffff', .80), rl=('#8ae0ff', 1.2), rr=('#ffc88a', 1.1), amb=('#a8c0f0', .75))
put('bag_6', 'bag_stars', '#06041e', '#5a3ad8', size=1.18, aura=('#c8a8ff', 1.0, .10), pre=lambda p: [p.stars(120, '#ffffff', 1.3), p.glow(.04, .46, .8, '#ffc0ff', .6)], post=lambda p: [p.flare(.05, .62, .52, '#fff6c8', 1.1), p.flare(-.30, .50, .22, '#a8f0ff', .9), p.flare(.34, .46, .24, '#ffc0f0', .9)], **VIO)
put('bag_gloop', 'bag_gloop', '#12063a', '#7a3ac8', size=1.10, glow=.9, aura=('#b8ff6a', 1.0, .10), rays='#c8a0ff', key=('#ffffff', .75), rl=('#e8ff8a', 1.3), rr=('#8affc8', 1.1), amb=('#7ae08a', .7))
def strands(p): [p.over(cover(stroke([(math.cos(math.radians(a)) * 1.5, math.sin(math.radians(a)) * 1.5), (0, 0)], .006)[0]), '#c8a8f0', .45) for a in range(15, 375, 30)]; [p.over(cover(stroke([(math.cos(math.radians(a)) * r * (1 if i % 2 == 0 else .90), math.sin(math.radians(a)) * r * (1 if i % 2 == 0 else .90)) for i, a in enumerate(range(15, 390, 15))], .006)[0]), '#c8a8f0', .45) for r in (.85, 1.08, 1.32)]
put('bag_vexweave', 'bag_vexweave', '#1c0420', '#c83a7a', size=1.05, y=-.02, aura=('#ff8ad0', .9, .08), pre=strands, key=('#ffffff', .78), rl=('#ff8ad0', 1.4), rr=('#b88aff', 1.3), amb=('#a890f0', .8))
put('bag_ankhamet', 'bag_ankhamet', '#062a3a', '#1aa0a8', size=1.05, rays='#ffe08a', aura=('#ffd86a', .9, .08), sparks='gold', post=lambda p: [p.flare(-.17, .22, .40, '#fff0b0', 1.0), p.glow(-.17, .22, .22, '#ff9a4a', .5)], **WARM)
put('bag_dreadmoor', 'bag_dreadmoor', '#02141c', '#1a6a7a', size=1.05, aura=('#5affd8', .8, .08), pre=lambda p: p.smoke(ss(-1, .9, Y), '#0a3a4a', .6, 2.0, lit='#5ad8c8'), post=lambda p: [p.glow(-.02, .14, .5, '#4affd0', .35), bubbles(p, ((-.80, .74, .08), (-.66, .90, .05), (.84, .66, .06)), '#a8ffe8')], key=('#f0fff8', .8), rl=('#8affe0', 1.3), rr=('#6ab8ff', 1.2), amb=('#7ac0c8', .8))
put('bag_zithrael', 'bag_zithrael', '#14042e', '#a03ae8', size=1.14, rays='#e0a0ff', aura=('#d88aff', 1.2, .12), pre=lambda p: p.smoke(ss(1.2, .3, RR), '#1a0a4a', .5, 2.2, lit='#c07aff'), post=lambda p: [p.glow(-.02, -.12, .5, '#c85aff', .5), p.stars(26, '#f0d8ff', 1.5), p.flare(.02, -.06, .22, '#ffffff', .7)], **VIO)
