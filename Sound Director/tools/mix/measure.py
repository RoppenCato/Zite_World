"""Weighs a recording of the running game (record.sh): music, air and effects against each other as they reach the ear, what is drowned, what comes too near the top, what repeats, what was asked for and is not there.
    python tools/mix/measure.py camp city ...        --mp3 out/x.mp3   also the whole as he would hear it (one scene)
Loudness here is lab.py's `weighted`, near LUFS; the parts are laid at the game's own sliders (effects .8, world .7, music .35)."""
import json, os, subprocess, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lab import *
S = os.path.join(STUDIO, "out", "game", "sounds"); GAME = os.path.join(os.path.dirname(STUDIO), "Game Developer", "game", "sounds")
BUS = {"effects": .8, "world": .7, "music": .35}; BANDS = [60, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]
H = .1; N = int(.2 * SR)


def tape(d, n):
    """Raw numbers of one part. What sounds on the bus Water (under the water) belongs to the effects."""
    x = _raw(d, n); w = os.path.join(d, "water.f32")
    if n == "effects" and os.path.exists(w): y = _raw(d, "water"); k = min(len(x), len(y)); x = x[:k] + y[:k]
    return x
def _raw(d, n):
    x = np.fromfile(os.path.join(d, n + ".f32"), dtype=np.float32).reshape(-1, 2).astype(np.float64); p = os.path.join(d, "rate.txt"); r = float(open(p).read()) if os.path.exists(p) else SR      # beside a player the game mixes at 44100 (LIGHT=1)
    if abs(r - SR) < 1: return x
    m = int(round(len(x) * SR / r)); return np.stack([np.fft.irfft(np.fft.rfft(x[:, c]), m) * (m / len(x)) for c in range(2)], 1)


def bands(x):
    """Strength of each octave, each tenth of a second, after the ear's weighing: rows times."""
    m = weighted(x if x.ndim == 1 else np.sqrt((x ** 2).mean(1)) * np.sign(x.sum(1))) if x.ndim == 1 else None
    if m is None: a, b = bands(x[:, 0]), bands(x[:, 1]); return (a + b) / 2
    h = int(H * SR); k = max(1, (len(m) - N) // h + 1); m = np.pad(m, (0, max(0, N - len(m)))); w = np.hanning(N); f = np.fft.rfftfreq(N, 1 / SR); o = np.zeros((len(BANDS) - 1, k))
    for i in range(0, k, 400):
        fr = np.stack([m[j * h:j * h + N] * w for j in range(i, min(k, i + 400))]); p = np.abs(np.fft.rfft(fr, axis=1)) ** 2 / (N * (w ** 2).sum()) * 2
        for b in range(len(BANDS) - 1): o[b, i:i + len(fr)] = p[:, (f >= BANDS[b]) & (f < BANDS[b + 1])].sum(1)
    return o


def pw(v): return 10 * np.log10(np.maximum(1e-12, v))
def mid(v, q=50): return float(np.percentile(v, q)) if len(v) else -99.0


_files = {}
def filed(f):
    if f not in _files:
        p = os.path.join(S, f); p = p if os.path.exists(p) else os.path.join(GAME, f); b = bands(np.pad(read(p)[:4 * SR], (int(.1 * SR), int(.1 * SR)))) if os.path.exists(p) else np.zeros((8, 1)); _files[f] = b[:, max(0, int(b.sum(0).argmax())) ]
    return _files[f]


def one(name, mp3=None):
    d = os.path.join(WORK, "mix", name); I = json.load(open(os.path.join(S, "index.json"), encoding="utf-8")); P = {k: tape(d, k) * g for k, g in BUS.items()}; M = tape(d, "master"); n = min(map(len, [M, *P.values()])); pre = sum(x[:n] for x in P.values())
    B = {k: bands(x[:n]) for k, x in P.items()}; L = {k: pw(b.sum(0)) for k, b in B.items()}; W = pw(sum(b.sum(0) for b in B.values())); out = ["== %s   %.0f s" % (name, n / SR)]
    top = np.abs(pre).max(); held = np.maximum(1, np.abs(pre).max(1) / lin(-.5)); out.append("whole: usually %.1f, loud moments %.1f, quiet ones %.1f   highest peak before the limiter %.1f dB, held back %.0f ms in all, at most %.1f dB" % (mid(W), mid(W, 95), mid(W, 5), db(top), (held > 1.0).sum() / SR * 1000, db(held.max())))
    for k in ("effects", "world", "music"):
        on = L[k] > -65; out.append("%-8s sounds %3.0f %% of the time: usually %5.1f, loud %5.1f, quiet %5.1f" % (k, on.mean() * 100, mid(L[k][on]), mid(L[k][on], 95), mid(L[k][on], 5)))
    a, b = L["music"] > -60, L["effects"] > -55
    if a.any(): out.append("music over air %+.1f dB (while it plays)" % mid((L["music"] - L["world"])[a]) + ("; effects over music %+.1f, their loud ones %+.1f" % (mid((L["effects"] - L["music"])[a & b]), mid((L["effects"] - L["music"])[a & b], 90)) if (a & b).any() else ""))
    ev, beds, miss = {}, {}, []; last = {}; files = {**I["sounds"]}
    for line in open(os.path.join(d, "list.txt"), encoding="utf-8"):
        q = line.rstrip("\n").split("\t")
        if q[0] in ("missing", "asked, no row", "most voices at once"): miss.append(": ".join(q)); continue
        t = float(q[0])
        if q[1] == "beds":
            for w in q[2].split():
                k, v = w.split("="); beds.setdefault(k, []).append(float(v))
            continue
        nme, vol, far, bus = q[1], float(q[2]), float(q[3]), q[4]; e = files.get(nme)
        if not e: continue
        g = (min(0, vol + 20 * np.log10(float(e.get("far", 7)) / max(far, .01))) if far else vol) + db({"Effects": .8}.get("Effects" if bus == "Water" else bus, .7)); own = np.mean([filed(f) for f in e["f"]], axis=0) * 10 ** (g / 10)
        i = min(int(t / H), B["effects"].shape[1] - 1); j = slice(max(0, i - 1), i + 5); all_ = sum(b[:, j] for b in B.values()).mean(1); rest = np.maximum(all_ - own * .5, all_ * .15) + 1e-9; snr = float(pw(own / rest).max()); ev.setdefault(nme, []).append((t, float(pw(own.sum())), snr))
    out.append("what goes on: " + ", ".join("%s %.0f" % (k, np.mean(v)) for k, v in sorted(beds.items(), key=lambda q: -np.mean(q[1]))))
    mins = n / SR / 60; out.append("%-28s %5s %6s %7s %7s  %s" % ("sound", "times", "a min", "loud", "over", "takes, shortest gap"))
    for k, v in sorted(ev.items(), key=lambda q: -len(q[1])):
        tt = [q[0] for q in v]; gap = min(np.diff(tt)) if len(tt) > 1 else 0; l_, s_ = mid([q[1] for q in v]), mid([q[2] for q in v]); bad = ("  DROWNED" if s_ < -3 else "") + ("  few takes" if len(v) / mins > 12 and len(files[k]["f"]) < 3 else "")
        out.append("%-28s %5d %6.1f %7.1f %+7.1f  %d, %.2f s%s" % (k, len(v), len(v) / mins, l_, s_, len(files[k]["f"]), gap, bad))
    out += miss
    if mp3:
        os.makedirs(os.path.dirname(os.path.abspath(mp3)), exist_ok=True); w = os.path.join(d, "whole.wav"); x = M[:n].copy(); f = int(.3 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; f = int(2 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write(w, x.astype(np.float32), SR, subtype="PCM_16"); subprocess.run([FF, "-v", "error", "-y", "-i", w, "-b:a", "192k", mp3], check=True); os.remove(w)
    return "\n".join(out)


if __name__ == "__main__":
    A = sys.argv[1:]; mp = None
    if "--mp3" in A: i = A.index("--mp3"); mp = A[i + 1]; del A[i:i + 2]
    for a in A: r = one(a, mp); open(os.path.join(WORK, "mix", a, "report.txt"), "w", encoding="utf-8").write(r + "\n"); print(r)
