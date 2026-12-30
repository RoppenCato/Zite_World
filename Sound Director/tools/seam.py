"""Does a piece that goes round really have no seam, and is there a hole in it? For the music and the beds in out/game/sounds: the step and the change of loudness over the join, the quietest second, left against right.   python tools/seam.py music_ air_"""
import glob, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *
from concurrent.futures import ThreadPoolExecutor
def one(p):
    x = read(p, True) if "stereo" in read.__code__.co_varnames else sf.read(p, always_2d=True)[0]; x = x if x.ndim == 2 else x[:, None]; m = x.mean(1); n = SR // 2; j = np.concatenate([m[-n:], m[:n]]); d = np.abs(np.diff(j)); step = d[n - 1] / (np.percentile(d, 99.5) + 1e-9); a, b = (float(db(np.sqrt((weighted(q)[-n // 2:] ** 2).mean()) if i else np.sqrt((weighted(q)[:n // 2] ** 2).mean()))) for i, q in ((1, m[-SR:]), (0, m[:SR])))
    e = db(frames(weighted(m), 1.0, .25)); lr = float(db(np.sqrt((x[:, 0] ** 2).mean()) / np.sqrt((x[:, -1] ** 2).mean()))); return "%-28s %6.1f s  step %.2f  over the join %+5.1f dB  quietest %5.1f loudest %+5.1f  left-right %+.1f  peak %.1f  %.2f MB" % (os.path.basename(p), len(m) / SR, step, b - a, e.min() - np.median(e), e.max() - np.median(e), lr, float(db(np.abs(x).max())), os.path.getsize(p) / 2**20)
P = [p for q in sys.argv[1:] for p in sorted(glob.glob(os.path.join(STUDIO, "out", "game", "sounds", q + "*_0.ogg"))) if "_one" not in p]
with ThreadPoolExecutor(3) as ex: [print(t) for t in ex.map(one, P)]
