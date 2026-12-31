"""Coins, potions, food, drink, trinkets, mounts, junk, quest things, and the marks of class, tree and element."""
from paint import *
from abilities import METALWARM, METALCOLD, cracks, ground, rocks, burst, dome, orbglow, plasma, wing, firebird
from talents import cloud, snowflake, zbolt, goldbolt, funnel, thorns, VIO, ICE, EMB
ICONS = {}
def icon(*names):
    def f(fn):
        for n in names: ICONS[n] = fn
        return fn
    return f
def put(id, obj, deep, light, x=0, y=0, size=1.12, rot=0, rays=None, sparks=None, aura=None, flare=None, k=.8, at=(0, .05), post=None, pre=None, r=1.05, **o):
    def f():
        p = P(deep, light, at=at, k=k, r=r)
        if rays: p.rays(x, y, 14, rays, .55, .2, 1.7)
        if pre: pre(p)
        p.obj(obj, x, y, size, rot=rot, aura=aura, **o)
        if sparks: p.sparks(36, sparks, 1.6, x, y, 1.15)
        if post: post(p)
        if flare: p.flare(flare[0], flare[1], flare[2], '#ffffff', .9)
        return p
    ICONS[id] = f
WARM = dict(key=('#fff0dc', .75), rl=('#ffb06a', 1.2), rr=('#ffa05a', 1.1), amb=('#b8a8f0', .7))
COOL = dict(key=('#f4f8ff', .78), rl=('#7ab8ff', 1.3), rr=('#8aa8ff', 1.2), amb=('#a8b8ff', .75))
# ---------------------------------------------------------------- coins
def coin(id, deep, light, col, shade, top, sign, n):
    def one(p, x, y, s, a, dim=1.0):
        c, sh, t = C(col) * dim, C(shade) * dim, C(top) * dim; e = disc(x + .05 * s, y - .13 * s, .80 * s); p.shape(np.maximum(e, disc(x + .025 * s, y - .065 * s, .80 * s)), sh * 2.0, shade=sh, top=c, bevel=.05 * s, shadow=.8, gloss=.8); f = disc(x, y, .80 * s); p.shape(f, c, shade=sh, top=t, bevel=.09 * s, relief=1.2, gloss=1.0, shadow=0); i_ = disc(x, y, .64 * s); q = turned(X, Y, 0, x, y); p.over(i_, ramp(np.clip(.52 - q[0] / s * .35 - q[1] / s * .55 + (fbm(X * 4, Y * 4, 5) - .5) * .25, 0, 1), [(0, t * .95), (.5, c * .85), (1, sh * 1.5)])); p.add(np.exp(-((np.hypot(X - x, Y - y) - .645 * s) / (.018 * s)) ** 2) * ss(.3, -.6, (q[0] * -.6 + q[1] * .8) / s), t, .9 * dim)
        m = sign(x, y, s * .52, a); p.shape(m, t, shade=sh, top=C('#ffffff') * dim * .6 + t * .6, bevel=.08 * s, relief=1.4, gloss=1.1, rim=t, shadow=.9)
    def f():
        p = P(deep, light, at=(.1, .1), k=.8); [one(p, *q) for q in ((-.46, -.56, .56, 14, .62), (.50, -.52, .58, -16, .75), (.02, .14, .96, 8, 1.0))[3 - n:]]; p.flare(-.36, .56, .60, '#ffffff', 1.0); return p
    ICONS[id] = f
def s_gem(x, y, s, a): return poly(place([(0, 1.0), (.62, .42), (.50, -.34), (0, -1.0), (-.50, -.34), (-.62, .42)], x, y, s, a)) * (1 - .55 * np.maximum.reduce([cover(stroke(place(L, x, y, s, a), .035 * s)[0], .006) for L in ([(-.62, .42), (-.18, .30), (.18, .30), (.62, .42)], [(-.18, .30), (0, -1.0)], [(.18, .30), (0, -1.0)], [(-.18, .30), (0, 1.0)], [(.18, .30), (0, 1.0)])]))
def s_moon(x, y, s, a): return np.clip(disc(x - .06 * s, y, .92 * s) - disc(x + .36 * s, y + .20 * s, .74 * s), 0, 1)
def s_leaf(x, y, s, a): q = place(smooth([(0, 1.0), (.50, .50), (.56, -.06), (.24, -.54), (0, -.70), (-.24, -.54), (-.56, -.06), (-.50, .50)], 6, True), x, y, s, a - 20); st = place([(0, .5), (0, -1.0)], x, y, s, a - 20); return np.maximum(poly(q) * (1 - .6 * cover(stroke(place([(0, .72), (0, -.6)], x, y, s, a - 20), .035 * s)[0], .006)), cover(stroke([st[0], st[1]], .06 * s)[0]) * (1 - poly(q)))
coin('coin_copper', '#160a10', '#6a3a34', '#e0703a', '#4a1414', '#ffc09a', s_leaf, 1); coin('coin_silver', '#0a1024', '#4a5a8a', '#a8b8dc', '#2a305e', '#f4faff', s_moon, 2); coin('coin_gold', '#1c0e04', '#b8781a', '#ffbe1e', '#8a3a08', '#fff2a0', s_gem, 3)
# ---------------------------------------------------------------- potions: the stronger, the more light
for i in range(1, 7):
    for h, b, deep, light, a in (('health', 'r', '#1a040c', '#8a1a3a', '#ff4a5a'), ('mana', 'b', '#040c2a', '#1a4ab0', '#4a9aff')):
        def post(p, i=i, a=a, b=b):
            if i >= 3: p.sparks(12 * i, ('#ffc0b0', '#b8e0ff')[b == 'b'], 1.5, 0, 0, 1.2)
            if i >= 5: p.flare(-.30, .46, .30 + .10 * (i - 4), '#ffffff', .9)
            if i == 6: p.flare(.34, -.30, .4, a, .9)
        put('potion_%s_%d' % (h, i), 'bottle_%s%d' % (b, i), deep, light, size=1.0 + .035 * i, rot=(-4, 4, 0, 0, 0, 0)[i - 1], k=.45 + .09 * i, rays=a if i >= 4 else None, aura=(a, .22 * i, .08), post=post, key=('#fff4ec', .70), rl=(('#ff9a7a', '#7ac8ff')[b == 'b'], 1.4), rr=(('#ff7a9a', '#8ab0ff')[b == 'b'], 1.3), amb=('#d0c0ff', .65))
# ---------------------------------------------------------------- food and drink
FOOD = dict(food_1=('bread', '#1c0f08', '#8a5a2a', 1.18, 12), food_2=('honeycake', '#201004', '#c8861a', 1.16, 0), food_3=('cheese', '#141a10', '#5a7a3a', 1.12, 0), food_4=('lamb', '#1a0808', '#9a3a1a', 1.14, 0), food_5=('salmon', '#06161c', '#2a7a8a', 1.32, 0), food_6=('pie', '#120824', '#6a3ab8', 1.16, 0))
for k_, (o_, d_, l_, s_, r_) in FOOD.items(): put(k_, o_, d_, l_, size=s_, rot=r_, **WARM, aura=('#ffcf8a', .35, .07), flare=(.0, .30, .55) if k_ == 'food_6' else None, sparks='#e8c0ff' if k_ == 'food_6' else None)
def wisps(col='#ffffff', k=.35, x0=0):
    def f(p):
        for i, x in enumerate((-.22, .02, .26)): p.add(blur(cover(stroke(smooth([(x + x0, .30), (x + x0 + .10, .50), (x + x0 - .06, .70), (x + x0 + .08, .95)], 8), [.012, .035, .03, .004])[0], .02), .018), col, k)
    return f
put('drink_1', 'waterskin', '#081420', '#3a6a7a', size=1.12, **WARM); put('drink_2', 'bottle_elder', '#0a1a0a', '#4a8a3a', size=1.12, rot=-6, **WARM, aura=('#c8f07a', .4)); put('drink_3', 'glacier_cup', '#04183a', '#2a7ac8', size=1.10, **COOL, aura=('#8ae8ff', .5), sparks='ice'); put('drink_4', 'teacup', '#0a1c18', '#3a8a6a', y=-.12, size=1.12, **WARM, post=wisps('#e8fff0', .5)); put('drink_5', 'cordial', '#1c0620', '#9a2a8a', size=1.10, **WARM, aura=('#ff9ae0', .5)); put('drink_6', 'moonmilk', '#060824', '#4a4ac8', y=-.08, size=1.12, **COOL, aura=('#c8d0ff', .6), sparks='white', flare=(.22, .62, .5))
# ---------------------------------------------------------------- mounts and the way home
@icon('mount_moonstag')
def _(): p = P('#060a2c', '#3a4ac8', at=(-.1, .3), k=.8); p.over(disc(-.02, .24, .68, .02), ramp(np.clip(.6 + Y * .3 + (fbm(X * 3, Y * 3, 4) - .5) * .5, 0, 1), [(0, '#7a8ae8'), (1, ('#f0f4ff', 1.2))])); p.glow(-.02, .24, 1.0, '#8aa0ff', .5); p.stars(60); p.obj('head_stag', .02, -.10, 1.22, key=('#c8d8ff', .6), rl=('#a8d8ff', 2.0), rr=('#d8e8ff', 2.0), amb=('#4a5ac8', .8), glow=1.6, aura=('#8ac8ff', .7, .05), shadow=.3); return p
@icon('mount_emberlion')
def _(): p = P('#1c0604', '#b83a0e', at=(.1, .1), k=.8); p.fire(disc(.18, .10, .60, .1), 100, .95, 3.0, seed=6, core=.35); p.obj('head_lion', 0, -.02, 1.24, key=('#ffd8b0', .65), rl=('#ff9a3a', 1.8), rr=('#ff6a1a', 1.8), amb=('#b84a5a', .7), glow=1.4, sat=1.15, shadow=.5); p.sparks(40, 'amber', 1.8, 0, .3, 1.1, tail=.07, vel=(.3, 1)); return p
@icon('mount_starwyrm')
def _(): p = P('#04081c', '#1a7a9a', at=(.2, .2), k=.8); p.smoke(ss(-.9, .8, X * .5 + Y), '#4a2ac8', .7, 1.8, lit='#8af0ff'); p.stars(90); p.obj('head_wyrm', .04, -.06, 1.22, key=('#e8e0ff', .65), rl=('#5af0e8', 2.0), rr=('#c88aff', 2.0), amb=('#5a5ae0', .8), glow=2.0, aura=('#4ad8ff', .6, .06)); return p
put('homeward_charm', 'homestone', '#041c1a', '#1a9a8a', size=1.10, rays='#aaffe8', sparks='#c8fff0', aura=('#4affd8', .9), **COOL)
SC = [(0, .98), (.30, .86), (.60, .74), (.76, .34), (.66, -.14), (.38, -.62), (0, -1.05), (-.38, -.62), (-.66, -.14), (-.76, .34), (-.60, .74), (-.30, .86)]
def scale(p, col, shade, top, rim='#ffffff', stars=False, rot=0, x=0, y=0, s=.86):
    """a dragon's scale: a keeled, pointed plate, before the hide it fell from"""
    def one(x, y, s, r, f, big=False):
        P_ = place(SC, x, y, s, r); m = poly(P_); u, v = turned(X, Y, r, x, y); u, v = u / s, v / s; d = dist(m) / s; side = ss(-.02, .02, u); n = (fbm(u * 6, v * 3, 3) - .5) * .30; l = np.clip((.86 - np.abs(u) * .35) * (1 - side) + (.36 + u * .15) * side + v * .20 + n, 0, 1); b = ss(.13, .10, d); l = np.clip(l + b * (.30 - .55 * side) * 1.0, 0, 1); q = np.hypot(u * .9, v - 1.3); l = l - ss(.82, 1.0, np.sin(q * 24)) * .22 * ss(1.5, .7, q)
        p.dark(samp(blur(m, .05), X - .03, Y + .05), .75); p.over(m, ramp(np.clip(l, 0, 1), [(0, C(shade) * f), (.42, C(col) * f), (.82, C(top) * f), (1, C(rim) * 1.15 * f)])); p.add(m * np.exp(-(u / .018) ** 2) * ss(-1.05, -.2, v), rim, .7 * f); p.add(m * np.exp(-(d / .016) ** 2) * (1 - side * .6), rim, .8 * f); return m
    for r in range(6):
        for c in range(-3, 4): one(c * .62 + (.31 if r % 2 else 0), -1.15 + r * .42, .44, 0, .30)
    p.dark(ss(1.0, .3, RR), .45); m = one(x, y, s, rot, 1.0)
    if stars: g = rng(4); [p.glow(x + a, y + b, r_, '#ffffff', 2.2) for a, b, r_ in zip(g.uniform(-.42, .42, 30), g.uniform(-.6, .7, 30), g.uniform(.012, .04, 30))]
    return p
def fscale(id, bg, *a, **k):
    aura, fl = k.pop('aura', None), k.pop('flare', None)
    def f():
        p = P(*bg, k=.75)
        if aura: pass
        scale(p, *a, **k); p.flare(*fl, '#ffffff', .9) if fl else None; return p
    ICONS[id] = f
# ---------------------------------------------------------------- the twenty-eight trinkets
def T(id, *a, **k): put('trk_' + id, *a, **k)
T('gloop_crown', 'gloop_crown', '#041a08', '#2a8a2a', size=1.14, aura=('#7aff5a', .7), sparks='#c8ff8a', **WARM); T('bristle_tusk', 'tusk', '#1c1006', '#a86a2a', size=1.12, **WARM); T('honey_jar', 'honey_jar', '#241004', '#e8961a', size=1.12, rays='#ffe08a', aura=('#ffc03a', .7), **WARM); T('silk_spindle', 'spindle', '#0c0c24', '#5a5a9a', size=1.24, aura=('#e8e8ff', .6), sparks='white', **COOL); T('hollow_acorn', 'acorn', '#0a1a08', '#4a8a2a', size=1.12, aura=('#7affd8', .5), **WARM); T('stonefist_knuckle', 'knuckle', '#14100e', '#8a6a4a', size=1.20, rot=10, **WARM, post=lambda p: p.sparks(26, 'amber', 1.8, 0, 0, 1.0, tail=.08, vel='out')); T('prism_core', 'prism', '#0c0824', '#5a3ac8', size=1.14, aura=('#ff8af0', .8), rays='#a8e8ff', flare=(.04, .30, .7), **VIO)
T('stormfeather', 'feather_copper', '#0a1230', '#3a5ac8', size=1.18, **WARM, post=lambda p: [p.bolt([(-.80, .60), (-.30, .30), (-.44, .02), (.0, -.12)], .020, '#ffd03a', branch=3, seed=3), p.bolt([(.85, -.65), (.42, -.30), (.52, -.05), (.20, .10)], .020, '#ffd03a', branch=3, seed=7)])
T('stinger_vial', 'stinger_vial', '#0c1404', '#5a8a1a', size=1.12, aura=('#a8e03a', .7), **WARM); T('hourglass', 'hourglass', '#1c1204', '#b8862a', size=1.12, aura=('#ffe08a', .6), sparks='gold', **WARM); T('murk_lantern', 'lantern_green', '#04140c', '#1a6a3a', size=1.12, aura=('#4aff6a', 1.0, .12), sparks='#a8ffb0', **COOL); T('hydra_tooth', 'tooth_hydra', '#061a14', '#2a8a6a', size=1.16, **WARM); T('jarls_horn', 'drinking_horn', '#0a1c38', '#4a8ac8', size=1.18, **COOL, sparks='white'); T('rime_mirror', 'mirror', '#04143a', '#2a6ad8', size=1.18, aura=('#8ae8ff', .8), flare=(.10, .30, .7), **COOL); T('dread_compass', 'compass', '#08120e', '#2a5a4a', size=1.14, y=-.06, key=('#e0ffe8', .65), rl=('#5affb0', 1.5), rr=('#ffb05a', 1.2), amb=('#7a9ab8', .7), aura=('#4affb0', .5)); T('leviathan_pearl', 'pearl_shell', '#021a2a', '#0c7a9a', size=1.14, aura=('#8af0ff', .9), rays='#c8ffff', flare=(-.05, .40, .5), **COOL)
@icon('trk_hollow_star')
def _(): p = P('#0a0418', '#6a2ac8', k=.8); p.rays(0, 0, 16, '#b87aff', .6, .3, 1.7); m = poly(star(5, .98, .46, 0, -.04)); p.add(blur(m, .08), '#a85aff', 1.2); p.shape(m, '#2a1a4a', shade='#04020c', top='#6a4aa8', bevel=.16, relief=1.3, gloss=1.0, rim='#d8a8ff', shadow=.6); h = disc(0, -.04, .30); a = np.arctan2(Y + .04, X); d = np.hypot(X, Y + .04); s = .5 + .5 * np.sin(a * 2 + np.log(np.maximum(d, .02)) * 5); p.over(h, ramp(np.clip(s * .6 + fbm(X * 9, Y * 9) * .5 - .1, 0, 1), [(0, '#04020e'), (.5, '#5a2ac8'), (1, ('#e8b8ff', 1.3))])); p.glow(0, -.04, .12, '#ffffff', 2.4); p.add(np.exp(-((d - .30) / .018) ** 2), '#e8c0ff', 1.6); p.stars(60, k=1.4); return p
fscale('trk_night_scale', ('#0a0830', '#4a4ad8'), '#1c2a9a', '#04041c', '#4a6af0', '#a8c0ff', stars=True, aura='#5a6aff', flare=(-.16, .36, .55)); T('zite_heart', 'zite_heart', '#0a0630', '#5a3ae8', size=1.08, rays='#8af0ff', aura=('#7a8aff', 1.2, .10), sparks='#c8f0ff', flare=(-.26, .42, .7), **COOL); T('lucky_clover', 'clover', '#1c1a04', '#c8a82a', size=1.10, rays='#fff0a0', aura=('#fff08a', .7), **WARM); T('ember_bottle', 'ember_bottle', '#1a0604', '#a83a0e', size=1.12, aura=('#ff7a2a', .9), **WARM, post=lambda p: p.sparks(30, 'orange', 2, 0, .1, .9, tail=.05, vel=(0, 1))); T('horseshoe', 'horseshoe', '#1a1428', '#7a6a9a', size=1.10, **WARM, flare=(-.52, .20, .5)); T('thunder_drum', 'drum', '#0e0a28', '#4a3aa8', y=-.10, size=1.06, **WARM, post=lambda p: [p.bolt([(0, .62), (x * .5, .78), (x, .70 + abs(x) * .3)], .024, '#ffd03a', branch=3, seed=i + 2) for i, x in enumerate((-.85, .85, -.4, .4))]); T('frozen_tear', 'tear', '#041238', '#1a5ad8', size=1.14, aura=('#8ae8ff', .9), rays='#a8e8ff', flare=(-.06, -.12, .6), **COOL); T('giants_belt_buckle', 'buckle', '#1a0c06', '#a8602a', size=1.32, **WARM); T('sprite_dust', 'pouch_pink', '#1c0620', '#b83aa8', size=1.10, aura=('#ff8af0', .7), sparks='#ffc0f8', **WARM); T('old_medal', 'medal', '#12141c', '#5a6a7a', size=1.12, **WARM, flare=(.10, -.22, .45)); T('scarab_brooch', 'scarab', '#1c1408', '#c89a4a', size=1.28, rays='#ffe8a0', **WARM)
# ---------------------------------------------------------------- junk: the same small things on dull ground
DULL = {'s': ('#101218', '#4a5260'), 'b': ('#16100e', '#5e4e42'), 'g': ('#0e140e', '#465440'), 'v': ('#141020', '#524a66'), 't': ('#0c1418', '#3e5660'), 'r': ('#180e10', '#644446')}
JUNK = dict(slime=[('jelly', 's', {}), ('button', 'g', {})], beast=[('bristles', 's', {}), ('pelt_meadow', 'g', {}), ('pelt_star', 'v', dict(sparks='white')), ('fang_hum', 'b', {}), ('pelt_frost', 't', {}), ('fang_ice', 'r', {})], insect=[('bugwing', 'g', {}), ('wax', 'v', {}), ('shell_lapis', 'b', {}), ('glass_sting', 's', {})], goblin=[('spoons', 'g', {}), ('boot_old', 's', {})], fae=[('petal_folded', 'g', {}), ('shoe_tiny', 'v', {})], spider=[('silk', 'v', {}), ('shell_spider', 'r', {})], plant=[('heartwood', 'g', {}), ('firefly_jar', 't', dict(aura=('#d8ff5a', .6)))], kobold=[('candle_stub', 'b', dict(flame=(.0, .50))), ('nugget', 's', {})], harpy=[('feather_violet', 's', {}), ('bracelet', 'g', {}), ('feather_storm', 'b', dict(volt=1)), ('ring_wreck', 't', {})],
    troll=[(None, 'r', {}), ('spoon_giant', 'b', {}), ('truffle', 'g', {}), ('beard', 't', {})], stone=[('splinter', 's', {}), ('pebble', 'v', dict(rings=1))], dragon=[(None, 'b', {}), ('claw', 'g', {}), (None, 'v', {}), ('drop_', 'r', dict(tint='#ff7a12', mono=1, aura=('#ff9a3a', .8), post=lambda p: (p.glow(.0, -.30, .34, '#ffd84a', 1.0), p.flame(.0, -.62, .16, .56, seed=3, k=.7))))], human=[('veil', 'v', {}), ('dice', 'r', {})], sand=[('pouch_sand', 'b', {}), ('mask_chip', 't', {})], undead=[('linen', 's', {}), ('locket', 'v', {})], leech=[('jar_leech', 't', {}), ('ring_teeth', 'r', {})], lizardman=[(None, 'g', {}), ('shell_necklace', 'b', {})], witch=[('paper_label', 'v', {}), ('jar_pickle', 'g', {})],
    yeti=[('tuft', 't', {}), ('mitten', 's', {})], ice=[('ice_block', 's', {}), (None, 't', {})], giant=[('beard_ring', 'b', {}), ('thimble', 's', {})], pirate=[('glass_eye', 'r', {}), ('paper_map', 't', {})], seafolk=[('coral_comb', 't', {}), (None, 'v', {})], water=[(None, 't', {}), ('starfish', 's', {})], shadow=[('pouch_dusk', 'v', {}), (None, 'v', {})], mage=[('paper_burnt', 'r', {}), ('paper_chart', 'v', {})], knight=[('rivet', 't', {}), ('crest', 'r', {})], construct=[('finger', 's', {}), ('feather_gold', 'v', {})])
for race, L in JUNK.items():
    for i, (o_, bg, k_) in enumerate(L):
        if not o_: continue
        k_ = dict(k_); fl, vo, ri = k_.pop('flame', None), k_.pop('volt', None), k_.pop('rings', None)
        def post(p, fl=fl, vo=vo, i=i):
            if fl: p.flame(fl[0], fl[1], .16, .46, seed=4)
            if vo: [p.bolt([(x, y), (x + dx, y + dy)], .016, '#c0d8ff', branch=2, seed=j + 3) for j, (x, y, dx, dy) in enumerate(((-.70, .50, .5, -.35), (.75, -.50, -.5, .3)))]
        def pre(p, ri=ri):
            if ri: [p.ring(0, 0, r, .02, '#c8b8ff', .45, glow=.05) for r in (.60, .80, 1.0)]
        put('junk_%s_%d' % (race, i + 1), o_, *DULL[bg], **{**dict(size=1.10, k=.75, key=('#fff4e8', .68), rl=('#e8d0b8', 1.0), rr=('#b8c8e8', 1.0), amb=('#b8b4d0', .7), post=post, pre=pre), **k_})
fscale('junk_dragon_1', DULL['b'], '#e07a3a', '#4a1418', '#ffc89a', '#ffd8a8'); fscale('junk_dragon_3', DULL['g'], '#7a4ae0', '#1a0c4a', '#d0b0ff', '#e0c8ff', rot=16); fscale('junk_lizardman_1', DULL['v'], '#7ac02a', '#143a1a', '#ffe87a', '#f8ffb0', rot=-16)
@icon('junk_troll_1')
def _():
    p = P(*DULL['r'], k=.75); q = [tuple(w) for w in smooth([(-.62, .78), (-.20, .90), (.30, .88), (.66, .70)], 8)] + [(.74, -.10), (.70, -.58), (.44, -.50), (.30, -.86), (.02, -.72), (-.16, -.96), (-.34, -.66), (-.66, -.74), (-.74, -.10)]; m = poly(q); p.shape(m, '#b0a488', shade='#3a2c34', top='#f0e8c8', bevel=.30, relief=1.1, gloss=.7, tex=1.2, rim='#fff0d0', shadow=.8, bump=np.sin(X * 34 + Y * 3) * .004); c = cover(stroke([(.16, -.80), (.06, -.36), (.18, -.08), (.08, .22)], [.03, .022, .014, .002])[0]) * m; p.over(c, '#2a1c20', .9); n = fbm(X * 5, Y * 5, 9, 4); p.over(m * ss(.55, .62, n) * ss(.2, .8, np.abs(Y) + .1), '#6a8a3a', .75); p.over(m * ss(.10, .03, 1.0 - Y - .08), '#8a5a5a', .5); return p
@icon('junk_seafolk_2')
def _():
    p = P(*DULL['v'], k=.8); [p.ring(-.10, .0, r, .022, '#c8b8ff', .7, a0=-50, a1=50, glow=.06) for r in (.82, .98, 1.14)]; cx, cy = -.14, .06; u, v = X - cx, Y - cy; r = np.hypot(u, v); a = np.arctan2(v, u); g_ = 2.05; k = np.log(np.maximum(r, 1e-4) / .82) / math.log(g_); w = k - (a + 2.2) / TAU; turn_ = np.ceil(w); f = turn_ - w; out = np.ceil(w) <= 0; sweep = ((a + 2.2) / TAU + turn_); m = np.where(sweep <= 1.0, 1, 0) * (r < .82 * g_ ** (np.minimum((a + 2.2) / TAU, 1))) * 1.0; m = blur(m.astype(F), .010); h = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)); rib = .5 + .5 * np.sin((a + TAU * turn_) * 13); l = np.clip(h * .62 + (v - u) * .28 + .10 + rib * .16 * h, 0, 1)
    p.dark(samp(blur(m, .05), X - .04, Y + .06), .9); p.over(m, ramp(l, [(0, '#4a1a4a'), (.4, '#e07a8a'), (.72, '#ffd0a8'), (1, '#ffffff')])); st = m * ss(.55, .85, np.sin((a + TAU * turn_) * 4.5)); p.over(st * h, '#a84a8a', .45); d = dist(np.clip(m, 0, 1)); p.add(m * np.exp(-(d / .02) ** 2) * ss(-.4, .6, v - u), '#fff0e0', .7); p.flare(-.36, .44, .35, '#ffffff', .8); return p
@icon('junk_ice_2')
def _():
    p = P(*DULL['t'], k=.75); p.obj('bottle_b1', 0, -.02, 1.08, mono=1, tint='#c8e8f0', dim=.55, key=('#ffffff', .7), rl=('#a8e8ff', 1.4), rr=('#a8d8ff', 1.4)); m = p.m
    for i, (a, w) in enumerate((([(-.18, -.62), (.10, -.44), (-.14, -.22), (.12, -.02), (.0, .16)], .07), ([(.16, -.60), (-.06, -.40), (.16, -.18), (-.02, .04)], .045))): p.add(blur(cover(stroke(smooth(a, 8), [.01, w, w, .01])[0], .02), .02) * m, '#e8fbff', 1.3)
    return p
@icon('junk_water_1')
def _(): p = P(*DULL['t'], k=.75); p.obj('drop_', 0, 0, 1.12, mono=1, tint='#1a3ac8', key=('#ffffff', .9), rl=('#4a9aff', 1.6), rr=('#4a7aff', 1.6), amb=('#3a5ae0', .8), glow=None); p.glow(.04, -.24, .24, '#6ab8ff', .8); return p
@icon('junk_shadow_2')
def _():
    p = P('#1a1624', '#8a82a8', at=(.2, .4), k=.8); ground(p, -.30, '#4a4458', '#a8a0b8', rough=.01); q = p.sil('fig_run', -.05, -.02, 1.10, 0, '#08040f', alpha=.94) if True else None; p.add(p.m * 0 if hasattr(p, 'm') else 0 * X, 'white', 0); d = np.zeros((N, N), F); [p.glow(x, .55, .045, '#c8a0ff', 2.4) for x in (-.20, -.08)]; p.smoke(ss(-.2, -1.0, Y), '#1a1030', .9, 2.4, lit='#6a5a98'); return p
# ---------------------------------------------------------------- quest things: on gold
def Q(id, o_, size=1.10, deep='#2a1a06', light='#e8b03a', **k): put('quest_' + id, o_, deep, light, **{**dict(size=size, rays='#fff0b0', aura=('#ffe08a', .8, .08), k=.72, **WARM), **k})
Q('dewcup', 'dewcup', size=1.50, y=-.46); Q('honeycomb', 'comb'); Q('silver_spoon', 'spoon_silver', **{**COOL}); Q('gleamdust', 'pouch_teal'); Q('moon_silk', 'silk', mono=.6, tint='#d8d0ff'); Q('ringcap', 'ringcap'); Q('mine_candle', 'candle', post=lambda p: p.flame(0, .46, .15, .50, seed=4)); Q('violet_feather', 'feather_violet', rot=-90, flip=False); Q('singing_shard', 'crystal_cluster', post=lambda p: [p.ring(0, 0, r, .022, '#a8ffff', .7, a0=20, a1=70, glow=.06) for r in (.70, .86, 1.02)]); Q('spice_box', 'spice_box'); Q('gold_mask', 'mask_gold'); Q('venom_sting', 'stinger_vial', mono=.0, tint='#a8ff7a', flip=True); Q('clay_tablet', 'tablet');  Q('yeti_fur', 'tuft', rot=20); Q('ice_heart', 'ice_heart', **{**COOL}); Q('song_page', 'paper_song'); Q('false_light', 'lantern_gold', post=lambda p: p.glow(0, -.12, .32, '#ff6a8a', .8)); Q('tide_pearl', 'pearl_shell', tint='#8affe8', flip=True); Q('powder_keg', 'keg', post=lambda p: (p.flare(.30, .72, .5, '#ffd08a', 1.2), p.sparks(24, 'amber', 2, .30, .72, .4, tail=.08, vel='out'))); Q('star_page', 'paper_star'); Q('oath_ring', 'ring_oath')
@icon('quest_troll_moss')
def _():
    p = P('#2a1a06', '#e8b03a', k=.72); p.rays(0, 0, 14, '#fff0b0', .55, .2, 1.7); cloud(p, [(-.52, -.40, .38), (.50, -.42, .40), (0, -.30, .50), (-.28, .02, .36), (.30, .06, .34), (.02, .26, .30), (-.02, -.66, .40)], ('#0c2a14', '#5aa82a', '#e8ff8a'), seed=6); g_ = rng(5)
    for x, y, s in ((-.42, .10, .13), (.36, .22, .15), (.04, -.14, .14), (.58, -.34, .11), (-.58, -.46, .10)): [p.shape(disc(x + math.cos(t) * s * .7, y + math.sin(t) * s * .7, s * .52), '#c8f4ff', shade='#4a8ac8', top='#ffffff', bevel=s * .4, shadow=.5) for t in np.arange(5) / 5 * TAU + x]; p.shape(disc(x, y, s * .42), '#ffd83a', shade='#d8700e', bevel=s * .3, shadow=.3); p.glow(x, y, s * 2.2, '#a8ffd8', .35)
    p.sparks(30, '#e8ffb0', 1.6); return p
@icon('quest_green_wisp')
def _(): p = P('#2a1a06', '#c89a2a', k=.65); p.glow(0, -.1, .9, '#4aff6a', .7); p.flame(0, -.80, .62, 1.62, [(0, '#021a08'), (.25, '#0c6a2a'), (.5, ('#2ae05a', 1.2)), (.75, ('#a8ff8a', 1.6)), (1, ('#ffffff', 2.2))], seed=5, k=1.05); [(p.over(disc(x, -.28, .075), '#04200c'), p.glow(x + .02, -.25, .03, '#ffffff', 1.5)) for x in (-.14, .14)]; p.sparks(36, '#b8ffa0', 1.7, 0, .2, 1.0); return p
@icon('quest_star_light')
def _():      # a bit of the star that fell on the wyrm's hill: warm at heart, violet at the edge, and it floats
    p = P('#2a1a06', '#e8b03a', k=.72); p.rays(-.06, -.10, 14, '#fff0b0', .50, .2, 1.7); x, y = -.08, -.12
    for d, w, k in ((0, .20, .9), (.13, .07, .7), (-.15, .09, .6)): q = cover(stroke(np.array([(x + .10 + d, y + .10 - d), (x + .62 + d * .8, y + .66 - d * .8), (1.15 + d * .6, 1.22 - d * .6)]), [w, w * .55, .005])[0], .05); p.add(blur(q, .03), '#9a4aff', .75 * k); p.add(blur(q * cover(stroke(np.array([(x, y), (1.2, 1.25)]), [.3, .3])[0], .05), .01), '#ffd0ff', .30 * k)      # the way it came
    m = poly(smooth(star(5, .86, .50, x, y, 104), 8, True), .012); p.add(blur(m, .09), '#ffe08a', .55); p.add(blur(m, .04), '#c890ff', .8); r = np.hypot(X - x, Y - y); heart = np.exp(-(r / .34) ** 2)
    p.shape(m, '#8a4cf0', shade='#2c0e96', top='#c89aff', bevel=.24, relief=1.7, gloss=.7, rim='#e8c8ff', shadow=.8, tex=.05); p.over(m * heart, '#ffb83a', .85); p.add(m * np.exp(-(r / .17) ** 2), '#fff0c0', 1.5)
    p.shards([(-.94, .52, .22, .10, 60), (.74, -.90, .26, .12, 110), (-.86, -.82, .17, .08, 40)], ('#3a14a8', '#a868ff', '#ffe0a8'), 1.0); p.flare(x, y, .62, '#fff0c0', .8, a=14); p.flare(x - .20, y + .52, .22, '#ffffff', .9); p.sparks(26, '#ffe0ff', 1.5, 0, .1, 1.1); return p
# ---- the second lot (2026-12-30): things_quest.py
def zzz(p, x=.46, y=.44, col='#d8fff0'):
    for i, k in enumerate((.17, .12, .085)): u, v = x + i * .13, y + i * .19; p.glow(u, v, k * 1.6, col, .30); p.add(cover(stroke(np.array([(u - k * .5, v + k * .5), (u + k * .5, v + k * .5), (u - k * .5, v - k * .5), (u + k * .5, v - k * .5)]), k * .15)[0], .006), col, 1.6)
def shut_star(p, x, y, r, col='#fff2c0'): p.glow(x, y, r * .8, '#ffd86a', .7); p.flare(x, y, r, col, 1.2)
Q('stolen_lantern', 'path_lantern', aura=('#ffc060', 1.0, .10)); Q('truffle', 'hollow_truffle', y=-.06, post=wisps('#ffe8b0', .5)); Q('blushcap', 'blushcap', aura=('#ff9ac8', .9, .09)); Q('good_arrow', 'arrow_green', size=1.12, aura=('#c8ff9a', .8, .07)); Q('star_tuft', 'star_tuft', size=1.04, aura=('#b0c0ff', .9, .08), post=lambda p: p.stars(26, '#fff6d0', 1.4)); Q('sleeping_acorn', 'sleeping_acorn', size=1.04, x=-.08, y=-.08, aura=('#8affc0', .9, .08), post=zzz)
Q('runaway_barrel', 'runaway_barrel'); Q('wyvern_scale', 'wyvern_scale', aura=('#ff9a5a', 1.0, .10), sparks='amber'); Q('storm_glass', 'storm_glass', **COOL, aura=('#90d8ff', 1.0, .10), post=lambda p: [p.bolt([(.30, .92), (.10, .60)], .014, '#7ac8ff', branch=2, seed=3), p.bolt([(-.86, .30), (-.44, .46)], .012, '#7ac8ff', branch=2, seed=5), p.sparks(18, '#c8f0ff', 1.6, 0, .1, 1.0)]); Q('raisin_bag', 'raisin_bag', y=-.02); Q('scorpion_claw', 'scorpion_claw', post=lambda p: [p.ring(.02, .56, r, .016, '#fff0c0', .6, a0=55, a1=125, glow=.04) for r in (.34, .46)]); Q('stone_rose', 'stone_rose', size=1.14, aura=('#ffb0a0', .9, .09))
Q('leech_tooth', 'leech_hook', aura=('#d8ffc0', .8, .08)); Q('dry_stone', 'dry_stone', size=1.0, post=wisps('#ffe8b0', .35)); Q('boat_lamp', 'boat_lamp', aura=('#8af0d8', .8, .08)); Q('witch_hat', 'witch_hat', y=.02, size=1.12, aura=('#b890ff', 1.0, .10), post=lambda p: [p.stars(30, '#e8d0ff', 1.6), p.flare(.52, .42, .22, '#e8d0ff', .9), p.flare(-.66, -.10, .16, '#ffffff', .8)]); Q('snowberry', 'snowberry', post=lambda p: p.sparks(26, '#ffffff', 1.3, 0, .2, 1.1)); Q('lost_parcel', 'lost_parcel'); Q('blue_ice', 'blue_ice', size=1.14, **COOL, aura=('#80d0ff', 1.0, .10)); Q('giant_button', 'giant_button', size=1.14)
def skim(p):      # the rings it leaves on the water
    for x, y, r, k in ((-.62, -.66, .20, .5), (-.10, -.62, .30, .7), (.42, -.44, .34, .9)): p.ring(x, y, r, .016, '#e8fbff', k, ry=r * .34, glow=.04)
Q('flat_stone', 'flat_stone', size=1.02, x=.04, y=.20, rot=10, light='#5aa8e8', deep='#08183a', rays='#d8f0ff', aura=('#e0f4ff', .9, .08), pre=skim); Q('rope_coil', 'rope_coil'); Q('wreck_nails', 'patient_nails', post=lambda p: [p.flare(-.20, .74, .26, '#ffffff', .8)]); Q('serpent_oil', 'serpent_oil', size=1.02, aura=('#70c0ff', 1.0, .10)); Q('abbey_candle', 'abbey_candle', y=-.12, size=1.02, post=lambda p: shut_star(p, .03, .58, .40)); Q('fresh_shadow', 'shadow_jar', aura=('#a080ff', 1.0, .10)); Q('dragon_ember', 'dragon_ember', aura=('#ff8a3a', 1.0, .12), sparks='amber', post=wisps('#ffd8a0', .35)); Q('white_feather', 'stone_feather', aura=('#f0f4ff', 1.0, .09))
# ---------------------------------------------------------------- the marks: class, tree, element
@icon('class_warrior', 'cls_warrior')
def _(): p = P('#1a0606', '#b8401a', at=(0, .1), k=.8); p.rays(0, 0, 16, '#ffb05a', .5, .2, 1.7); p.obj('crossed_swords', 0, .06, 1.42, **METALCOLD); p.obj('helm_great', 0, -.02, .84, **METALWARM); return p
@icon('class_magician', 'cls_magician')
def _(): p = P('#08082c', '#4a4ae0', at=(.2, .2), k=.8); p.stars(50); p.rays(.34, .34, 16, '#b8a0ff', .5, .2, 1.7); p.obj('staff', -.02, -.02, 1.24, **VIO); orbglow(p, .52, .52, .20, '#a87aff'); p.flare(.52, .52, .9, '#e8d0ff', 1.0); p.ring(.52, .52, .36, .02, '#8ae0ff', .7, glow=.05); return p
@icon('tree_warlord', 'warlord')
def _(): p = P('#2a0c04', '#d8593a', k=.75); p.obj('banner_', 0, 0, 1.20, tint='#ff9a8a', key=('#ffe8dc', .6), rl=('#ff7a4a', 1.4), rr=('#ff9a5a', 1.4), dim=.8); p.obj('greatsword', 0, .02, .98, rot=225, **METALWARM, aura=('#ffb06a', .6)); return p
@icon('tree_berserker', 'berserker')
def _(): p = P('#241004', '#e8a13a', k=.8); burst(p, 0, .05, 1.1, 13, '#ff8a1e', seed=9, k=.8); p.obj('helm_horned', 0, 0, 1.16, key=('#fff0d8', .8), rl=('#ff8a2a', 1.8), rr=('#ffb03a', 1.8), amb=('#b890b8', .8), glow=('#ff5a1a', 3)); return p
@icon('tree_guardian', 'guardian')
def _(): p = P('#08142e', '#5a8fd8', k=.8); p.rays(0, 0, 16, '#d8ecff', .6, .2, 1.7); p.obj('shield_kite', 0, 0, 1.20, rot=0, key=('#ffffff', .8), rl=('#8ac8ff', 1.5), rr=('#ffd86a', 1.6), aura=('#a8d8ff', .8)); return p
@icon('tree_pyromancer', 'pyromancer', 'mark_fire', 'fire')
def _(): p = P('#200804', '#ff7a2e', at=(0, -.2), k=.6); p.ring(0, -.02, .86, .04, '#ffb04a', .8, glow=.08); p.flame(0, -.78, .74, 1.72, seed=11, k=1.05); p.sparks(30, 'amber', 1.8, 0, .2, 1.0, tail=.05, vel=(0, 1)); return p
@icon('tree_cryomancer', 'cryomancer', 'mark_frost', 'frost')
def _(): p = P('#04143a', '#5fc8ff', k=.6); p.ring(0, 0, .90, .035, '#a8f0ff', .8, glow=.08); [p.shards([(math.cos(math.radians(a)) * .10, math.sin(math.radians(a)) * .10, L, w, a)], ('#1450d0', '#7ae0ff', '#ffffff')) for a, L, w in [(30 + 60 * i, .52, .10) for i in range(6)] + [(90 + 60 * i, .80, .13) for i in range(6)]]; p.glow(0, 0, .20, '#ffffff', 1.5); return p
@icon('tree_stormweaver', 'stormweaver', 'mark_thunder', 'thunder')
def _(): p = P('#100a34', '#8a6aff', k=.7); p.ring(0, 0, .90, .035, '#c8b0ff', .8, glow=.08); goldbolt(p, 0, 0, .96, -6); [p.bolt([(math.cos(math.radians(a)) * .9, math.sin(math.radians(a)) * .9), (math.cos(math.radians(a + 25)) * .55, math.sin(math.radians(a + 25)) * .55)], .014, '#b88aff', branch=2, seed=a) for a in (20, 150, 200, 330)]; return p
def mark(names, deep, light, ring, fn):
    @icon(*names)
    def _(): p = P(deep, light, k=.7); p.ring(0, 0, .90, .035, ring, .8, glow=.08); fn(p); return p
def m_arcane(p): m = np.maximum(poly(star(4, .82, .20, 0, 0, 90)), poly(star(4, .50, .16, 0, 0, 45))); p.add(blur(m, .08), '#ff5ae8', 1.0); p.shape(m, '#e87aff', shade='#6a1ac8', top='#ffffff', bevel=.12, inner=('#ffd0ff', 1.2), rim='#ffffff')
def m_nature(p):
    for a, s, k in ((132, .62, 1), (48, .62, 1), (90, .92, 0)):
        t = math.radians(a); u = np.array([math.cos(t), math.sin(t)]); o = np.array([-u[1], u[0]]); b = np.array([0, -.52]); q = smooth([b, b + u * s * .45 + o * s * .30, b + u * s * 1.45, b + u * s * .45 - o * s * .30], 8, True); p.shape(poly(q), '#4ad03a', shade='#0c4a1a', top='#d8ff8a', bevel=.12, gloss=.8, rim='#e8ffb0'); p.line([b, b + u * s * 1.25], [.022, .004], '#e8ffb8', .8, .02)
    p.line([(0, -.50), (0, -.86)], [.05, .035], '#6ab03a', 1, .01)
def m_shadow(p): c = np.clip(disc(0, 0, .72) - disc(.26, .14, .60), 0, 1); p.add(blur(c, .08), '#6a3aff', 1.1); p.shape(c, '#7a5ae0', shade='#1a0c5a', top='#e0d0ff', bevel=.14, gloss=.8, rim='#c8b0ff'); p.smoke(ss(.9, .1, RR) * .8, '#3a1a8a', .7, 2.6, lit='#9a7aff'); p.over(poly(star(4, .26, .06, .22, .16)), ('#e8d8ff', 1.8)); p.glow(.22, .16, .3, '#a88aff', .8)
def m_light(p): p.rays(0, 0, 16, '#fff0a0', 1.0, .3, 1.2); m = poly(star(12, .82, .50)); p.shape(m, '#ffc83a', shade='#c8641a', top='#fff6b8', bevel=.10, rim='#ffffff'); p.shape(disc(0, 0, .42), '#ffe88a', shade='#e89a2a', top='#ffffff', bevel=.40, gloss=1.0, inner=('#ffffff', .6), shadow=.3)
def m_steel(p): p.obj('fist_iron', 0, -.04, 1.02, **METALCOLD)
def m_water(p): p.obj('drop_', 0, .04, .98, tint='#2ab8e8', key=('#ffffff', 1.0), rl=('#4affe8', 1.6), rr=('#8ad8ff', 1.6), amb=('#4ac8d8', .9), glow=None); [p.ring(0, -.66, r, .03, '#8affff', .7, ry=r * .24, glow=.05) for r in (.80, .5)]
mark(('mark_arcane', 'arcane'), '#1c0830', '#b84ae8', '#ffb0ff', m_arcane); mark(('mark_nature', 'nature'), '#061c0a', '#4ab03a', '#c8ff9a', m_nature); mark(('mark_shadow', 'shadow'), '#06041a', '#3a2a9a', '#9a8aff', m_shadow); mark(('mark_light', 'light', 'holy'), '#241804', '#d8a83a', '#fff0b0', m_light); mark(('mark_physical', 'physical'), '#101420', '#5a6a8a', '#c8d8f8', m_steel); mark(('mark_water', 'water'), '#021a24', '#1a8aa8', '#8affff', m_water)
