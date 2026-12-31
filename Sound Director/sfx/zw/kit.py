"""The kit every effect of Zite World is built with (Melvin, SD, 2026-12-30): recordings by name, made tones (glass, hum, spark), noise shaped in time and pitch, a room, and the runner that levels and packs.
A sound is a function with @snd over it; `python sfx/zw/<set>.py [names...]` makes the set. Nothing here plays anything.
    @snd("m_fireball_hit", 4, -18.5, far=16, kind="hit")   its name, how many takes, how loud it is played (dB as the ear weighs its loudest 50 ms; the sword's hit is -19.4), and what the game's index needs
    def f(i, r): ...                                        i the take, r its own seeded numbers; gives the samples (48 kHz, one channel)"""
import glob, json, os, sys, re, zlib
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); STUDIO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(STUDIO, "tools"), os.path.join(STUDIO, "music", "hall")]
from lab import *
import band as BD

OUT = os.path.join(STUDIO, "out", "game", "sounds"); META = os.path.join(STUDIO, "work", "meta")
SGS = "C:/dev/SG/Sound Director/sfx/"; GEN = "C:/dev/SG 3D/.claude/worktrees/sound/studios/sound/work/gen/"; LIB = "C:/dev/Baldr/library/sounds/"; OWN = os.path.join(STUDIO, "work", "gen").replace("\\", "/") + "/"
MARK = (("cut/axe", "N"), ("cut/seax", "N"), ("cut/dagger", "N"), ("cut/spear", "N"), ("cut/xshot", "N"), ("cut/arrowhit", "N"), ("cut/woodcrack", "I"), ("cut/cr_", "R"), ("cut/whip", "B"), ("cut/pass", "N"), ("cut/rc", "N"), ("cut/lb", "N"), ("cut/usc", "U"), ("cut/pig", "R"), ("cut/bark_", "B"), ("cut/punch", "P"), ("cut/book", "K"), ("cut/handle", "K"), ("runes/ref/cut", "B"), ("fishing/ref", "B"), ("/work/gen/", "M"), ("VSCO", "S"), ("VCSL", "S"), ("bsb", "B"), ("weather/ref/cut", "B"), ("oga_creature", "R"), ("oga_wood_cracks", "I"), ("squish", "I"), ("lowpunch", "B"), ("meat_", "P"), ("slap_", "B"), ("splat_", "I"), ("bark_", "B"), ("/ships/ref/", "B"), ("qubodup_punch", "P"), ("oga_punch", "P"),
        ("male_grunts", "H"), ("tree_creak", "A"), ("beach_waves", "J"), ("oga_medieval", "N"), ("sse", "U"), ("usc", "U"), ("melee", "Q"), ("swing_", "Q"), ("kenney", "K"), ("rubberduck", "R"), ("wood_chop", "W"))
SEEN = set(); RECIPES = {}


# ---------------------------------------------------------------- recordings by name

@lru_cache(None)
def _where():
    d = {}
    for root in (SGS, GEN):
        for p in glob.glob(root + "**/*.*", recursive=True):
            p = p.replace("\\", "/")
            if p.rsplit(".", 1)[-1] in ("wav", "ogg", "flac", "mp3") and "/out/" not in p and "/_old" not in p and (root == GEN or "/ref/" in p): d.setdefault(os.path.basename(p).split(".")[0], p)
    return d


@lru_cache(None)
def _lib(): return {q["set"] + "/" + q["name"]: q for q in json.load(open(LIB + "index.json", encoding="utf-8"))["sounds"] if q["game"] in ("World", "Western")}


@lru_cache(None)
def _read(p): return read(p)


def raw(name):
    """A recording as it lies: a free file by its name ("bsb_1022", "troll_01"), soundbox's own ("own:slime_2"), or the library's ("lib:weather/lightning:2")."""
    if name.startswith("lib:"):
        _, k, *t = name.split(":"); q = _lib()[k]; p = "C:/dev/Baldr/" + q["files"][(int(t[0]) if t else 0) % len(q["files"])]; SEEN.update(re.findall(r"[A-Z]", q.get("from") or ""))
    elif name.startswith("own:"): p = next(q for e in ("wav", "flac", "ogg") for q in [OWN + name[4:] + "." + e] if os.path.exists(q)); SEEN.add("M")
    else: p = _where()[name]; SEEN.add(next((m for k, m in MARK if k in p), "?" + p))
    return _read(p).copy()


def ref(name, under=-34, lo=0, hi=0, r=1.0, a=None, b=None, tail=.03):
    """From its first real sound (or from second a to b), full, tuned r times as fast."""
    x = raw(name)
    if a is not None: x = x[int(a * SR):int((b or 99) * SR)]
    x = trim(x, under, .002, .03) if a is None else x
    if r != 1: x = rate(x, r)
    if lo: x = highpass(x, lo)
    if hi: x = lowpass(x, hi)
    return norm(fade(x, .001, min(tail, len(x) / SR / 2)), 0)


@lru_cache(None)
def events(name, up=-26, gap=.12, least=.04, lo=0):
    """The separate sounds of a long recording: [(from, to, how loud)] in seconds."""
    x = raw(name); x = highpass(x, lo) if lo else x; e = frames(x, .006, .002); on = e > np.percentile(e, 99.7) * lin(up); L, i = [], 0
    while i < len(on):
        if not on[i]: i += 1; continue
        j = i; quiet = 0
        while j < len(on) and quiet < gap / .002: quiet = 0 if on[j] else quiet + 1; j += 1
        end = j - quiet
        if (end - i) * .002 >= least: L.append((max(0, i * .002 - .004), end * .002 + .02, float(db(e[i:end + 1].max()))))
        i = j + 1
    return L


def bit(name, k, up=-22, gap=.1, least=.03, lo=0, most=9, **q):
    """The k-th of a recording's loudest separate sounds."""
    L = sorted(events(name, up, gap, least, lo), key=lambda e: -e[2]); a, b, _ = L[k % len(L)]; return ref(name, a=a, b=min(b, a + most), **q)


def note(inst, n, v=.8, sec=2.0):
    """One recorded note of the band (Versilian), one channel, struck ones ring, others are let go at `sec`."""
    SEEN.add("S"); m = BD.midi(n) if isinstance(n, str) else n; Z = BD.zones(inst); p, g = min(Z, key=lambda z: abs(z[1] - m)); x, rise = BD.tuned(p, round((m - g) * 100), inst); y = x[:int((sec + .5) * SR)]
    if v < .75: y = BD._softer(y, v)
    return norm(fade(y.mean(1), .002, .45 if BD.KIT[inst].get("ring") else .3), 0) * lin((v - .8) * 26)


def skin(name, i=0): SEEN.add("S"); L = BD.skin(name); return norm(L[i % len(L)].mean(1), 0)


# ---------------------------------------------------------------- made sounds

def T(sec): return np.arange(int(sec * SR)) / SR
def noise(sec, r, pink=1.0):
    n = int(sec * SR); F = np.fft.rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); return norm(np.fft.irfft(F * np.maximum(f, 25) ** (-pink / 2), n), 0)


def tf(x, G, N=1024):
    """Any gain over time and pitch: G(f, t) in dB, f in Hz and t in seconds, laid on in overlapping windows."""
    H = N // 4; w = np.hanning(N + 1)[:N]; n = len(x); p = np.concatenate([np.zeros(N), x, np.zeros(N + H)]); k = (len(p) - N) // H; i = np.arange(k)[:, None] * H + np.arange(N); f = np.fft.rfftfreq(N, 1 / SR); t = (np.arange(k) * H - N / 2) / SR
    F = np.fft.rfft(p[i] * w, axis=1) * lin(np.clip(G(np.maximum(f, 20)[None, :], np.clip(t, 0, n / SR)[:, None]), -100, 40)); y = np.fft.irfft(F, N, axis=1) * w; o = np.zeros(len(p)); 
    for j in range(k): o[j * H:j * H + N] += y[j]
    return o[N:N + n] / 1.5


def curve(t, *pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def env(x, *pts):
    """How loud over time: (second, dB) pairs, straight in dB between."""
    return x * lin(curve(np.arange(len(x)) / SR, *pts))


def whoosh(sec, r, *pts, wide=1.0, pink=.6, amp=None, up=.35):
    """Air that moves: noise through a hill whose top walks through (second, Hz) points; wide in octaves; it swells to `up` of its length, or as `amp` says in (second, dB)."""
    x = noise(sec, r, pink); lf = [(a, np.log2(b)) for a, b in pts]; y = tf(x, lambda f, t: -12 * ((np.log2(f) - curve(t, *lf)) / wide) ** 2); t = T(sec)[:len(y)] / sec
    return norm(env(y, *amp) if amp else y * np.where(t < up, np.sin(np.clip(t / up, 0, 1) * np.pi / 2) ** 2, np.cos(np.clip((t - up) / (1 - up), 0, 1) * np.pi / 2) ** 1.5), 0)


def modes(hz, sec, r, ratios, fall, beat=.0025, soft=1.0):
    """Something struck that rings: its own partials, each a pair a hair apart so that it shimmers; higher ones die sooner."""
    t = T(sec); y = np.zeros(len(t))
    for k, (q, g) in enumerate(ratios):
        f = hz * q
        if f > 15000: continue
        d = fall / (1 + .55 * k * soft); e = np.exp(-t / d * 2.3) * lin(g)
        for s in (-1, 1): y += np.sin(2 * np.pi * f * (1 + s * beat * r.uniform(.4, 1)) * t + r.uniform(0, 6.3)) * e * .5
    return y * np.minimum(1, t / .0012)


GLASS = [(1, 0), (2.32, -7), (4.25, -12), (6.63, -18), (9.38, -25)]; BAR = [(1, 0), (2.756, -9), (5.404, -17), (8.933, -26)]; BELL = [(.5, -9), (1, 0), (1.19, -8), (1.5, -13), (2, -6), (2.74, -14), (3.0, -17), (4.07, -20)]; TINE = [(1, 0), (4.0, -17), (6.27, -24), (10.1, -34)]


def glass(n, sec=1.2, r=None, fall=.8, kind=GLASS): return modes(BD.hz(BD.midi(n)) if isinstance(n, str) else n, sec, r or np.random.default_rng(1), kind, fall)


def twinkle(sec, r, notes, many, lo=0.0, hi=1.0, when=lambda u: u, fall=.35, kind=GLASS, soft=8):
    """Many small glasses touched at random over the time: `when` bends where they gather (u ** 2: early, sqrt: late)."""
    y = np.zeros(int((sec + .8) * SR))
    for _ in range(many):
        a = (lo + (hi - lo) * when(r.random())) * sec; g = modes(BD.hz(BD.midi(notes[r.integers(len(notes))])) * (1 + r.normal(0, .0015)), .7, r, kind, fall * r.uniform(.6, 1.3)); i = int(a * SR); m = min(len(g), len(y) - i); y[i:i + m] += g[:m] * lin(-r.uniform(0, soft))
    return norm(y, 0)


def hum(sec, r, notes, bright=900, breathe=.25, buzz=0.0, rate_=5.0):
    """A held tone of several strings of partials that breathe against each other: power that waits. buzz: how much of a wasp is in it."""
    t = T(sec); y = np.zeros(len(t))
    for n in notes:
        f = BD.hz(BD.midi(n)) if isinstance(n, str) else n
        for d in (-.004, 0, .0035):
            ph = 2 * np.pi * np.cumsum(f * (1 + d) * (1 + .002 * np.sin(2 * np.pi * r.uniform(.3, 1.2) * t + r.uniform(0, 6)))) / SR
            for k in range(1, int(min(28, 9000 / f)) + 1):
                g = 1 / k / np.sqrt(1 + (f * k / bright) ** 4)
                if g > 2e-4: y += np.sin(ph * k + r.uniform(0, 6)) * g
    y = y * (1 - breathe * (.5 + .5 * np.sin(2 * np.pi * rate_ * t + r.uniform(0, 6))))
    if buzz: y = y * (1 - buzz) + norm(y * np.abs(np.sin(np.pi * 50 * t)) ** 3, 0) * np.abs(y).max() * buzz
    return norm(y, 0)


def arcs(sec, r, many=60, lo=900, hi=7500, when=lambda u: u, big=10):
    """Electricity: single tiny snaps, each with a tail of its own, gathering as `when` says."""
    y = np.zeros(int((sec + .1) * SR))
    for _ in range(many):
        d = r.uniform(.002, .02); n = int(d * SR * 3); s = r.standard_normal(n) * np.exp(-np.arange(n) / (d * SR * .5)); i = int(when(r.random()) * sec * SR); m = min(n, len(y) - i); y[i:i + m] += s[:m] * lin(-r.uniform(0, big))
    return norm(band(y, lo, hi, 2), 0)


def zap(sec, r, f0=3200, f1=160, jag=.35, fall=.12, hiss=.3):
    """The stroke of lightning near by: a jagged tone that falls through the whole range in a blink, torn with noise."""
    t = T(sec); k = np.exp(-t / fall); j = np.interp(t, np.arange(0, sec + .004, .003), 1 + jag * r.uniform(-1, 1, len(np.arange(0, sec + .004, .003)))); f = (f1 + (f0 - f1) * k) * j; ph = np.cumsum(f) / SR; s = np.sign(np.sin(2 * np.pi * ph)) * .5 + (2 * (ph % 1) - 1) * .5
    y = (s + hiss * r.standard_normal(len(t))) * np.exp(-t / fall / 1.6); return norm(lowpass(highpass(y, 140), 6500, 2), 0)


def boom(sec, hz0=130, hz1=42, fall=.25): t = T(sec); f = hz1 + (hz0 - hz1) * np.exp(-t / .045); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / fall) * np.minimum(1, t / .0015)


def blast(sec, r, bright=6000, dark=260, fall=.35, first=.05):
    """A burst of hot air: all pitches at once, the high ones gone first."""
    return norm(tf(noise(sec, r, .7), lambda f, t: -8.7 * t / (fall * np.clip((900 / f) ** .45, .3, 1.7)) - 10 * np.log10(1 + (f / (dark + bright * np.exp(-t / first / 2.5))) ** 2), 512) * np.minimum(1, T(sec)[:int(sec * SR)] / .0008), 0)


@lru_cache(None)
def _ir(sec, dark, pre, seed):
    r = np.random.default_rng(seed); n = int(sec * 1.2 * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for a, b, k in ((90, 400, 1.0), (400, 1500, .95), (1500, 4500, .7), (4500, 12000, .4)): y += band(r.standard_normal(n), a, b, 3) * np.exp(-6.9 * t / (sec * k)) / np.sqrt(1 + (a / dark) ** 2)
    y *= np.minimum(1, t / .012); y = np.concatenate([np.zeros(int(pre * SR)), y]); y /= np.sqrt((y ** 2).sum())
    for i in range(6): y[int((pre + .004 + .006 * i + r.uniform(0, .003)) * SR)] += .2 * .8 ** i
    return y


def hall(x, sec=.9, wet=-9, dark=5000, pre=.008, seed=3):
    """The sound in a room: wet dB under it. The tail is kept."""
    h = _ir(sec, dark, pre, seed); n = len(x) + len(h); m = int(2 ** np.ceil(np.log2(n))); w = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:n]; y = np.zeros(n); y[:len(x)] = x; return y + w * lin(wet)


def drive(x, k=1.6): return np.tanh(norm(x, 0) * k) / np.tanh(k)
def air(x, g=-20, f=5500):
    """Puts back what a recording of 8 kHz lacks: the upper partials of its own top."""
    h = highpass(np.tanh(highpass(norm(x, 0), 2000) * 4), f); return x + lowpass(h, 14000) * lin(g) * np.abs(x).max()


def strike(x, tail, hold=0.0): t = np.arange(len(x)) / SR; return fade(x * np.exp(-np.maximum(0, t - hold - .01) / tail * 1.15), .0006, .02)
def over(x, sec, r):
    """A stretch of a longer recording, taken where it is lively; laid end over end if it is too short."""
    n = int(sec * SR)
    while len(x) < n + SR // 2: c = min(len(x) // 3, SR // 3); w = np.linspace(0, 1, c); x = np.concatenate([x[:-c], x[-c:] * np.sqrt(1 - w) + x[:c] * np.sqrt(w), x[c:]])
    a = int(r.integers(0, len(x) - n)); return norm(fade(x[a:a + n], .01, .02), 0)


def steady(x, k=.6, w=.15):
    """Evens a recording out by k (1: flat)."""
    e = np.sqrt(np.convolve(x * x, np.hanning(int(w * SR)) / np.hanning(int(w * SR)).sum(), "same")) + 1e-4 * np.abs(x).max(); return norm(x * (e / np.median(e)) ** -k, 0)


def mix(*parts, sec=None):
    """Layers: (sound, at which second, dB). As long as they need, or `sec`."""
    sec = sec or max(a + len(x) / SR for x, a, _ in parts); return lay(sec, *parts)


def notes(*L, gap=.09, inst="harp", v=.8, sec=1.8, curve_=0.0):
    """A run of recorded notes, one after the other."""
    return mix(*[(note(inst, n, v, sec), gap * i, curve_ * i) for i, n in enumerate(L)])


def turned(x): return x[::-1].copy()
def pick(L, i): return L[i % len(L)]


# ---------------------------------------------------------------- the runner

FLAT = False
# A set that says kit.FLAT = True has its loudness in the files, and its rows say 1.0. Godot lifts a sound that is nearer than `far` metres (20 log(far / distance)) until it stands at max_db, 0: whatever a row says, near by it is
# played at the file's own full level (measured 2026-12-30: ten to fourteen dB above its row). With the loudness in the file it is as loud as meant up to `far` metres, and fades beyond.


def snd(name, takes=3, at=-22, **how):
    """how: near (how loud close up, in the file itself: whatever is nearer than `far` stands at the file's own level, whatever its row says), far, spread, bus, loop, kind (hit: loud within 25 ms), what (in plain words), hold (kept as long as it is), q (packing)."""
    def put(f): RECIPES[name] = (f, takes, at, how); return f
    return put


def _one(job):
    name, i = job; f = RECIPES[name][0]; how = RECIPES[name][3]; SEEN.clear(); r = np.random.default_rng(zlib.crc32((name + str(i)).encode()))
    try: x = np.asarray(f(i, r), float)
    except Exception as e: return name, i, None, ["%s: %s line %s" % (type(e).__name__, str(e)[:90], e.__traceback__.tb_next.tb_lineno if e.__traceback__.tb_next else "?")]
    x = np.nan_to_num(x); x = highpass(x, 38) if x.ndim == 1 else x
    if how.get("kind") == "hit": e = frames(x, .005, .001); j = int(np.nonzero(e > e.max() * .3)[0][0]); x = x[max(0, int((j * .001 - .005) * SR)):]
    if not how.get("loop"): x = trim(x, -58, .001, .02); x = fade(x, .0004 if how.get("kind") == "hit" else .002, .06 if len(x) > .5 * SR else .02)
    return name, i, norm(x, 0).astype(np.float32), sorted(SEEN)


def run(argv=None, workers=5):
    argv = sys.argv[1:] if argv is None else argv; want = [n for n in RECIPES if RECIPES[n][0].__module__ == "__main__" and (not argv or any(re.fullmatch(a.replace("*", ".*"), n) for a in argv))]; jobs = [(n, i) for n in want for i in range(RECIPES[n][1])]
    os.makedirs(OUT, exist_ok=True); os.makedirs(META, exist_ok=True); got = {}
    with ProcessPoolExecutor(workers) as ex:
        for n, i, x, seen in ex.map(_one, jobs, chunksize=2): got.setdefault(n, []).append((x, seen)) if x is not None else i == 0 and print("!!", n, i, seen[0], flush=True)
    for n in [n for n in want if len(got.get(n, [])) == RECIPES[n][1]]: finish(n, [x.astype(float) for x, _ in got[n]], sorted({s for _, q in got[n] for s in q}), *RECIPES[n][1:], doc=(RECIPES[n][0].__doc__ or "").strip())


def finish(n, X, marks, takes, at, how, doc=""):
    """Every take of a sound equally loud to the ear, its peak under -1.5 dB, and beside it the number that says how loud the game plays it."""
    loop_ = how.get("loop"); L = [float(db(np.sqrt((weighted(x) ** 2).mean()))) if loop_ else loud50(x) for x in [x if x.ndim == 1 else x.mean(1) for x in X]]; head_ = [-1.5 - float(db(np.abs(x).max())) for x in X]; to = min(l + h for l, h in zip(L, head_)); g = lin(at - to); note_ = []
    if g > 1.35:       # too thin a peak: held a little, so that it can be as loud as it should
        X = [np.tanh(norm(x, 0) * 2.2) / np.tanh(2.2) for x in X]; L = [loud50(x) for x in X]; to = min(l - 1.5 - float(db(np.abs(x).max())) for l, x in zip(L, X)); g = lin(at - to); note_.append("held")
    if how.get("near") is not None and how["near"] > to + .3 and how.get("round"):       # its first peak rounded off, `round` times over: a slap is a millisecond of peak and hardly any loudness
        d = how["round"]; X = [np.tanh(norm(x, 0) * d) / np.tanh(d) for x in X]; L = [loud50(x) for x in X]; to = min(l - 1.5 - float(db(np.abs(x).max())) for l, x in zip(L, X)); g = lin(at - to); note_.append("rounded")
    X = [x * lin(to - l) for x, l in zip(X, L)]; files = []; size = 0
    for p in glob.glob(os.path.join(glob.escape(OUT), n + "_[0-9]*.ogg")):
        if re.fullmatch(re.escape(n) + r"_\d+\.ogg", os.path.basename(p)): os.remove(p)
    flat = g if FLAT and "far" in how and not how.get("loop") else 1.0; far_ = how.get("far")
    if how.get("near") is not None: far_ = round(far_ * g * how.get("reach", 1.4), 1); flat = min(1.0, lin(how["near"] - to)); g = flat      # so loud close up, and it fades from `reach` times as far as it did
    g = g / flat
    for i, x in enumerate(X): f = "%s_%d.ogg" % (n, i); p = os.path.join(OUT, f); write(p, x * flat, SR, how.get("q", 4)); files.append(f); size = max(size, os.path.getsize(p))
    M = [measure(x if x.ndim == 1 else x.mean(1)) for x in X]; late = []
    for x in [x if x.ndim == 1 else x.mean(1) for x in X]: e = frames(x, .005, .001); late.append(round(float(np.nonzero(e > e.max() * .7)[0][0]) * .001, 3))
    e = {"f": files, "g": round(g, 4)}; e.update({k: how[k] for k in ("bus", "spread", "far", "loop") if k in how}); e.update({"far": far_} if far_ else {})
    if how.get("kind") == "hit" and max(late) > .025: note_.append("LATE %s" % late)
    if size > 60 * 1024 and not loop_: note_.append("BIG %d KB" % (size // 1024))
    if g > 1.4: note_.append("TOO QUIET g %.2f" % g)
    json.dump(dict(index=e, what=how.get("what") or doc.split("\n")[0], marks=marks, secs=[round(len(x) / SR, 2) for x in X], late=late, centre=[m["centre"] for m in M], bands=M[0]["bands"], at=at, set=os.path.basename(sys.argv[0])), open(os.path.join(META, n + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("%-26s x%d g %.3f %4.1fs late %.3f mid %5d | %s | %s %s" % (n, len(X), g, len(X[0]) / SR, max(late), M[0]["centre"], " ".join("%2d" % b for b in M[0]["bands"]), "".join(marks), " ".join(note_)), flush=True)
