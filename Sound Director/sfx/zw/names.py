"""Writes the list of what a set holds, for the notes: python sfx/zw/names.py spells steel ..."""
import glob, json, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "work", "meta")
for s in sys.argv[1:]:
    print("\n| `%s.py` | Takes | Seconds | What it is |\n| --- | --- | --- | --- |" % s)
    for p in sorted(glob.glob(D + "/*.json")):
        m = json.load(open(p, encoding="utf-8"))
        if m["set"] == s + ".py": print("| `%s` | %d%s | %.1f | %s |" % (os.path.basename(p)[:-5], len(m["index"]["f"]), " loop" if m["index"].get("loop") else "", max(m["secs"]), m["what"]))
