"""The mouse's own pointers (Robin, 2026-12-30: "its own mouse thats a darker bigger color to make it easy to see"): night-dark body, light gold rim, a dark line outside it, a turquoise shard behind.
    python tools/zite/make/ui/pointers.py          out/game/ui/pointers/<name>_<48|64>.png and pointers.json (the point's place)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut import *
OUT = 'out/game/ui/pointers'
def shard(s, x, y, a, b, turn, cols=('#c9fff4', '#1fb7b4'), glow='#39f3e0'):
    p = s.p; t = np.radians(turn); u, v = (np.cos(t), np.sin(t)), (-np.sin(t), np.cos(t)); at = lambda i, j: (x + u[0] * i + v[0] * j, y + u[1] * i + v[1] * j)
    m = p.poly([at(-a, 0), at(-a * .35, -b), at(a * .3, -b), at(a, 0), at(a * .3, b), at(-a * .35, b)]); s.glow(m, glow, 2.4, .75); w = (p.x - x) * v[0] + (p.y - y) * v[1]; s.cut(m, cols, ('#ffffff', '#9ff5ea'), '#07243a', .9, .7, 0.0, 2, np.where(w > 0, .15, .85), .2)
def dart(s, body, facet=True, rim=('#fffbe6', '#eeb04a')):
    p = s.p; m = p.soft(p.poly([(3.2, 3.2), (49, 20.5), (29.5, 29.5), (20.5, 49)]), .7); s.shade(m); w = p.y - p.x; s.cut(m, body, rim, facet=np.where(w > 0, .02, .72) + np.hypot(p.x, p.y) / 190); s.lay(C('#aab6ff'), np.clip(1 - np.abs(w) / .9, 0, 1) * (np.hypot(p.x, p.y) > 13) * (np.hypot(p.x, p.y) < 37) * .55); return m
def plain(s): shard(s, 43.5, 43.5, 13.5, 5.2, 45); dart(s, ('#4650cc', '#12143f')); s.spark(43, 41, 5.5)
def no(s):
    dart(s, ('#6d7390', '#2c3048'), rim=('#e4e6ee', '#9197ab')); p = s.p; m = p.disc(44.5, 44.5, 15); s.shade(m, a=.5); s.cut(m, ('#ff6a5c', '#b3172c'), ('#fff1e6', '#ffc09a'), '#2a0512', 1.1, 1.8, .5, 4, None, .3)
    b = p.cap((38.2, 38.2), (50.8, 50.8), 2.7) | p.cap((50.8, 38.2), (38.2, 50.8), 2.7); d = signed(b) / p.k; s.lay(C('#5a0618'), np.clip(d + 1.6, 0, 1)); s.lay(C('#fff6ea'), np.clip(d + .5, 0, 1))
def attack(s):
    p = s.p; r = lambda i, j: (3.0 + (i - j) * .7071, 3.0 + (i + j) * .7071)      # i along the sword from its point, j across
    along = ((p.x - 3) + (p.y - 3)) * .7071; across = ((p.y - 3) - (p.x - 3)) * .7071
    blade = p.poly([r(0, 0), r(11, -7.0), r(50, -5.6), r(50, 5.6), r(11, 7.0)]); hilt = p.cap(r(55, 0), r(72, 0), 3.4); guard = p.cap(r(52, -14.5), r(52, 14.5), 3.9, 3.9) | p.disc(*r(50, -15.5), 4.4) | p.disc(*r(50, 15.5), 4.4); knob = p.disc(*r(74.5, 0), 5.6); al = blade | hilt | guard | knob
    s.shade(al); s.glow(blade, '#ff3b3b', 2.6, .6); s.cut(hilt, ('#7a4a9c', '#2c1650'), ('#e9d5ff', '#a77bd8'), '#0a0620', 1.1, .8, .2, 2); s.cut(blade, ('#5560dc', '#12143f'), facet=np.where(across > 0, .05, .75), wide=2.0); s.lay(C('#ff6a5c'), np.clip(1.15 - np.abs(across), 0, 1) * (along > 13) * (along < 45) * .95)
    s.cut(guard, ('#ffe08a', '#c06a1e'), ('#fffbe6', '#ffcf6a'), '#2a1206', 1.1, 1.0, .1, 3); s.cut(knob, ('#ff8a7a', '#b3172c'), ('#fffbe6', '#ffcf6a'), '#2a1206', 1.1, 1.5, .4, 3)
def speak(s):
    p = s.p; m = p.soft(p.round(10, 12, 61, 48, 14) | p.poly([(3.2, 3.2), (33, 13.5), (12, 33)]), .8); s.shade(m); s.cut(m, ('#4650cc', '#12143f'), facet=(p.y - 8) / 42)
    for x in (23.5, 36, 48.5): q = p.disc(x, 30.5, 4.1); s.glow(q, '#39f3e0', 1.8, .7); s.cut(q, ('#eafffb', '#2cc7c0'), ('#ffffff', '#b6fff5'), '#07243a', .6, .5, 0, 2, None, .1)
def take(s):
    p = s.p; t = np.radians(-41); cx, cy = 34.0, 35.0; r = lambda x, y: (cx + x * np.cos(t) - y * np.sin(t), cy + x * np.sin(t) + y * np.cos(t))      # a glove, drawn upright round (0, 0), then laid over towards the point
    cuff = p.poly([r(-11, 13), r(11, 13), r(13.5, 25), r(-13.5, 25)]); s.shade(p.disc(*r(0, 4), 13) | cuff, a=.6); th = [(-11, 6), (-19, -2), (-19.5, -8)]
    fing = [((-7.6, 0), (-9.6, -21), 3.9), ((-1.4, 0), (-1.7, -32), 4.1), ((4.6, 0), (6.0, -22), 3.9), ((9.6, 3), (13.2, -14), 3.5)]
    palm = p.disc(*r(0, 4), 12.6) | p.cap(r(-4, 6), r(-4, 14), 8) | p.cap(r(4, 6), r(4, 14), 8); m = palm | p.cap(r(*th[0]), r(*th[1]), 4.6, 4.2) | p.cap(r(*th[1]), r(*th[2]), 4.2, 3.7)
    for a, b, w in fing: m |= p.cap(r(*a), r(*b), w)
    s.shade(m); s.cut(p.soft(m, .5), ('#4650cc', '#12143f'), wide=1.7, inner=.5, bevel=4)
    s.cut(p.soft(cuff, .8), ('#ffe08a', '#c06a1e'), ('#fffbe6', '#ffcf6a'), '#2a1206', 1.1, 1.0, .2, 4); x, y = r(0, 4.5); shard(s, x, y, 6.6, 4.4, 49)
SET = dict(plain=plain, attack=attack, speak=speak, take=take, no=no)
def main():
    os.makedirs(OUT, exist_ok=True); D = {}
    for k, f in SET.items():
        for z in (48, 64):
            s = Sheet(Pen(z)); f(s); im = s.small(); im.save('%s/%s_%d.png' % (OUT, k, z)); a = np.asarray(im)[..., 3] > 110; ys, xs = np.nonzero(a); i = np.argmin(xs + ys); D.setdefault(k, {})[str(z)] = [int(xs[i]), int(ys[i])]
    json.dump(D, open(OUT + '/pointers.json', 'w'), indent=1); print(D)
if __name__ == '__main__': main()
