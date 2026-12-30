"""Pictures for the bag out of the shapes themselves, in the style of the others: a dark line round the thing, soft at its rim, 160 a side.
    python tools/ui/shape_icons.py shield sword=iron_sword [--flip shield] [--clock 12]        name of the shape, or shape=name of the picture
Draws them with the game (game/tests/icons.gd), lays them in game/ui/icon/. Look at them afterwards."""
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
a = sys.argv[1:]
flip, clock, names = '', '12', {}
while a:
    q = a.pop(0)
    if q == '--flip': flip = a.pop(0)
    elif q == '--clock': clock = a.pop(0)
    else: names[q.split('=')[0]] = q.split('=')[-1]
if not names: sys.exit(__doc__)
tmp = tempfile.mkdtemp().replace('\\', '/')
env = dict(os.environ, W='480', H='270')
print(subprocess.run(['sh', ROOT.replace('\\', '/') + '/tools/play.sh', 'icons', tmp, 'shapes=' + ','.join(names), 'flip=' + flip, 'clock=' + clock, 'world=flat'], env=env, capture_output=True, text=True).stdout)
for shape, name in names.items():
    im = Image.open(f'{tmp}/{shape}.png').convert('RGBA')
    A = im.getchannel('A')
    line = A.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(2.2))
    under = Image.new('RGBA', im.size, (226, 214, 190, 255)); under.putalpha(A.filter(ImageFilter.MaxFilter(27)).filter(ImageFilter.GaussianBlur(4)).point(lambda v: v * 0.42))      # a pale rim, for a dark place
    dark = Image.new('RGBA', im.size, (34, 22, 16, 255)); dark.putalpha(line); under.alpha_composite(dark)
    c = np.asarray(im).astype(float)
    c[..., :3] = np.clip(((c[..., :3] / 255.0) ** 0.86) * 1.08, 0, 1) * 255.0      # a little lighter: it is seen small, on a dark place
    under.alpha_composite(Image.fromarray(c.astype(np.uint8)))
    under.resize((160, 160), Image.LANCZOS).save(f'{ROOT}/game/ui/icon/{name}.png')
    print('game/ui/icon/' + name + '.png')
