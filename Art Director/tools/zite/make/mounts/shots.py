"""Many free pictures in one visit to the painter: python shots.py out.png cols WxH "glb clip t view high mid side night" ...      (high 0: all of it; what is left out is 0)"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); import look
def main(a):
    out, cols, (w, h) = a[0], int(a[1]), (int(q) for q in a[2].split('x')); tmp = tempfile.mkdtemp().replace('\\', '/'); cells, jobs = [], []
    for i, q in enumerate(a[3:]):
        g, c, t, v, high, mid, side, night = (q.split() + ['0'] * 8)[:8]; g = os.path.abspath(g if os.path.exists(g) else 'C:/dev/Zite World/Art Director/work/mounts/%s.glb' % g).replace('\\', '/'); f = '%s/%03d.png' % (tmp, i); y, p = look.view(v); s = {'file': f, 'clip': c, 't': float(t), 'yaw': y, 'pitch': p, 'root': True, 'side': float(side)}
        if float(high): s.update(high=float(high), mid=float(mid))
        cells.append((f, '%s %s %s' % (c, t, v))); k = (g, float(night)); j = next((j for j in jobs if j['k'] == k), None)
        if j is None: j = {'k': k, 'glb': g, 'w': w, 'h': h, 'wear': [], 'drop': [], 'over': '', 'dye': {}, 'far': [], 'hold': {}, 'night': k[1], 'clear': False, 'air': False, 'post': False, 'lift': False, 'shots': []}; jobs.append(j)
        j['shots'].append(s)
    look.take(jobs); look.lay(cells, cols, out, w, h)
main(sys.argv[1:])
