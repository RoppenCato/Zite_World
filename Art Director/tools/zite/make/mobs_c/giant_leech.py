"""giant_leech: a wet violet worm with a round mouth of teeth that opens like a flower. Goes like an inchworm. The boot of the last one is still on its tail."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = args()[0]; N = 9; L = 2.0; l = L / N; B = ['b%d' % i for i in range(N)]
r = Rig({b: ((B[i - 1] if i else None), (0, 1.0 - l * i, 0), (0, 1.0 - l * (i + 1), 0), .2) for i, b in enumerate(B)})
F_ = V(0, -1.0, 0); K = 6; LP = ['lip%d' % i for i in range(K)]; A_ = [TAU * (i + .5) / K for i in range(K)]
for i, a in enumerate(A_): d = V(math.cos(a), 0, math.sin(a)); r.bone(LP[i], B[-1], F_ + V(0, .10, 0) + d * .17, F_ + V(0, -.12, 0) + d * .30, .05)
r.bone('eyeL', B[-1], F_ + V(.13, .20, .22), F_ + V(.17, .17, .42), .05); r.bone('eyeR', B[-1], F_ + V(-.13, .20, .22), F_ + V(-.17, .17, .42), .05); r.bone('boot', 'b0', (0, .92, 0), (0, 1.2, 0), .1)
# the body: rings, fat in the middle, flat below
prof = [(0, .125), (.06, .13), (.14, .155), (.28, .235), (.45, .30), (.60, .315), (.74, .27), (.84, .215), (.91, .205), (.96, .245), (1.0, .29)]; seg = 46
rr = np.interp(np.linspace(0, 1, seg + 1), *zip(*prof)); ring = 15
body = tube([(0, .97, 0), (0, .3, 0), (0, -.4, 0), F_], rr, 18, seg, '#6a35b4', lambda t, a: .085 * (abs(math.sin(t * ring * math.pi)) ** .6 - .6) * (1 if t < .93 else 0) + .02 * np.cos(a * 2), (True, None), flat=.96)
q = body.p; t = (.97 - q[:, 1]) / 1.97; rad = np.hypot(q[:, 0], q[:, 2]); up = q[:, 2] / np.maximum(rad, .01); side = np.abs(q[:, 0]) / np.maximum(rad, .01); cr = np.abs(np.sin(t * ring * math.pi))
dye(body, '#3b2080', ss(.45, .05, cr) * .9); dye(body, '#ff86b8', ss(-.25, -.75, up) * .85); dye(body, '#2f1a72', ss(.55, .9, up) * .55); dye(body, '#8f5be0', ss(.6, 1, cr) * ss(.1, .7, up) * .5)
dye(body, '#ff9ac8', ss(.94, 1.0, t) * .8)
sp = []; g = rng(3)      # a row of lights along each side, and wet glints
for x in (1, -1):
    for i in range(3, 12):
        tt = (i + .5) / ring; R_ = np.interp(tt, *zip(*prof)); a = math.radians(14 + 6 * math.sin(i * 1.7)); k = .55 + .45 * math.sin(math.pi * (tt - .1) / .8); d = V(math.cos(a) * x, 0, math.sin(a)); sp.append(at(ball((0, 0, 0), (.036 * k, .058 * k, .015), 'lime', 8, 5), V(0, .97 - 1.97 * tt, 0) + d * R_ * 1.035, aim(d, (0, -1, 0))))
lamps = glow(fuse(sp), None, .18); gl = []
for i, (tt, a, k) in enumerate(((.24, 62, .7), (.31, 60, 1), (.44, 58, 1.2), (.51, 62, 1.0), (.57, 55, .7), (.71, 60, .9), (.31, 128, .5), (.51, 126, .6), (.64, 124, .5))): R_ = np.interp(tt, *zip(*prof)); a = math.radians(a); d = V(math.cos(a), 0, math.sin(a)); gl.append(at(ball((0, 0, 0), (.052 * k, .026 * k, .010), '#f3e4ff', 7, 4), V(0, .97 - 1.97 * tt, 0) + d * R_ * 1.03, aim(d, (0, -1, 0))))
wet = glow(fuse(gl), None, .55)
# the mouth: six lips round a funnel, three rings of teeth
def lipring(rs, col, n=36): return loft(np.array([[(math.cos(a) * R_ * (1 + .05 * math.cos(a * K)), y, math.sin(a) * R_ * (1 + .05 * math.cos(a * K))) for a in np.arange(n) / n * TAU] for R_, y in rs])[:, ::-1], col, (False, False))
lip = lipring([(.285, -.985), (.335, -1.02), (.352, -1.075), (.325, -1.12), (.270, -1.125), (.235, -1.09), (.205, -1.03), (.165, -.96), (.11, -.88), (.02, -.80)], '#ff7fb4'); lip.f = lip.f if (lip.normals() * (lip.p - V(0, -1.05, 0)))[:36].sum() > 0 else lip.f[:, ::-1]; lip.n = None; R0 = np.hypot(lip.p[:, 0], lip.p[:, 2]); inn = ((R0 < .24) & (lip.p[:, 1] > -1.10)).astype(float); dye(lip, '#a02468', inn); dye(lip, '#4b1450', ss(.17, .06, R0)); dye(lip, '#6a35b4', ss(-1.06, -.99, lip.p[:, 1]) * (1 - inn))
th = []
for n, R1, R2, y0, y1, w in ((12, .262, .185, -1.10, -1.16, .031), (10, .200, .125, -1.02, -1.09, .027), (7, .135, .07, -.93, -1.0, .022)):
    for i in range(n): a = TAU * (i + (.5 if n == 10 else 0)) / n; d = V(math.cos(a), 0, math.sin(a)); k = 1.25 if i % 3 == 0 and n == 12 else 1.0; th.append((horn([d * R1 + V(0, y0, 0), d * (R1 * .6 + R2 * .4) + V(0, (y0 + y1) / 2 - .03 * k, 0), d * lerp(R1, R2, k) + V(0, y1 - .01, 0)], w * k, 5, '#fff3d0', 3), a, n))
# weights: along the body; the lips by their angle
def lipw(s, much=1.0):
    a = np.arctan2(s.p[:, 2], s.p[:, 0]); k = ss(-.90, -1.02, s.p[:, 1]) * much; W = np.zeros((len(r.order), len(s.p))); z = np.array([np.maximum(0, np.cos((a - q))) ** 5 for q in A_]); z /= z.sum(0)
    for i, b in enumerate(LP): W[r.ix(b)] = z[i] * k
    W[r.ix(B[-1])] += 1 - k; return W
P0 = [(0, 1.0 - l * i, 0) for i in range(N)]
bw = chainw(r, B, body); lw = lipw(body); k = ss(.93, .99, t); bw = bw * (1 - k) + lw * k
eyes = []; stalk = []
for x, b, R_ in ((1, 'eyeL', .098), (-1, 'eyeR', .080)):
    o = r.head[b]; e = r.tip[b]; stalk.append((pipe([o - (e - o) * .3, lerp(o, e, .5), e], [.075, .055, .07], 9, 5, '#6a35b4'), b)); eyes.append((fuse([eye(e + V(.0, -.02, .03), R_, (x * .20, -1, .12), 'lime', '#fff4c8', .40, 1.0, .45, '#7a44c8', .34 if x > 0 else .16), ball(e + V(0, .006, .03), R_ * .97, '#6a35b4', 10, 7)]), b))
# the boot, a tag of weed on the back
f = Field((-.2, .80, -.30), (.2, 1.42, .34), .012); f.limb((0, .90, 0), (0, 1.12, -.01), .150, .125, .02); f.limb((0, 1.13, -.02), (0, 1.17, .16), .118, .100, .05); f.ell((0, 1.16, .22), (.092, .10, .085), .05); f.push(lambda X, Y, Z: .010 * np.sin(Y * 60) * ss(1.1, 1.0, Y)); boot = blob(f, 420, 'orange', 1); q = boot.p; dye(boot, '#a8452e', ss(1.02, 1.2, q[:, 1]) * .5); sole = at(slab([(.10 * w * math.cos(a), .20 * math.sin(a)) for a in np.arange(16) / 16 * TAU for w in [1 - .16 * math.exp(-((math.sin(a) + .25) / .3) ** 2)]], .06, .014, '#5a2f6a'), (0, 1.262, .09), (0, 0, 0)); cuff = at(turn([(.140, -.03), (.172, -.02), (.172, .03), (.140, .04)], 14, 'cream'), (0, .93, 0), (90, 0, 0)); buck = at(metal(box((.09, .03, .075), .01), 'gold'), (0, 1.07, .118), (-90, 0, 0)); strap = at(turn([(.128, -.022), (.142, -.018), (.142, .018), (.128, .022)], 14, 'darkleather'), (0, 1.07, 0), (90, 0, 0))
def on_back(tt, a): R_ = np.interp(tt, *zip(*prof)); d = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); return V(0, .97 - 1.97 * tt, 0) + d * R_ * 1.02, d
lv = []
for tt, a, s_, y in ((.40, 82, .13, 20), (.47, 100, .10, 160), (.36, 108, .085, 90)): o, d = on_back(tt, a); c = turn([(.0, .0), (s_ * .7, -.004), (s_, .008), (s_ * .96, .02), (0, .016)], 9, 'leaf2'); dye(c, 'leaf', ss(.4, 1, np.hypot(c.p[:, 0], c.p[:, 1]) / s_) * .7); lv.append((at(c, o + d * .008, aim(d, (math.cos(y), -1, 0))), chainw))
o, d = on_back(.43, 90); fl = at(petals(6, .085, .055, 'white', 35, 'yellow', 'pink', .30, 1, .1, 2), o + d * .02, aim(d))
parts = [(body, bw), (lamps, chainw(r, B, lamps)), (wet, chainw(r, B, wet)), (lip, lipw(lip)), *[(h, LP[int(a / TAU * K) % K]) if n == 12 else (h, B[-1]) for h, a, n in th], *stalk, *eyes, (boot, 'boot'), (sole, 'boot'), (cuff, 'boot'), (buck, 'boot'), (strap, 'boot'), *[(k_, chainw(r, B, k_)) for k_, _ in lv], (fl, chainw(r, B, fl))]
r.one(parts, reach=.16)
# ---- movements: every bone's pitch in the world (up +), degrees; the lowest corner lies on the ground
REST = np.array([0, 0, 0, 0, 6, 30, 52, 30, 4.])
def lay(p, up, yaw=None, roll=None, open_=0.0, puls=0.0):
    yaw = np.zeros(N) if yaw is None else np.broadcast_to(yaw, (N,)); roll = np.zeros(N) if roll is None else np.broadcast_to(roll, (N,)); turns(p, B, [rz(yaw[i]) @ rx(-up[i]) @ ry(roll[i]) for i in range(N)])
    for i, b in enumerate(LP): a = A_[i]; p.turn(b, np.cross(V(0, -1, 0), V(math.cos(a), 0, math.sin(a))), open_ + puls * math.sin(i * 2.1))
def chord(up): return sum(l * math.cos(math.radians(q)) for q in up)
def eyes_(p, u, k=1.0, back=0.0): p.rot('eyeL', 7 * S_(u) * k - back, 0, 9 * S_(u, .2) * k); p.rot('eyeR', 7 * S_(u, .4) * k - back, 0, -9 * S_(u, .55) * k)
def idle(u, p): w = np.array([0, 0, 0, 1, 2, 4, 5, -3, -8]) * S_(u); lay(p, REST + w + np.array([0, 0, 3, 4, 2, 0, 0, 0, 0]) * S_(u, .3), np.array([0, 0, 0, 2, 5, 9, 14, 18, 20]) * S_(u, .15) * .9, None, 5 + 7 * S_(u * 2), 4 * S_(u * 3)); eyes_(p, u * 2); p.rot('boot', 0, 9 * S_(u * 2, .3), 0)
ARCH = np.array([64, 58, 26, -8, -46, -40, 14, 34, 12.]); FLAT = np.array([0, 0, 0, 0, 0, 8, 34, 30, 6.])
def inch(name, secs, k=1.0, low=0.0):
    arch = FLAT + (ARCH - FLAT) * k; v = chord(FLAT) - chord(arch)
    def f(u, p):
        a = key(u, (0, 1), (.5, 0), (1, 1)); up = FLAT + (arch - FLAT) * a; c = chord(up); cA, cF = chord(arch), chord(FLAT); rear = v * u if u < .5 else .5 * v - cF + v * (u - .5) + c; lay(p, up + np.array([0, 0, 0, 0, 0, 0, 8, 4, -6]) * S_(u, .1) * low, np.array([0, 0, 0, 0, 0, 2, 5, 7, 8]) * S_(u, .1), None, 4 + 10 * a); p.move('b0', 0, rear - .5 * v + (cF - 2.0) * .5 + .1, 0); eyes_(p, u, 1.3); p.rot('boot', 0, 0, 0); p.rot('boot', 18 * a)
    r.clip(name, secs, f); r.ground(name); print('    %s: %.2f m/s' % (name, v / secs))
r.clip('idle', 3.2, idle); r.ground('idle'); inch('walk', 1.2, .8); inch('run', .57, 1.0, 1.0)
WIND = np.array([0, 0, 10, 30, 62, 88, 80, 30, -30.]); LUNGE = np.array([0, 4, 14, 20, 16, 10, 6, 2, -4.]); 
def attack(u, p): up = key(u, (0, REST), (.28, WIND), (.36, WIND), (.47, LUNGE), (.60, LUNGE), (1, REST)); o = key(u, (0, 5), (.30, 44), (.44, 52), (.48, -16), (.6, -10), (1, 5)); lay(p, up, None, None, o); p.move('b0', 0, key(u, (0, 0), (.30, .12), (.47, -.42), (.62, -.40), (1, 0)), 0); eyes_(p, u * 3, .8, -30 * bump(u, .1, .3, .47) + 20 * bump(u, .4, .5, .8))
r.clip('attack', 1.0, attack, False); r.ground('attack')
HIGH = np.array([0, 20, 50, 74, 86, 84, 70, 50, 20.]); SLAM = np.array([0, 8, 24, 20, -4, -22, -28, -12, -2.])
def attack2(u, p): up = key(u, (0, REST), (.34, HIGH), (.44, HIGH + 4), (.54, SLAM), (.68, SLAM * .5), (1, REST)); y = key(u, (0, 0), (.36, -34), (.54, 12), (1, 0)); lay(p, up, y * np.linspace(0, 1, N) ** 1.0, None, key(u, (0, 5), (.4, 30), (.54, 40), (.7, 14), (1, 5))); p.move('b0', 0, key(u, (0, 0), (.4, .10), (.54, -.10), (1, 0)), 0); eyes_(p, u * 3, .8, 24 * bump(u, .5, .58, .9))
r.clip('attack2', 1.27, attack2, False); r.ground('attack2')
def cast(u, p): up = key(u, (0, REST), (.35, WIND * 1.05), (.5, WIND * 1.1), (.60, REST * .8 - 4), (1, REST)); lay(p, up, None, None, key(u, (0, 5), (.35, -14), (.5, -14), (.58, 46), (.75, 30), (1, 5)), 5 * S_(u * 5) * bump(u, .05, .4, .6)); p.move('b0', 0, .10 * bump(u, .1, .5, .6), 0); eyes_(p, u * 4, 1)
r.clip('cast', 1.2, cast, False); r.ground('cast')
# latch: gathers, springs, hangs on (at a man's belly) and drinks in five draughts, lets go
GATH = np.array([50, 44, 10, -30, -44, 0, 46, 40, 10.]); FLY = np.array([14, 18, 22, 26, 26, 22, 16, 8, 0.]); HANG = np.array([20, 40, 62, 66, 52, 34, 20, 8, 0.])
T1, T2 = .20, .86
def latch(u, p):
    up = key(u, (0, REST), (.09, GATH), (.13, GATH), (T1, FLY), (.27, HANG), (T2, HANG), (.93, FLAT), (1, REST)); k = bump(u, .24, .32, T2 + .02); d = (u - T1) * 9; w = np.array([0, 3, 8, 13, 10, -4, -12, -8, 0]) * S_(d) * k; wy = np.array([1, .8, .5, .3, .1, 0, 0, 0, 0]) * 16 * S_(d * .5) * k
    lay(p, up + w, wy, None, key(u, (0, 5), (.12, 30), (T1 - .02, 58), (T1 + .01, 26), (T2, 26), (.90, 50), (1, 5)) + 8 * S_(d) * k); p.move('b0', 0, key(u, (0, 0), (.12, .12), (T1, -.75), (.27, -.55), (T2, -.55), (.95, 0), (1, 0)), key(u, (0, 0), (.13, 0), (T1 - .02, .34), (.26, .02), (1, 0))); eyes_(p, u * 6, .6, 34 * k); p.rot('boot', 0, 30 * S_(d, .1) * k)
r.clip('latch', 3.0, latch, False); r.ground('latch', only=lambda u: u < .14 or u > .25)
def hit(u, p): g = key(u, (0, 0), (.22, 1), (.5, .45), (1, 0)); lay(p, REST + np.array([20, 24, 0, -20, -10, 34, 40, 24, -20]) * g, np.array([0, 0, 2, 5, 9, 14, 20, 26, 30]) * g, None, 5 + 34 * g); p.move('b0', 0, .10 * g, 0); eyes_(p, u, 0, -50 * g)
r.clip('hit', .5, hit, False); r.ground('hit')
def death(u, p):
    up = key(u, (0, REST), (.22, HIGH + 12), (.34, HIGH), (.58, np.array([0, 2, 5, 6, 4, 0, -3, -4, -4.])), (.68, np.array([0, 5, 9, 8, 6, 4, 2, 2, 4.])), (.80, np.zeros(N)), (1, np.zeros(N))); w = key(u, (0, 0), (.12, 18), (.24, -16), (.34, 8), (.5, 0), (1, 0)); ro = key(u, (0, 0), (.36, 0), (.62, 78), (.72, 104), (.80, 97), (1, 100)); cy = key(u, (0, 0), (.45, 0), (.85, 1), (1, 1)) * np.array([-26, -14, 0, 12, 22, 28, 24, 14, 4.])
    lay(p, up, w * np.linspace(0, 1, N) + cy, ro * np.ones(N), key(u, (0, 5), (.25, 50), (.5, 24), (.7, 36), (1, 26))); eyes_(p, u * 2, .5 * (1 - u), 40 * ss(.4, .7, u)); p.rot('eyeL', 0, 0, 34 * ss(.45, .7, u)); p.rot('eyeR', 0, 0, 50 * ss(.45, .75, u))
r.clip('death', 1.8, death, False); r.ground('death')
def drink(u, p):
    """what the game keeps while it hangs on him: the mouth on his belly, four draughts a round, the tail beating"""
    d = u * 4; up = HANG * .72 + np.array([0, 2, 6, 10, 8, -3, -10, -7, 0]) * S_(d); wy = np.array([1, .8, .5, .3, .1, 0, 0, 0, 0]) * 16 * S_(d * .5); lay(p, up, wy, None, 26 + 8 * S_(d)); eyes_(p, u * 2, .6, 34); p.rot('boot', 0, 30 * S_(d, .1)); p.move('b0', 0, 0, 0)
    p.move('b0', *(V(0, -.20 - .05 * S_(d, .1), .47) - mouth_(p)))      # the game holds it .35 m before him and .55 m up: so the mouth is at his belly
def mouth_(p): G_, P_ = p.solve(); return P_[B[-1]] + G_[B[-1]] @ (V(0, -1.05, 0) - r.head[B[-1]])
r.clips['spring'] = r.clips['latch']; retime(r, 'spring', [(0, 0), (.62, .13), (1, .17)], 1.0, 'windup'); del r.clips['spring']; at45(r, 'attack', .47); at45(r, 'attack2', .54); r.clip('latch', 2.67, drink); print('    windup and latch: the game holds the first and goes round the second')
r.marks['mouth'] = (B[-1], (0, -1.05, 0)); q_ = [r.posed('latch', k)[:, 2].min() for k in (0, 20, 40, 60)]; print('    in latch its lowest is at', np.round(q_, 2), '(the ground: -.55)'); whole(r); r.save(OUT)
