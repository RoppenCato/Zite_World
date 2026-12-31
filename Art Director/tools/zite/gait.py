"""Walks and runs whose feet stand still on the ground. A gait is made of its SPEED: while a foot is planted it goes back exactly as fast as the ground does, so it cannot slide when the
game moves the figure at that speed (at another speed play the clip at speed / its own speed; from half to one and a half times it still looks right).
    from moves import Figure, Person; from gait import gait
    f = Figure('hero.glb'); gait(Person(f), 'walk', 1.6); gait(Person(f), 'run', 4.4); f.save('out.glb')
The left foot lands at nought, the right one half way: every gait of a figure keeps that, so that one step clock can carry him from a walk into a run without a foot changing place."""
import math
import numpy as np
from moves import AT, BA, LEGS, V, curve
TAU = 2 * math.pi
# secs: two steps. on: how much of a round a foot is planted. lift: how high the ankle comes behind him; off: the heel's rise as it leaves (degrees); land: the toes' at the landing (minus: up)
# wide: a foot's way from the middle. yaw, roll: the hips' turning and dropping; twist: the chest against them; side: the whole back leaning over the standing foot
# lean: forward; low, bob: how much lower than standing the hips go, and up and down; arm: how far a hand swings; hand: where it is in the middle [out, height, forward]; rise: how much higher in front
KIND = {'walk': dict(secs=1.02, on=.62, lift=.13, off=52, land=-20, wide=.085, yaw=9, roll=4.5, twist=8, side=2.2, lean=3, low=None, bob=0, arm=.20, hand=(.255, .835, .045), rise=.085, sway=.020),
        'jog': dict(secs=.74, on=.40, lift=.30, off=62, land=-6, wide=.070, yaw=12, roll=5, twist=12, side=3.0, lean=7, low=.075, bob=.030, arm=.19, hand=(.225, 1.06, .115), rise=.13, sway=.012),
        'run': dict(secs=.64, on=.33, lift=.40, off=70, land=-2, wide=.055, yaw=15, roll=6, twist=17, side=3.5, lean=11, low=.085, bob=.036, arm=.24, hand=(.215, 1.08, .100), rise=.19, sway=.010),
        'sprint': dict(secs=.56, on=.27, lift=.46, off=78, land=6, wide=.045, yaw=18, roll=7, twist=22, side=4.0, lean=16, low=.085, bob=.038, arm=.29, hand=(.205, 1.09, .085), rise=.24, sway=.008),
        'sneak_walk': dict(secs=1.10, on=.64, lift=.13, off=34, land=-8, wide=.120, yaw=9, roll=3, twist=7, side=2, lean=27, low=.24, bob=.008, arm=.09, hand=(.27, .98, .23), rise=.03, sway=.030)}
def foot(k, speed, u):
    """a foot's ball [height, z], its pitch and the toes' bend at the part u of a round, landing at nought"""
    st = speed * k['secs'] * k['on']; a, b = st * .54, -st * .46; on = k['on']; heel = .165
    if u < on:
        q = u / on; down = max(0, 1 - q / .18); up = max(0, (q - .58) / .42) ** 1.6; pitch = k['land'] * down ** 1.3 + k['off'] * .62 * up; return max(0, -math.sin(math.radians(k['land'] * down ** 1.3))) * heel * (k['land'] < 0), a + (b - a) * q, pitch, max(0, pitch) * .85
    q = (u - on) / (1 - on); w = st * (1 - on) / on      # it leaves and lands with the ground's own speed, so there is no jerk
    z = curve([(0, V(b)), (.10, V(b - w * .035)), (.55, V(b + (a - b) * .52)), (.90, V(a + w * .030)), (1, V(a))], q)[0]
    y = curve([(0, V(0)), (.34, V(k['lift'])), (.66, V(k['lift'] * .50)), (.88, V(.045 + k['lift'] * .06)), (1, V(max(0, -math.sin(math.radians(k['land']))) * heel))], q)[0]
    pitch = curve([(0, V(k['off'] * .62)), (.26, V(k['off'])), (.62, V(k['off'] * .30)), (.90, V(k['land'] * .9)), (1, V(k['land']))], q)[0]; return y, z, pitch, curve([(0, V(k['off'] * .53)), (.22, V(4)), (1, V(0))], q)[0]
def gait(p, name, speed, kind=None, rounds=1, **more):
    """writes the clip `name` for the Person p; more: anything of KIND, to be changed; rounds: so many rounds of two steps in the one clip (for something slower that goes on over them)"""
    k = {**KIND[kind or name], **more}
    def f(t, u, v):
        c, s = math.cos(TAU * u), math.sin(TAU * u); v[AT['hr']] = [-k['yaw'] * math.cos(TAU * (u + .03)), k['lean'] * .55, k['roll'] * math.sin(TAU * (u - .02))]; v[AT['c']] = [k['twist'] * math.cos(TAU * (u - .02)), k['lean'], -k['side'] * s]; v[AT['hd']] = [k['twist'] * .12 * c, k['lean'] * .22 + 1.2 * math.cos(2 * TAU * u), -k['side'] * .25 * s]
        v[AT['h']] = [k['sway'] * s, 0, 0]
        for d, sg, ph in (('L', 1, u), ('R', -1, (u + .5) % 1)):
            y, z, pitch, toe = foot(k, speed, ph); v[AT['f' + d + 'p']] = [sg * k['wide'], y, z + .02]; v[AT['f' + d + 'r']] = [sg * 5, pitch, 0]; v[AT['f' + d + 't']] = [toe]; v[AT['f' + d + 'k']] = [sg * .10, 0, 1]
            w = -math.cos(TAU * (ph + .035)); h = k['hand']; fw = max(0, w); low = h[1] < .95
            v[AT[d + 'p']] = [sg * (h[0] - .055 * fw), h[1] + k['rise'] * (fw ** 1.4 if low else .5 + .5 * w) - (0 if low else k['rise'] * .5), h[2] + k['arm'] * w]
            v[AT[d + 'f']] = [sg * .05, -1, .30 + .35 * w] if low else [-sg * .16, .18 + .45 * w, 1]; v[AT[d + 'm']] = [-sg, -.05, 0]; v[AT[d + 'e']] = [sg * .42, -.25, -1]; v[AT[d + 's']] = [1]; v[AT[d + 'w']] = [1 if low else .75]
        v[AT['sh']] = [1.5 * c, -4 * c, -1.5 * c, 4 * c]
        if k['low'] is None: p.straight(v, .992)
        else: v[AT['h']][1] = -k['low'] - k['bob'] * math.cos(2 * TAU * (u - k['on'] / 2 + .01))
    n = max(2, round(k['secs'] * 30)); p.clip(name, n * rounds / 30, [(0, {}), (n * rounds / 60, {})], more=lambda t, u, v: f(t, t * 30 / n, v)); print('             made for %.2f m/s, %.2f m a round' % (speed, speed * n / 30))
# ---------------------------------------------------------------- four legs
# when each foot lands: hind left, fore left, hind right, fore right
STEP = {'walk': dict(order=dict(hL=0, fL=.25, hR=.5, fR=.75), on=.64, lift=.13, bend=1.2, nod=2.2, bob=.010), 'trot': dict(order=dict(hL=0, fR=.02, hR=.5, fL=.52), on=.44, lift=.20, bend=1.5, nod=1, bob=.022), 'run': dict(order=dict(hL=0, hR=.11, fL=.46, fR=.58), on=.27, lift=.30, bend=11, nod=5, bob=.045)}
def beast_gait(b, name, speed, secs, kind=None, **more):
    """the same for a Beast: its height decides how far it lifts its feet. A run stretches and gathers the back; a walk only sways it.
    Told that a foot is more than a few cm short? The step is longer than the leg: give it fewer seconds"""
    k = {**STEP[kind or name], **more}; H = b.H; n = max(2, round(secs * 30)); st = speed * n / 30 * k['on']
    def f(t, u, v):
        u = t * 30 / n; S = lambda a: math.sin(TAU * a); wild = k['bend'] > 5
        for l in LEGS:
            ph = (u - k['order'][l]) % 1; on = k['on']
            if ph < on: q = ph / on; y, z, t_ = 0, st * (.5 - q), 18 * max(0, (q - .7) / .3)
            else: q = (ph - on) / (1 - on); w = st * (1 - on) / on; z = curve([(0, V(-st / 2)), (.12, V(-st / 2 - w * .03)), (.88, V(st / 2 + w * .03)), (1, V(st / 2))], q)[0]; y = k['lift'] * H * math.sin(math.pi * q) ** 1.3; t_ = 26 * math.sin(math.pi * min(1, q * 1.4)) if q < .7 else 0
            i = BA[l].start; v[i + 1] += y; v[i + 2] += z; v[i + 4] += t_
        if wild: v[BA['b']] += [0, k['bob'] * H * S(u + .05), 0]; v[BA['c']][1] += k['bend'] * S(u + .30); v[BA['hp']][1] -= k['bend'] * S(u + .30); v[BA['br']][1] += 2.5 * S(u + .55); v[BA['hd']][1] -= k['nod'] * S(u + .30); v[BA['t']][1] -= 24 + 10 * S(u + .2); v[BA['e']][[0, 2]] -= 24
        else: v[BA['b']] += [.012 * H * S(u), k['bob'] * H * math.cos(2 * TAU * (u - k['on'] / 2 + .25)), 0]; v[BA['c']] += [3 * S(u + .25), 0, k['bend'] * S(u + .25)]; v[BA['hp']] += [3 * S(u), 0, k['bend'] * S(u)]; v[BA['hd']][1] += k['nod'] * math.cos(2 * TAU * u); v[BA['t']][0] += 7 * S(u + .1); v[BA['t']][2] += 9 * S(u - .05)
    b.clip(name, n / 30, [(0, {}), (n / 60, {})], more=f); print('             made for %.2f m/s, %.2f m a round' % (speed, speed * n / 30))
