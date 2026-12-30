"""After a town is changed: only its houses on the map are drawn anew; no plant, chest or height moves.   Owner: Ross.
python tools/worldgen/bake.py dry keep          once, for the land in out/L.pkl
python tools/worldgen/towns.py <commit>         the commit whose layouts the present map.png shows (the last one that changed map.png); then tools/check.sh twice
The map is drawn twice on the same land, with the layouts of then and of today, and only the shapes that differ are laid into map.png, never through a tree that stands there."""
import json, os, pickle, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
from nz import *
from plan import *
import marsh, paint, picture, roofs

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); MAP = os.path.join(LAND, "map.png")


def drawn(L, pl, name):
    roofs.PL = pl; p = os.path.join(OUT, name); picture.draw(L, p, lambda *_: None); im = Image.open(p).convert("RGB"); im.load(); return im


def main():
    now = roofs.PL; old = os.path.join(OUT, "layouts"); os.makedirs(old, exist_ok=True); L = pickle.load(open(os.path.join(OUT, "L.pkl"), "rb")); marsh.wet(L, lambda *_: None); paint.paint(L, lambda *_: None)
    for q in ["kit"] + list(HUBS): open(os.path.join(old, q + ".json"), "wb").write(subprocess.run(["git", "show", "%s:./%s.json" % (sys.argv[1], q)], cwd=now, capture_output=True, check=True).stdout)
    a = np.array(drawn(L, old, "map_old.png")).astype(int); n = drawn(L, now, "map_new.png"); b = np.array(n).astype(int); o = Image.open(MAP); O = np.array(o); was = np.array(o.convert("RGB")).astype(int)
    new = np.array(n.quantize(palette=o, dither=Image.Dither.NONE)); ax = (np.arange(O.shape[0]) + .5) * SIZE / O.shape[0] - HALF; x, z = np.meshgrid(ax, ax); im = lambda m: Image.fromarray((m * 255).astype(np.uint8))
    tree = np.array(im(np.abs(was - a).max(-1) > 40).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5))) > 0
    for h in HUBS:
        cx, cz = spot(h); r = float(json.load(open(os.path.join(now, h + ".json"), encoding="utf-8"))["r"]) + 45; m = (np.maximum(abs(x - cx), abs(z - cz)) < r) & (np.abs(a - b).max(-1) > 30)
        m &= sum(np.roll(np.roll(m, i, 0), j, 1).astype(int) for i in (-1, 0, 1) for j in (-1, 0, 1)) >= 4                      # shapes, not the grain of the colours
        m = (np.array(im(m).filter(ImageFilter.MaxFilter(3))) > 0) & ~tree; O[m] = new[m]; print("%-12s %5d points" % (h, m.sum()))
    q = Image.fromarray(O, "P"); q.putpalette(o.getpalette()); q.save(MAP, optimize=True)


if __name__ == "__main__": main()
