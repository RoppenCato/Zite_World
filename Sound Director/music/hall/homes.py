"""The hubs' own songs: smaller than the zones', in the zone's key or its friendly neighbour, played by the few who sit there of an evening (Melvin, SD, 2026-12-30)."""
from zite import *
import lands as L


def home(key, title, bpm, per, A, B, ca, cb, one_, two, three, root, plucked="harp", fig=None, step=.5, lo=43, second=("kalimba", None), beat=None, bstep=.5, minor=False, bass="r.f.", binst="bass", hall=1.6, dark=4600, long=True, choir=0, low_=0, seed=300, group=4, at=-29.0, more=False):
    """one_, two, three: (instrument, octaves, how loud) who leads the first tune, who takes it over, who plays the second."""
    def write_():
        i4 = " ".join((ca.split()[:1] + cb.split()[3:4]) * 2); o4 = " ".join(cb.split()[:1] + ca.split()[-2:-1] + ca.split()[-1:] * 2)
        F = Form("in: %s | a: %s | a2: %s | b: %s | %s a3: %s | b2: %s | %s a4: %s | out: %s" % (i4, ca, ca, cb, "b1: %s |" % cb if long else "", ca, cb, "c: %s | c2: %s | b3: %s |" % (ca, cb, cb) if more else "", ca, o4)); s = begin(key, bpm, F, per, seed)
        s.part("one", 0, .1, -7); s.part("two", -1.5, -.25, -7); s.part("three", -.5, .2, -6); s.part("pl", -5, -.35, -8); s.part("se", -9, .4, -8); s.part("cel", -10, .35, -5); s.part("pad", -14, 0, -5); s.part("ch", -9, 0, -3, wide=.9); s.part("bass", -7.5, 0, -13); s.part("drum", -10, .05, -9)
        big = [n for n in F.at if n not in ("in", "out")]; f = fig or "0 2 3 4 3 2"; pluck(s, "pl", plucked, F("in", *big), f, step, .72, lo, 2.2, group=group); pluck(s, "pl", plucked, F("out")[:3], f, step, .6, lo, 2.2, group=group); zite_call(s, "cel", "celesta", 1, root, .7, per / 4 if per != 6 else 3, per - 3 if per == 4 else 0, minor)
        play = lambda who, part, text, bars, v=.82: sing(s, part, who[0], text, bars, v + who[2], 8, who[1])
        play(one_, "one", A, F.a); play(two, "two", A, F.a2); play(three, "three", B, F.b)
        if long: play(two, "two", B, F.b1, .78); play(three, "three", B, F.b1, .7)
        play(one_, "one", A, F.a3, .8); play(two, "two", A, F.a3, .76); play(three, "three", B, F.b2); sing(s, "cel", "celesta", B, F.b2, .7, 8, 1 if max(n for n in _tops(B)) < 80 else 0); play(one_, "one", A, F.a4, .8)
        if more:       # another round: the low strings sing it, the first two answer each other, then all
            sing(s, "one", "cellos", A, F.c, .84, 8, -1); play(three, "three", B, F.c2, .76); play(one_, "one", B, F.b3, .8); sing(s, "two", "violins", B, F.b3, .74, 8, 0)
        if second[1]: pluck(s, "se", second[0], F(*[n for n in big if n not in ("a", "a4")]), second[1], step, .7, 60 if second[0] in ("kalimba", "chimes") else 52, 1.6, group=group)
        pad(s, [("pad", "violas", 50, 63, "any"), ("pad", "violins", 58, 70, "any"), ("pad", "cellos", 38, 50, "bass")], {"a2": .54, "b": .62, "b1": .64, "a3": .66, "b2": .68, "c": .52, "c2": .58, "b3": .7, "a4": .54, "out": .5})
        if choir: pad(s, [("ch", "choirm", 45, 60, "any"), ("ch", "choirm", 48, 62, "any")], {"b": .6, "b1": .66, "a3": .7, "b2": .72, "out": .54})
        low(s, "bass", binst, F(*big), bass, 1.0, .74, 31 if binst == "bass" else 36); low(s, "bass", binst, F("out")[:3], "r" + "." * (len(bass.replace(" ", "")) - 1), 1.0, .64, 31 if binst == "bass" else 36)
        if beat: drums(s, "drum", F("a2", "b", *(["b1"] if long else []), "a3", "b2", *(["c2", "b3"] if more else [])), beat, bstep, -.05); drums(s, "drum", F("a", "a4"), beat, bstep, -.1)
        zite_call(s, plucked, plucked, F.out + 3, root, .7, .5 if per != 6 else 1, 0, minor) if plucked in s.parts else zite_call(s, "pl", plucked if plucked in ("harp", "pianosoft") else "harp", F.out + 3, root, .68, .5 if per != 6 else 1, 0, minor); s.mix(hall, dark); return s
    SONGS[key] = (write_, title, at, [25, 60])


def _tops(text): return [midi(q.split(":")[0]) for q in text.replace("|", " ").split() if not q.startswith("r")]


home("millbrook", "Millbrook", 330, 6, "B4:h D5:q G5:h D5:q | E5:h C5:q G4:h. | B4:h D5:q G5:h F#5:q | E5:h. D5:h. | C5:h E5:q G5:h E5:q | D5:h B4:q G4:h. | A4:h B4:q C5:h F#4:q | G4:h. r:h. | ", "D5:h. B4:h. | C5:h D5:q E5:h. | D5:h B4:q G4:h B4:q | A4:w. | D5:h. B4:h. | C5:h D5:q E5:h G5:q | F#5:h E5:q D5:h C5:q | B4:w. | ",
     "G C G D C G D7 G", "G C G D Em7 C D7 G", ("clarinet", 0, 0), ("fiddle", 0, 0), ("whistle", 1, -.04), "G4", "dulcimer", "0 - 2+3 0 - 2+3", 1, 50, ("pizz", "- - 2 - - 3"), "f - n m - n", 1, False, "r..f..", seed=301, group=3, more=True)
home("lanternroot", "Lanternroot", 100, 3, "E5:h B4:q | G4:h A4:q | B4:h D5:q | A4:h. | E5:h F#5:q | G5:h E5:q | D5:q. C#5:e A4:q | B4:h. | ", "G5:h F#5:q | E5:h B4:q | D5:h C#5:q | A4:h. | C5:h E5:q | D5:h B4:q | F#4:h A4:q | E4:h. | ",
     "Em Em/G G D Em Em A Bm", "G Em D A C G D Em", ("tenorrec", 0, 0), ("flute", 0, 0), ("violins", 0, 0), "E4", "harp", "0 2 3 4 3 2", .5, 43, ("kalimba", "2 - 3 - 4 -"), "f - n - n -", .5, True, "r.f", hall=2.4, seed=302, group=6)
home("anvilrest", "Anvilrest", 104, 4, "C4:q C4:e D4:e Eb4:q G4:q | F4:q. Eb4:e D4:h | Eb4:q Eb4:e F4:e G4:q Bb4:q | G4:h. r:q | Ab4:q. G4:e F4:q Eb4:q | G4:q. F4:e Eb4:q C4:q | D4:q F4:q Eb4:q D4:q | C4:h. r:q | ", L.DB,
     "Cm Bb Eb Eb Ab Cm G7 Cm", "Cm Ab Gm Eb Ab Gm Bb7 Cm", ("bassoon", 0, 0), ("choirm", -1, .02), ("horn", -1, .02), "C4", "dulcimer", "0 - 2 1 0 - 3 2", .5, 48, ("pizz", "- - 2 - - - 3 -"), "F - r m f - r m", .5, True, "r.fr", long=False, choir=1, hall=2.2, dark=3800, seed=303)
home("saffra", "Saffra Oasis", 92, 4, "A4:q Bb4:e A4:e G4:q F#4:q | G4:q. A4:e Bb4:h | A4:q D5:q C5:e Bb4:e A4:q | A4:h. r:q | D5:q. C5:e Bb4:q A4:q | Bb4:q. A4:e G4:h | F#4:q G4:e A4:e Bb4:e A4:e G4:e F#4:e | D4:h. r:q | ", L.GB,
     "D Gm D D Gm Gm D D", "D Eb D Cm Gm Gm Cm D", ("flute", 0, 0), ("oboe", 0, 0), ("clarinet", 0, 0), "D4", "dulcimer", "0 1 2 1 3 2 1 2", .5, 50, ("harp", "- - 4 - - - 5 -"), "f - h s - s f n h n s n f - s n", .25, False, "r..rf.r.".replace(".", ".")[:4], long=False, hall=1.8, seed=304)
home("stiltmere", "Stiltmere", 126, 3, "F#4:q B4:q D5:q | C#5:h B4:q | G4:q B4:q D5:q | F#4:h. | E4:q G4:q B4:q | D5:h C#5:q | A#4:q B4:q C#5:q | B4:h. | ", "D5:h F#5:q | E5:h C#5:q | D5:h B4:q | A4:h. | G4:h B4:q | A4:h F#4:q | G4:q F#4:q E4:q | F#4:h. | ",
     "Bm F#m G Bm Em D F# Bm", "D A Bm A G D Em F#", ("clarinet", 0, 0), ("bassoon", -1, .02), ("tenorrec", 0, 0), "B3", "pizz", "0 2+3 2+3", 1, 48, ("kalimba", "3 4 3"), "y - n - n -", .5, True, "r--", "cellopizz", 1.8, 4000, seed=305, group=3)
home("emberhall", "Emberhall", 108, 3, "E4:q A4:q C#5:q | B4:h A4:q | F#4:q A4:q D5:q | C#5:h. | E5:h C#5:q | D5:h B4:q | A4:q C#5:q B4:q | A4:h. | ", "F#5:h E5:q | D5:h C#5:q | B4:h D5:q | C#5:h. | F#5:h E5:q | D5:h F#5:q | E5:q D5:q B4:q | A4:h. | ",
     "A E D A A Bm E7 A", "D Bm E7 A F#m D E7 A", ("fiddle", 0, 0), ("horn", -1, .02), ("violins", 0, 0), "A3", "dulcimer", "0 - 2 3 4 3", .5, 50, ("harp", "- - 4 - 5 -"), "f - n - m n", .5, False, "r.f", choir=1, hall=2.0, seed=306, group=6)
home("gullsrest", "Gull's Rest", 318, 6, "G4:h C5:q E5:h D5:q | C5:h A4:q G4:h. | A4:h C5:q F5:h E5:q | D5:w. | E5:h G5:q E5:h C5:q | D5:h C5:q A4:h C5:q | B4:h C5:q D5:h B4:q | C5:w. | ", "E5:h. A5:h G5:q | E5:h D5:q C5:h. | D5:h E5:q F5:h D5:q | E5:w. | A4:h B4:q C5:h E5:q | G5:h E5:q D5:h C5:q | A4:h C5:q B4:h D5:q | C5:w. | ",
     "C Am7 F G C Dm7 G7 C", "Am C Dm Em Am C G7 C", ("whistle", 1, -.04), ("fiddle", 0, 0), ("clarinet", 0, 0), "C4", "dulcimer", "0 - 2 3 - 2", 1, 48, ("pizz", "- 2 3 - 2 3"), "f - n m n n", 1, False, "r..f..", choir=1, hall=1.8, seed=307, group=3, more=True)
home("lastlight", "Last Light", 76, 4, "F4:q. Gb4:e Ab4:h | Db5:h. C5:q | Bb4:q. Ab4:e Gb4:q F4:q | Eb4:h. r:q | F4:q. Gb4:e Ab4:h | Db5:q. Eb5:e F5:h | Eb5:q Db5:q Bb4:q C5:q | Db5:h. r:q | ", shift(L.Z1, -1),
     "Db Bbm Gb Ab Db Bbm Ab7 Db", "Db Bbm Gb Db/F Db Fm7 Gb Ab", ("cellos", -1, .04), ("tenorrec", 0, 0), ("violins", 0, 0), "Db4", "pianosoft", "0 2 3 4 5 4 3 2", .5, 37, ("harp", "- - 5 - - - 6 -"), "w - - - m - - -", .5, False, "r...", "cellos", 2.6, 4000, long=False, choir=1, seed=308)
