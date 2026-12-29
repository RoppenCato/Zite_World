"""What was told to the game by voice (N in the game), for Claude to read and to answer. The same for a Godot game and one in a browser.

  python tools/reports.py                          those not yet read, and those sent back: words, place, what was near, faults, pictures
  python tools/reports.py all                      every one, a line each
  python tools/reports.py show <id>                one, with all that is known of it
  python tools/reports.py sheet <id> <out.jpg>     its pictures on one sheet: before, at the press, meanwhile, at the end (needs Pillow)
  python tools/reports.py mark <id> read|mended|asked ["the answer"]      the player sees it in the game, under Reports
  python tools/reports.py clear                    the mended ones out of the folder (on Windows into the Recycle Bin). First see that the words and the answer stand in docs/
  python tools/reports.py take <file.json>         reports a browser saved as one file, laid where the others lie
  python tools/reports.py words <folder>           writes one voice out now
  python tools/reports.py whisper                  whether Whisper is here, and what to fetch when it is not

An id may be shortened as long as only one begins or ends so. The folder is reports/ beside the game in the main folder of the repository, or REPORTS=<folder>. It is never committed.
Without Whisper everything else works: the voice files are kept, and are written out the day it is there.
"""
import base64, json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATES = ("new", "read", "mended", "asked", "good", "again")
WIN = os.name == "nt"


def main_folder():
    """The game's own folder; from a git worktree the one it belongs to, so that all read the same reports."""
    try:
        r = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True)
        if r.returncode == 0:
            return Path(r.stdout.strip()).parent
    except OSError:
        pass
    return HERE.parent


HOME = main_folder()


def folder():
    if os.environ.get("REPORTS"):
        return Path(os.environ["REPORTS"])
    for p in (Path.cwd() / "reports", HERE.parent / "reports", HOME / "reports"):
        if p.is_dir():
            return p
    return HOME / "reports"


ROOT = folder()


def read(p):
    return json.loads((p / "report.json").read_text(encoding="utf8"))


def write(p, d):
    new = p / "report.json.new"
    new.write_text(json.dumps(d, ensure_ascii=False, indent="\t"), encoding="utf8")
    new.replace(p / "report.json")


def every():
    return [(p, read(p)) for p in sorted(ROOT.iterdir()) if (p / "report.json").exists()] if ROOT.is_dir() else []


def one(want):
    L = [q for q in every() if q[0].name.startswith(want) or q[0].name.endswith(want)]
    if len(L) != 1:
        sys.exit(f"{len(L)} reports are called {want}")
    return L[0]


# ---------------------------------------------------------------- Whisper

def whisper():
    """(the program, the model), or None. Looked for in $WHISPER, engine/whisper of this game and of its neighbours, and on the PATH."""
    places = [os.environ.get("WHISPER"), HERE.parent / "engine/whisper", HOME / "engine/whisper", HOME.parent / "Baldr/engine/whisper", "C:/dev/Baldr/engine/whisper", "C:/dev/SG 3D/engine/whisper"]
    if HOME.parent.is_dir():
        places += sorted(HOME.parent.glob("*/engine/whisper"))
    exe = "whisper-cli.exe" if WIN else "whisper-cli"
    model = None
    for q in places:
        if not q or not Path(q).is_dir():
            continue
        q = Path(q)
        models = sorted((m for d in (q / "model", q / "models", q) if d.is_dir() for m in d.glob("ggml-*.bin")), key=lambda m: -m.stat().st_size)
        program = next((p for p in (q / "bin/Release" / exe, q / "Release" / exe, q / "bin" / exe, q / exe) if p.is_file()), None) or shutil.which("whisper-cli")
        if program and models:
            return Path(program), models[0]
    return None


FETCH = """Whisper is not on this computer, so the voices are kept as sound files and not yet written out. To have it (free, MIT licence, works without the net afterwards), ask the owner first, then:
  1. the program, 9 MB: whisper-bin-x64.zip from https://github.com/ggml-org/whisper.cpp/releases, unpacked so that engine/whisper/bin/Release/whisper-cli.exe is there
  2. a model from https://huggingface.co/ggerganov/whisper.cpp, laid in engine/whisper/model/ : ggml-large-v3-turbo-q5_0.bin (548 MB, hears best, many languages)
     or ggml-base.en-q5_1.bin (57 MB, English only, quick, more mistakes)
  engine/ is not committed. Or set WHISPER=<a folder that has both>. Then `python tools/reports.py` writes out all that wait."""


def as_wav(p):
    """The voice as something Whisper reads. A browser that could not make a wav sent what it had: ffmpeg turns it, if there is one."""
    if (p / "voice.wav").exists():
        return p / "voice.wav"
    for k in ("voice.webm", "voice.mp4"):
        if (p / k).exists():
            f = shutil.which("ffmpeg") or next((str(q) for q in (Path("C:/dev/ffmpeg/bin/ffmpeg.exe"),) if q.exists()), None)
            if not f:
                print(f"   {p / k}: ffmpeg is needed to read it", file=sys.stderr)
                return None
            subprocess.run([f, "-v", "error", "-y", "-i", str(p / k), "-ar", "16000", "-ac", "1", str(p / "voice.wav")], check=False)
            return p / "voice.wav" if (p / "voice.wav").exists() else None
    return None


def words(p, d=None):
    """The voice as words, on this computer, at a low priority so that the game does not feel it (at the very lowest a busy computer never came to it)."""
    d = d or read(p)
    if d.get("words") is not None:
        return d
    j = p / "words.json"
    if not j.exists():
        w, v = whisper(), as_wav(p)
        if not w or not v:
            return d
        low = {"creationflags": subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW} if WIN else {"preexec_fn": lambda: os.nice(15)}
        lang = "en" if ".en" in w[1].name else "auto"
        # -sns: nothing but speech; -ojf: with how sure it was of each piece
        with open(p / "words.log", "w", encoding="utf8", errors="replace") as log:
            subprocess.run([str(w[0]), "-m", str(w[1]), "-f", str(v), "-l", lang, "-t", "4", "-np", "-nt", "-sns", "--prompt", str(d.get("names") or ""), "-ojf", "-of", str(p / "words")], stdout=log, stderr=log, **low)
    if j.exists():
        t = json.loads(j.read_text(encoding="utf8", errors="replace"))
        d = read(p)      # it may have been marked meanwhile
        d.update(words="".join(s["text"] for s in t.get("transcription", [])).strip(), lang=t.get("result", {}).get("language", ""))
        d.pop("nowhisper", None)
        write(p, d)
    return d


def doubtful(p):
    """The words Whisper itself was in doubt of: a word is as sure as its weakest piece."""
    j = p / "words.json"
    if not j.exists():
        return []
    L = []
    for s in json.loads(j.read_text(encoding="utf8", errors="replace")).get("transcription", []):
        for t in s.get("tokens", []):
            x = t["text"]
            if x.startswith("[_"):
                continue
            if x.startswith(" ") or not L:
                L.append([x.strip(), t["p"]])
            elif re.match(r"\w", x):
                L[-1] = [L[-1][0] + x, min(L[-1][1], t["p"])]
    return [f"{w} ({round(q * 100)}%)" for w, q in L if q < 0.55 and re.search(r"\w{3}", w)]


def unsure(p, d):
    if d.get("typed"):
        return ""
    if d.get("loud", 1) < 0.006:
        return "the microphone heard nothing"
    if d.get("loud", 1) < 0.05:
        return "very low voice: the words may be wrong"
    L = doubtful(p)
    return "not sure of: " + ", ".join(L) if L else ""


# ---------------------------------------------------------------- told

KNOWN = {"id", "state", "words", "typed", "lang", "seconds", "loud", "when", "game", "version", "size", "ratio", "agent", "names", "page", "fps", "worst", "p", "yaw", "eye", "place", "doing", "board", "near", "trail", "keys", "faults", "after", "answer",
         "nowhisper", "written"}


def tell(p, d, whole=False):
    print(f"\n== {p.name}  [{d.get('state')}]  {d.get('seconds', '?')} s{', ' + d['lang'] if d.get('lang') else ''}{', written, not spoken' if d.get('typed') else ''}")
    voice = any((p / f"voice.{k}").exists() for k in ("wav", "webm", "mp4"))
    print(f"   \"{d['words']}\"" if d.get("words") else "   (only pictures)" if d.get("words") == "" else "   (the voice is kept but not written out: python tools/reports.py whisper)" if voice else "   (no voice)")
    if unsure(p, d):
        print(f"   ?? {unsure(p, d)}")
    if d.get("answer"):
        print(f"   answered before: {d['answer']}")
    print(f"   at {d.get('p')} {d.get('place') or ''}{'; doing ' + str(d['doing']) if d.get('doing') else ''}{'; board ' + str(d['board']) if d.get('board') else ''}")
    more = {k: v for k, v in d.items() if k not in KNOWN and v not in (None, "", [], {})}
    if more:
        print("   " + "; ".join(f"{k} {json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v}" for k, v in more.items())[: 4000 if whole else 500])
    print(f"   {d.get('fps', '?')} frames a second, the worst lately {d.get('worst', '?')} ms, {d.get('size')}; version {d.get('version') or '?'}{'; ' + d['agent'] if whole and d.get('agent') else ''}")
    if d.get("near"):
        print("   near: " + "; ".join(f"{q[1]} {q[0]} m" + (f" ({q[3]})" if len(q) > 3 else "") for q in d["near"][: 14 if whole else 6]))
    for q in d.get("faults") or []:
        print(f"   FAULT x{int(q['n'])} {q['where']}: {q['what']}")
    if whole:
        print("   keys: " + " ".join(f"{q[0]:.1f}:{q[1]}" for q in d.get("keys") or []))
        print("   way (second, x, y, z, faces, ...):")
        for q in d.get("trail") or []:
            print("     ", *q)
        print("   after:", json.dumps(d.get("after"), ensure_ascii=False)[:900])
    print("   pictures: " + ", ".join(q.name for q in pictures(p)) + f"\n   in {p}")


def pictures(p):
    b = sorted(p.glob("before_*.jpg"), key=lambda q: -int(q.stem.split("_")[1]))
    return [q for q in b + [p / "at.jpg"] + sorted(p.glob("while_*.jpg")) + [p / "end.jpg"] if q.exists()]


def sheet(p, out):
    from PIL import Image, ImageDraw
    L = pictures(p)
    if not L:
        sys.exit("it has no pictures")
    w = 860
    I = [Image.open(q).convert("RGB") for q in L]
    if I[0].height > I[0].width:
        w = 360      # a phone held upright
    I = [i.resize((w, round(w * i.height / i.width))) for i in I]
    h = max(i.height for i in I)
    cols = (2 if len(I) < 9 else 3) if w > 400 else min(6, len(I))
    o = Image.new("RGB", (w * cols, h * -(-len(I) // cols)))
    for n, (q, i) in enumerate(zip(L, I)):
        o.paste(i, (n % cols * w, n // cols * h))
        ImageDraw.Draw(o).text((n % cols * w + 10, n // cols * h + 8), q.stem, fill="white", stroke_width=2, stroke_fill="black")
    o.save(out, quality=88)
    print(out)


def away(p):
    if WIN:
        q = str(p).replace("'", "''")
        subprocess.run(["powershell", "-NoProfile", "-c", "Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory('" + q + "', 'OnlyErrorDialogs', 'SendToRecycleBin')"], check=True)
    else:
        to = ROOT / "mended"
        to.mkdir(exist_ok=True)
        shutil.move(str(p), str(to / p.name))


def take(f):
    t = json.loads(Path(f).read_text(encoding="utf8"))
    ROOT.mkdir(parents=True, exist_ok=True)
    for r in t["list"]:
        if not re.fullmatch(r"[\d_-]{10,30}", r["id"]):
            continue
        p = ROOT / r["id"]
        if (p / "report.json").exists():
            print(f"{r['id']}  is here already")
            continue
        p.mkdir(exist_ok=True)
        for n, b in r["files"].items():
            if re.fullmatch(r"[a-z0-9_]+\.(jpg|wav|webm|mp4|save)", n):
                (p / n).write_bytes(base64.b64decode(b))
        write(p, r["d"])
        print(f"{r['id']}  taken in")


def go(a):
    if not a:
        L = [(p, words(p, d)) for p, d in every() if d.get("state") in ("new", "again")]
        for p, d in L:
            tell(p, d)
        f = ROOT / "faults.txt"
        if f.exists():
            print(f"\nFaults the game noted by itself, the last of them ({f}):\n" + "\n".join(f.read_text(encoding="utf8").splitlines()[-12:]))
        n = {}
        for _, d in every():
            n[d.get("state")] = n.get(d.get("state"), 0) + 1
        print(f"\n{len(L)} to read; in all: " + (", ".join(f"{v} {k}" for k, v in n.items()) or "none") + f"   ({ROOT})")
        if any(d.get("words") is None for _, d in L) and not whisper():
            print("\n" + FETCH)
    elif a[0] == "all":
        for p, d in every():
            print(f"{p.name}  {d.get('state', ''):7} {str(d.get('place') or ''):16.16} {str(d.get('words'))[:110]}")
    elif a[0] == "show":
        p, d = one(a[1])
        tell(p, words(p, d), True)
    elif a[0] == "sheet":
        sheet(one(a[1])[0], a[2])
    elif a[0] == "mark" and len(a) > 2 and a[2] in STATES[1:4]:      # "good" and "again" are the player's to say
        p, d = one(a[1])
        d["state"] = a[2]
        if len(a) > 3:
            d["answer"] = a[3]
        write(p, d)
        print(p.name, a[2], d.get("answer", ""))
    elif a[0] == "clear":
        for p, d in every():
            if d.get("state") not in ("mended", "good"):
                print(f"{p.name}  stays: {d.get('state')}")
                continue
            away(p)
            print(f"{p.name}  {'is still there' if p.exists() else 'taken away'}: {str(d.get('words'))[:90]}")
    elif a[0] == "take":
        take(a[1])
    elif a[0] == "words":
        p = Path(a[1])
        print(words(p).get("words"))
    elif a[0] == "whisper":
        w = whisper()
        print(f"{w[0]}\n{w[1]}" if w else FETCH)
    else:
        print(__doc__)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    go(sys.argv[1:])
