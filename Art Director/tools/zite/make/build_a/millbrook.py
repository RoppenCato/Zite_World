"""Millbrook: flower-roofed cottages, white windmills, a stone bridge."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
FLOW = ('pink', 'yellow', 'white', 'coral')
@make('cottage_a')
def _():
    W, D, z0, zr = 6.0, 4.7, 2.75, 6.0; g = Gable(W, D / 2, zr, z0, over=.55, eave=.70, k=.55, sweep=.34); B = [shell([(-.3, W, D), (.8, W, D), (1.8, W, D), (z0, W, D)] + g.gable(4), CREAM, .14, 6, 5, seed=1)]
    B += footing(W, D, .5, seed=1, skip=(.5, 2.3)); B += roof(g, CORAL, 3, .52, odd_col='#ffb53a')
    f = [(-2.95, .3, -2.95, z0), (2.95, .3, 2.95, z0), (-3.05, z0 - .12, 3.05, z0 - .12), (-.05, .3, -.05, z0), (-2.9, .55, -2.2, z0 - .2), (2.9, .55, 2.45, 1.4)]
    B += wall_beams(f, D / 2, .22, HONEY, 1); B += wall_beams([(-2.95, .3, -2.95, z0), (2.95, .3, 2.95, z0), (-3.05, z0 - .12, 3.05, z0 - .12), (-1.0, .3, -1.0, z0), (1.0, .3, 1.0, z0), (-2.9, .5, -1.1, z0 - .2), (2.9, .5, 1.1, z0 - .2)], D / 2, .22, HONEY, 11, face='b')
    for k in 'lr': B += wall_beams([(-2.35, z0 - .05, 2.35, z0 - .05), (0, z0 + 1.55, 0, zr - .5), (-1.35, z0 + 1.45, 1.35, z0 + 1.45), (-1.9, z0 + .1, -1.0, z0 + 1.4), (1.9, z0 + .1, 1.0, z0 + 1.4)], W / 2, .20, HONEY, 21, face=k)
    B += on('f', door(1.3, 2.3, 'turquoise', HONEY, seed=2, wreath=('pink', 'white')), 1.4, .2, D / 2) + put(steps(1.6, 1, .2, .55, seed=3), (1.4, -D / 2, 0)) + put(lantern('house', .42), (.42, -D / 2 - .28, 2.35))
    B += on('f', window(1.05, 1.15, 'round', HONEY, 'turquoise', FLOW, seed=5), -1.55, 1.05, D / 2)
    B += on('r', window(.95, 1.1, 'round', HONEY, 'turquoise', FLOW, seed=6), -.2, 1.05, W / 2) + on('l', window(.8, 1.0, 'round', HONEY, None, None, seed=7), .4, 1.1, W / 2) + on('b', window(.95, 1.0, 'round', HONEY, 'turquoise', None, seed=8), 0, 1.1, D / 2)
    for k in 'lr': B += on(k, window(.62, .62, 'ring', HONEY, seed=9), 0, z0 + .50, W / 2)
    B += put(dormer(1.35, 1.0, 2.2, CORAL, .85, flowers=('pink', 'white'), seed=4), (-1.35, -2.05, z0 + .55))
    B += put(chimney(2.3, .85, seed=2, lean=(.10, .05)), (1.75, .75, zr - 1.5))
    S = g.S(-1); B += [turf(g.S(1), 160, u=(0, .5), v=(0, .35), size=.5, seed=2)]; q = rng(5); a, b = q.uniform(0, .42, 60), q.uniform(0, .27, 60); B.append(blooms(S(a, b) + [0, -.10, .22], .17, FLOW, 3, (0, -.6, 1))); a, b = q.uniform(.5, 1, 30), q.uniform(0, .3, 30); B.append(blooms(g.S(1)(1 - a, b) + [0, .10, .22], .17, FLOW, 4, (0, .6, 1))); B.append(turf(S, 170, u=(0, .42), v=(0, .26), size=.5, seed=4, lift=.14))
    B += climber([(-2.75, -D / 2 - .05, .1), (-2.9, -D / 2 - .1, 1.6), (-2.6, -D / 2 - .15, 2.5), (-1.9, -D / 2 - .5, 2.85)], (0, -1, .1), .7, 70, 3, nb=22)
    B = crook(B, z0, zr, W + 1, (.22, .05), .22, .035, 1.5, .07, 1); B += put(posy(1.7, .5, .45, FLOW, 14, 4), (-1.4, -D / 2 - .30, -.05)) + put(cat('orange', 'cream', 1.0, look=-25), (1.0, -D / 2 - .72, .02)); return done(B)
if __name__ == '__main__': run('town/millbrook')
