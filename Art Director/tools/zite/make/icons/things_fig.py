"""Things for the icons: figures (the starter's hero, posed, as a dark shape with light round him), faces, skulls, hearts, beasts' heads. See studio.py."""
from studio import *
from things_arms import *
from glb import Glb, up as up_
G_ = {}
def down(p): p = np.asarray(p, float); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)      # from the file's room to ours
def ours(g, clip):
    """a movement of our own hero ('z:swing_2h_a'), on the bones of the one the figures are cut from: they are the same"""
    z = G_.setdefault('z', Glb(os.path.join(ROOT, 'out', 'game', 'models', 'hero', 'hero_m.glb'))); F_ = z.clip(clip); bare = lambda n: (n or '').replace('mixamorig:', ''); at_ = {bare(q.get('name')): i for i, q in enumerate(z.nodes)}; o = np.repeat(np.array(g.rest()[0])[None], len(F_), 0)
    for i, q in enumerate(g.nodes):
        if bare(q.get('name')) in at_: o[:, i] = F_[:, at_[bare(q['name'])]]
    return o
def fig(clip, t, hold=None, left=None, helm='great', plate=True, cape=None, fists='RL', kh=1.12, col='#3a3f66', legs=1.0, robe=False, extra=()):
    """the hero in one moment of a movement: hold, left: lists of Parts (made standing on z, grip at the nought); helm: great, horned, hood, hat or None"""
    g = G_.setdefault('h', Glb('C:/dev/Baldr/library/models/figures/hero.glb')); a = G_.setdefault('a', Glb('C:/dev/Baldr/library/models/figures/armour.glb')); ix = {q.get('name'): i for i, q in enumerate(g.nodes)}; F_ = g.clip(clip) if ':' not in clip else ours(g, clip[2:]); G = F_[min(len(F_) - 1, int(round(t * 30)))]; Rst = g.rest()[0]; L = []
    names = ['body', 'armL', 'armR', 'face', 'trousers', 'shoes', 'tunic', 'fistR' if 'R' in fists else 'looseR', 'fistL' if 'L' in fists else 'looseL']
    if helm: names.remove('face')
    for i, q in enumerate(g.nodes):
        if q.get('name') not in names or 'mesh' not in q: continue
        for p, sk in zip(g.j['meshes'][q['mesh']]['primitives'], g.skins([q['name']])): f = g.acc(p['indices']).reshape(-1, 3).astype(int); s = Skin(down(g.skinned(G, sk)), f); s.paint(C(col)); L.append(Part(s, 'paint', .5))
    def on(parts, bone, M=None):
        D = G[ix['mixamorig:' + bone]] @ np.linalg.inv(Rst[ix['mixamorig:' + bone]]); o = []
        for q in flat(parts):
            s = copy(q.s); n = s.n if s.n is not None else s.normals(); n = up_(n); p = up_(s.p)
            if M is not None: p = p @ M[0].T + M[1]; n = n @ M[0].T
            s.p = down(np.c_[p, np.ones(len(p))] @ D[:3].T); s.n = down(n @ D[:3, :3].T); o.append(Part(s, q.mat, q.r))
        return o
    def grip_(right, turn_=0): y = unit(V(-.34, 0, .94)) if right else V(0, 0, 1.); x = V(-.94, 0, -.34) if right else V(1., 0, 0); x = unit(x - y * (y @ x)); return np.stack([x, y, np.cross(x, y)], 1), V(-.836 if right else .836, 1.386, -.008)
    if hold: L += on(hold, 'RightHand', grip_(True))
    if left: L += on(left, 'LeftHand', grip_(False))
    H = V(0, .0, 1.70)
    if helm: h = {'great': helm_great, 'horned': helm_horned}.get(helm); L += on([Part(at(q.s, H, (0, 0, 0), .46 * kh), q.mat, q.r) for q in flat(h())], 'Head') if h else on([HEADS[helm](H)], 'Head')
    if plate:
        for x, b in ((1, 'LeftArm'), (-1, 'RightArm')): L += on([met(at(turn([(.145, -.06), (.150, 0), (.12, .07), (.05, .115), (.001, .125)], 16), (.235 * x, .01, 1.475), (0, 38 * x, 0), 1.12), 'steel', .34), met(at(torus(.150, .018, n=22), (.235 * x, .01, 1.475), R(0, 38 * x, 0) @ R(90, 0, 0), 1.12), 'gold')], b)
        for x, b in ((1, 'LeftForeArm'), (-1, 'RightForeArm')): L += on([met(at(turn([(.050, 0), (.060, .02), (.072, .16), (.078, .18), (.06, .19)], 14), (.70 * x, .02, 1.417), (0, -90 * x, 0), 1.05), 'steel', .34)], b)
    if cape:      # a cloth from the shoulders, thrown by the wind: cape = (dx, dz) where its hem goes
        S2 = G[ix['mixamorig:Spine2']][:3, 3]; l, r = (down(G[ix['mixamorig:%sArm' % q]][:3, 3]) for q in ('Left', 'Right')); T = np.linspace(0, 1, 9); V_ = np.linspace(0, 1, 9); net = np.array([[lerp(l, r, u) + V(0, .10, .02) + (V(*cape) * v ** .9) * (1 + .12 * math.sin(u * 9)) + V((u - .5) * .55 * v, 0, .05 * math.sin(u * 14 + v * 4) * v) for v in V_] for u in T]); L.append(Part(cloth(net, 'red', .02), 'paint'))
    return [L, *extra]
def _hood(H): f = Field(H - .4, H + .45, .013); f.ell(H + V(0, .02, .01), (.150, .165, .175)); f.chain([H + V(0, .08, .12), H + V(0, .20, .13), H + V(0, .27, .02)], [.09, .06, .02], .06); f.limb(H + V(0, .02, -.12), H + V(0, .03, -.26), .15, .24, .06); f.ell(H + V(0, -.16, -.02), (.10, .13, .125), .02, cut=True); return blob(f, 900, 'violet', 1)
def _hat(H): s = turn([(.36, .06), (.37, .075), (.17, .12), (.14, .20), (.10, .36), (.05, .50), (.001, .60)], 20, 'violet'); s.p[:, 1] += ss(.2, .6, s.p[:, 2]) * .16; s.p[:, 0] += ss(.3, .6, s.p[:, 2]) * .08; return fuse([at(s, H), ball(H, (.115, .125, .15), 'skin')])
HEADS = {'hood': _hood, 'hat': _hat}
def held(fn, k=1.0, dz=0.0, rx=0): return [Part(at(q.s, (0, 0, dz), (0, 0, rx), k), q.mat, q.r) for q in flat(fn())]
@thing(view=(-62, 4), fin=False)
def fig_charge(): return fig('sprint', .20, left=[Part(at(q.s, (0, -.10, 0), (0, 0, 0), .8), q.mat, q.r) for q in flat(shield_kite())], hold=held(sword, .95), helm='horned', cape=(0, .75, -.25))
@thing(view=(-70, 2), fin=False)
def fig_run(): return fig('sprint', .12, helm='great', cape=(0, .7, -.3))
@thing(view=(-48, 4), fin=False)
def fig_leap(): return fig('overhead', .12, hold=held(greatsword, 1.05), helm='horned', cape=(0, .45, .35))
@thing(view=(-40, 4), fin=False)
def fig_leap2(): return fig('leap', .22, hold=held(greatsword, 1.05), helm='horned', cape=(0, .45, .35))
@thing(view=(-55, 4), fin=False)
def fig_kneel(): return fig('tend', 1.0, helm='great', cape=(0, .28, -.75))
@thing(view=(0, 4), fin=False)
def fig_stand(): return fig('ready', .5, hold=held(sword, .95), helm='horned', cape=(0, .15, -1.1))
@thing(view=(-20, 4), fin=False)
def fig_cast(): return fig('cast', .42, helm='hat', plate=False, fists='', cape=(0, .35, -1.0))
@thing(view=(-60, 4), fin=False)
def fig_mage_run(): return fig('sprint', .18, helm='hood', plate=False, fists='', cape=(0, .7, -.3))
@thing(view=(0, 4), fin=False)
def fig_mage(): return fig('idle', .5, helm='hood', plate=False, fists='', cape=(0, .1, -1.25))
@thing(view=(-30, 4), fin=False)
def fig_heavy(): return fig('heavy', .55, hold=held(greatsword, 1.05), helm='great', cape=(0, .5, -.6))
@thing(view=(-25, 4), fin=False)
def fig_guard(): return fig('guard', 1.0, left=[Part(at(q.s, (0, -.10, 0), (0, 0, 0), .95), q.mat, q.r) for q in flat(shield_kite())], hold=held(sword, .95), helm='great', cape=(0, .15, -1.1))
def eyeball(iris='amber', slit=0.0, pupil=.17, r=.5, c=(0, 0, 0), look=(0, 0), white='#fff2e0', size=.62):
    """a fine round eye looking to -y; slit: how wide a cat's pupil is (0: round), look: turned (x, z)"""
    s = ball((0, 0, 0), 1, white, 72, 54); s = at(s, (0, 0, 0), (90, 0, 0)); q = s.p; x, z = q[:, 0] - look[0], q[:, 2] - look[1]; d = np.hypot(x, z); f = q[:, 1] < 0; a = np.arctan2(z, x); I = C(iris); n = noise(a * 9 + 20, d * 3); k = np.where((f & (d < size))[:, None], mix(tone(I, .55, 1.1, -12), tone(I, 1.25, .95, 14), np.clip(ss(.9, -.9, z / size) * .75 + (n - .5) * .9 + .1, 0, 1)), s.c); k = np.where((f & (np.abs(d - size) < .05))[:, None], C('ink'), k); p_ = d < pupil * 1.25 if not slit else (np.abs(x) < slit * np.clip(1 - (z / (size * .86)) ** 2, 0, 1)) & (np.abs(z) < size * .86); s.c = np.where((f & p_)[:, None], C('#0c0418'), k); vein = ss(.70, 1.0, d) * ss(.62, .72, noise(a * 7, d * 4 + 3)) * f; dye(s, '#ff6a6a', vein * .6); s.p = s.p * r + np.asarray(c, float); s.n = None; return [gloss(s, .06)]
# ---------------------------------------------------------------- faces, bones, hearts
def head_field(vox=.0125, neck=True):
    f = Field((-.6, -.7, -.95), (.6, .65, .65), vox); f.ell((0, .05, .16), (.31, .39, .35)); f.ell((0, -.12, -.10), (.24, .25, .28), .08); f.ell((0, -.24, -.30), (.13, .12, .10), .08)
    f.limb((-.14, -.30, .10), (.14, -.30, .10), .055, .055, .05); f.chain([(0, -.33, .08), (0, -.41, -.02), (0, -.44, -.08)], [.035, .045, .058], .03); f.ell((0, -.35, -.205), (.085, .05, .022), .02); f.ell((0, -.34, -.245), (.075, .05, .026), .02)
    for x in (1, -1): f.ell((.125 * x, -.345, .012), (.080, .060, .050), .03, cut=True); f.ell((.125 * x, -.275, .010), (.060, .055, .045), .01); f.ell((.315 * x, .04, -.02), (.04, .08, .11), .03); f.ell((.17 * x, -.24, -.09), (.08, .08, .06), .05)
    if neck: f.limb((0, .10, -.2), (0, .14, -.9), .185, .21, .06); f.ell((0, .14, -.98), (.55, .28, .20), .12)
    return f
@thing(view=(-88, 2))
def head_side(): return [gloss(blob(head_field(), 4200, '#8a74d8', 1), .4)]
@thing(view=(-14, 2))
def head_front(): return [gloss(blob(head_field(), 4200, '#8a74d8', 1), .4)]
@thing(view=(-22, 3))
def head_iron(): f = head_field(neck=True); return [met(crisp(blob(f, 4600, 'steel', 1), 70), 'steel', .32), [glow(ball((.125 * x, -.318, .008), (.040, .022, .018), n=10, m=6), 'cyan', 0) for x in (1, -1)]]
def skull_(jaw=.0, tris=4600):
    f = Field((-.6, -.65, -.75), (.6, .6, .6), .0125); f.ell((0, .06, .14), (.36, .42, .36)); f.ell((0, -.16, -.10), (.25, .22, .22), .07); f.limb((-.20, -.26, .10), (.20, -.26, .10), .065, .065, .05); f.box((0, -.24, -.25), (.15, .10, .08), None, .05, .05)
    for x in (1, -1): f.ell((.215 * x, -.20, -.06), (.10, .12, .07), .05); f.ell((.140 * x, -.35, -.005), (.105, .16, .092), .015, R(0, 14 * x, 0), True); f.ell((.31 * x, -.08, -.17), (.11, .14, .09), .04, cut=True)
    f.limb((-.03, -.38, -.13), (0, -.36, -.055), .034, .02, .01, cut=True); f.limb((.03, -.38, -.13), (0, -.36, -.055), .034, .02, .01, cut=True); up = blob(f, tris, 'bone', 1); q = up.p; [dye(up, '#1c0a2c', ss(1.18, .92, np.sqrt(((q[:, 0] - x * .140) / .105) ** 2 + ((q[:, 2] + .005) / .092) ** 2)) * ss(-.19, -.25, q[:, 1])) for x in (1, -1)]; dye(up, '#1c0a2c', ss(.055, .035, np.abs(q[:, 0])) * ss(-.15, -.12, q[:, 2]) * ss(-.045, -.07, q[:, 2]) * ss(-.25, -.3, q[:, 1])); g = Field((-.5, -.6, -.9), (.5, .4, 0), .0125); z = -.10 - jaw; g.chain([(.27, .02, -.12), (.24, -.05, -.32 + z * .8), (.13, -.25, -.36 + z), (0, -.31, -.37 + z), (-.13, -.25, -.36 + z), (-.24, -.05, -.32 + z * .8), (-.27, .02, -.12)], [.055, .06, .07, .075, .07, .06, .055], .02); jw = blob(g, 1100, 'bone', 1); T = []
    for i in range(6): x = (i - 2.5) * .050; T.append(at(box((.044, .045, .085), .014, 'cream'), (x, -.330 + x * x * 1.5, -.335))); T.append(at(box((.042, .045, .075), .014, 'cream'), (x, -.330 + x * x * 1.5, -.30 + z)))
    return up, jw, T
@thing(view=(-18, 2))
def skull(): u, j, T = skull_(.02); return [gloss(u, .55), j, T, paint_(ball((0, .0, .0), (.22, .25, .2)), '#1a0a24')]
@thing(view=(-24, 0))
def skull_roar(): u, j, T = skull_(.17); return [gloss(u, .55), j, T, paint_(ball((0, .02, -.05), (.21, .24, .22)), '#1a0a24')]
@thing(view=(-16, 4))
def heart():
    f = Field((-.85, -.5, -.9), (.85, .5, .85), .016); [f.chain([(x * .33, 0, .30), (x * .27, 0, .02), (x * .13, 0, -.30), (0, 0, -.68)], [.345, .33, .22, .05], .03, .86, (0, 1, 0)) for x in (1, -1)]; f.limb((0, 0, .02), (0, 0, -.45), .26, .12, .10, .8, (0, 1, 0)); s = blob(f, 3000, 'red', 1); ramp(s, [(-.7, '#8a0a30'), (0, '#e01c34'), (.6, '#ff5a4a')]); return [gloss(s, .22)]
@thing(view=(-22, 6))
def heart_real():
    """a beating one, with its vessels"""
    f = Field((-.75, -.5, -.9), (.75, .5, .95), .015); f.ell((.08, 0, -.05), (.42, .33, .44), 0, R(0, -24, 0)); f.ell((-.20, .0, .16), (.30, .27, .28), .08); f.ell((.20, -.06, -.38), (.22, .20, .25), .12); f.chain([(0, .02, .25), (.03, .0, .56), (.24, .0, .74), (.44, .02, .60)], [.13, .115, .105, .095], .05); f.limb((-.22, .02, .3), (-.27, .02, .72), .09, .085, .05); f.limb((.05, .0, .60), (.02, .0, .85), .06, .055, .02); f.push(lambda X, Y, Z: .02 * (fbm(X * 7, Y * 7, Z * 7) - .5)); s = blob(f, 3800, 'red', 1); spots(s, '#8a0a30', 2, 5, .5); ramp_ = s; V_ = [pipe([(.05, -.31, .18), (.14, -.355, -.05), (.12, -.33, -.30), (.24, -.25, -.48)], [.028, .024, .02, .010], 6, 14, '#ff9a7a'), pipe([(.13, -.355, -.05), (.30, -.27, -.14), (.40, -.15, -.30)], [.02, .017, .008], 6, 10, '#ff9a7a'), pipe([(-.10, -.27, .12), (-.12, -.30, -.10), (-.03, -.31, -.26)], [.022, .018, .008], 6, 10, '#9a5ad8')]; return [gloss(s, .22), [gloss(v, .3) for v in V_]]
@thing(view=(-20, 6))
def eye_(): return eyeball('amber', .13, .40)
# ---------------------------------------------------------------- beasts' heads
@thing(view=(-38, 6))
def head_lion():
    f = Field((-.6, -.9, -.6), (.6, .5, .7), .014); f.ell((0, 0, .08), (.31, .32, .30)); f.limb((0, -.18, .04), (0, -.46, -.06), .19, .155, .08); f.ell((0, -.52, .02), (.105, .08, .07), .04); f.ell((.09, -.50, -.09), (.095, .10, .085), .03); f.ell((-.09, -.50, -.09), (.095, .10, .085), .03); f.ell((0, -.40, -.21), (.12, .16, .07), .05)
    for x in (1, -1): f.limb((.05 * x, -.33, .20), (.20 * x, -.22, .25), .05, .05, .04); f.ell((.27 * x, .06, .32), (.10, .05, .10), .04); f.ell((.135 * x, -.31, .135), (.05, .05, .038), .015, cut=True); f.ell((.18 * x, -.2, -.02), (.14, .16, .12), .06)
    s = blob(f, 3600, '#ffb04a', 1); q = s.p; dye(s, '#fff0c8', ss(-.36, -.46, q[:, 1]) * ss(.04, -.04, q[:, 2])); dye(s, '#b0402a', np.exp(-((q - V(0, -.60, .04)) ** 2).sum(1) / .006)); dye(s, '#6a2030', ((np.abs(q[:, 2] + .150 - np.abs(q[:, 0]) * .1) < .012) & (q[:, 1] < -.36)).astype(float)); ey = [eye((.128 * x, -.300, .135), .050, (x * .35, -1, .1), '#fff060', '#ffffff', .4, 2.0, .1, '#c8702a', .22) for x in (1, -1)]; M_ = []; g = rng(4)
    for i in range(54): t = i / 54 * TAU + g.uniform(-.1, .1); r = .30 + .10 * (i % 3) / 2; o = V(math.cos(t) * r * .95, -.06 + .10 * (i % 3), .06 + math.sin(t) * r); d = V(math.cos(t), .32, math.sin(t) + .30); d = unit(d); l = g.uniform(.30, .52); M_.append(lock([o, o + d * l * .5 + V(0, .03, 0), o + d * l + V(0, .02, .12)], [.075, .070, .008], [.035, .03, .006], (0, -1, 0), ('#ff5a1e', '#ff8a22', '#ffc23a')[i % 3], '#fff08a', 5))
    [glow(m, None, .55) for m in M_]; return [gloss(s, .5), ey, M_]
@thing(view=(-62, 4))
def head_stag():
    f = Field((-.5, -.9, -1.0), (.5, .6, .5), .014); f.ell((0, .02, .06), (.17, .22, .18)); f.limb((0, -.10, .03), (0, -.52, -.16), .145, .080, .06); f.ell((0, -.55, -.17), (.085, .075, .070), .03); f.chain([(0, .12, .0), (0, .28, -.35), (0, .30, -.95)], [.16, .20, .30], .08)
    for x in (1, -1): f.limb((.10 * x, -.16, .13), (.14 * x, -.04, .14), .04, .04, .03)
    s = blob(f, 3000, '#cfe0ff', 1); q = s.p; ramp(s, [(-.9, '#5a5ac8'), (-.3, '#a8b8ff'), (.2, '#f2f6ff')]); dye(s, '#3a3470', np.exp(-((q - V(0, -.62, -.15)) ** 2).sum(1) / .004)); ey = [eye((.125 * x, -.175, .085), .045, (x, -.7, .1), '#6ff0ff', '#ddffff', .4, 1, .1) for x in (1, -1)]; ears = [at(leaf(.30, .14, '#cfe0ff', .1, .4, 6, '#ffc0e8', .4, 0, .012), (.12 * x, .06, .14), R(0, 0, 90 * x + 20 * x) @ R(-25, 0, 0)) for x in (1, -1)]; A = []
    for x in (1, -1):
        b = [V(.08 * x, .03, .20), V(.22 * x, .16, .42), V(.36 * x, .20, .72), V(.30 * x, .08, 1.02), V(.24 * x, -.02, 1.14)]; A.append(pipe(b, [.045, .042, .034, .022, .006], 7, 18, '#8af4ff'))
        for i, d in ((1, V(.10 * x, -.28, .16)), (2, V(.06 * x, -.34, .16)), (2, V(.20 * x, .16, .18)), (3, V(.16 * x, -.10, .14))): A.append(horn([b[i], b[i] + d * .6 + V(0, 0, -.02), b[i] + d + V(0, 0, .08)], .030, 6, '#c8fbff', 8))
    [glow(a, None, .15) for a in A]; mane = [lock([V(x_, .20 + z * .05, -.05 - z * .8), V(x_ * 1.6, .36, -.22 - z * .8), V(x_ * 2, .44, -.42 - z * .8)], [.06, .06, .01], [.03, .03, .006], (0, 1, 0), '#8f9cf0', '#e8f0ff', 5) for z in np.linspace(0, .8, 9) for x_ in (-.07, .07)]; return [gloss(s, .5), ey, ears, A, mane]
@thing(view=(-58, 4))
def head_wyrm():
    f = Field((-.6, -1.1, -1.0), (.6, .8, .6), .015); f.ell((0, .02, .08), (.22, .27, .20)); f.limb((0, -.10, .06), (0, -.68, -.06), .17, .115, .07); f.ell((0, -.72, -.03), (.12, .10, .08), .03); f.limb((0, -.04, -.14), (0, -.60, -.27), .12, .070, .03); f.chain([(0, .16, .0), (0, .42, -.30), (0, .40, -.95)], [.18, .22, .27], .08)
    for x in (1, -1): f.limb((.09 * x, -.42, .13), (.17 * x, -.10, .21), .04, .055, .03); f.ell((.07 * x, -.77, .03), (.035, .04, .03), .02)
    s = blob(f, 3600, '#5a3ac0', 1); q = s.p; ramp(s, [(-.9, '#2a1a7a'), (-.2, '#6a3ae0'), (.3, '#c06aff')]); dye(s, '#3af0e0', ss(.05, -.05, q[:, 2] + .25 - q[:, 1] * .4) * .55); ey = [eye((.150 * x, -.24, .125), .058, (x, -.8, .1), '#7afff0', '#ddffff', .35, 3.0, .05, '#4a2aa8', .3) for x in (1, -1)]; H_ = [horn([V(.13 * x, .10, .18), V(.26 * x, .36, .36), V(.24 * x, .72, .40), V(.16 * x, .95, .56)], .075, 9, '#fff0c0', 18, ridges=8) for x in (1, -1)] + [horn([V(.20 * x, .06, .02), V(.34 * x, .28, .04), V(.38 * x, .46, .12)], .045, 7, '#ffe0a0', 9) for x in (1, -1)]
    T = [horn([V(.10 * x, y, -.06 + .02), V(.10 * x, y - .01, -.16)], .024, 5, 'cream', 4) for x in (1, -1) for y in (-.70, -.58, -.47, -.36)] + [horn([V(.075 * x, y, -.22), V(.075 * x, y - .01, -.13)], .02, 5, 'cream', 4) for x in (1, -1) for y in (-.60, -.50, -.40)]; Sp = [horn([V(0, y, z), V(0, y + .12, z + .16), V(0, y + .24, z + .20)], .05, 6, '#7afff0', 7, flat=.4) for y, z in ((.10, .26), (.27, .16), (.42, .0), (.53, -.20), (.58, -.42))]; [glow(k, None, .3) for k in Sp]; return [gloss(s, .4), ey, H_, T, Sp]
@thing(view=(-50, 4))
def head_wolf():
    f = Field((-.5, -.9, -.9), (.5, .6, .6), .014); f.ell((0, .02, .08), (.23, .25, .21)); f.limb((0, -.14, .03), (0, -.56, -.06), .135, .075, .07); f.ell((0, -.60, -.02), (.055, .05, .045), .02); f.limb((0, -.10, -.12), (0, -.48, -.21), .09, .05, .03); f.chain([(0, .10, -.05), (0, .24, -.40), (0, .22, -.85)], [.20, .27, .34], .08)
    s = blob(f, 3000, '#7a86c8', 1); q = s.p; ramp(s, [(-.8, '#3a3a8a'), (0, '#8a94d8'), (.3, '#c8d0ff')]); dye(s, '#1a1434', np.exp(-((q - V(0, -.65, .0)) ** 2).sum(1) / .003)); ey = [eye((.115 * x, -.235, .115), .042, (x * .6, -1, .1), '#ffe060', '#ffffff', .4, 2, .05, '#5a62b0', .3) for x in (1, -1)]; E_ = [horn([V(.13 * x, .04, .22), V(.17 * x, .06, .42), V(.19 * x, .04, .52)], .095, 6, '#7a86c8', 8, flat=.45) for x in (1, -1)]; T = [horn([V(.06 * x, y, -.09), V(.06 * x, y - .01, -.20)], .022, 5, 'cream', 4) for x in (1, -1) for y in (-.54, -.42, -.32)]; M_ = []; g = rng(2)
    for i in range(40): t = g.uniform(-1.9, 1.9); z = g.uniform(-.75, .1); o = V(math.sin(t) * .24, .12 + math.cos(t) * .16 * (1 if abs(t) < 1.57 else -1), z); M_.append(lock([o, o + V(math.sin(t) * .12, .14, -.08), o + V(math.sin(t) * .16, .24, -.26)], [.055, .05, .006], [.03, .025, .005], (0, .3, 1), ('#6470bc', '#8a94d8')[i % 2], '#dfe4ff', 5))
    return [gloss(s, .5), ey, E_, T, M_]
