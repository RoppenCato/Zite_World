"""All photographed things on one sheet: python objsheet.py out.png [names]"""
import sys
from paint import *
from paint import _obj
from PIL import ImageFont
a = sys.argv[2:] or sorted(f[:-4] for f in os.listdir(OBJ) if f.endswith('.npz')); n = 8; s = 232; w = Image.new('RGB', (n * s, math.ceil(len(a) / n) * s)); d = ImageDraw.Draw(w); f = ImageFont.truetype('arial.ttf', 13)
for i, q in enumerate(a): p = P('#141030', '#3a3a78', cloud=.2); p.obj(q, 0, 0, 1); w.paste(p.done(oil=0, size=s - 2), (i % n * s, i // n * s)); d.text((i % n * s + 4, i // n * s + 3), q, 'white', f)
w.save(sys.argv[1]); print(w.size)
