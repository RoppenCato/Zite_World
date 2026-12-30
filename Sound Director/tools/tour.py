"""Many short sounds one after the other in one MP3, each as loud as the game plays it, so that a whole drop can be heard at one press. Nothing here plays anything.
    python tools/tour.py out/<drop>/<name>.mp3 [--gap .45] [--loops 3.5] name name:2 "pattern*" ..."""
import json, os, re, subprocess, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *
args = sys.argv[1:]; out = args.pop(0); gap = .45
if args and args[0] == "--gap": args.pop(0); gap = float(args.pop(0))
long = 3.5
if args and args[0] == "--loops": args.pop(0); long = float(args.pop(0))      # how many seconds of what goes round
G = os.path.join(STUDIO, "out", "game", "sounds"); I = json.load(open(os.path.join(G, "index.json"), encoding="utf-8"))["sounds"]; L = []; said = []
for a in args:
    n, _, k = a.partition(":")
    for m in ([n] if n in I else [q for q in I if re.fullmatch(n.replace("*", ".*"), q)]):
        e = I[m]; f = e["f"][int(k or 0) % len(e["f"])]; p = os.path.join(G, f)
        if not os.path.exists(p): continue
        x = read(p) * e["g"]; x = x[:int(long * SR)] if e.get("loop") else x; x = fade(x, .001, .4) if e.get("loop") else x; said.append("%d:%04.1f %s" % (sum(map(len, L)) // SR // 60, sum(map(len, L)) / SR % 60, m)); L += [x, np.zeros(int(gap * SR))]
x = np.concatenate(L); x = x * min(4.0, lin(-1.5) / np.abs(x).max()); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); w = out + ".wav"; write(w, x, SR); subprocess.run([FF, "-v", "error", "-y", "-i", w, "-b:a", "160k", out], check=True); os.remove(w)
open(out[:-4] + ".txt", "w", encoding="utf-8").write("\n".join(said) + "\n"); print(out, "%.0f s, %d sounds" % (len(x) / SR, len(said)))
