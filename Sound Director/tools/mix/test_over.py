"""Is a sound heard over the running game, without a new recording? Lays it (at its level in the index) over a recording's own tape at many places and asks how far it stands over what was there.
    python tools/mix/test_over.py after_warrior5 [--loud 1.0] drop_rare "drop_*"
For each: its loudest 50 ms and 0.4 s, and how far its best octave stands over the rest: at the middle of 40 places, and at the worst tenth of them. Over +6 one cannot miss it, under -3 it is drowned."""
import json, re
from measure import *


def main(A):
    loud = 1.0
    if "--loud" in A: i = A.index("--loud"); loud = float(A[i + 1]); del A[i:i + 2]
    d = os.path.join(STUDIO, "work", "mix", A[0]); I = json.load(open(os.path.join(S, "index.json"), encoding="utf-8"))["sounds"]; P = [tape(d, k).mean(1) * g for k, g in BUS.items()]; n = min(map(len, P)); rest = bands(sum(p[:n] for p in P)); r = np.random.default_rng(5)
    M = {q: json.load(open(os.path.join(STUDIO, "work", "meta", q + ".json"), encoding="utf-8")) for q in (os.path.basename(p)[:-5] for p in __import__("glob").glob(os.path.join(STUDIO, "work", "meta", "*.json")))}
    for a in A[1:]:
        for q in [k for k in M if re.fullmatch(a.replace("*", ".*"), k) and "index" in M[k] and not M[k].get("music")]:
            e = I.get(q, M[q]["index"]); e = M[q]["index"] if q not in I else e; x = read(os.path.join(S, e["f"][0])); x = (x if x.ndim == 1 else x.mean(1)) * e["g"] * loud * BUS["world" if e.get("bus") == "World" else "effects"]; w = weighted(x); b = bands(np.pad(x, (int(.1 * SR),) * 2)); k = b.shape[1]; o = []
            for _ in range(40): s = int(r.integers(5, rest.shape[1] - k - 5)); z = rest[:, s:s + k]; o.append(float((10 * np.log10(b[:, :z.shape[1]] + 1e-14) - 10 * np.log10(z + 1e-14)).max()))
            print("%-24s %5.1f s  loud %6.1f  0.4 s %6.1f   over %+5.1f, at worst %+5.1f" % (q, len(x) / SR, db(frames(w, .05, .01).max()), db(frames(np.pad(w, (0, SR // 2)), .4, .05).max()), np.median(o), np.percentile(o, 10)))


if __name__ == "__main__": main(sys.argv[1:])
