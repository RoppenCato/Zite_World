"""Pictures of any .glb, laid together in one sheet, so that a model or a movement can be judged without a game.
  python look.py turn hero.glb out.png [wear=a,b] [drop=c] [clip=idle] [t=0]            the same moment from six sides
  python look.py time hero.glb walk out.png [n=8] [from=0 to=1.2] [views=side,front]    one movement in moments, a row for each side it is seen from
  python look.py clips hero.glb out.png [views=three]                                   every movement it has, five moments a row
  python look.py pieces folder out.png [cols=6] [post=1]                                many things, each filling its square; post=1 puts a grey man-high post beside them, lift=1 the ground under what is held in a hand
  python look.py one hero.glb out.png [clip=.. t=..] [view=three or yaw:pitch] [w=1600 h=1200] [high=.5 mid=1.65]     one large picture
For all: cell=360x420 (one picture's size), wear= and drop= (meshes by name; of a thing with shapes for near and far only the near is shown, wear=oak_1 shows another), over=armour.glb (clothes on the same bones; name them in wear=), dye=tunicA:8c3a3a,trousers:5a4a3c, high= (metres it holds), mid= (the height in its middle), night=0..1, air=1 (no ground), clear=1 with `one`: a see-through background, hold=R:sword.glb, hold=L:axe.glb (a weapon in the left hand), hold=arm:shield.glb, one word for each.
Views: front, side (its left), right, back, three (from before, aside), threeback, eye (as a camera behind a hero sees him), top, low; or yaw:pitch in degrees.
Godot does the drawing, out of sight and silent: $GODOT, or the first that is found among engine/, C:/dev/Baldr/engine, C:/dev/SG 3D/engine.
NOBODY CAN WATCH A MOVEMENT HERE. Eight moments from two sides, looked at in full size, show nearly all that is wrong with it; measure.py finds the rest."""
import json, math, os, subprocess, sys, tempfile
import numpy as np
import bl
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glb import Glb
VIEWS = {'front': (0, 4), 'side': (90, 4), 'right': (-90, 4), 'back': (180, 4), 'three': (-42, 8), 'threeback': (138, 12), 'eye': (180, 14), 'top': (0, 88), 'low': (-50, -2)}
def godot():
    root = 'C:/dev/Baldr'
    for p in (os.environ.get('GODOT', ''), *(d + '/Godot_v4.8-stable_win64_console.exe' for d in (root + '/engine', 'C:/dev/Baldr/engine', 'C:/dev/SG 3D/engine'))):
        if p and os.path.exists(p): return p
    sys.exit('No Godot found: set GODOT to the program (engines/ says where to get it).')
def take(jobs):
    """the jobs drawn; see look/look.gd"""
    f = tempfile.mktemp('.json'); json.dump(jobs, open(f, 'w')); seat = bl.place('look', 2)
    try: r = subprocess.run([godot(), '--path', HERE + '/look', '--audio-driver', 'Dummy', '--resolution', '64x64', '--position', '60000,60000', '--script', 'res://look.gd', '--', 'jobs=' + f], capture_output=True, text=True, timeout=600, creationflags=0x4000 | 0x08000000); os.remove(f)
    finally: bl.drop(seat)
    bad = [l for l in (r.stdout + r.stderr).split('\n') if 'ERROR' in l or 'cannot' in l]
    if bad: print('\n'.join(bad[:8]))
def font(n):
    try: return ImageFont.truetype('arial.ttf', n)
    except OSError: return ImageFont.load_default()
def lay(cells, cols, out, w, h):
    """cells: [(file, label)]"""
    rows = math.ceil(len(cells) / cols); im = Image.new('RGB', (cols * w + (cols - 1) * 2, rows * h + (rows - 1) * 2), (30, 30, 30)); d = ImageDraw.Draw(im); F = font(max(12, w // 22))
    for i, (f, t) in enumerate(cells):
        x, y = i % cols * (w + 2), i // cols * (h + 2)
        if os.path.exists(f): im.paste(Image.open(f).convert('RGB'), (x, y)); os.remove(f)
        d.text((x + 6, y + 4), t, (255, 255, 255), F, stroke_width=2, stroke_fill=(20, 20, 20))
    im.save(out, **({'quality': 88} if out.endswith('.jpg') else {})); print('SHEET', out, im.size)
def room(src, K, moments, wide):
    """how much a figure takes up over some moments: {high, mid}, or nothing for a thing without bones"""
    g = Glb(src)
    if not g.j.get('skins'): return {}
    only = K['wear'].split(',') if 'wear' in K else [q['name'] for q in g.nodes if 'mesh' in q and q.get('name') not in K.get('drop', '').split(',')]; S = g.skins(only, 23); lo, hi = np.full(3, 9e9), np.full(3, -9e9); M = {}
    for c, t in moments:
        if c and c not in M: M[c] = g.clip(c)
        G = M[c][min(len(M[c]) - 1, int(round(t * 30)))] if c else g.rest()[0]
        for q in S: p = g.skinned(G, q); lo = np.minimum(lo, p.min(0)); hi = np.maximum(hi, p.max(0))
    r = max(np.abs(lo[[0, 2]]).max(), np.abs(hi[[0, 2]]).max()); lo[1] = min(lo[1], 0); return {'high': float(max((hi[1] - lo[1]) * 1.12, 2 * r * 1.06 / wide)), 'mid': float((hi[1] + lo[1]) / 2)}
def view(v): return VIEWS[v] if v in VIEWS else tuple(float(q) for q in v.split(':'))
def main(a):
    A = [q for q in a if '=' not in q]; K = {}; hold = {}
    for q in a:
        if '=' not in q: continue
        k, v = q.split('=', 1)
        if k == 'hold': s, f = v.split(':', 1); f = f.split('@'); hold[s] = [os.path.abspath(f[0]).replace('\\', '/')] + ([float(z) for z in f[1].split(',')] if len(f) > 1 else [])
        else: K[k] = v
    if len(A) < 3: sys.exit(__doc__)
    mode, src = A[0], os.path.abspath(A[1]).replace('\\', '/'); out = os.path.abspath(A[-1]); w, h = (int(q) for q in K.get('cell', '360x420').split('x')); tmp = tempfile.mkdtemp().replace('\\', '/'); cells = []
    base = {k: float(K[k]) for k in ('high', 'mid', 'side', 'fov') if k in K}
    job = lambda f, shots: {'glb': f, 'w': w, 'h': h, 'wear': K['wear'].split(',') if 'wear' in K else [], 'drop': K['drop'].split(',') if 'drop' in K else [], 'over': os.path.abspath(K['over']).replace('\\', '/') if 'over' in K else '', 'dye': dict(q.split(':') for q in K['dye'].split(',')) if 'dye' in K else {}, 'far': K['far'].split(',') if 'far' in K else [], 'hold': hold, 'night': float(K.get('night', 0)), 'clear': K.get('clear') == '1', 'air': K.get('air') == '1', **{k: float(K[k]) for k in ('sun', 'ambient') if k in K}, 'post': K.get('post') == '1', 'lift': K.get('lift') == '1', 'shots': shots}
    def shot(v, clip='', t=0.0, label='', **k): f = '%s/%03d.png' % (tmp, len(cells)); cells.append((f, label)); y, p = view(v); return {'file': f, 'clip': clip, 't': t, 'yaw': y, 'pitch': p, 'root': 'mid' in base, **base, **k}
    if mode == 'turn': base = {**room(src, K, [(K.get('clip', ''), float(K.get('t', 0)))], w / h), **base}; take([job(src, [shot(v, K.get('clip', ''), float(K.get('t', 0)), v) for v in K.get('views', 'front,three,side,threeback,back,eye').split(',')])]); lay(cells, int(K.get('cols', 3)), out, w, h)
    elif mode in ('time', 'clips'):
        g = Glb(src); secs = {q['name']: max(g.j['accessors'][s['input']]['max'][0] for s in q['samplers']) for q in g.j['animations']}; names = [A[2]] if mode == 'time' else (K['only'].split(',') if 'only' in K else sorted(secs)); n = int(K.get('n', 8 if mode == 'time' else 5)); S = []
        for c in names:
            if c not in secs: sys.exit('no movement %s; it has: %s' % (c, ' '.join(sorted(secs))))
            t0, t1 = float(K.get('from', 0)), float(K.get('to', secs[c])); own = base; base = {**room(src, K, [(c, t0 + (t1 - t0) * i / 7) for i in range(8)], w / h), **base}
            for v in K.get('views', 'side,three' if mode == 'time' else 'three').split(','):
                for i in range(n): t = t0 + (t1 - t0) * i / max(1, n - 1); S.append(shot(v, c, t, '%s %.2f' % (c, t), root=True))
            base = own
        take([job(src, S)]); lay(cells, n, out, w, h)
    elif mode == 'pieces':
        fs = sorted(os.path.join(src, f).replace('\\', '/') for f in os.listdir(src) if f.endswith('.glb')) if os.path.isdir(src) else [os.path.abspath(f).replace('\\', '/') for f in A[1:-1]]
        take([job(f, [shot(K.get('view', 'three'), K.get('clip', ''), 0.0, os.path.basename(f)[:-4])]) for f in fs]); lay(cells, int(K.get('cols', 6)), out, w, h)
    elif mode == 'one': w, h = int(K.get('w', 1600)), int(K.get('h', 1200)); base = {**room(src, K, [(K.get('clip', ''), float(K.get('t', 0)))], w / h), **base}; take([job(src, [shot(K.get('view', 'three'), K.get('clip', ''), float(K.get('t', 0)))])]); (os.replace(cells[0][0], out) if K.get('clear') == '1' else lay(cells, 1, out, w, h))
    else: sys.exit(__doc__)
    try: os.rmdir(tmp)
    except OSError: pass
if __name__ == '__main__': main(sys.argv[1:])
