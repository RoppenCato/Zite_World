"""How Zite World's songs are written: the band of band.py, a celesta and a choir of our own (made.py), and the players' habits: held strings, plucked figures, hand drums, a bass, the Zite's call.
The call of the Zite, 1 5 2' 3' (D A E' F#'), is hidden in every piece. (Melvin, SD, 2026-12-30)"""
import os, sys, json
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from band import *
MADE = os.path.join(WORK, "samples").replace("\\", "/") + "/"
KIT.update(celesta=dict(d=MADE + "celesta", rel=.9, lo=200, ring=1), choirw=dict(d=MADE + "choirw", rel=.7, lo=190), choirwa=dict(d=MADE + "choirwa", rel=.6, lo=190), glasses=dict(d=MADE + "rims", rel=1.1, lo=200), choirm=dict(d=MADE + "choirm", rel=.7, lo=70))
SONGS = {}


def song(key, title, at=-28.0, rest=None):
    """key: what score.gd asks for; at: how loud it is played on the whole, as the ear weighs it (the starter's title is -27.1); rest: seconds of silence after it, None for the ones that go round."""
    def d(f): SONGS[key] = (f, title, at, rest); return f
    return d


class Form:
    """The bars of a song: "intro: D D | a: D Bm ..." gives the chords, the plan, and where each part begins (F.a is its first bar, F("a") all of them)."""
    def __init__(f, text):
        f.CH, f.at, P = [], {}, []
        for seg in text.replace("\n", " ").split("|"):
            if not seg.strip(): continue
            n, c = seg.split(":"); n = n.strip(); L = [chord(q) for q in c.split()]; f.at[n] = (len(f.CH) + 1, len(L)); f.CH += L; P += [n, str(len(L))]
        f.plan = " ".join(P); f.bars = len(f.CH)
    def __getattr__(f, n):
        if n in f.__dict__.get("at", {}): return f.at[n][0]
        raise AttributeError(n)
    def __call__(f, *names): return [b for n in names for b in range(f.at[n][0], sum(f.at[n]))]


def begin(name, bpm, F, per=4, seed=1): s = Song(name, bpm, F.bars, per, seed); s.plan = F.plan; s.F = F; return s


def ladder(c, lo=43, hi=91):
    b = c["bass"]
    while b < lo: b += 12
    while b - 12 >= lo: b -= 12
    P = {n % 12 for n in c["notes"]}; return [b] + [n for n in range(b + 3, hi) if n % 12 in P]


def pluck(s, part, inst, bars, pat, step=.5, v=.7, lo=43, ring=2.0, first=.06, group=4):
    """A figure of chord notes, counted from the bass up: "0 2 3 4 5 4 3 2"; "-" is a rest, "13" two at once is written 1+3."""
    for b in bars:
        L = ladder(s.F.CH[b - 1], lo)
        for i, k in enumerate(pat.split()):
            if k == "-": continue
            for q in k.split("+"): s.note(part, inst, (b - 1) * s.per + i * step, ring, L[min(int(q), len(L) - 1)], v + (first if i % group == 0 else 0), .008)


def pad(s, seats, lift, most=7.5, swell=(.25, .5)):
    """Held notes that move as little as they can from chord to chord. seats: [(part, instrument, lowest, highest, "bass" or "any")]; lift: {part of the song: how hard}."""
    F = s.F; now = [None] * len(seats); held = [None] * len(seats); where = {b: n for n, (a, k) in F.at.items() for b in range(a, a + k)}
    def let_go(i):
        if held[i]: at, long, n, v = held[i]; s.note(seats[i][0], seats[i][1], at, long, n, v, .012, swell, .10, quick=False); held[i] = None
    for b, c in enumerate(F.CH):
        used = []; v = lift.get(where[b + 1], 0)
        for i, (p, inst, lo, hi, what) in enumerate(seats):
            if v <= 0: let_go(i); now[i] = None; continue
            C_ = [n for n in range(lo, hi + 1) if n % 12 == c["bass"] % 12] if what == "bass" else [n for n in range(lo, hi + 1) if n % 12 in {q % 12 for q in c["notes"]}]
            m = now[i] if now[i] is not None else (lo + hi) / 2; n = min(C_, key=lambda q: abs(q - m) + (5 if q % 12 in used and what == "any" else 0) + (.3 if q > m else 0)); used.append(n % 12)
            if held[i] and held[i][2] == n and abs(held[i][3] - v) < .05 and (held[i][1] + s.per) * s.beat < most: held[i][1] += s.per
            else: let_go(i); held[i] = [b * s.per, s.per, n, v]
            now[i] = n
    for i in range(len(seats)): let_go(i)


def low(s, part, inst, bars, pat, step=1.0, v=.78, lo=31, long=.95):
    """The bass: r root, f fifth, o the root an octave up, l a step that leads to the next bar's root, - nothing, . goes on."""
    F = s.F
    for b in bars:
        c, nx = F.CH[b - 1], F.CH[b % len(F.CH)]; r = c["bass"] % 12
        while r < lo: r += 12
        n2 = nx["bass"] % 12
        while n2 < lo: n2 += 12
        up5 = min(((n - r) % 12 for n in c["notes"] if n % 12 != r % 12), key=lambda q: (abs(q - 7), q)); f = r + up5 if r + up5 < lo + 15 else r + up5 - 12; P = pat.replace(" ", "")
        for i, k in enumerate(P):
            if k in "-.": continue
            j = i + 1
            while j < len(P) and P[j] == ".": j += 1
            n = {"r": r, "f": f, "o": r + 12, "l": n2 + (-2 if n2 > r else 2) if n2 != r else f}[k]; s.note(part, inst, (b - 1) * s.per + i * step, (j - i) * step * long, n, v + (.05 if i == 0 else 0), .006)


DRUM = {"W": ("war", .9), "w": ("warsoft", .74), "F": ("framehard", .85), "f": ("frame", .75), "m": ("framemute", .68), "s": ("frames", .72), "n": ("framesmute", .62), "T": ("tomlo", .86), "t": ("tomhi", .82), "S": ("shake_dn", .74), "u": ("shake_up", .62), "h": ("hand", .72),
        "B": ("bdrumhard", .92), "b": ("bdrum", .76), "c": ("claves", .7), "k": ("block", .7), "g": ("tamb", .7), "j": ("sleigh", .62), "C": ("cymhit", .8), "r": ("rim", .7), "N": ("tenor", .86), "x": ("warhand", .8), "y": ("warhandp", .7)}
def drums(s, part, bars, pat, step=.5, v=0.0, cut=None):
    P = pat.replace(" ", "")
    for b in bars:
        for i, k in enumerate(P):
            if k in DRUM: w, q = DRUM[k]; s.hit(part, w, (b - 1) * s.per + i * step, q + v, cut=cut)
def swell(s, part, bar, v=.7): s.hit(part, "cymroll", (bar - 1) * s.per - 2.6 / s.beat, v)


def zite_call(s, part, inst, bar, root, v=.7, gap=1.0, at=0.0, minor=False, ring=5):
    held = inst not in ("celesta", "harp", "chimes", "pianosoft", "kalimba")      # what is blown or bowed plays it as a line, what rings lets it ring
    for i, n in enumerate((0, 7, 14, 15 if minor else 16)): s.note(part, inst, (bar - 1) * s.per + at + i * gap, gap if held and i < 3 else ring, midi(root) + n, v + .02 * i, .006)


def sing(s, part, inst, text, bars, v=.82, want=None, oct_=0, **k):
    for b in ([bars] if isinstance(bars, int) else bars): s.play(part, inst, up(text, oct_) if oct_ else text, b, v, want=want, **k)
