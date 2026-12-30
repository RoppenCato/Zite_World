"""Plays the songs into the game's files: out/game/sounds/music_<key>_0.ogg, and an MP3 of each into work/mp3/.
    python music/hall/make.py            all        python music/hall/make.py title hub      some
Two at a time. Nothing here plays anything aloud."""
import subprocess, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from zite import *
import lands, foes, homes, dawn
OUT = os.path.join(STUDIO, "out", "game", "sounds"); META = os.path.join(STUDIO, "work", "meta"); MP = os.path.join(STUDIO, "work", "mp3")


def one(key):
    import io, contextlib
    t = time.time(); f, words, at, rest = SONGS[key]; b = io.StringIO()
    try:
        with contextlib.redirect_stdout(b): s = f()
    except (SystemExit, Exception) as e: import traceback; return key, "!! " + (str(e) if isinstance(e, SystemExit) else traceback.format_exc()[-700:])
    x = s.out; q = facts(x); n = "music_%s_0.ogg" % key; p = os.path.join(OUT, n); g = lin(at - q["loud"]); write(p, x, SR, 3.0 if key.startswith("dawn_") and not rest else 4.5); e = {"f": [n], "g": round(g, 4), "name": words}
    if rest: e["rest"] = rest
    else: e["loop"] = 1
    json.dump(dict(index=e, key=key, music=1, what=words, marks=["S", "T"], secs=[q["sec"]], set="music/hall", facts=q), open(os.path.join(META, "music_%s.json" % key), "w", encoding="utf-8"), ensure_ascii=False)
    os.makedirs(MP, exist_ok=True); w = os.path.join(WORK, "tmp", key + ".wav"); os.makedirs(os.path.dirname(w), exist_ok=True); write(w, x, SR); subprocess.run([FF, "-v", "error", "-y", "-i", w, "-b:a", "192k", "-metadata", "title=" + words, "-metadata", "artist=Zite World", os.path.join(MP, key + ".mp3")], check=True); os.remove(w)
    np.save(os.path.join(WORK, "tmp", key + "_score.npy"), np.array([(a, b_, c, d) for a, b_, c, d in s.score], dtype=object), allow_pickle=True)
    return key, b.getvalue().rstrip() + "\n   %s  %.1f MB, %.0f s of work" % (" ".join("%s %s" % kv for kv in q.items()), os.path.getsize(p) / 2**20, time.time() - t)


if __name__ == "__main__":
    want = sys.argv[1:] or list(SONGS)
    with ProcessPoolExecutor(min(2, len(want)), max_tasks_per_child=1) as ex:
        for f in as_completed([ex.submit(one, k) for k in want]): k, t = f.result(); print("==", k, "\n" + t, flush=True)
