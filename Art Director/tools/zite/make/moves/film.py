"""A film of movements at their real speed, for Robin's phone (an MP4 plays in the chat; a GIF stands still there):
    python tools/zite/make/moves/film.py out.mp4 "caption|sex|armour|right|left|view|clip*rounds,clip*rounds" ...
    the armour and the weapons by file name; left may be empty; a loop is written with its rounds (run*4). 30 pictures a second, no sound."""
import os, sys, shutil, subprocess, tempfile
ZITE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, ZITE)
from look import take, VIEWS; from glb import Glb; from PIL import Image, ImageDraw, ImageFont
AD = os.path.abspath(os.path.join(ZITE, '..', '..')).replace('\\', '/'); O = AD + '/out/game/models/'; FF = 'C:/dev/ffmpeg/bin/ffmpeg.exe'; S = 640
def main(out, *parts):
    tmp = tempfile.mkdtemp().replace('\\', '/'); jobs = []; n = 0; words = []
    for q in parts:
        cap, sex, ar, r, l, view, clips = q.split('|'); g = O + 'hero/hero_%s.glb' % sex; G = Glb(g); shots = []; y, p = VIEWS[view]
        for c in clips.split(','):
            c, _, k = c.partition('*'); a = next(a for a in G.j['animations'] if a['name'] == c); T = max(G.j['accessors'][s['input']]['max'][0] for s in a['samplers']); m = round(T * 30)
            for _ in range(int(k or 1)):
                for i in range(m): shots.append({'file': '%s/%05d.png' % (tmp, n), 'clip': c, 't': i / 30, 'yaw': y, 'pitch': p, 'root': True, 'high': 3.5, 'mid': 1.3}); words.append(cap); n += 1
        wear = ['body', 'face_1', 'eyes_1', 'iris_1', 'brows_1'] + ['%s_%s' % (k, sex) for k in 'head shoulders chest hands legs feet'.split()]
        jobs.append({'glb': g, 'w': S, 'h': S, 'wear': wear, 'drop': [], 'over': O + 'armor/%s.glb' % ar, 'dye': {}, 'far': [], 'hold': {h: [O + 'weapons/%s.glb' % w] for h, w in (('R', r), ('L', l)) if w}, 'night': 0.0, 'clear': False, 'air': False, 'post': False, 'lift': False, 'shots': shots})
    for j in jobs: take([j])
    F = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 30)
    for i, w in enumerate(words): f = '%s/%05d.png' % (tmp, i); im = Image.open(f).convert('RGB'); ImageDraw.Draw(im).text((18, 12), w, '#ffffff', F, stroke_width=3, stroke_fill='#33285a'); im.save(f)
    r = subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', '30', '-i', tmp + '/%05d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', '-movflags', '+faststart', out], capture_output=True, text=True); print(r.stderr[-600:], out, n, 'pictures, %.1f s, %d KB' % (n / 30, os.path.getsize(out) // 1024)); shutil.rmtree(tmp)
if __name__ == '__main__': main(*sys.argv[1:])
