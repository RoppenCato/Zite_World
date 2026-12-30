"""Puts the pictures of tests/kit.gd on one sheet with their names:   python tools/places/sheet.py C:/folder C:/sheet.png [word] [columns] [width of one]"""
import glob, os, sys
from PIL import Image, ImageDraw
d, out = sys.argv[1:3]; word = sys.argv[3] if len(sys.argv) > 3 else ""; n = int(sys.argv[4]) if len(sys.argv) > 4 else 8; w = int(sys.argv[5]) if len(sys.argv) > 5 else 250
f = [p for p in sorted(glob.glob(os.path.join(d, "*~*.png"))) if word in os.path.basename(p)]; h = 0; im = None
for k, p in enumerate(f):
    q = Image.open(p).convert("RGB"); hh = int(w * q.height / q.width)
    if im is None: h = hh; im = Image.new("RGB", (w * n, (h + 14) * ((len(f) + n - 1) // n)), "#222"); D = ImageDraw.Draw(im)
    x, y = k % n * w, k // n * (h + 14); im.paste(q.resize((w, h)), (x, y + 14)); D.text((x + 3, y + 1), os.path.basename(p)[:-4].split("~", 1)[1], fill="#fff")
im.save(out); print(len(f), im.size)
