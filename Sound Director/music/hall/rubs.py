"""Where do two held notes rub (a half step, or an octave and a half step) for a beat or longer? Reads the songs on paper.   python music/hall/rubs.py [song ...]"""
from zite import *
import band, lands, foes, homes
NOTE = []
NM = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
band.Song.note = lambda s, part, inst, at, long, n, v=.8, *a, **k: NOTE.append((part, inst, at, long, midi(n) if isinstance(n, str) else n))
band.Song.hit = lambda s, *a, **k: None; band.Song.mix = lambda s, *a, **k: None
SHORT = {"harp", "celesta", "kalimba", "dulcimer", "spiccato", "vspiccato", "pizz", "bass", "chimes", "cellopizz", "psalpluck", "pianosoft"}
for k in sys.argv[1:] or SONGS:
    NOTE.clear(); s = SONGS[k][0](); F = s.F; H = [q for q in NOTE if q[1] not in SHORT and q[3] >= .9]; got = {}
    for i, (p, a, t0, l0, n0) in enumerate(H):
        for q, b, t1, l1, n1 in H[i + 1:]:
            o = min(t0 + l0, t1 + l1) - max(t0, t1)
            if o >= .9 and abs(n0 - n1) in (1, 13): t = max(t0, t1); got.setdefault((int(t // s.per) + 1, NM[n0 % 12] + "/" + NM[n1 % 12]), []).append((p, q, round(o, 1)))
    # the tune against the chord of its bar: a held note that is a half step over a chord note
    print("==", k, len(got), "rubs"); where = {b: n for n, (a, c) in F.at.items() for b in range(a, a + c)}
    for (b, w), L in sorted(got.items())[:40]: print("   %-4s bar %d (its %d) %s  %s" % (where.get(b, "?"), b, b - F.at[where[b]][0] + 1 if b in where else 0, w, "; ".join("%s+%s %.0f" % q for q in sorted(set(L))[:4])))
