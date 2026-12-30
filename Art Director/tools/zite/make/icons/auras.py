"""What lies on a figure: the harm and the good. Read at 24 pixels, so each is one plain shape."""
from paint import *
from abilities import METALWARM, METALCOLD, cracks, ground, rocks, burst, dome, orbglow, plasma, wing
from talents import cloud, snowflake, zbolt, goldbolt, funnel, thorns, wolf, VIO, ICE, EMB
ICONS = {}
def icon(*names):
    def f(fn):
        for n in names: ICONS[n] = fn
        return fn
    return f
VENOM = [(0, '#041a08'), (.25, '#0c5a1a'), (.5, ('#4ac82a', 1.1)), (.75, ('#c8ff5a', 1.5)), (1, ('#ffffff', 2.0))]
VIOF = [(0, '#0a0220'), (.25, '#3a0c7a'), (.5, ('#8a2ae0', 1.2)), (.75, ('#e08aff', 1.6)), (1, ('#ffffff', 2.2))]
def web(p, x=0, y=0, r=1.0, col='#f0f4ff', n=9, k=1.0, seed=3):
    g = rng(seed); A = [TAU * i / n + g.uniform(-.12, .12) for i in range(n)]; m = np.zeros((N, N), F)
    for a in A: m = np.maximum(m, cover(stroke([(x, y), (x + math.cos(a) * r * 1.3, y + math.sin(a) * r * 1.3)], .016)[0], .007))
    for q in (.22, .44, .68, .94):
        for i in range(n): a, b = A[i], A[(i + 1) % n] + (TAU if i == n - 1 else 0); c = (a + b) / 2; m = np.maximum(m, cover(stroke(smooth([(x + math.cos(a) * r * q, y + math.sin(a) * r * q), (x + math.cos(c) * r * q * .84, y + math.sin(c) * r * q * .84), (x + math.cos(b) * r * q, y + math.sin(b) * r * q)], 5), .013)[0], .007))
    p.dark(samp(blur(m, .02), X - .01, Y + .02), .8); p.add(blur(m, .03), col, .35 * k); p.over(m, C(col) * 1.25, k); return p
def bubbles(p, L, col, lit='#ffffff'):
    for x, y, r in L: p.shape(disc(x, y, r), col, shade=C(col) * .35, top=lit, bevel=r, gloss=1.3, shadow=.4)
# ---------------------------------------------------------------- harm
@icon('bleed', 'bleeding')
def _(): p = P('#1a0206', '#8a0c1a', k=.8); p.obj('drop_', -.10, .06, 1.02, mono=1, tint='#e01024', key=('#fff0e8', .9), rl=('#ff6a4a', 1.5), rr=('#ff3a5a', 1.4), amb=('#ff8a8a', .7), glow=None, aura=('#ff2a2a', .5)); p.drops([(.56, .34, .22, 270), (.50, -.52, .28, 270), (-.72, -.62, .18, 270)], '#e01024', '#ffb0a0'); return p
@icon('burn', 'burning', 'flaming')
def _(): p = P('#200402', '#c83a0a', at=(0, -.3), k=.75); p.flame(-.46, -.92, .40, 1.12, seed=2, k=1.0); p.flame(.48, -.94, .40, 1.22, seed=6, k=1.0); p.flame(0, -.98, .54, 1.88, seed=9, k=1.05); return p
@icon('chill', 'chilled')
def _(): p = P('#04204a', '#3a9ae0', k=.75); m = snowflake(-.22, .20, .66, .070); m2 = snowflake(.48, -.50, .42, .052, 75); [(p.add(blur(q, .06), '#5ad0ff', .8), p.shape(q, '#c8f4ff', shade='#3a8ae8', top='#ffffff', bevel=.05, inner=('#ffffff', .6), shadow=.7)) for q in (m, m2)]; p.sparks(30, 'white', 1.5); return p
@icon('frozen')
def _(): p = P('#041a4a', '#4ab0f0', k=.75); p.obj('ice_block', 0, .02, 1.14, **ICE, aura=('#8ae8ff', .8), glow=0); m = snowflake(0, -.02, .40, .045); p.add(blur(m, .04), '#ffffff', .6); p.over(m, ('#ffffff', 1.5)); p.flare(-.46, .52, .5, '#ffffff', 1.0); return p
@icon('poison', 'poisoned')
def _():
    p = P('#081a04', '#4a9a1a', k=.75); p.obj('drop_', 0, .08, 1.08, mono=1, tint='#4ac81a', key=('#fbffe8', .9), rl=('#c8ff5a', 1.6), rr=('#5affa0', 1.4), amb=('#8ae86a', .7), glow=None, aura=('#8aff3a', .7)); p.obj('skull', .0, -.16, .52, mono=1, tint='#d8ff9a', key=('#ffffff', .6), rl=('#a8ff5a', 1.2), rr=('#a8ff5a', 1.0), amb=('#3a7a2a', .8), shadow=.9); bubbles(p, [(-.70, -.50, .15), (.72, -.30, .12), (.66, -.74, .19), (-.76, .20, .09), (.68, .36, .10)], '#7ae03a'); return p
@icon('stun', 'stunned', 'dazed')
def _():
    p = P('#120a34', '#5a4ac8', k=.75); p.obj('head_front', 0, -.40, 1.0, mono=.6, tint='#8a7ae0', key=('#c8c0ff', .5), rl=('#a88aff', 1.5), rr=('#ffd06a', 1.4), amb=('#3a2a9a', .8)); p.ring(0, .44, .74, .035, '#ffe08a', .8, ry=.24, glow=.08, a0=180, a1=360)
    for i, a in enumerate((128, 52, 180, 0, 222, 270, 318)): t = math.radians(a); d = .5 - .5 * math.sin(t); x, y = math.cos(t) * .74, .44 + math.sin(t) * .26; s = .13 + .13 * d; m = poly(star(5, s, s * .45, x, y, 90 + i * 14)); p.add(blur(m, .05), '#ffc83a', .9); p.shape(m, '#ffd83a', shade='#e0701a', top='#fffbd0', bevel=.06, rim='#ffffff', shadow=.6)
    return p
@icon('silence', 'silenced')
def _():
    p = P('#1c0828', '#8a2a9a', k=.75); u = poly(smooth([(-.80, .02), (-.44, .30), (-.16, .42), (0, .32), (.16, .42), (.44, .30), (.80, .02), (.40, .02), (0, -.02), (-.40, .02)], 7, True)); l = poly(smooth([(-.80, .0), (-.40, -.02), (0, -.06), (.40, -.02), (.80, .0), (.46, -.36), (0, -.50), (-.46, -.36)], 7, True)); [p.shape(m, '#e84a8a', shade='#5a0c3a', top='#ffa8c8', bevel=.20, relief=1.2, gloss=1.0, shadow=.6) for m in (l, u)]
    for x in (-.50, -.25, 0, .25, .50): p.line([(x - .07, .20 - abs(x) * .16), (x + .07, -.24 + abs(x) * .16)], .032, '#2a0820', 1, .001); p.line([(x - .07, .20 - abs(x) * .16), (x + .07, -.24 + abs(x) * .16)], .020, ('#ffe0ff', 1.6), 1, .05, '#ff6af0')
    return p
@icon('slow', 'slowed')
def _(): p = P('#0a1428', '#3a5a8a', k=.75); p.obj('shackle', 0, 0, 1.18, **METALCOLD); return p
@icon('root', 'rooted')
def _(): p = P('#0c1a0c', '#4a8a3a', at=(0, .3), k=.75); p.obj('boot', .04, .10, 1.08, flip=True, dim=.8, **METALWARM); [p.shape(cover(stroke(smooth(q, 8), w)[0]), '#8a5a2a', shade='#2a1410', top='#c8e07a', bevel=.07, tex=1.0, shadow=.9) for q, w in (([(-1.0, -.90), (-.50, -.52), (.02, -.30), (.50, -.06), (.62, .24), (.42, .40)], [.10, .09, .08, .06, .04, .01]), ([(1.0, -.86), (.50, -.62), (-.02, -.10), (-.46, .10), (-.52, .40), (-.30, .52)], [.10, .09, .08, .06, .04, .01]), ([(-.30, -1.05), (-.10, -.70), (.34, -.62), (.80, -.30)], [.09, .08, .06, .01]))]; return p
@icon('fear', 'feared')
def _(): p = P('#0c0420', '#5a2a9a', k=.75); p.flame(0, -.9, .80, 1.8, VIOF, seed=8, k=.9); p.obj('skull_roar', 0, -.06, 1.10, mono=.7, tint='#c8a8ff', key=('#e8e0ff', .7), rl=('#a85aff', 1.8), rr=('#5a8aff', 1.8), amb=('#4a2a9a', .8)); [p.glow(x, .10, .12, '#f08aff', 2.2) for x in (-.20, .17)]; return p
@icon('curse', 'cursed')
def _():
    p = P('#0a0218', '#4a0c6a', k=.8); m = poly(smooth([(-.96, .02), (-.46, .44), (0, .56), (.46, .44), (.96, .02), (.46, -.38), (0, -.50), (-.46, -.38)], 8, True)); p.fire(m, 90, .7, 3.4, VIOF, 1.0, seed=5, core=.2); p.shape(m, '#3a0c5a', shade='#0a0214', top='#7a2ac8', bevel=.14, shadow=0, rim='#e08aff'); i_ = disc(0, .02, .36); p.over(i_, ramp(np.clip(np.hypot(X, Y - .02) / .36, 0, 1), [(0, ('#fff0ff', 1.8)), (.5, ('#f04aff', 1.4)), (1, '#5a0c9a')])); p.over(poly(smooth([(0, .36), (.09, .02), (0, -.32), (-.09, .02)], 6, True)), '#05010c'); p.glow(0, 0, .7, '#e04aff', .5); return p
@icon('gripped', 'drained')
def _(): p = P('#10020c', '#7a0a2a', k=.8); [p.fire(cover(stroke(smooth(q, 8), [.03, .07, .04])[0]), 90, .3, 4, [(0, '#1a0006'), (.3, '#8a0a1a'), (.6, ('#ff2a3a', 1.3)), (1, ('#ffc0b0', 1.8))], 1, seed=i, core=.5) for i, q in enumerate(([(-1.0, .9), (-.5, .4), (0, .1)], [(1.0, .8), (.5, .5), (.1, .1)], [(-.9, -.5), (-.4, -.1), (0, 0)]))]; p.obj('hand_claw', 0, -.16, 1.14, mono=.8, tint='#7a5a9a', key=('#e0d0ff', .55), rl=('#ff3a4a', 2.0), rr=('#ff3a5a', 2.0), amb=('#4a2a6a', .8)); p.glow(0, .12, .28, '#ff3a4a', 1.6); return p
# ---------------------------------------------------------------- good
@icon('haste', 'hasted')
def _():
    p = P('#241604', '#e8a82a', at=(.3, 0), k=.75); p.speed(0, 18, '#fff0b0', .8, w=(.01, .04), L=(.5, 1.3), x=-.4)
    for i, x in enumerate((-.62, -.10, .42)): m = poly([(x - .26, .62), (x + .06, .62), (x + .50, 0), (x + .06, -.62), (x - .26, -.62), (x + .18, 0)]); p.add(blur(m, .06), '#ffb82a', .3 + .3 * i); p.shape(m, ('#e87a1a', '#ffa82a', '#ffe04a')[i], shade=('#8a2a0a', '#c8501a', '#ff8a1a')[i], top='#fffbd0', bevel=.08, rim='#ffffff', shadow=.6, inner=('#fff0b0', .2 + .3 * i))
    return p
@icon('shield', 'shielded')
def _(): p = P('#04142e', '#2a7ad8', k=.75); m = poly(smooth([(0, .92), (.40, .74), (.78, .70), (.74, .10), (.52, -.44), (0, -.94), (-.52, -.44), (-.74, .10), (-.78, .70), (-.40, .74)], 6, True)); p.add(blur(m, .10), '#4ab8ff', 1.2); p.over(m, ramp(np.clip(.35 + Y * .3 - X * .25, 0, 1), [(0, '#0c3aa8'), (.6, '#3a9af0'), (1, '#c8f0ff')])); d = dist(m); p.add(m * np.exp(-d / .07), '#aaf0ff', 1.6); i_ = poly(smooth([(x * .62, y * .62 + .02) for x, y in [(0, .92), (.40, .74), (.78, .70), (.74, .10), (.52, -.44), (0, -.94), (-.52, -.44), (-.74, .10), (-.78, .70), (-.40, .74)]], 6, True)); p.add(i_, '#8ae8ff', .35); p.add(np.exp(-(dist(i_) / .02) ** 2) * i_, '#ffffff', 1.0); p.flare(-.36, .46, .5, '#ffffff', 1.0); return p
@icon('rested')
def _(): p = P('#081034', '#3a5ac8', at=(.2, .2), k=.75); p.stars(70, k=1.6); c = np.clip(disc(-.04, 0, .74) - disc(.32, .20, .62), 0, 1); p.add(blur(c, .08), '#ffe08a', .9); p.shape(c, '#ffd86a', shade='#c86a2a', top='#fffbd8', bevel=.18, gloss=.8, rim='#fff8d0'); [p.over(poly(star(4, s, s * .28, x, y)), ('#ffffff', 1.8)) for x, y, s in ((.42, .36, .22), (.70, -.16, .13), (.16, .02, .11))]; return p
@icon('enrage', 'enraged')
def _():
    p = P('#1a0002', '#a80c10', k=.85); p.fire(disc(0, .40, .60, .2), 90, .7, 2.8, seed=7, core=.2)
    for f in (1, -1): m = poly([(f * .10, .02), (f * .44, .22), (f * .90, .50), (f * .74, .10), (f * .38, -.08)]); p.glow(f * .50, .14, .45, '#ff3a12', 1.0); p.over(m, ramp(np.clip(.4 + np.abs(X) * .6, 0, 1), [(0, ('#ff6a1a', 1.5)), (1, ('#fff0a0', 2.2))]))
    g = poly([(-.72, -.34)] + [(-.72 + 1.44 * i / 12, -.34 - (.26 if i % 2 else 0) - .10 * math.sin(i / 12 * math.pi)) for i in range(1, 12)] + [(.72, -.34), (.60, -.72)] + [(.60 - 1.2 * i / 10, -.72 + (.22 if i % 2 else 0) - .12 * math.sin(i / 10 * math.pi)) for i in range(1, 10)] + [(-.60, -.72)]); p.over(np.clip(blur(poly(smooth([(-.80, -.26), (0, -.40), (.80, -.26), (.56, -.86), (0, -.98), (-.56, -.86)], 6, True)), .01), 0, 1), '#0c0004'); [p.shape(poly([(x - .09, y), (x + .09, y), (x, y + h)]), '#fff0d8', shade='#a85a3a', top='#ffffff', bevel=.06, shadow=0) for x, y, h in ((-.58, -.32, -.30), (-.36, -.36, -.24), (-.13, -.38, -.22), (.13, -.38, -.22), (.36, -.36, -.24), (.58, -.32, -.30), (-.44, -.84, .24), (-.20, -.92, .22), (.06, -.94, .22), (.32, -.88, .24))]; return p
@icon('stone_skin')
def _(): p = P('#14121a', '#7a6a6a', k=.75); p.obj('fist', 0, -.02, 1.22, mono=1, tint='#b8a898', key=('#fff4e4', .8), rl=('#ffb87a', 1.2), rr=('#a8b8e0', 1.2), amb=('#9a94b8', .7)); n = ridge(X * 2.3, Y * 2.3, 4, 3); c = p.m * ss(.84, .96, n); p.over(c, '#1a1218', .9); p.add(p.m * ss(.955, .99, n), '#ffb04a', 1.4); return p
@icon('unquiet')
def _(): p = P('#041410', '#2a7a5a', at=(0, .1), k=.75); p.over(disc(.44, .52, .30, .02), ('#c8f0d8', .9)); p.glow(.44, .52, .7, '#8affc8', .5); p.obj('hand_claw', -.08, -.10, 1.10, mono=.8, tint='#8ac8a0', key=('#e8fff0', .65), rl=('#5affa0', 2.0), rr=('#8affd8', 1.8), amb=('#2a6a5a', .8)); ground(p, -.58, '#1c1a1a', '#6a8a5a', rough=.06); p.smoke(ss(-.2, -.9, Y), '#4aff9a', .6, 2.0, lit='#c8ffe0'); return p
@icon('crystal_shield')
def _(): p = P('#1a0a34', '#a84ad8', k=.75); p.rays(0, 0, 12, '#ffb0ff', .4, .3, 1.6); p.shards([(math.cos(math.radians(a)) * .42, math.sin(math.radians(a)) * .42, .58, .15, a) for a in range(0, 360, 45)], ('#6a1ac8', '#e87aff', '#ffffff')); p.obj('shield_kite', 0, 0, .86, mono=1, tint='#e8a0ff', key=('#ffffff', .8), rl=('#ff8aff', 1.6), rr=('#8ad8ff', 1.6), aura=('#ff9aff', .8)); return p
# ---------------------------------------------------------------- Static Charges, one to eight
def static(n):
    def f():
        p = P('#0e0a30', '#5a3ad0', k=.7); [p.ring(0, 0, .66, .018, '#8a7aff', .7, glow=.05)]
        for i in range(n):
            t = math.radians(90 - 360 * i / n) if n > 1 else math.radians(90); r = .66 if n > 1 else 0; x, y = math.cos(t) * r, math.sin(t) * r; s = (.62, .34, .32, .30, .28, .26, .245, .23)[n - 1] * (1.3 if n == 1 else 1)
            p.glow(x, y, s * 1.3, '#ffb82a', .9); p.shape(disc(x, y, s * .82), '#ffcf2a', shade='#e06a0e', top='#fffbd0', bevel=s * .8, gloss=1.0, inner=('#ffffff', .8), shadow=.5)
            if n > 1: a = (90 - 360 * (i + 1) / n) if n > 2 else 270; q = math.radians(a); p.bolt([(x, y), (math.cos(q) * r, math.sin(q) * r)], .014, '#b890ff', '#ffffff', .8, .22, seed=i + n * 9, branch=1, taper=False, fork=.2) if (n > 2 or i == 0) else None
        if n == 1: [p.bolt([(math.cos(q) * .42, math.sin(q) * .42), (math.cos(q + .2) * .95, math.sin(q + .2) * .95)], .024, '#b890ff', '#ffffff', .9, .22, seed=int(q * 10), branch=3) for q in (.3, 1.5, 2.6, 3.8, 5.0)]
        if n > 1: plasma(p, 0, 0, .13 + .02 * n, '#9a7aff', seed=n, n=3, k=.8)
        return p
    return f
for _n in range(1, 9): ICONS['static_%d' % _n] = static(_n)
@icon('static', 'static_charge')
def _(): return static(5)()
# ---------------------------------------------------------------- what the monsters lay: the names are <monster>_<its skill>
@icon('giant_bee_sting', 'bee_poison')
def _(): p = P('#1c1404', '#c89a1a', k=.75); p.obj('glass_sting', 0, 0, 1.16, rot=180, mono=1, tint='#ffb82a', key=('#fff0c8', .8), rl=('#ffe05a', 1.6), rr=('#ff8a2a', 1.4), glow=0); p.drops([(-.46, -.56, .22, 250), (.50, .34, .12, 250)], '#7ad81e', '#f0ffb0'); return p
@icon('forest_sprite_pollen_burst', 'pollen')
def _():
    p = P('#0a1c08', '#6a9a2a', k=.75); g = rng(4)
    for i in range(6): a = math.radians(60 * i + 15); q = [(0, 0), (math.cos(a - .42) * .34, math.sin(a - .42) * .34), (math.cos(a) * .62, math.sin(a) * .62), (math.cos(a + .42) * .34, math.sin(a + .42) * .34)]; p.shape(poly(smooth(q, 7, True)), '#ff8ad0', shade='#8a1a7a', top='#ffe0f4', bevel=.12, shadow=.5)
    p.shape(disc(0, 0, .22), '#ffc82a', shade='#c85a0e', top='#fff6a0', bevel=.2, tex=1.4); bubbles(p, [(math.cos(t) * r, math.sin(t) * r, s) for t, r, s in zip(g.uniform(0, TAU, 22), g.uniform(.62, 1.1, 22), g.uniform(.03, .09, 22))], '#ffe04a'); p.sparks(50, '#ffe86a', 1.6, 0, 0, 1.2); return p
@icon('giant_spider_web', 'webbed')
def _(): return web(P('#0e0c20', '#4a4a7a', k=.75), .06, .02)
@icon('vexweave_web_lines', 'great_web')
def _(): p = P('#160428', '#7a2aa8', k=.75); web(p, .0, -.04, 1.1, '#e8c0ff', 8, seed=6); m = np.maximum(disc(0, -.12, .26), disc(0, .20, .15)); [p.shape(cover(stroke(smooth([(f * .10, y0), (f * .42, y0 + a), (f * .62, y0 + b)], 6), [.035, .03, .008])[0]), '#2a1040', shade='#08020e', top='#a86ae8', bevel=.04, shadow=.6) for f in (1, -1) for y0, a, b in ((.18, .30, .10), (.08, .16, -.10), (-.04, -.02, -.34), (-.14, -.22, -.60))]; p.shape(m, '#3a1a5a', shade='#08020e', top='#c88aff', bevel=.18, gloss=1.0, rim='#ff8aff'); [p.glow(x, .24, .06, '#ff3a6a', 2.4) for x in (-.06, .06)]; return p
@icon('treant_roots')
def _(): return ICONS['root']()
@icon('kobold_digger_rubble', 'dust_eyes')
def _(): return dusteye('#1a120c', '#7a5a3a', '#b8926a', 3)
@icon('desert_bandit_sand', 'sand_eyes')
def _(): return dusteye('#241604', '#d89a3a', '#ffd88a', 8)
def dusteye(a, b, c, s): p = P(a, b, k=.75); p.obj('eye_', 0, .02, .92, key=('#fff4e8', .8), rl=('#ffc88a', 1.2), rr=('#ffb07a', 1.2)); m = np.clip(1 - poly(smooth([(-.86, .0), (-.36, .26), (.10, .30), (.86, .04), (.30, -.26), (-.36, -.28)], 8, True)), 0, 1); p.shape(m * disc(0, .02, .80), '#c89070', shade='#5a2a2a', top='#f0c8a0', bevel=.12, shadow=.6); p.smoke(ss(.7, -.6, Y + X * .5), b, .95, 2.0, seed=s, lit=c); g = rng(s); bubbles(p, [(g.uniform(-1, 1), g.uniform(-1, .5), g.uniform(.03, .09)) for _ in range(26)], c); return p
@icon('mountain_troll_slam', 'shaken')
def _(): p = P('#140e18', '#7a6a8a', at=(0, .2), k=.75); ground(p, -.30, '#4a3a48', '#a88a8a'); cracks(p, 0, -.55, 9, 1.2, '#1a0c14', 5, .4, .045, core='#000000', k=.0); [p.ring(0, -.46, r, .04, '#ffe0b0', .9 - i * .2, ry=r * .34, glow=.06) for i, r in enumerate((.40, .70, 1.0))]; rocks(p, [(-.50, .30, .22, 10), (.44, .46, .26, 40), (.02, .14, .16, 70), (-.10, .74, .13, 5), (.82, .02, .11, 33), (-.86, -.02, .12, 12)], ('#241c30', '#7a6a7a', '#ffe0b8')); return p
@icon('sand_spirit_whirl', 'whirled')
def _(): p = P('#241404', '#c8862a', at=(0, .2), k=.7); funnel(p, 0, -.95, 1.80, .92, ('#8a4a12', '#e8b05a', '#fff2c8'), seed=2, lean=.22); return p
def tail(p, col, shade, top, ven, lit):
    q = smooth([(.70, -1.0), (.78, -.40), (.62, .20), (.20, .54), (-.24, .48)], 5); D = np.r_[0, np.cumsum([math.dist(q[i], q[i + 1]) for i in range(len(q) - 1)])]; L = [(float(np.interp(v, D, [w[0] for w in q])), float(np.interp(v, D, [w[1] for w in q]))) for v in np.linspace(0, D[-1], 8)]
    for i, (x, y) in enumerate(L): r = .245 - .012 * i; p.shape(disc(x, y, r), col, shade=shade, top=top, bevel=r * .9, gloss=.9, shadow=.7, rim=lit)
    p.shape(poly(smooth([(-.10, .62), (-.44, .56), (-.70, .22), (-.74, -.24), (-.56, .10), (-.34, .22), (-.12, .28)], 6, True)), C(top), shade=shade, top='#ffffff', bevel=.12, gloss=1.0, rim=lit, shadow=.7); p.drops([(-.74, -.44, .20, 270), (-.60, -.82, .13, 270)], ven, '#ffffff'); p.glow(-.72, -.44, .4, ven, .7); return p
@icon('giant_scorpion_tail_strike', 'scorpion_poison')
def _(): return tail(P('#1c0e04', '#a8662a', k=.75), '#b8621a', '#3a1010', '#ffc06a', '#8ae01e', '#ffd88a')
@icon('sekhar_tail_line', 'sekhar_poison')
def _(): return tail(P('#04141c', '#1a7a8a', k=.75), '#1a6ab8', '#0a0c3a', '#8ae8ff', '#d83aff', '#ffcf5a')
@icon('mummy_priest_curse', 'dust_curse')
def _(): p = P('#141008', '#8a7a2a', k=.75); p.flame(0, -.95, .82, 1.85, VENOM, seed=3, k=.7); p.obj('skull', 0, -.04, 1.06, mono=.5, tint='#e8d8a0', key=('#fff8d8', .7), rl=('#c8e04a', 1.7), rr=('#e8c84a', 1.6), amb=('#6a6a4a', .8)); [p.glow(x, -.03, .12, '#c8ff3a', 2.2) for x in (-.19, .17)]; return p
@icon('ankhamet_royal_curse', 'royal_curse')
def _(): p = P('#10042a', '#6a2ac8', k=.75); p.flame(0, -.95, .90, 1.85, VIOF, seed=6, k=.8); p.obj('mask_gold', 0, -.02, 1.10, key=('#fff0d0', .75), rl=('#d86aff', 1.8), rr=('#a87aff', 1.8), amb=('#8a5ac8', .8)); return p
@icon('swamp_witch_hex', 'frog')
def _(): p = P('#0a1a10', '#4a9a5a', k=.75); p.obj('frog', 0, -.02, 1.14, aura=('#a8ff6a', .6), **METALWARM); return p
@icon('mother_murkroot_great_hex', 'great_hex')
def _(): p = P('#180428', '#9a3ac8', k=.75); p.ring(0, 0, .86, .045, '#f08aff', 1.0, glow=.10, broken=.3); p.obj('frog', 0, -.02, 1.0, aura=('#ff6aff', 1.0), mono=.4, tint='#c8ff8a', **METALWARM); p.sparks(40, '#ffb0ff', 1.7); return p
@icon('ice_wolf_frost_bite', 'rare_snowmane_frost_bite', 'frostbite')
def _(): p = P('#04183a', '#4a9ae0', k=.75); wolf(p, .04, -.02, 1.0, col='#7ab8f0', shade='#1a3a9a', top='#ffffff', rim='#8af0ff', eye='#4af0ff'); p.sparks(40, 'white', 1.5, -.6, -.2, .8); return p
@icon('yeti_snowball', 'snowed')
def _(): p = P('#0a2450', '#6aa8e8', k=.75); p.speed(35, 16, '#ffffff', .8, w=(.01, .04), L=(.5, 1.2), x=.5, y=.4); p.shape(disc(-.14, -.12, .62, .02), '#e8f4ff', shade='#5a84d0', top='#ffffff', bevel=.6, relief=1.0, tex=1.2, gloss=.2, rim='#c8f0ff'); rocks(p, [(.56, .52, .15, 10), (.76, .16, .10, 40), (.30, .80, .10, 70)], ('#6a90d0', '#d8ecff', '#ffffff')); p.sparks(40, 'white', 1.5, .4, .3, .9); return p
@icon('ice_elemental_ice_ring', 'iced')
def _(): p = P('#041a44', '#2a8ae0', k=.7); p.ring(0, 0, .80, .06, '#8af0ff', 1.0, glow=.12); p.shards([(math.cos(math.radians(a)) * .62, math.sin(math.radians(a)) * .62, .42, .10, a) for a in range(0, 360, 30)], ('#0c3cc0', '#5ac8ff', '#f4ffff')); p.obj('boot', 0, 0, .62, flip=True, mono=.7, tint='#a8d8ff', **ICE); return p
def ghost(p, col, dark, x=0, y=0, s=1.0): m = np.maximum(poly(smooth([(x + a * s, y + b * s) for a, b in ((0, .92), (.42, .74), (.56, .20), (.62, -.40), (.80, -.96), (.44, -.74), (.20, -1.02), (0, -.76), (-.24, -1.02), (-.46, -.74), (-.80, -.96), (-.62, -.40), (-.56, .20), (-.42, .74))], 6, True)), 0); p.add(blur(m, .10), col, .8); p.over(m, ramp(np.clip(.45 + Y * .45 + (fbm(X * 3, Y * 2, 3) - .5) * .6, 0, 1), [(0, C(col) * .35), (.6, C(col)), (1, '#ffffff')]), .92); [p.over(poly(smooth([(x + f * .20 * s - .11 * s, y + .44 * s), (x + f * .20 * s, y + .56 * s), (x + f * .20 * s + .11 * s, y + .44 * s), (x + f * .20 * s, y + .24 * s)], 6, True)), dark) for f in (1, -1)]; p.over(poly(smooth([(x, y + .14 * s), (x + .17 * s, y - .10 * s), (x, y - .46 * s), (x - .17 * s, y - .10 * s)], 6, True)), dark); return p
@icon('frost_wraith_wail', 'wail')
def _(): p = P('#040e2c', '#2a5ac8', k=.75); [p.ring(0, -.10, r, .03, '#a8e8ff', .7, glow=.05) for r in (.80, 1.02)]; return ghost(p, '#8ad8ff', '#04082a')
@icon('rare_palehound_howl', 'howl')
def _():
    p = P('#0c0624', '#4a2a9a', k=.8); p.over(disc(.14, .10, .76, .02), ramp(np.clip(.55 + Y * .4 + (fbm(X * 3, Y * 3, 5) - .5) * .5, 0, 1), [(0, '#7a5ac8'), (1, ('#f4ecff', 1.2))])); p.glow(.14, .10, 1.0, '#a88aff', .4); wolf(p, .10, -.30, .92, -52, col='#1a0e34', shade='#04020c', top='#3a2a6a', rim='#c8a8ff', eye='#d8b0ff'); p.over(ss(-.72, -.80, Y) * ss(-.7, -.5, X), '#0a0418', .0); [p.ring(-.46, .74, r, .030, '#ffffff', 1.0, a0=88, a1=190, glow=.06) for r in (.22, .38, .54)]; return p
@icon('queen_honeymaw_great_sting', 'queen_poison')
def _(): p = P('#241204', '#e8a01a', k=.75); [p.shape(poly([(x + math.cos(math.radians(60 * i + 30)) * .30, y + math.sin(math.radians(60 * i + 30)) * .30) for i in range(6)]), '#ffb01e', shade='#8a3a0a', top='#ffe88a', bevel=.08, shadow=.4, dim=1) if False else p.over(poly([(x + math.cos(math.radians(60 * i + 30)) * .30, y + math.sin(math.radians(60 * i + 30)) * .30) for i in range(6)]), '#8a4a0e', .7) for x, y in ((-.62, .5), (0, .5), (.62, .5), (-.31, -.04), (.31, -.04), (-.62, -.58), (0, -.58), (.62, -.58), (.93, -.04), (-.93, -.04))]; p.obj('glass_sting', 0, .06, 1.22, rot=180, mono=1, tint='#d84aff', key=('#fff0ff', .8), rl=('#ffb0ff', 1.6), rr=('#ffcf5a', 1.6), glow=0, aura=('#ff8aff', .7)); p.drops([(-.50, -.62, .26, 250)], '#8ae01e', '#f0ffb0'); return p
@icon('vexweave_venom', 'vex_venom')
def _():
    p = P('#0a0418', '#5a1a8a', k=.75)
    for f in (1, -1): p.shape(poly(smooth([(f * .16, .84), (f * .52, .70), (f * .62, .20), (f * .42, -.24), (f * .14, -.52), (f * .24, -.10), (f * .20, .30)], 7, True)), '#4a2a6a', shade='#0c0414', top='#c890ff', bevel=.14, gloss=1.2, rim='#e0a0ff', shadow=.7)
    p.drops([(0, -.34, .24, 270), (.10, -.74, .15, 270), (-.24, -.66, .11, 270)], '#8aff2a', '#f8ffd0'); p.glow(0, -.4, .5, '#8aff2a', .7); return p
@icon('mawgrim_frost_breath', 'maw_frost')
def _():
    p = P('#04142a', '#2a7a9a', k=.75); p.fire(disc(-.10, .10, .16, .08), -38, 1.9, 2.6, FROST, 1.0, seed=3, core=.3); p.shards([(-.02, .06, 1.1, .12, -38), (.10, .22, .9, .09, -22), (-.10, -.10, .9, .09, -56)], ('#0c44c0', '#6ad4ff', '#ffffff')); p.obj('head_wyrm', -.42, .26, 1.12, flip=True, rot=-22, mono=.6, tint='#6ad0a8', **ICE); return p
@icon('hrimgar_avalanche', 'buried')
def _(): p = P('#0c2a5a', '#6ab0f0', at=(0, .5), k=.8); p.obj('hand_open', .0, .06, 1.02, mono=.5, tint='#b8d8ff', **ICE); cloud(p, [(-.90, -.62, .40), (-.46, -.56, .34), (0, -.66, .36), (.44, -.56, .34), (.90, -.62, .40), (-.20, -.90, .4), (.3, -.92, .4)], ('#5a80c0', '#c8e0ff', '#ffffff')); p.sparks(50, 'white', 1.4); return p
@icon('isolde_frost_lances', 'lanced')
def _(): p = P('#08104a', '#4a6ae8', k=.75); p.shards([(-.70, 1.02, 1.95, .13, -68), (-.10, 1.10, 2.05, .15, -78), (.54, 1.08, 1.95, .13, -86)], ('#2a3ad8', '#9ac8ff', '#ffffff')); p.ring(.30, -.78, .60, .04, '#b8d8ff', .9, ry=.16, glow=.08); p.flare(.28, -.80, .5, '#ffffff', 1.0); return p
@icon('morvane_frost_turn', 'hollow_frost')
def _(): p = P('#10042a', '#5a2ac8', k=.75); p.rays(0, 0, 14, '#8ae8ff', .4, .3, 1.6); m = snowflake(0, 0, .86, .075); p.add(blur(m, .07), '#8a5aff', 1.0); p.shape(m, '#b8a8ff', shade='#3a1ab8', top='#ffffff', bevel=.05, inner=('#e0f8ff', .8), shadow=.6, rim='#ffffff'); p.over(disc(0, 0, .22), '#0a0220'); p.add(np.exp(-((RR - .22) / .02) ** 2), '#e0c8ff', 1.8); return p
@icon('mummy_drain', 'giant_leech_latch')
def _(): return ICONS['gripped']()
# ---------------------------------------------------------------- the same picture under another name (make.py copies)
SAME = dict(coin='coin_gold', bag='quest_gleamdust', home='homeward_charm', charm='homeward_charm', book='quick_study', quests='quest_song_page', map='junk_pirate_2', food='food_1', drink='drink_1', eating='food_1', drinking='drink_1')
