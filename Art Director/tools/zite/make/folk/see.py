"""Line-ups and faces of the folk, Godot started once.   python tools/zite/make/folk/see.py out.png id,id,.. [dir=work/folk/try] [views="0:4 180:4"] [clip=idle] [t=0] [cell=200x300] [high=0] [mid=0] [side=0] [cols=16] [dye=#hex | id:hex,id:hex] [black=1: only the outlines]
high and mid: how much of him is seen (metres) and round what height; nought: the whole of him. rows: one for each view (cols wraps)."""
import sys, os, tempfile
ROOT = 'C:/dev/Zite World/Art Director'; sys.path.insert(0, ROOT + '/tools/zite'); import look
A = [q for q in sys.argv[1:] if '=' not in q]; K = dict(q.split('=', 1) for q in sys.argv[1:] if '=' in q); out, ids = A[0], A[1].split(','); d = os.path.join(ROOT, K.get('dir', 'out/game/models/folk')); V = K.get('views', '0:4').split(); w, h = (int(x) for x in K.get('cell', '200x300').split('x')); cols = int(K.get('cols', len(ids))); tmp = tempfile.mkdtemp().replace('\\', '/'); J, cells = {}, []
for a in range(0, len(ids), cols):
    for v in V:
        for i in ids[a:a + cols] + [None] * (cols - len(ids[a:a + cols]) if len(ids) > cols else 0):
            f = '%s/%03d.png' % (tmp, len(cells)); cells.append((f, i if v == V[0] and i else ''))
            if i: y, pt = look.view(v); J.setdefault(i, []).append({'file': f, 'clip': K.get('clip', 'idle'), 't': float(K.get('t', 0)), 'yaw': y, 'pitch': pt, 'high': float(K.get('high', 2.25)), 'mid': float(K.get('mid', 1.02)), 'side': float(K.get('side', 0)), 'root': False})
def tint(i): d = K.get('dye', ''); d = dict(q.split(':') for q in d.split(',')).get(i, '') if ':' in d else d; return {'dye': d.lstrip('#')} if d else {}
look.take([{'glb': os.path.join(d, i + '.glb').replace('\\', '/'), 'w': w, 'h': h, 'wear': [], 'drop': [], 'over': '', 'dye': tint(i), 'far': [], 'hold': {}, 'night': 0.0, 'clear': K.get('black') == '1', 'air': False, 'post': False, 'lift': False, 'shots': s} for i, s in J.items()]); cells = [c for c in cells if os.path.exists(c[0])] if len(ids) <= cols else cells
if K.get('black') == '1':      # black shapes on light: is each known by his outline?
    from PIL import Image
    for f, _ in cells:
        if os.path.exists(f): q = Image.open(f).convert('RGBA'); a = q.split()[3].point(lambda v: 255 if v > 90 else 0); o = Image.new('RGB', q.size, '#e8e4f2'); o.paste('#1a1430', (0, 0), a); o.save(f)
look.lay(cells, cols, out, w, h)
