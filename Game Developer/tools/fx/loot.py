"""What tests/loot.gd has photographed: how far the light of what lies there stands out against what is behind it, at noon on grass, sand and snow and by night; and a sheet. Owner: Stan.
    python tools/fx/loot.py C:/folder [sheet.jpg] [pick=lies]
dE: how strongly its strongest hundredth of the picture differs from the same moment without it (10 at a glance); wide: how much of the picture it changes so that one sees it (per cent)."""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clouds import im, lab

PLACES, KINDS = "grass sand snow night".split(), "common uncommon rare epic legendary".split()


def stands(f):
    a = Image.open(f).convert("RGB"); b = im(f[:-4] + "_no.png"); a = np.asarray(a.resize(b.shape[1::-1], Image.LANCZOS)).astype(np.float32) / 255.
    d = np.sqrt(((lab(a) - lab(b)) ** 2).sum(-1)); return np.sort(d.ravel())[-max(40, d.size // 1000):].mean(), 100. * (d > 10).mean()


if __name__ == "__main__":
    d = sys.argv[1]; J = [a for a in sys.argv if a.endswith(".jpg")]; pick = [a[5:] for a in sys.argv if a.startswith("pick=")]
    for p in PLACES:
        for k in range(5):
            L = [f for f in sorted(glob.glob("%s/%s_%d_*.png" % (d, p, k)), key=os.path.getmtime) if os.path.exists(f[:-4] + "_no.png")]
            if L: print("%-6s %-10s" % (p, KINDS[k]), "   ".join("%s dE %3.0f wide %4.1f" % ((os.path.basename(f)[len(p) + 3:-4],) + stands(f)) for f in L))
    if J:
        w, h = 480, 270; f = ImageFont.truetype("arial.ttf", 15); R = []
        for p in PLACES:
            for k in range(5):
                L = [q for q in sorted(glob.glob("%s/%s_%d_*.png" % (d, p, k)), key=os.path.getmtime) if not q.endswith("_no.png") and (not pick or pick[0] in q)]
                if L: R.append((p, k, L))
        o = Image.new("RGB", (w * max(len(r[2]) for r in R), h * len(R))); g = ImageDraw.Draw(o)
        for y, (p, k, L) in enumerate(R):
            for x, q in enumerate(L): o.paste(Image.open(q).convert("RGB").resize((w, h), Image.LANCZOS), (x * w, y * h)); g.text((x * w + 6, y * h + 4), "%s %s %s" % (p, KINDS[k], os.path.basename(q)[len(p) + 3:-4]), font=f, fill="white", stroke_width=3, stroke_fill="black")
        o.save(J[0], quality=88); print(o.size)
