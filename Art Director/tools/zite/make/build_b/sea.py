"""What every place by the sea is made of: hulls of lapped planks, clapboard walls, portholes, nets, masts and yards, gulls."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stones import *
from copperdig import pole, board, slat, bind, candle
def clap(w, d, z0, z1, col, row=.36, top=(1, 1), out=.055, shift=(0, 0), c=(0, 0), seed=0, a=.84):
    """walls of lapped boards round a body w by d from z0 to z1; top: its upper end against its lower; shift: how far that end stands aside"""
    n = max(2, int(round((z1 - z0) / row))); g = rng(seed); R_ = []; K = []; k = lambda t: ((w / 2) * (1 + (top[0] - 1) * t), (d / 2) * (1 + (top[1] - 1) * t), c[0] + shift[0] * t, c[1] + shift[1] * t); base = C(first(col))
    for i in range(n):
        q = tone(base, 1 + g.uniform(-.045, .045), 1, g.uniform(-3, 3))
        for t, o in ((i / n, out), ((i + 1) / n, 0)): x, y, cx, cy = k(t); x += o; y += o; R_.append([(cx - x, cy - y, z0 + (z1 - z0) * t), (cx + x, cy - y, z0 + (z1 - z0) * t), (cx + x, cy + y, z0 + (z1 - z0) * t), (cx - x, cy + y, z0 + (z1 - z0) * t)]); K.append(q)
    s = loft(np.array(R_), 'white', (True, True)); m = len(s.p); s.c[:] = base; j = np.minimum((np.clip((s.p[:, 2] - z0) / (z1 - z0), 0, .9999) * n).astype(int), n - 1); s.c = np.array([K[2 * i] for i in j]); s = outside(crisp(s, 25)); s.a[:] = a; return s
def edges(w, d, z0, z1, col='trim', t=.18, top=(1, 1), shift=(0, 0), c=(0, 0)):
    """white boards at the corners"""
    return fuse([bar((c[0] + sx * w / 2, c[1] + sy * d / 2, z0), (c[0] + shift[0] + sx * w / 2 * top[0], c[1] + shift[1] + sy * d / 2 * top[1], z1), t, t, col) for sx in (1, -1) for sy in (1, -1)])
def circle(r, n=10, z=0.0): a = -np.arange(n) / n * TAU + math.pi * 1.5; return np.stack([np.cos(a) * r, np.sin(a) * r + z], 1)
def port(r=.34, glass='warm', col='gold', bars=True, a=.2):
    """a round ship's window, its middle at the nought, on the wall y = 0"""
    q = shape(at(hoop(r + .06, .13, .14, 12, first(col), 1), (0, -.05, 0), (90, 0, 0))); q = gilt(q) if col == 'gold' else q; return fuse([pane(circle(r + .02), glass, -.075, a=a), q] + ([bar((-r, -.095, 0), (r, -.095, 0), .05, .05, 'trim'), bar((0, -.095, -r), (0, -.095, r), .05, .05, 'trim')] if bars else []))
def shape(s): return outside(crisp(s, 40))
def hullskin(L, b, keel, gun, rows=5, n=12, cols=('#26407e',), lap=.05, s0=-1.0, s1=1.0, pw=.72, inner=False, t0=0.0):
    """the planks of a hull, bow to -y: b, keel, gun: half its breadth, its lowest and highest line as functions of s (-1 stern .. 1 bow); cols: one a row, from the keel up"""
    S = np.linspace(s0, s1, n + 1); o = []
    for sg in (1, -1):
        for r in range(rows):
            P = []
            for j, t in enumerate((r / rows, (r + 1) / rows)):
                t = t0 + (1 - t0) * t; th = t * math.pi / 2
                for s in S: k, g_ = keel(s), gun(s); u = lap * (1 if j == 0 and not inner else 0) * min(1, b(s) * 3); P.append((sg * (b(s) * math.sin(th) ** pw + u), -s * L / 2, k + (g_ - k) * (1 - math.cos(th)) ** .9))
            m = n + 1; F = [f for i in range(n) for f in ((i, i + 1, m + i + 1), (i, m + i + 1, m + i))]; s_ = Skin(np.array(P), F); N = np.cross(s_.p[s_.f[:, 1]] - s_.p[s_.f[:, 0]], s_.p[s_.f[:, 2]] - s_.p[s_.f[:, 0]]); want = np.sign((N * [sg, 0, -.25]).sum(1)) * (-1 if inner else 1); s_.f[want < 0] = s_.f[want < 0][:, ::-1]; s_.n = None; s_.paint(C(cols[min(r, len(cols) - 1)])); o.append(crisp(s_, 30))
    return fuse(o)
def rail(L, b, gun, w=.16, t=.14, n=12, col='trim', k=1.0, dz=0.0, s0=-1.0, s1=1.0):
    S = np.linspace(s0, s1, n + 1); return fuse([sweep([(sg * b(s) * k, -s * L / 2, gun(s) + dz) for s in S], w, t, (0, 0, 1), col=col) for sg in (1, -1)])
def rowboat(L=5.0, W=1.94, H=.75, col='#26407e', band_='#fff6ea', inside='#d9a866', oars=True, seats=3):
    """an open boat, pointed at both ends, its keel at -.2"""
    b = lambda s: (1 - abs(s) ** 2.4) * W / 2 + .02; keel = lambda s: -.24 + .20 * abs(s) ** 3; gun = lambda s: H - .22 + .42 * abs(s) ** 3; L_ = [hullskin(L, b, keel, gun, 4, 10, (tone(C(col), .8), col, col, band_), .035), hullskin(L, lambda s: b(s) * .92, lambda s: keel(s) + .07, gun, 2, 10, (tone(C(inside), .85), inside), 0, inner=True), rail(L, b, gun, .13, .10, 10, 'gold' if 0 else band_)]
    L_ += [block((W * .74 * (1 - abs(2 * y / L) ** 2.4), .30, .07), (0, y, H * .28), inside) for y in np.linspace(-L * .25, L * .25, seats)] + [bar((0, sg * L / 2 * .99, keel(1) - .02), (0, sg * L / 2 * 1.0, gun(1) + .16), .09, .09, col, (1, 0, 0)) for sg in (1, -1)]
    if oars: L_ += [fuse([bar((sg * .55, -1.35, .58), (sg * .30, 1.35, .56), .05, .05, '#e8c080', (0, 0, 1)), block((.16, .62, .03), (sg * .27, 1.55, .54), '#ffcf3a')]) for sg in (1, -1)]
    return fuse(L_)
def gull(k=1.0, wings='#a9b8d8', sleepy=False, hat=False):
    """a stout gull, half a metre, standing on the nought, looking to -y"""
    w = '#fffaf2'; L = [shape(ball((0, .05, .30), (.17, .27, .17), w, 9, 6)), shape(ball((0, -.17, .50), (.125, .135, .125), w, 8, 6)), shape(at(turn([(.055, 0), (.035, .12), (0, .20)], 5, C('#ffb01e')), (0, -.28, .49), (84, 0, 0))), shape(at(turn([(.09, 0), (0, .26)], 5, C(wings), sq=(1, .4)), (0, .26, .32), (-104, 0, 0)))]
    for sg in (1, -1): L += [shape(ball((sg * .145, .09, .33), (.055, .23, .115), wings, 7, 5)), bar((sg * .065, .02, .16), (sg * .065, 0, 0), .03, .03, '#ff8a2a'), block((.10, .12, .02), (sg * .065, -.03, 0), '#ff8a2a'), ball((sg * .095, -.255, .535), (.022, .02, .024 if not sleepy else .008), 'ink', 5, 4)]
    if hat: L += [shape(turn([(.13, .60), (.15, .66), (.0, .69)], 8, C('#26407e'))), shape(at(turn([(.12, 0), (.13, .03), (0, .035)], 8, C('ink'), sq=(1, .6)), (0, -.27, .60))), gilt(ball((0, -.28, .645), .028, n=5, m=3))]
    return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def fishy(l=.8, col='#5fb8e8', belly='#fff0d8', col2='#ffcf3a', smile=True):
    """a fish, its middle at the nought, its head to -x, flat side to -y"""
    s = shape(ball((0, 0, 0), (l * .36, l * .13, l * .22), col, 11, 8)); dye(s, C(belly), ss(.02, -.08 * l, s.p[:, 2]) * 1.0); L = [s, crisp(slab([(l * .28, 0), (l * .52, l * .20), (l * .46, 0), (l * .52, -l * .20)], .05 * l, .005, C(col2)), 40), crisp(slab([(-l * .10, l * .18), (l * .06, l * .34), (l * .20, l * .10)], .05 * l, .005, C(col2)), 40)]
    for sg in (1, -1): L += [ball((-l * .22, sg * l * .105, l * .05), (l * .045, l * .03, l * .045), '#fffaf0', 7, 5), ball((-l * .235, sg * l * .128, l * .05), (l * .022, l * .014, l * .025), 'ink', 5, 4)]
    if smile: L += [sweep([(-l * .345 + .0, -l * .06, -l * .02), (-l * .30, -l * .095, -l * .065), (-l * .20, -l * .115, -l * .06)], l * .018, l * .018, (0, -1, 0), col='#3a3a6a')]
    return fuse(L)
def buoy_ring(r=.36, a='#ffffff', b='#ff5a3a'): s = at(hoop(r, .15, .13, 16, a, 1), (0, 0, 0), (90, 0, 0)); s = shape(s); t = np.arctan2(s.p[:, 2], s.p[:, 0]); s.c = np.where((np.abs(((t / (TAU / 4) + .5) % 1) - .5) < .16)[:, None], C(b), s.c); return s
def netting(P, n=8, m=6, col='#e8d8a8', w=.03, floats=(), y=0.0):
    """a net between P(u, v): cords slanting both ways, floats of glass at its lower edge"""
    L = []
    for sg in (1, -1):
        for i in range(-m, n + 1):
            pts = [(i / n + sg * 0 + (v if sg > 0 else 1 - v) * m / n * 1.0, v) for v in np.linspace(0, 1, 5)]; pts = [q for q in pts if -.001 <= q[0] <= 1.001]
            if len(pts) > 1: L.append(sweep([P(*q) for q in pts], w, w * .5, (0, -1, 0), col=col, ends=False))
    for i, (u, v, c) in enumerate(floats): b = ball(P(u, v), .11, c, 7, 5); b.a[:] = .45; L.append(b)
    return fuse(L)
def coil(r=.28, n=3, col='#e8cf9a'): return fuse([crisp(hoop(r - .02 * i, .10, .07, 10, tone(C(col), 1 - .05 * (i % 2)), 1, z=.05 + .07 * i), 40) for i in range(n)])
def barrel(h=.9, r=.34, col='#b0703c', iron='#5a6690', p=(0, 0, 0), lid=True): return at(fuse([shape(turn([(r * .80, 0), (r, h * .5), (r * .80, h), (0, h - .02)], 10, C(col)))] + [shape(turn([(np.interp(z, [0, .5, 1], [r * .80, r, r * .80]) + .005, z * h - .03), (np.interp(z, [0, .5, 1], [r * .80, r, r * .80]) + .03, z * h), (np.interp(z, [0, .5, 1], [r * .80, r, r * .80]) + .005, z * h + .04)], 10, C(iron))) for z in (.18, .80)]), p)
def crate(s=.7, seed=0, col='#c98a4e', p=(0, 0, 0), rz=0.0): return at(fuse([block((s, s, s), (0, 0, 0), tone(C(col), .86))] + [block((s + .05, s * .12, s * .16), (0, sy * s / 2, z), col) for sy in (1, -1) for z in (0, s * .84)] + [block((s * .12, s + .05, s * .16), (sx * s / 2, 0, z), col) for sx in (1, -1) for z in (0, s * .84)] + [block((s * .14, .05, s), (sx * s * .43, sy * s / 2, 0), col) for sx in (1, -1) for sy in (1, -1)]), p, (0, 0, rz))
def anchor(h=1.4, col='iron', c='#5a6690'):
    m = lambda s: metal(s, col); return fuse([m(shape(pipe([(0, 0, .1), (0, 0, h)], [.07, .055], 6, 2, c))), m(shape(at(hoop(.13, .05, .05, 9, c, 1), (0, 0, h + .12), (90, 0, 0)))), m(bar((-.34 * h * .7, 0, h * .82), (.34 * h * .7, 0, h * .82), .07, .07, c)), m(shape(pipe([(-.40 * h, 0, .36 * h), (-.26 * h, 0, .10 * h), (0, 0, 0), (.26 * h, 0, .10 * h), (.40 * h, 0, .36 * h)], [.03, .07, .085, .07, .03], 6, 8, c)))] + [m(crisp(at(slab([(-.12, 0), (.12, 0), (0, .24)], .07, .01, C(c)), (sg * .36 * h, 0, .26 * h), (0, sg * 20, 0)), 40)) for sg in (1, -1)])
def scallop(r=.3, col='#ffb0c0', c2='#fff0ea', n=7): a = np.linspace(-1.15, 1.15, n + 1); L = [crisp(slab([(0, 0), (math.sin(a[i]) * r, math.cos(a[i]) * r), (math.sin((a[i] + a[i + 1]) / 2) * r * 1.08, math.cos((a[i] + a[i + 1]) / 2) * r * 1.08), (math.sin(a[i + 1]) * r, math.cos(a[i + 1]) * r)], .06, .012, C((col, c2)[i % 2])), 40) for i in range(n)]; return fuse(L)
# ---------------------------------------------------------------- ships
def ship(L, W, H, deck, P, masts=3, furled=True, torn=False, light='#ffd06a', seed=0, figure=None, sails=None, lamps=None, rows=8, crest=None, cab=2.6, s1=1.0):
    """a ship, bow to -y, water at 0: P its colours dict(hull=(..rows from the keel up), rail, deck, cabin, mast, glass). Gives (solids, cloths). Deck flat at `deck`; the captain's cabin aft; torn: planks gone, a mast broken"""
    g = rng(seed); hl = L / 2; b = lambda s: W / 2 * (1 - max(0, s) ** 2.6) * (1 - .25 * max(0, -s) ** 3) + .05; gun = lambda s: deck + .9 + 1.2 * max(0, s) ** 3 + 2.4 * max(0, -s - .35); keel = lambda s: -2.4 + 1.7 * max(0, s) ** 4 + .5 * max(0, -s) ** 4; S, K = [], []; n = 16; hc = P['hull']
    S += [hullskin(L, b, keel, gun, rows, n, hc, .07, s1=s1), hullskin(L, lambda s: b(s) * .94, lambda s: deck - .25, gun, 1, n, (P['deck'],), 0, inner=True, pw=.12, t0=.35, s1=s1), rail(L, b, gun, .30, .20, n, P['rail'], .98, s1=s1), rail(L, lambda s: b(s) + .05, lambda s: deck + .05 + .9 * max(0, s) ** 3 + 1.5 * max(0, -s - .35) - .03, .16, .22, n, P['rail'], s1=s1)]
    q = np.linspace(-1, s1, n + 1); out = [(b(s) * .95, -s * hl) for s in q] + [(-b(s) * .95, -s * hl) for s in q[::-1]]; d = Skin(np.array([(0, 0, deck)] + [(x, y, deck) for x, y in out]), [(0, 1 + i, 1 + (i + 1) % len(out)) for i in range(len(out))]); d.f = d.f if d.normals()[0][2] > 0 else d.f[:, ::-1]; d.n = None; d.paint(C(P['deck'])); S.append(d); m = int(W / .5); fore = lambda x: max([q_ for q_ in np.linspace(-.9, s1 - .01, 120) if b(q_) * .84 > abs(x) + .04] or [-.9]); aft = lambda x: max([q_ for q_ in np.linspace(0, .9, 60) if b(-q_) * .84 > abs(x) + .04] or [0])
    S += [bar(((i - (m - 1) / 2) * .5, hl * aft((i - (m - 1) / 2) * .5), deck + .012), ((i - (m - 1) / 2) * .5, -hl * fore((i - (m - 1) / 2) * .5), deck + .012), .05, .02, tone(C(P['deck']), .78), (0, 0, 1)) for i in range(m)]
    zt = gun(-1); bw = b(-1); o = [(-bw, zt), (-bw * .96, deck - .4), (-bw * .72, keel(-1) + 1.2), (0, keel(-1)), (bw * .72, keel(-1) + 1.2), (bw * .96, deck - .4), (bw, zt), (bw * .5, zt + .35), (0, zt + .5), (-bw * .5, zt + .35)]; S += [at(crisp(slab(o, .22, .03, C(hc[-2])), 40), (0, hl + .02, 0), (0, 0, 180)), at(frame(o[7:] + o[:1], .24, .2, P['rail']) if 0 else fuse([]) if 0 else block((bw * 2.05, .3, .22), (0, 0, 0), P['rail']), (0, hl + .05, deck - .5))]
    cy, ch, cw = L * .36, cab, W * .74; S += [clap(cw, L * .20, deck, deck + ch, P['cabin'], .34, seed=seed), edges(cw, L * .20, deck, deck + ch, P['rail'], .2), block((W * .82, L * .225, .2), (0, 0, deck + ch), P['deck'])]; [setattr(s, 'p', s.p + [0, cy, 0]) for s in S[-3:]]
    fr = cy - L * .10; S += [at(door(1.0, 1.95, P.get('door', '#c8402e'), step=0, wide=.2, lamp=False, kind='flat', d=.12), (0, fr, deck))] + [at(port(.30, P['glass']), (sg * cw * .33, fr - .02, deck + 1.35)) for sg in (1, -1)] + [at(port(.32, P['glass']), (sg * cw / 2, cy + dy, deck + 1.4), (0, 0, sg * 90)) for sg in (1, -1) for dy in (-L * .05, L * .05)]
    nw = max(2, int(bw * 2 / 1.25)); S += [at(win(.78, 1.25, P['glass'], 'flat', bars=(1, 2), sill=False, col=P['rail']), ((i - (nw - 1) / 2) * bw * 1.7 / nw, hl + .13, deck + .15), (0, 0, 180)) for i in range(nw)]
    P2 = [(-W * .39, cy - L * .108, deck + ch + .2), (-W * .39, cy + L * .108, deck + ch + .2), (W * .39, cy + L * .108, deck + ch + .2), (W * .39, cy - L * .108, deck + ch + .2)]; S.append(balus(P2, .85, .62, col=P['rail'], rail=.18, r=.07)); S += [at(shape(at(hoop(.52, .10, .10, 12, P['mast'], 1), (0, 0, 0), (90, 0, 0))), (0, cy - L * .05, deck + ch + 1.05))] + [at(bar((-.70, 0, 0), (.70, 0, 0), .06, .06, P['mast']), (0, cy - L * .05, deck + ch + 1.05), (0, a, 0)) for a in (0, 60, 120)] + [block((.24, .3, 1.0), (0, cy - L * .05 + .18, deck + ch + .2), P['mast'])]
    lx, ly, lz = lamps or (W * .32, L * .46, deck + ch + 1.3)
    for sg in (1, -1): S += [bar((sg * lx, ly - .25, gun(-.95) - .2), (sg * lx, ly, lz + .35), .10, .10, P['mast']), lantern((sg * lx, ly, lz + .46), 1.5, 0, light)]
    for k, y in enumerate(np.linspace(L * .2, -L * .27, masts)):
        h = H * (.80, 1.0, .78)[k % 3]; hh = h * (.55 if torn and k == 0 else 1); S.append(shape(pipe([(0, y, deck - .1), (0, y, deck + (hh - deck) * .5), (0, y, hh)], [.034 * W + .16, .028 * W + .13, .09], 7, 3, P['mast'])))
        for j, t in enumerate((.44, .69, .89)):
            if t * h > hh - .2: continue
            ww = W * (1.2, .92, .60)[j]; z = t * h; tilt = 0 if not torn else g.uniform(-.10, .10) * ww; S.append(shape(pipe([(-ww / 2, y - .22, z - tilt), (0, y - .22, z), (ww / 2, y - .22, z + tilt)], [.06, .11, .06], 5, 2, P['mast'])))
            if furled:
                m = 9; pts = [(x, y - .30, z - .24 - .10 * math.sin(i / (m - 1) * math.pi * 4) ** 2 + tilt * 2 * x / ww) for i, x in enumerate(np.linspace(-ww * .46, ww * .46, m))]; S.append(shape(pipe(pts, [.10] + [.20 + .07 * (i % 2) for i in range(m - 2)] + [.10], 6, m, P['sail']))); S += [shape(at(hoop(.27, .05, .07, 7, P['rope'], 1), (x, y - .28, z - .22 + tilt * 2 * x / ww), (0, 90, 0))) for x in np.linspace(-ww * .3, ww * .3, 3)]
            elif j < 2:
                hg = h * (.235 if j == 0 else .185); u = np.linspace(0, 1, 7); v = np.linspace(0, 1, 6); rag = [g.uniform(.25, 1) * (.42 if i_ % 2 else 1) if torn else 1 for i_, _ in enumerate(u)]; net = np.array([[((uu - .5) * ww * .94 * (1 + .06 * vv), y - .30 - 1.3 * math.sin(math.pi * (vv * .85 + .05)) * (.45 + .55 * math.sin(math.pi * uu)) * (.6 if torn else 1), z - .12 - vv * hg * (1 if not torn else (1 - (1 - rag[i]) * (vv > .3) * vv)) + tilt * 2 * (uu - .5)) for vv in v] for i, uu in enumerate(u)])
                for i in range(6): s = cloth(net[i:i + 2], P['sail'] if i % 2 or 'sail2' not in P else P['sail2'], .03); w_ = np.array([[math.sin(math.pi * min(1, vv * (.95 if not torn else .5))) * .5 for vv in v]] * 2).ravel(); s.w = np.concatenate([w_, w_]); s.k[:] = .3 * k + .1 * j; K.append(s)
        if hh == h: p, c = flag(min(2.6, W * .33), .7, .5, seed + k, P.get('flag', P['rail']), 'gold', 7); K.append(at(c, (0, y, h - .3), (0, 0, 90)))
        s_ = -y / hl
        for sg in (1, -1): S += [rope([(sg * (b(s_ + e / hl) * .98 - .12), y - e, gun(s_ + e / hl) + .12), (sg * .12, y, hh * (.66 if hh == h else .9))], .035, n=2) for e in (-L * .05, 0, L * .05)] + [bar(*[(sg * ((b(s_ - o * .05 * 2) * .98 - .12) * (1 - t) + .12 * t), y + o * L * .05 * (1 - t), (gun(s_ - o * .05 * 2) + .12) * (1 - t) + hh * .66 * t) for o in (-1, 1)], .035, .035, P['rope']) for t in np.arange(.12, .72, .2)]
        if k == 1: S += [shape(at(turn([(.42, 0), (.62, .85), (.55, .85), (.40, .12), (0, .10)], 9, C(P['rail'])), (0, y, h * .72)))]
    if s1 >= 1: S += [shape(pipe([(0, -hl * .92, deck + 1.5), (0, -L * .62, deck + 4.0 * L / 26 + .4)], [.045 * W ** .6 + .08, .06], 6, 2, P['mast'])), rope([(0, -L * .61, deck + 4.0 * L / 26 + .3), (0, -L * .27, H * .78 * .9)], .035, n=2), rope([(0, -L * .57, deck + 3.2 * L / 26 + .4), (0, -L * .27, H * .78 * .62)], .035, n=2)]
    if figure is not None: S.append(at(figure, (0, -hl * .985, deck + .75)))
    return S, K
