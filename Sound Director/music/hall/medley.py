"""A taste of many songs in one MP3: from each the first bars of its tune and then its greatest place, each as loud as the game plays it.   python music/hall/medley.py out/<drop>/<name>.mp3 song song:part ..."""
from zite import *
import band, lands, foes, homes, subprocess
band.Song.note = band.Song.hit = lambda s, *a, **k: None; band.Song.mix = lambda s, *a, **k: None
out = sys.argv[1]; L, said, at = [], [], 0.0
for a in sys.argv[2:]:
    k, _, big = a.partition(":"); s = SONGS[k][0](); F = s.F; bar = s.per * s.beat; I = json.load(open(os.path.join(WORK, "meta", "music_%s.json" % k), encoding="utf-8"))["index"]; x = sf.read(os.path.join(STUDIO, "out", "game", "sounds", I["f"][0]), always_2d=True)[0] * I["g"]
    names = [n for n in F.at if n not in ("in", "out")]; big = big or names[-1]; y = []
    for n, want in ((names[0], 13), (big, 17)):
        c = max(4, 4 * round(want / bar / 4)); i = int((F.at[n][0] - 1) * bar * SR); q = np.take(x, np.arange(i - int(.06 * SR), i + int((c * bar + 1.2) * SR)), axis=0, mode="wrap"); y.append(fade(q, .05, 1.2))
    t = np.concatenate([y[0][:-int(1.0 * SR)], np.zeros((0, 2))]); m = np.zeros((len(y[0]) + len(y[1]) - int(1.1 * SR), 2)); m[:len(y[0])] += y[0]; m[-len(y[1]):] += y[1]; said.append("%d:%02d  %s" % (at // 60, at % 60, SONGS[k][1])); L += [m, np.zeros((int(.5 * SR), 2))]; at += len(m) / SR + .5
x = np.concatenate(L); x = x * min(6.0, lin(-1.2) / np.abs(x).max()); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); w = os.path.join(WORK, os.path.basename(out)[:-4] + "_medley.wav"); write(w, x, SR); subprocess.run([FF, "-v", "error", "-y", "-i", w, "-b:a", "160k", out], check=True); os.remove(w)
open(out[:-4] + ".txt", "w", encoding="utf-8").write("\n".join(said) + "\n"); print("\n".join(said), "\n%s %.0f s, %.1f MB" % (out, len(x) / SR, os.path.getsize(out) / 2**20))
