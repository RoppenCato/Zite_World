"""Four instruments nobody recorded for us, made note by note so that the band can play them: a celesta and rubbed glasses (reckoned), and a choir of women and of men (choir.py, reckoned singers). Written to work/samples (rebuilt by this file in a minute).
    python music/hall/made.py      (Melvin, SD, 2026-12-30)"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from choir import *
W = os.path.join(WORK, "samples"); N = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
name = lambda k: N[k % 12] + str(k // 12 - 1)


def celesta(k):
    r = np.random.default_rng(k); sec = 4.0; t = np.arange(int(sec * SR)) / SR; f = hz(k); y = np.zeros((len(t), 2)); d = .95 * 2 ** (-(k - 72) / 30)
    for c in (0, 1):
        for q, g, e in ((1, 0, 1), (2, -19, .6), (3.0, -30, .4), (4, -25, .35), (6.8, -38, .12)):
            if f * q < 15000: y[:, c] += np.sin(2 * np.pi * f * q * (1 + r.normal(0, .0002)) * t + r.uniform(0, .4)) * lin(g) * np.exp(-t / (d * e))
    knock = band(r.standard_normal(len(t)), 700, 3000, 2) * np.exp(-t / .006); y += (knock / np.abs(knock).max() * .05)[:, None]; return fade(y * np.minimum(1, t / .0015)[:, None], .0005, .3)


def glasses(k):
    """Glasses rubbed at the rim: nearly pure, slow to speak, each a hair off the other so that they shimmer."""
    r = np.random.default_rng(k + 500); sec = 8.0; t = np.arange(int(sec * SR)) / SR; f = hz(k); y = np.zeros((len(t), 2))
    for c in (0, 1):
        w = 1 + .0011 * np.sin(2 * np.pi * (4.1 + .4 * c) * t + r.uniform(0, 6)); ph = 2 * np.pi * np.cumsum(f * w) / SR
        for q, g in ((1, 0), (1.0022, -7), (2, -24), (3, -33), (4, -42)):
            if f * q < 15000: y[:, c] += np.sin(ph * q + r.uniform(0, 6)) * lin(g)
        rub = band(r.standard_normal(len(t)), f * 1.5, min(f * 5, 12000), 2); y[:, c] += rub / np.abs(rub).max() * .02
        y[:, c] *= 1 + .12 * np.sin(2 * np.pi * (3.2 + .5 * c) * t + r.uniform(0, 6))
    return fade(y * np.minimum(1, t / .35)[:, None] ** 1.5, .001, .6)


def one_(job):
    kind, k = job; p = os.path.join(W, kind, "%s_%s.wav" % (kind, name(k).replace("#", "#")))
    if kind in ("celesta", "rims"): y = celesta(k) if kind == "celesta" else glasses(k)
    else:
        who = "men" if kind == "choirm" else "women"; y = sing(int(7.5 * SR), 60, [(0.1, 6.4, k)], who, 11, {"choirw": ("u", "o"), "choirwa": ("o", "a"), "choirm": ("o", "a")}[kind], 100 + k, rise=(.25, .5), fall=(.5, .9))
    write(p, y / np.abs(y).max() * .7, SR); return p


if __name__ == "__main__":
    J = [("celesta", k) for k in range(60, 109, 3)] + [("choirw", k) for k in range(57, 83, 2)] + [("choirwa", k) for k in range(57, 83, 2)] + [("choirm", k) for k in range(38, 66, 2)] + [("rims", k) for k in range(57, 85, 3)]
    if sys.argv[1:]: J = [j for j in J if j[0] in sys.argv[1:]]
    for k in {j[0] for j in J}: os.makedirs(os.path.join(W, k), exist_ok=True)
    with ProcessPoolExecutor(6) as ex: print(len(list(ex.map(one_, J))), "notes")
