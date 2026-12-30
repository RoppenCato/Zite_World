"""How much skin shows below the collar, in thousandths of the figure's own picture: python holes.py 01,02,w04 [m|f] [clips=...]      draws the body in a loud colour (see.py skin=) and counts it, the neck left out by looking only below z 1.12 (legs, hips) and at the arms from the sides"""
import subprocess, sys, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); T = sys.argv[1].split(','); sx = 'f' if 'f' in sys.argv[2:] else 'm'; C = next((a[6:] for a in sys.argv if a.startswith('clips=')), 'idle,ready_1h,run,run@.6,ride_idle,leap_air').split(',')
out = os.path.join(HERE, '../../../../work/made_w/holes_%s.png' % sx); W, H = 200, 240; V = ['front', 'threeback']
subprocess.run([sys.executable, HERE + '/see.py', 'poses', ','.join(T), out, sx, 'try=1', 'skin=ff00ff', 'clips=' + ','.join(C), 'views=' + ','.join(V), 'cell=%dx%d' % (W, H), 'high=1.2', 'mid=.55'], stdout=subprocess.DEVNULL)
a = np.asarray(Image.open(out).convert('RGB')).astype(int); R, G, B = a[..., 0], a[..., 1], a[..., 2]; m = (R > 90) & (G < .30 * R) & (np.abs(R - B) < .30 * R) & (B > 80) & (R > B * .95); h = a.shape[0] / len(T); w = a.shape[1] / (len(C) * len(V)); print('      ' + ' '.join('%9s' % c[:9] for c in C))
for i, t in enumerate(T): print('%-5s ' % t + ' '.join('%4d/%4d' % tuple(1000 * m[int(i * h) + 18:int((i + 1) * h), int((j * 2 + k) * w):int((j * 2 + k + 1) * w)].sum() // 1000 for k in (0, 1)) for j in range(len(C))))
