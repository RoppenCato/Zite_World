"""What was sung and how often a voice cried, from a recording's list (record.sh):
    python tools/mix/songs.py now_grind now_boss_zithrael        [voice ...]
For each scene: which song from when to when, how much of the time he was in a fight, how much of that with a song; then each voice with a pause of its own (gap) against its shortest."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); STUDIO = os.path.dirname(os.path.dirname(HERE))


def one(name):
    I = json.load(open(os.path.join(STUDIO, "out", "game", "sounds", "index.json"), encoding="utf-8"))["sounds"]; L = [l.rstrip("\n").split("\t") for l in open(os.path.join(STUDIO, "work", "mix", name, "list.txt"), encoding="utf-8")]
    beds = [(float(p[0]), (p[3].split() + ["-"])[1], len(p) > 4 and p[4] == "fight") for p in L if len(p) > 3 and p[1] == "beds"]; print("== %s  %.0f s" % (name, beds[-1][0])); a, k = beds[0][0], beds[0][1]
    for t, m, _ in beds[1:] + [(beds[-1][0], None, 0)]:
        if m != k: print("  %5.0f - %4.0f s  %s" % (a, t, "no song" if k == "-" else k)); a, k = t, m
    f = [m != "-" for _, m, x in beds if x]
    if f: print("  in a fight %.0f %% of the time; a song in %.0f %% of that" % (100 * len(f) / len(beds), 100 * sum(f) / len(f)))
    ev = {}
    for p in L:
        if len(p) == 6 and "gap" in I.get(p[1], {}): ev.setdefault(p[1], []).append(float(p[0]))
    for n, t in sorted(ev.items(), key=lambda q: -len(q[1]))[:12]:
        g = min((b - a for a, b in zip(t, t[1:])), default=99); print("  %-30s %3d times, %.1f a minute, shortest pause %.2f s of %.2f%s" % (n, len(t), len(t) * 60 / beds[-1][0], g, I[n]["gap"], "  !! TOO SOON" if g < I[n]["gap"] - .04 else ""))


if __name__ == "__main__":
    for n in sys.argv[1:]: one(n)
