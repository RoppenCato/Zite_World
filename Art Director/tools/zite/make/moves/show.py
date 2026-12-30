"""Sheets of the movements, each with the thing it is made for in his hands:   python tools/zite/make/moves/show.py work/moves/t.glb out.png name[@t0-t1][:views] ... n=8 cell=230x260
One below the other; the time and the name stand in each picture. A name with views, e.g. slam:front,eye; across=1: side by side"""
import os, subprocess, sys, tempfile
from PIL import Image
from hand import *
import fights
try: import folk
except ImportError: pass
A = [a for a in sys.argv[1:] if '=' not in a]; K = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); src, out, names = A[0], A[1], A[2:]; tmp = tempfile.mkdtemp(); run = []; fs = []
for i, a in enumerate(names):
    a, v = a.split(':') if ':' in a else (a, K.get('views', 'side,front')); a, t = a.split('@') if '@' in a else (a, ''); f = os.path.join(tmp, '%d.png' % i); fs.append(f); q = BOOK.get(a, {'wear': 'body'}); fr = ['from=' + t.split('-')[0], 'to=' + t.split('-')[1]] if t else []
    run.append(subprocess.Popen([sys.executable, os.path.join(ZITE, 'look.py'), 'time', src, a, f, 'n=' + K.get('n', '8'), 'views=' + v, 'cell=' + K.get('cell', '230x260'), 'high=' + K.get('high', '2.5'), 'mid=' + K.get('mid', '1.05'), 'wear=' + K.get('wear', q['wear'])] + fr, stdout=subprocess.DEVNULL))
    if len(run) % 2 == 0: [r.wait() for r in run]
[r.wait() for r in run]; I = [Image.open(f) for f in fs]
if K.get('across'): o = Image.new('RGB', (sum(i.width + 6 for i in I), max(i.height for i in I)), (20, 20, 20)); [(o.paste(i, (sum(j.width + 6 for j in I[:k]), 0))) for k, i in enumerate(I)]; o.save(out); print(out, o.size); sys.exit()
w = max(i.width for i in I); o = Image.new('RGB', (w, sum(i.height + 6 for i in I)), (20, 20, 20)); y = 0
for i in I: o.paste(i, (0, y)); y += i.height + 6
o.save(out); print(out, o.size)
