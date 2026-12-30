"""Reads every song through without playing it: does each instrument have each note, and does each line fill its bars. Seconds, not minutes.   python music/hall/dry.py [song ...]"""
from zite import *
import band, lands, foes, homes
def note(s, part, inst, at, long, n, *a, **k):
    n = midi(n) if isinstance(n, str) else n; Z = band.zones(inst); d = min(abs(z - n) for z in SPAN(Z)); assert part in s.parts, part
    if d > 5: BAD.setdefault((inst, part), set()).add(round(n))
    USED.setdefault(inst, []).append(n)
def SPAN(Z): return [z[1] for z in Z]
band.Song.note = note; band.Song.hit = lambda s, part, *a, **k: s.parts[part]; band.Song.mix = lambda s, *a, **k: None
for k in sys.argv[1:] or SONGS:
    BAD, USED = {}, {}
    try: s = SONGS[k][0](); print("%-16s %5.1f s %3d bars %s" % (k, s.F.bars * s.per * s.beat, s.F.bars, "" if not BAD else "MISSING " + str(BAD)))
    except (SystemExit, Exception) as e: print("!!", k, type(e).__name__, str(e)[:200])
