"""The "!" and "?" over people (Robin, 2026-12-30: "so it looks more clear and is easier to see"), cut out of gold with a broad night-dark edge, and grey for not yet; and a small flat pair for the maps.
    python tools/zite/make/ui/marks.py          out/game/ui/marks/<mark|ask>[_grey][_small].png: 256 wide, the small ones 64"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut import *
OUT = 'out/game/ui/marks'
GOLD, GREY = ('#fffbd8', '#ffd02e', '#e07a08'), ('#ffffff', '#bcc6e2', '#6a769c')
def gem(p, y, r=6.6): return p.poly([(32, y - r * 1.1), (32 + r * 1.1, y), (32, y + r * 1.1), (32 - r * 1.1, y)])      # the dot is a cut stone
def bang(p, fat=0): return p.soft(p.poly([(32 - 9.4 - fat, 5), (32, 8.4), (32 + 9.4 + fat, 5), (32 + 4.6 + fat, 40), (32 - 4.6 - fat, 40)]), .8) | p.soft(gem(p, 52, 7.0 + fat), .5)
def ask(p, fat=0):
    m = np.zeros((p.n, p.n), bool); P = [(32 + 11.6 * np.cos(np.radians(a)), 17.6 + 10.9 * np.sin(np.radians(a))) for a in range(-196, 40, 6)] + [(35.6, 29.6), (32.6, 34.0), (32, 40.0)]; W = np.interp(np.arange(len(P)), [0, 6, len(P) * .62, len(P) - 1], [3.6, 4.8, 6.1, 4.3]) + fat
    for i in range(len(P) - 1): m |= p.cap(P[i], P[i + 1], W[i], W[i + 1])
    m &= ~((p.y > 40.5) & (p.y < 44)); return p.soft(m, .4) | p.soft(gem(p, 52, 7.0 + fat), .5)
def main():
    os.makedirs(OUT, exist_ok=True)
    for n, f in (('mark', bang), ('ask', ask)):
        for g, cols in (('', GOLD), ('_grey', GREY)):
            s = Sheet(Pen(256, 70, 3, (3, 4.2))); m = f(s.p); s.chisel(m, cols, '#140c30' if not g else '#1a1d36', 3.6, flat=.0); s.small().save('%s/%s%s.png' % (OUT, n, g))
            s = Sheet(Pen(64, 73, 8, (4.5, 6))); m = f(s.p, 1.6); d = signed(m) / s.p.k; aa = lambda v: np.clip(v * s.p.k / 2 + .5, 0, 1); s.lay(C('#140c30'), aa(d + 4.6)); t = np.clip((s.p.y - 4) / 54, 0, 1)[..., None]; s.lay(C(cols[1]) * (1 - t) + C(cols[1]) * t * .9, aa(d)); s.lay(C(cols[0]), aa(d) * aa(1.6 - d) * (s.p.y < 34) * .6); s.small().save('%s/%s%s_small.png' % (OUT, n, g))
if __name__ == '__main__': main()
