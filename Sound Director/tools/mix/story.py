"""A listening file told in order: sounds at their seconds, each at its level in the game's index and through the game's sliders, over a recording of the running game or over nothing.
    from story import tell;  tell("out/x.mp3", [(1.0, "drop_rare"), (2.1, "drop_land"), ...], under="after_warrior5", start=8, sec=30)
A name may carry its take (drop_rare:1) and a third number, how loud it is asked for. Nothing here plays anything."""
import json, subprocess
from measure import *


def tell(out, L, under="", start=0.0, sec=None, up=0.0, pan=()):
    I = json.load(open(os.path.join(S, "index.json"), encoding="utf-8")); X = []
    for q in L:
        n, _, k = q[1].partition(":"); e = I["sounds"].get(n) or I["music"][n]; f = e["f"][int(k or 0) % len(e["f"])]; p = os.path.join(S, f) if os.path.exists(os.path.join(S, f)) else os.path.join(GAME, f); x = read(p, sf.info(p).channels == 1); x = x if x.ndim == 2 else np.stack([x, x], 1)
        x = x * e["g"] * (q[2] if len(q) > 2 else 1.0) * (BUS["music"] if n in I["music"] else BUS["world" if e.get("bus") == "World" else "effects"]); m = q[3] if len(q) > 3 else None
        if m and e.get("loop"): x = np.concatenate([x] * int(np.ceil(m * SR / len(x))))[:int(m * SR)]; f_ = int(min(1.5, m / 4) * SR); x[:f_] *= np.linspace(0, 1, f_)[:, None]; x[-f_:] *= np.linspace(1, 0, f_)[:, None]
        X.append((q[0], x))
    sec = sec or max(a + len(x) / SR for a, x in X) + .3; y = np.zeros((int(sec * SR), 2))
    if under: d = os.path.join(STUDIO, "work", "mix", under); P = [tape(d, k)[int(start * SR):int((start + sec) * SR)] * g for k, g in BUS.items()]; z = sum(P); y[:len(z)] += z; f_ = SR // 2; y[:f_] *= np.linspace(0, 1, f_)[:, None]; y[-2 * f_:] *= np.linspace(1, 0, 2 * f_)[:, None]
    for a, x in X: i = int(a * SR); m = min(len(x), len(y) - i); y[i:i + m] += x[:m]
    y *= lin(up); top = np.abs(y).max(); y = y if top < .94 else np.where(np.abs(y) > .7, np.sign(y) * (.7 + .24 * np.tanh((np.abs(y) - .7) / .24)), y)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); w = out + ".wav"; sf.write(w, y.astype(np.float32), SR, subtype="PCM_16"); subprocess.run([FF, "-v", "error", "-y", "-i", w, "-b:a", "192k", out], check=True); os.remove(w); print(out, "%.0f s, top %.1f dB" % (len(y) / SR, float(db(top))))
