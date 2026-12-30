"""python seefaces.py m|f file.glb out.png "1 2 3 4" [views] [extra meshes with # for the number] [dyes: skin,eye,hair hex] [size] [high] [mid]"""
import subprocess, sys, os
from PIL import Image
a = sys.argv[1:]; sex, glb, out, N = a[:4]; V = (a[4] if len(a) > 4 and a[4] else '0:2 -38:4 90:2').split(); more = a[5] if len(a) > 5 else ''; dy = (a[6] if len(a) > 6 and a[6] else 'ffe9dc,4f9fd0,7a4a2a').split(','); S = int(a[7]) if len(a) > 7 else 440; high = a[8] if len(a) > 8 else '.42'; mid = a[9] if len(a) > 9 else '1.665'
N = N.split(); im = Image.new('RGB', (S * len(V), S * len(N)))
for r, n in enumerate(N):
    for c, v in enumerate(V):
        t = 'work/hero/_t%d.png' % os.getpid(); w = ['body', 'face_' + n, 'eyes_' + n, 'iris_' + n, 'brows_' + n] + [q.replace('#', n) for q in more.split(',') if q]; d = 'body:%s,face_%s:%s,iris_%s:%s,brows_%s:%s' % (dy[0], n, dy[0], n, dy[1], n, dy[2]) + ''.join(',%s:%s' % (q, dy[2]) for q in w if q[:4] in ('hair', 'bear')); subprocess.run(['python', 'tools/zite/look.py', 'one', glb, t, 'w=%d' % S, 'h=%d' % S, 'view=' + v, 'high=' + high, 'mid=' + mid, 'wear=' + ','.join(w), 'dye=' + d], stdout=subprocess.DEVNULL); im.paste(Image.open(t), (c * S, r * S)); os.remove(t)
im.save(out); print(out, im.size)
