"""The icons of Robin's own round of talents and skills (2026-12-31): Bladestorm, Warcrime, Static Overload, and new ones for the talents he gave another meaning. The things in them: things_talents.py."""
from paint import *
from abilities import METALWARM, METALCOLD, burst, orbglow, plasma, ground
from talents import snowflake
ICONS = {}
def icon(*names):
    def f(fn):
        for n in names: ICONS[n] = fn
        return fn
    return f
@icon('bladestorm', 'w_bladestorm')
def _():
    """he himself seen from above, a great axe in both hands, in the middle of a whirl of blade-fire: what is behind him first, then he, then what passes before him"""
    p = P('#1a0410', '#d83a0a', at=(0, 0), k=.85, r=1.1); p.glow(0, .05, .75, '#ff8a1a', .9)
    for r, a, c in ((1.00, 20, '#ff7a0a'), (.78, 60, '#ff9a14'), (.56, 0, '#ffb42a')): p.slash(0, .02, r, 170 + a, a - 6, .34, c, '#fff0b8', .85, ry=r * .74, seed=int(r * 9), tail=.6)
    p.obj('fig_storm', .0, -.02, .98, key=('#fff0dc', .95), rl=('#ff8a2a', 1.7), rr=('#ffb04a', 1.7), amb=('#9a82e8', .65), low=('#ff6a1a', .7), aura=('#ffc050', 1.0, .05))
    p.slash(0, -.02, 1.02, 176, 316, .36, '#ff8a0a', '#fff4b0', .9, ry=.80, seed=4, tail=.8); p.slash(0, -.02, .98, 300, 372, .22, '#ffa81a', '#fff4b0', .7, ry=.78, seed=9)
    p.flare(.56, -.70, .55, '#fff0c0', 1.2); p.sparks(46, 'amber', 1.9, 0, 0, 1.2, tail=.10, vel='out'); return p
@icon('warcrime')
def _():
    """two great weapons, no shield, no doubt"""
    p = P('#1a0206', '#d0180e', at=(0, 0), k=.9); p.fire(disc(0, -.30, .62, .25), 90, 1.2, 2.6, seed=6, core=.25, k=.8); p.rays(0, .02, 14, '#ff6a2a', .5, .2, 1.7); W = dict(key=('#fff0e4', .8), rl=('#ff5a12', 1.5), rr=('#ff8a1a', 1.5), amb=('#9a86e0', .6), low=('#ff3a0a', .5), aura=('#ff7a1a', 1.0, .05))
    p.obj('headsman_axe', -.10, .06, 1.10, rot=42, **W); p.obj('greatsword', .04, .04, 1.10, rot=0, **W); p.flare(.0, .0, .50, '#ffe08a', 1.2, a=20); p.sparks(46, 'amber', 2.0, 0, -.3, 1.2, tail=.12, vel='out'); return p
@icon('static_overload')
def _():
    """the lightning has jumped, and a second bolt falls on whom it jumped to"""
    p = P('#0a0430', '#5a3ae8', at=(.30, -.25), k=.8); p.smoke(ss(.35, 1.0, Y), '#2a1a6a', .9, 2.0, lit='#a88aff'); p.bolt([(-.72, -.30), (-.30, -.02), (.08, -.44), (.36, -.34)], .030, '#4a9aff', '#e8f6ff', .95, .16, seed=3, branch=3, fork=.3); orbglow(p, -.72, -.32, .15, '#5ab0ff', k=.9)
    burst(p, .38, -.40, .62, 13, '#ffc83a', seed=5, k=.9); p.bolt([(.62, 1.15), (.30, .62), (.62, .28), (.24, .02), (.38, -.40)], .062, '#ffb01a', '#fffbe0', 1.0, .10, seed=8, branch=3, fork=.35, glow=.11); orbglow(p, .38, -.40, .20, '#ffe08a'); p.ring(.38, -.46, .56, .028, '#ffd86a', 1.0, ry=.20); p.sparks(34, '#ffe8a0', 1.8, .38, -.35, .8, tail=.08, vel='out'); return p
@icon('executioner')
def _():
    """a fallen foe's skull, and what leaves it goes into the axe: its edge burns for the next blow"""
    p = P('#14030a', '#a01420', at=(.1, .2), k=.85); p.rays(.16, .30, 14, '#ff8a4a', .45, .2, 1.6); p.obj('skull', -.46, -.56, .74, rot=14, key=('#ffe8d8', .7), rl=('#ff4a2a', 1.6), rr=('#ff6a3a', 1.6), amb=('#8a5ac0', .6)); [p.glow(-.46 + x, -.58 + d, .09, '#ff4a1a', 2.0) for x, d in ((-.13, -.01), (.12, .05))]
    for k, q in enumerate(([(-.52, -.36), (-.80, .02), (-.52, .42), (-.16, .50)], [(-.36, -.34), (-.30, .02), (-.06, .12), (.06, .34)], [(-.62, -.40), (-.98, .20), (-.60, .78), (-.02, .74)])): d, _z = stroke(smooth(q, 10), [.015, .075 - .015 * k, .055, .01]); p.fire(cover(d, .02), 60, .30, 4.0, seed=k + 3, core=.35, cover_=.7)
    p.obj('headsman_axe', .36, .16, 1.32, rot=-33, key=('#fff0e0', .7), rl=('#ff8a1a', 1.2), rr=('#ffc04a', 1.2), amb=('#9a7ad0', .55), aura=('#ff9a1a', 1.0, .07)); m = p.m; up_ = m * ss(.0, .5, Y); d = dist(np.clip(m, 0, 1)); p.add(up_ * np.exp(-d / .06), '#ffc81a', 1.0); p.over(up_ * np.exp(-d / .20), '#ff7a0a', .7); p.fire(up_ * np.exp(-d / .05), 70, .35, 4.5, seed=12, core=.4, cover_=.55); p.flare(.80, .72, .34, '#fff0c0', 1.0); p.sparks(30, 'amber', 1.8, .1, .3, 1.0, tail=.06, vel=(.4, 1)); return p
@icon('sunfire')
def _():
    """the little Dawnling, turned into a dragon of flame"""
    p = P('#2a0402', '#ff7a12', at=(.1, .1), k=.75); p.rays(.05, .05, 16, '#ffd06a', .5, .2, 1.8); p.fire(np.clip(disc(-.02, .0, .60, .1) + disc(.60, .10, .34, .1), 0, 1), 75, 1.05, 2.8, seed=5, core=.35, k=.95)
    p.obj('dawnling_head', .40, -.10, 1.58, key=('#ffe0a0', .50), rl=('#ff7a0a', .5), rr=('#ffb01a', .55), amb=('#ffb060', .28), low=('#ff5a0a', .25), tint='#ffb43a', aura=('#ffd060', 1.1, .05)); m = p.m; p.add(np.clip(m - blur(m, .06), 0, 1), '#ff9a0a', .7)
    for x, y, w, h, l in ((-.34, .40, .13, .62, 14), (-.10, .52, .16, .66, 4), (.16, .46, .14, .58, -10), (.52, .52, .14, .50, -20)): p.flame(x, y, w, h, lean=l, seed=int(9 + x * 10), k=1.0)
    p.sparks(44, 'amber', 2.0, 0, .2, 1.2, tail=.07, vel=(.1, 1)); return p
@icon('heart_of_the_phoenix')
def _():
    """a wild phoenix out of a fireball"""
    p = P('#240208', '#d8300c', at=(.35, .35), k=.8); p.glow(.40, .34, .75, '#ff7a1a', 1.0); p.fire(disc(.42, .36, .46, .08), 40, .95, 2.8, seed=8, core=.55); p.fire(disc(.36, .30, .36, .08), 40, .4, 4.0, seed=3, core=.8, k=1.1)
    p.obj('bird_fire', -.03, -.03, 1.06, rot=6, key=('#ffc870', .10), rl=('#ff8a12', .10), rr=('#ffc04a', .14), amb=('#ff8a2a', .04), low=None, glow='#c8b070', aura=('#ffb03a', 1.1, .07), shadow=.5); p.sparks(40, 'amber', 1.9, .1, .1, 1.2, tail=.12, vel=(1, .8)); return p
@icon('cold_blood')
def _():
    """a drop of blood gone to ice, a star of frost in it, and what it gives back rising round it"""
    p = P('#020828', '#1a5ae0', at=(0, -.05), k=.8); p.rays(0, -.05, 14, '#8ad8ff', .4, .2, 1.6); p.shards([(-.62, -1.02, .62, .13, 108), (-.36, -1.06, .50, .12, 96), (.66, -1.02, .66, .14, 70), (.40, -1.06, .46, .11, 86), (.92, -1.0, .42, .11, 58), (-.92, -1.0, .40, .11, 122)], ('#0f3ab8', '#4fb4ff', '#d8fbff'), .85)
    m = poly(smooth(place(DROP, 0, -.02, .90), 8, True), .01); p.add(blur(m, .09), '#4ab8ff', 1.1); p.shape(m, '#2a7af0', shade='#0a1a90', top='#a8f0ff', bevel=.34, relief=1.5, gloss=1.2, rim='#c8f8ff', shadow=.8, tex=.05); s = snowflake(0, -.24, .37, .042); p.add(blur(s, .035) * m, '#9af0ff', 1.2); p.over(s * m, ('#f4feff', 1.5)); p.add(np.exp(-(np.hypot(X + .20, (Y - .10) * .6) / .07) ** 2) * m, '#ffffff', 1.5)
    for x, y, r in ((-.70, .10, .055), (-.56, .52, .075), (.62, .30, .070), (.74, .70, .050), (-.80, .80, .040), (.50, -.12, .045)): orbglow(p, x, y, r, '#5ac8ff', k=.8)
    p.sparks(34, 'ice', 1.6, 0, .2, 1.1, tail=.07, vel=(0, 1)); return p
@icon('grounded')
def _():
    """he stands, and what strikes him runs off into the earth"""
    g = -.22; p = P('#0c0c34', '#4a5ad8', at=(0, .35), k=.7); p.ring(0, g + .02, .92, .03, '#ffe08a', .8, ry=.18); e = ss(g + .015, g - .015, Y + (fbm(X * 3, Y * .1, 4) - .5) * .05); n = fbm(X * 4, Y * 6, 6, 4); p.over(e, ramp(np.clip(.75 + (Y - g) * .8 + (n - .5) * .9, 0, 1), [(0, '#1c0c1a'), (.5, '#4a2a2a'), (1, '#8a5a3a')])); p.over(ss(g + .045, g + .02, Y + (n - .5) * .06) * ss(g - .05, g - .03, Y), '#5ab03a', .95)
    for i, q in enumerate(([(-.30, g - .02), (-.52, -.50), (-1.02, -.60)], [(-.28, g - .02), (-.30, -.62), (-.46, -1.05)], [(.28, g - .02), (.10, -.60), (.02, -1.05)], [(.34, g - .02), (.52, -.55), (.60, -1.05)], [(.36, g - .02), (.66, -.40), (1.02, -.52)])): p.bolt(q, .028, '#ffb82a', '#fffbe0', .9, .15, seed=i + 2, branch=3, fork=.28)
    p.obj('boot', .04, .30, 1.20, key=('#fff0dc', .8), rl=('#ffc04a', 1.5), rr=('#ffc04a', 1.5), amb=('#a8a8f0', .6), aura=('#ffd86a', .8, .06))
    p.glow(-.30, g, .26, '#ffe08a', 1.1, sy=.4); p.glow(.32, g, .26, '#ffe08a', 1.1, sy=.4); p.sparks(24, '#ffe8a0', 1.6, 0, -.2, 1.0, tail=.05, vel='out'); return p
