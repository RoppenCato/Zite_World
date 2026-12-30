"""The songs of the lands and hubs (Melvin, SD, 2026-12-30). Each has a key, a voice and a step of its own, a tune one can hum, and the Zite's call in it."""
from zite import *

# ---------------------------------------------------------------- the title: the Zite's own tune

Z1 = "D4:q A4:q E5:h | F#5:h. E5:q | D5:q. C#5:e B4:q A4:q | B4:h A4:h | D4:q A4:q E5:h | F#5:q. G5:e A5:h | G5:q F#5:q E5:q D5:q | E5:w | "
Z2 = "D4:q A4:q E5:h | F#5:h. E5:q | D5:q. C#5:e B4:q D5:q | A5:h F#5:h | G5:q. F#5:e E5:q B4:q | D5:q. C#5:e B4:q G4:q | A4:h E5:h | D5:w | "
ZM = "F#5:h. G5:q | A5:h D5:h | C5:h. D5:q | E5:h. r:q | F5:h. G5:q | A5:h. C6:q | B5:h A5:h | A5:w | "
ZA, ZB, ZC = "D Bm G D/F# D F#m7 G A", "D Bm G D/F# Em7 G A D", "Bm D/A C C F F G A7sus"


@song("title", "The Zite", -27.0)
def title():
    F = Form("in: Dadd9 Dadd9 Gadd9 A7sus | a: %s | b: %s | m: %s | a2: %s | b2: %s | out: Gadd9 D/F# Gadd9 Dadd9" % (ZA, ZB, ZC, ZA, ZB)); s = begin("title", 78, F, seed=5)
    s.part("flute", -1, -.1, -7); s.part("rec", -6, .2, -7); s.part("vln", -3, -.35, -6); s.part("horn", -5, .3, -4); s.part("celesta", -8, .3, -5); s.part("harp", -7, -.35, -7); s.part("choir", -8, 0, -3, wide=.9); s.part("men", -11, 0, -3, wide=.9)
    s.part("pad", -13, .1, -5); s.part("low", -9, .15, -7); s.part("drum", -9, 0, -5); s.part("cym", -20, .1, -4)
    zite_call(s, "celesta", "celesta", 1, "D5", .86, 1); zite_call(s, "celesta", "celesta", 3, "D5", .88, 1); pluck(s, "harp", "harp", F("in"), "0 2 3 4 5 4 3 2", .5, .8, 38)
    sing(s, "flute", "flute", Z1, F.a, .8, 8); pluck(s, "harp", "harp", F("a", "b"), "0 2 3 4 5 4 3 2", .5, .7, 38)
    sing(s, "vln", "violins", Z2, F.b, .82, 8); sing(s, "rec", "recorder", Z2, F.b, .74, 8, 1); sing(s, "horn", "horn", "r:w | A3:h D4:h | B3:w | F#4:h D4:h | E4:h G4:h | D4:w | C#4:h A3:h | D4:w | ", F.b, .76, 8)
    sing(s, "horn", "horn", ZM, F.m, .84, 8, -1); sing(s, "choir", "choirw", ZM, F.m, .8, 8); pluck(s, "harp", "harp", F("m"), "0 2 4 6 7 6 4 2", .5, .74, 38)
    sing(s, "vln", "violinsf", Z1, F.a2, .86, 8, 1); sing(s, "flute", "flute", Z1, F.a2, .78, 8, 1); sing(s, "horn", "hornloud", Z1, F.a2, .8, 8)
    sing(s, "vln", "violinsf", Z2, F.b2, .88, 8, 1); sing(s, "choir", "choirwa", Z2, F.b2, .84, 8); sing(s, "horn", "hornloud", "D4:h A3:h | B3:h D4:h | G3:h B3:h | F#4:h A4:h | G4:h E4:h | B3:h D4:h | A3:h C#4:h | D4:w | ", F.b2, .82, 8)
    pluck(s, "harp", "harp", F("a2", "b2"), "0 2 4 5 7 5 4 2", .5, .78, 38)
    pad(s, [("pad", "violas", 53, 66, "any"), ("pad", "violins", 60, 74, "any"), ("low", "cellos", 36, 50, "bass")], {"in": .7, "a": .62, "b": .72, "m": .8, "a2": .84, "b2": .88, "out": .55}); pad(s, [("low", "bassbow", 28, 40, "bass")], {"m": .7, "a2": .8, "b2": .82})
    pad(s, [("choir", "choirw", 62, 74, "any")], {"a2": .74, "out": .62}); pad(s, [("men", "choirm", 45, 60, "any"), ("men", "choirm", 40, 52, "bass")], {"m": .7, "a2": .76, "b2": .8, "out": .6})
    drums(s, "drum", F("a"), "f - - - m - - -", .5, -.08); drums(s, "drum", F("b"), "f - - m f - m -", .5, -.04); drums(s, "drum", F("m"), "w - - - w - w -", .5); drums(s, "drum", F("a2", "b2"), "B - - f w - f f", .5, -.03)
    for b in (F.m, F.a2, F.b2): swell(s, "cym", b, .74)
    s.hit("cym", "cymhit", (F.a2 - 1) * 4, .8); zite_call(s, "celesta", "celesta", F.out, "D5", .72, 1); zite_call(s, "harp", "harp", F.out + 2, "D4", .7, 1); s.note("celesta", "celesta", (F.out + 2) * 4, 4, midi("D6"), .6)
    s.mix(2.6, 4200); return s


# ---------------------------------------------------------------- Sunblossom Vale: G, a wooden flute that walks

SA = "G4:e B4:e D5:q. E5:e D5:q | B4:h. A4:q | G4:e B4:e D5:q. G5:e F#5:q | E5:h. r:q | E5:e F#5:e G5:q. F#5:e E5:q | D5:q B4:q G4:h | A4:q. B4:e C5:q B4:q | A4:h. r:q | "
SA2 = "G4:e B4:e D5:q. E5:e D5:q | B4:h. A4:q | G4:e B4:e D5:q. G5:e F#5:q | E5:h. r:q | C5:e D5:e E5:q. D5:e C5:q | B4:q D5:q G5:h | A5:q. G5:e F#5:q A5:q | G5:h. r:q | "
SB = "D5:h B4:q G4:q | A4:q. B4:e C5:h | C5:h A4:q F#4:q | G4:q. A4:e B4:h | E5:h C5:q A4:q | B4:q C5:q D5:h | E5:q D5:q C5:q A4:q | D5:h. r:q | "
SC = "E5:q. F#5:e G5:h | F#5:q. E5:e D5:h | C5:q. D5:e E5:h | D5:w | G5:q. A5:e B5:h | A5:q. G5:e F#5:h | E5:q G5:q C6:q B5:q | A5:w | "
SCA, SCB = "G Em G/B C C G/B Am7 D", "G Em G/B C Am7 Em7 D7 G"


@song("sunblossom", "Sunblossom Valley", -28.5, [25, 70])
def sunblossom():
    F = Form("in: G C G/B D | a: %s | a2: %s | b: G Am7 D7 G C G/B Am7 D | c: Em Bm7 C D Em Bm7 C D | a3: %s | a4: %s | out: C G/B Am7 G G" % (SCA, SCB, SCA, SCB)); s = begin("sunblossom", 104, F, seed=11)
    s.part("flute", 0, -.1, -8); s.part("rec", -7, .25, -7); s.part("clar", -1, .2, -8); s.part("harp", -5.5, -.35, -8); s.part("cel", -9, .35, -6); s.part("vln", -4, -.2, -6); s.part("kal", -10, .45, -8); s.part("horn", -10, .3, -4); s.part("pad", -14, 0, -5); s.part("bass", -7, .05, -14); s.part("drum", -9, .1, -9); s.part("shake", -15, -.4, -10)
    pluck(s, "harp", "harp", F("in"), "0 2 3 5 4 3 5 3", .5, .72, 43); sing(s, "flute", "flute", "r:w | r:w | r:w | r:h. D4:e F#4:e | ", F.__dict__["at"]["in"][0], .74, 4)
    zite_call(s, "cel", "celesta", 1, "G5", .66, .5, 2)
    sing(s, "flute", "flute", SA, F.a, .82, 8); sing(s, "flute", "flute", SA2, F.a2, .84, 8); pluck(s, "harp", "harp", F("a", "a2"), "0 3 2 4 3 5 4 3", .5, .7, 43)
    sing(s, "clar", "clarinet", SB, F.b, .84, 8); pluck(s, "harp", "harp", F("b"), "0 - 3 4 - 5 4 3", .5, .7, 43); pluck(s, "kal", "kalimba", F("b"), "- 4 - 5 - 6 - 5", .5, .7, 55)
    sing(s, "vln", "violins", SC, F.c, .84, 8); sing(s, "rec", "recorder", SC, F.c, .7, 8); pluck(s, "harp", "harp", F("c"), "0 2 3 4 5 6 5 4", .5, .74, 40); sing(s, "horn", "horn", "B3:h E4:h | D4:h F#4:h | G4:h E4:h | F#4:w | E4:h G4:h | F#4:h D4:h | E4:h G4:h | F#4:w | ", F.c, .74, 8)
    sing(s, "flute", "flute", SA, F.a3, .84, 8, 1); sing(s, "cel", "celesta", SA, F.a3, .72, 8, 1); sing(s, "vln", "violins", SA, F.a3, .74, 8); sing(s, "flute", "flute", SA2, F.a4, .84, 8); sing(s, "rec", "recorder", SA2, F.a4, .76, 8, 1); sing(s, "vln", "violins", SA2, F.a4, .74, 8)
    pluck(s, "harp", "harp", F("a3", "a4"), "0 3 2 4 3 5 4 3", .5, .74, 43); pluck(s, "kal", "kalimba", F("a3", "a4"), "4 - 5 - 6 - 5 -", .5, .64, 55)
    pluck(s, "harp", "harp", F("out")[:3], "0 2 3 5 4 3 5 3", .5, .66, 43); zite_call(s, "cel", "celesta", F.out + 3, "G5", .7, .5); zite_call(s, "harp", "harp", F.out + 3, "G3", .7, .5); sing(s, "flute", "flute", "E5:q. D5:e C5:h | D5:q. C5:e B4:h | A4:h C5:h | B4:w | r:w | ", F.out, .74, 5)
    pad(s, [("pad", "violas", 52, 65, "any"), ("pad", "violins", 59, 72, "any"), ("pad", "cellos", 40, 52, "bass")], {"a2": .6, "b": .66, "c": .78, "a3": .74, "a4": .76, "out": .55})
    low(s, "bass", "bass", F("a", "a2", "b", "c", "a3", "a4"), "r.fl", 1.0, .74); low(s, "bass", "bass", F("out")[:4], "r...", 1.0, .66)
    drums(s, "drum", F("a", "b"), "f - n - m - n n", .5, -.06); drums(s, "drum", F("a2", "a3", "a4"), "f - n m f - m n", .5, -.02); drums(s, "drum", F("c"), "f - - - m - n -", .5); drums(s, "shake", F("a2", "a3", "a4"), "S u S u S u S u", .5, -.02)
    s.mix(1.8, 5200); return s


# ---------------------------------------------------------------- Hearthglade: C, in three, a recorder by the fire

HA = "E5:q. D5:e C5:q | G4:h. | A4:q. B4:e C5:q | D5:h. | E5:q. D5:e C5:q | A5:h G5:q | E5:q D5:q C5:q | D5:h. | "
HA2 = "E5:q. D5:e C5:q | G4:h. | A4:q. B4:e C5:q | D5:h. | F5:q. E5:e D5:q | E5:q C5:q A4:q | B4:q. C5:e D5:q | C5:h. | "
HB = "A4:q C5:q E5:q | G5:h E5:q | F5:q E5:q C5:q | D5:h. | A4:q C5:q E5:q | G5:h A5:q | G5:q E5:q D5:q | E5:h. | "


@song("hearthglade", "Hearthglade", -29.0, [25, 70])
def hearthglade():
    a, a2, b_ = "C Em Am G C F C/E G", "C Em Am G Dm7 Am G7 C", "Am Em F G Am C/E G Am"
    F = Form("in: C F C/E G | a: %s | a2: %s | b: %s | a3: %s | a4: %s | b2: %s | a5: %s | out: F C/E Dm7 C C" % (a, a2, b_, a, a2, b_, a2)); s = begin("hearthglade", 96, F, 3, 21)
    s.part("rec", 0, .1, -8); s.part("harp", -4, -.3, -8); s.part("kal", -8, .4, -8); s.part("oca", -1, -.15, -7); s.part("cel", -10, .3, -5); s.part("vla", -4, .2, -6); s.part("pad", -14, 0, -5); s.part("bass", -8, 0, -14); s.part("drum", -13, -.1, -9)
    pat = "0 2 3 4 3 2"; pluck(s, "harp", "harp", F("in"), pat, .5, .7, 43); zite_call(s, "cel", "celesta", 1, "C5", .64, 1.0, 1)
    sing(s, "rec", "tenorrec", HA, F.a, .82, 8); sing(s, "rec", "tenorrec", HA2, F.a2, .84, 8); pluck(s, "harp", "harp", F("a", "a2"), pat, .5, .68, 43); pluck(s, "kal", "kalimba", F("a2"), "4 - 5 - 6 -", .5, .66, 52)
    sing(s, "oca", "ocarina", HB, F.b, .82, 8); pluck(s, "harp", "harp", F("b"), "0 3 4 5 4 3", .5, .7, 43); sing(s, "vla", "violas", "E4:h. | B3:h. | C4:h. | B3:h. | C4:h. | E4:h. | D4:h. | C4:h. | ", F.b, .72, 8)
    sing(s, "vla", "fiddle", HA, F.a3, .78, 8); sing(s, "rec", "recorder", HA2, F.a4, .8, 8, 1); sing(s, "vla", "fiddle", "C4:h. | B3:h. | C4:h. | D4:h. | A4:h. | E4:h. | D4:h F4:q | E4:h. | ", F.a4, .7, 8); pluck(s, "harp", "harp", F("a3", "a4"), pat, .5, .72, 43); pluck(s, "kal", "kalimba", F("a3", "a4"), "4 - 5 6 5 -", .5, .66, 52)
    sing(s, "oca", "ocarina", HB, F.b2, .8, 8); sing(s, "rec", "tenorrec", "C5:h. | B4:h. | A4:h. | G4:h B4:q | E5:h. | E5:h C5:q | B4:h. | C5:h. | ", F.b2, .72, 8); pluck(s, "harp", "harp", F("b2"), "0 3 4 5 4 3", .5, .72, 43)
    sing(s, "rec", "tenorrec", HA2, F.a5, .84, 8); sing(s, "cel", "celesta", HA2, F.a5, .7, 8, 1); pluck(s, "harp", "harp", F("a5"), pat, .5, .72, 43)
    pluck(s, "harp", "harp", F("out")[:3], pat, .5, .62, 43); zite_call(s, "harp", "harp", F.out + 3, "C4", .68, .5); s.note("cel", "celesta", (F.out + 2) * 3 + 2, 3, midi("C6"), .6)
    pad(s, [("pad", "violas", 50, 64, "any"), ("pad", "violins", 59, 71, "any"), ("pad", "cellos", 38, 50, "bass")], {"a2": .55, "b": .62, "a3": .62, "a4": .68, "b2": .7, "a5": .66, "out": .5})
    low(s, "bass", "bass", F("a2", "b", "a3", "a4", "b2", "a5"), "r.f", 1.0, .7); drums(s, "drum", F("a2", "b", "a3", "a4", "b2", "a5"), "f - n - n -", .5, -.08)
    s.mix(1.6, 4600); return s


# ---------------------------------------------------------------- Moonwhisper Forest: E Dorian, six eighths, an ocarina and glass

MA = "E5:h. B5:h. | A5:h G5:q F#5:h. | E5:h F#5:q G5:h A5:q | B5:w. | C#6:h. B5:h. | A5:h G5:q E5:h. | F#5:h G5:q F#5:h D5:q | E5:w. | "
MB = "G5:h A5:q B5:h. | D6:h. B5:h. | A5:h B5:q A5:h F#5:q | G5:w. | E5:h F#5:q G5:h. | B5:h. A5:h. | G5:h F#5:q E5:h D#5:q | E5:w. | "


@song("moonwhisper", "Moonwhisper Woods", -28.5, [25, 70])
def moonwhisper():
    a, b_ = "Em A G Bm A Em7 D Em", "G G D C Am Em B7 Em"
    F = Form("in: Em A Em A | a: %s | a2: %s | b: %s | w: Em C A Em Em C A B7 | a3: %s | b2: %s | out: Em A Em Em Em" % (a, a, b_, a, b_)); s = begin("moonwhisper", 174, F, 6, 31)
    s.part("oca", 0, -.1, -5); s.part("cel", -4, .3, -5); s.part("harp", -7, -.35, -6); s.part("gls", -13, .2, -3, wide=.9); s.part("choir", -9, 0, -2, wide=.9); s.part("cello", -4, .25, -6); s.part("vln", -7, -.2, -4); s.part("pad", -13, 0, -4); s.part("low", -11, .1, -8); s.part("drum", -13, 0, -7); s.part("chm", -12, .45, -4)
    fig = "0 2 3 4 3 2"; pluck(s, "harp", "harp", F("in", "a", "a2"), fig, 1, .66, 40, 4, group=3); zite_call(s, "cel", "celesta", 1, "E5", .72, 3, 0, True); zite_call(s, "cel", "celesta", 3, "E5", .74, 3, 0, True)
    sing(s, "oca", "ocarina", MA, F.a, .8, 8, shape=(.2, .4)); sing(s, "cel", "celesta", MA, F.a2, .8, 8); sing(s, "oca", "ocarina", "E5:w. | E5:w. | D5:w. | F#5:w. | E5:w. | G5:w. | F#5:w. | E5:w. | ", F.a2, .68, 8)
    sing(s, "vln", "violins", MB, F.b, .82, 8); sing(s, "cel", "celesta", MB, F.b, .66, 8, 1); pluck(s, "harp", "harp", F("b"), "0 2 4 5 4 2", 1, .72, 40, 4, group=3)
    sing(s, "cello", "cellos", "E3:w. | G3:h. E3:h. | C#4:h. A3:h. | B3:w. | E4:w. | C4:h D4:q E4:h. | C#4:h. A3:h. | B3:w. | ", F.w, .84, 8); pluck(s, "chm", "chimes", F("w"), "4 - - 5 - -", 1, .66, 52, 5, group=3); pluck(s, "cel", "celesta", F("w"), "- - 6 - 5 -", 1, .62, 60, 3, group=3)
    sing(s, "oca", "ocarina", MA, F.a3, .84, 8); sing(s, "vln", "violins", MA, F.a3, .72, 8); sing(s, "cel", "celesta", MA, F.a3, .66, 8, 1); pluck(s, "harp", "harp", F("a3"), "0 2 4 5 4 2", 1, .72, 40, 4, group=3)
    sing(s, "oca", "ocarina", MB, F.b2, .84, 8); sing(s, "choir", "choirw", MB, F.b2, .78, 8, -1); pluck(s, "harp", "harp", F("b2"), "0 2 4 5 4 2", 1, .74, 40, 4, group=3)
    pluck(s, "harp", "harp", F("out")[:3], fig, 1, .6, 40, 4, group=3); zite_call(s, "cel", "celesta", F.out + 2, "E5", .7, 3, 0, True)
    pad(s, [("gls", "glasses", 64, 76, "any")], {"in": .6, "a": .6, "w": .66, "out": .55}); pad(s, [("choir", "choirw", 60, 72, "any"), ("choir", "choirm", 47, 60, "any")], {"a2": .56, "w": .72, "a3": .66, "out": .55})
    pad(s, [("pad", "violas", 52, 64, "any"), ("pad", "violins", 59, 71, "any"), ("low", "cellos", 38, 50, "bass")], {"a": .5, "a2": .56, "b": .68, "a3": .72, "b2": .76, "out": .5})
    drums(s, "drum", F("a2", "b"), "w - - m - -", 1, -.12); drums(s, "drum", F("a3", "b2"), "w - n m - n", 1, -.06)
    s.mix(3.0, 4600); return s


# ---------------------------------------------------------------- Dragonspine: C minor, horns over a long march upward

DA = "C4:q. G4:e G4:h | Ab4:q. G4:e F4:q Eb4:q | F4:q. Eb4:e D4:q Bb3:q | C4:h. r:q | C4:q. G4:e G4:h | Bb4:q. Ab4:e G4:q F4:q | Eb4:q F4:q G4:q Ab4:q | G4:h. r:q | "
DB = "C5:q. Bb4:e G4:h | Ab4:q. Bb4:e C5:h | D5:q. C5:e Bb4:q G4:q | F4:q G4:h. | C5:q. D5:e Eb5:h | D5:q Bb4:q G4:h | Ab4:q G4:q F4:q D4:q | C4:h. r:q | "
DM = "Eb5:h. D5:q | C5:h G4:h | Ab4:h. Bb4:q | C5:w | Eb5:h. F5:q | G5:h Eb5:h | F5:h D5:h | G5:w | "


@song("dragonspine", "Dragonspine Mountains", -28.0, [25, 70])
def dragonspine():
    a, b_, m = "Cm Ab Bb Cm Cm Eb Ab G", "Cm Ab Gm Eb Ab Gm Bb7 Cm", "Cm Cm/G Ab Fm Cm Eb Bb G"
    F = Form("in: Cm Cm Ab Bb | a: %s | b: %s | m: %s | a2: %s | b2: %s | out: Ab Bb Cm Cm" % (a, b_, m, a, b_)); s = begin("dragonspine", 92, F, seed=41)
    s.part("horn", 0, .15, -5); s.part("vln", -4, -.3, -6); s.part("spic", -2.5, .3, -9); s.part("whis", -5, -.1, -5); s.part("bone", -8, .35, -6); s.part("harp", -10, -.4, -7); s.part("cel", -11, .4, -5); s.part("men", -10, 0, -4, wide=.9); s.part("pad", -13, 0, -5); s.part("low", -8, .1, -9); s.part("drum", -3.5, 0, -7); s.part("anvil", -11, .4, -5); s.part("cym", -20, 0, -4)
    ost = "0 0 2 0 3 0 2 1"; pluck(s, "spic", "spiccato", F("in", "a", "b", "a2", "b2"), ost, .5, .72, 36, .5); zite_call(s, "cel", "celesta", 1, "C5", .7, 1, 0, True); zite_call(s, "cel", "celesta", 3, "C5", .72, 1, 0, True)
    sing(s, "horn", "horn", DA, F.a, .86, 8); sing(s, "horn", "horn", DB, F.b, .88, 8); sing(s, "vln", "violins", "r:w | r:w | r:h Bb4:e C5:e D5:q | Eb5:q D5:q Bb4:h | r:w | r:w | r:h F5:q D5:q | C5:w | ", F.b, .78, 8, 0)
    sing(s, "whis", "recorder", DM, F.m, .82, 8); pluck(s, "harp", "harp", F("m"), "0 2 3 4 5 4 3 2", .5, .72, 40); sing(s, "vln", "violins", "G4:w | Eb4:w | C5:w | Ab4:w | G4:w | Bb4:w | D5:w | B4:w | ", F.m, .72, 8)
    sing(s, "horn", "hornloud", DA, F.a2, .88, 8); sing(s, "vln", "violinsf", DA, F.a2, .84, 8, 1); sing(s, "horn", "hornloud", DB, F.b2, .88, 8); sing(s, "vln", "violinsf", DB, F.b2, .88, 8); sing(s, "bone", "bonesoft", "C3:h G3:h | Ab3:h Eb3:h | G3:h Bb3:h | Eb3:w | Ab3:h C4:h | G3:h Bb3:h | Bb3:h F3:h | C3:w | ", F.b2, .82, 8)
    pad(s, [("pad", "violas", 51, 63, "any"), ("pad", "violins", 58, 70, "any"), ("low", "cellos", 36, 48, "bass")], {"in": .55, "a": .62, "b": .7, "m": .66, "a2": .8, "b2": .84, "out": .6}); pad(s, [("men", "choirm", 43, 60, "any"), ("men", "choirm", 48, 62, "any")], {"b": .6, "a2": .76, "b2": .8, "out": .6}); pad(s, [("low", "bassbow", 28, 40, "bass")], {"b": .66, "a2": .78, "b2": .8, "out": .6})
    drums(s, "drum", F("in", "a"), "F - m - f - m m", .5, -.06); drums(s, "drum", F("b"), "F - m f F - m m", .5); drums(s, "drum", F("m"), "w - - - m - - -", .5, -.06); drums(s, "drum", F("a2", "b2"), "W - m f T - f m", .5, -.02); drums(s, "anvil", F("a2", "b2"), "- - r - - - r -", .5, -.08)
    for b in (F.a2, F.b2): swell(s, "cym", b, .76)
    zite_call(s, "horn", "horn", F.out + 2, "C3", .76, 1, 0, True); s.mix(2.8, 3600); return s


# ---------------------------------------------------------------- the Crownlands and Aurenhal: B flat, the great theme

AA = "F4:q. Bb4:e D5:h | C5:q. Bb4:e F4:h | G4:q. Bb4:e Eb5:q D5:q | C5:h. r:q | F4:q. Bb4:e D5:h | F5:q. Eb5:e D5:q Bb4:q | Eb5:q D5:q C5:q A4:q | Bb4:h. r:q | "
AB = "D5:q. Eb5:e F5:h | G5:q. F5:e D5:h | Eb5:q. D5:e C5:q G4:q | A4:h. r:q | D5:q. Eb5:e F5:h | Bb5:q. A5:e G5:h | F5:q D5:q Eb5:q C5:q | F5:w | "
AC, ACB = "Bb F/A Eb F Bb Gm F7 Bb", "Bb Gm Cm F Bb Eb Bb/F F7"


@song("aurenhal", "Aurenhal", -27.5, [25, 60])
def aurenhal():
    F = Form("in: Bbadd9 Bbadd9 Eb F | a: %s | a2: %s | b: %s | m: Gm Dm Eb Bb Cm Gm Ab F | a3: %s | b2: %s | a4: %s | out: Eb F Bb Bb" % (AC, AC, ACB, AC, ACB, AC)); s = begin("aurenhal", 88, F, seed=51)
    s.part("horn", -2, .25, -5); s.part("vln", -1.5, -.3, -6); s.part("fl", -6, -.1, -6); s.part("cello", -3, .3, -6); s.part("choir", -5, 0, -3, wide=.9); s.part("men", -9, 0, -3, wide=.9); s.part("harp", -8, -.4, -7); s.part("cel", -11, .35, -5); s.part("bone", -8, .35, -6); s.part("pad", -13, 0, -5); s.part("low", -8, .1, -8); s.part("drum", -8, 0, -6); s.part("cym", -18, 0, -4); s.part("spic", -10, .3, -9)
    zite_call(s, "horn", "horn", 1, "Bb2", .7, 1); zite_call(s, "horn", "horn", 3, "Bb2", .74, 1); pluck(s, "harp", "harp", F("in"), "0 2 3 4 5 6 5 4", .5, .7, 41)
    sing(s, "cello", "cellos", AA, F.a, .84, 8, -1); sing(s, "vln", "violins", AA, F.a2, .84, 8); sing(s, "fl", "flute", AA, F.a2, .74, 8, 1); pluck(s, "harp", "harp", F("a", "a2"), "0 2 3 4 5 4 3 2", .5, .7, 41)
    sing(s, "horn", "horn", AB, F.b, .86, 8, -1); sing(s, "vln", "violins", "Bb4:w | D5:w | C5:w | C5:w | F5:w | G5:w | Bb5:h A5:h | A5:w | ", F.b, .76, 8); pluck(s, "spic", "vspiccato", F("b", "b2", "a4"), "2 3 4 3 2 3 4 3", .5, .7, 48, .5)
    sing(s, "choir", "choirw", "D5:h. C5:q | A4:h D5:h | Bb4:h. C5:q | D5:w | Eb5:h. D5:q | Bb4:h G4:h | C5:h. Eb5:q | C5:w | ", F.m, .84, 8); pluck(s, "harp", "harp", F("m"), "0 2 4 5 6 5 4 2", .5, .72, 41); zite_call(s, "cel", "celesta", F.m + 3, "Bb4", .7, .5)
    sing(s, "vln", "violinsf", AA, F.a3, .86, 8, 1); sing(s, "horn", "hornloud", AA, F.a3, .82, 8); sing(s, "vln", "violinsf", AB, F.b2, .88, 8); sing(s, "choir", "choirwa", AB, F.b2, .84, 8); sing(s, "bone", "bone", "Bb3:h D3:h | G3:h Bb3:h | Eb3:h C3:h | F3:w | Bb3:h D3:h | Eb3:h G3:h | F3:h Bb3:h | F3:w | ", F.b2, .8, 8)
    sing(s, "vln", "violinsf", AA, F.a4, .9, 8, 1); sing(s, "choir", "choirwa", AA, F.a4, .86, 8); sing(s, "horn", "hornloud", "D4:h F4:h | F4:h C4:h | Eb4:h G4:h | F4:h A4:h | D4:h F4:h | D4:h G4:h | F4:h Eb4:h | D4:w | ", F.a4, .84, 8); sing(s, "bone", "bone", "Bb2:h Bb3:h | A3:h F3:h | Eb3:h G3:h | F3:w | Bb3:h Bb2:h | G3:h D3:h | F3:h F3:h | Bb2:w | ", F.a4, .82, 8); pluck(s, "harp", "harp", F("a3", "b2", "a4"), "0 2 4 5 7 5 4 2", .5, .76, 41)
    pad(s, [("pad", "violas", 53, 65, "any"), ("pad", "violins", 60, 72, "any"), ("low", "cellos", 36, 48, "bass")], {"in": .6, "a": .56, "a2": .66, "b": .72, "m": .66, "a3": .8, "b2": .84, "a4": .88, "out": .66}); pad(s, [("low", "bassbow", 28, 40, "bass")], {"b": .7, "a3": .8, "b2": .82, "a4": .86, "out": .66}); pad(s, [("men", "choirm", 46, 62, "any"), ("men", "choirm", 41, 53, "bass")], {"m": .7, "a3": .72, "b2": .82, "a4": .86, "out": .66})
    drums(s, "drum", F("a2"), "w - - - m - - -", .5, -.08); drums(s, "drum", F("b"), "w - - m w - m m", .5, -.04); drums(s, "drum", F("a3", "b2"), "B - m m w - m m", .5); drums(s, "drum", F("a4"), "B - m m W - m w", .5, .02)
    for b in (F.b, F.a3, F.b2, F.a4): swell(s, "cym", b, .76)
    for b in (F.a3, F.a4): s.hit("cym", "cymhit", (b - 1) * 4, .84)
    zite_call(s, "cel", "celesta", F.out + 2, "Bb4", .72, .5); sing(s, "horn", "horn", "G4:h Eb4:h | F4:h A4:h | Bb4:w | Bb3:w | ", F.out, .8, 4); s.mix(3.0, 4400); return s


@song("crownlands", "The Crownlands", -28.5, [25, 70])
def crownlands():
    """The city's tune out in the fields: in three, an oboe and a harp, lighter by an army."""
    a = "Bb4:q D5:h | C5:q. Bb4:e F4:q | G4:q Eb5:q D5:q | C5:h. | F4:q Bb4:q D5:q | F5:h D5:q | Eb5:q C5:q A4:q | Bb4:h. | "; b_ = "D5:q. Eb5:e F5:q | G5:h D5:q | Eb5:q. D5:e C5:q | A4:h. | D5:q. Eb5:e F5:q | Bb5:h G5:q | F5:q Eb5:q C5:q | F5:h. | "; b2 = b_.rsplit("|", 3)[0] + "| F5:q Eb5:q A4:q | Bb4:h. | "
    F = Form("in: Bb Eb Bb F | a: %s | a2: %s | b: %s | m: Gm Dm Eb Bb Cm Gm C7 F | a3: %s | b2: Bb Gm Cm F Bb Eb F7 Bb | a4: %s | out: Eb Bb/D Cm7 Bb Bb" % (AC, AC, ACB, AC, AC)); s = begin("crownlands", 116, F, 3, 52)
    s.part("oboe", -1, .1, -7); s.part("fl", -2, -.15, -7); s.part("harp", -5, -.35, -8); s.part("vln", -4, -.25, -6); s.part("clar", -4, .3, -7); s.part("pizz", -9, .3, -9); s.part("cel", -10, .4, -6); s.part("horn", -10, .3, -4); s.part("pad", -14, 0, -5); s.part("bass", -8, 0, -13); s.part("drum", -13, .1, -9)
    w = "0 3 4 3 5 3"; pluck(s, "harp", "harp", F("in", "a", "a2", "a3", "b2", "a4"), w, .5, .7, 41); sing(s, "oboe", "oboe", a, F.a, .82, 8); sing(s, "oboe", "oboe", a, F.a2, .8, 8); sing(s, "clar", "clarinet", "D4:h. | F4:h. | Eb4:h G4:q | F4:h. | D4:h. | D4:h G4:q | A4:h F4:q | F4:h. | ", F.a2, .74, 8); zite_call(s, "cel", "celesta", 1, "Bb4", .68, 1, 1)
    sing(s, "fl", "flute", b_, F.b, .84, 8); pluck(s, "pizz", "pizz", F("b", "b2"), "- - 3 - 4 -", .5, .72, 53); pluck(s, "harp", "harp", F("b"), "0 - 3 - 4 -", .5, .7, 41)
    sing(s, "vln", "violins", "D5:h C5:q | A4:h D5:q | Bb4:h C5:q | D5:h. | Eb5:h D5:q | Bb4:h G4:q | E5:h D5:q | C5:h. | ", F.m, .82, 8); pluck(s, "cel", "celesta", F("m"), "- - 5 - 6 -", .5, .64, 58); pluck(s, "harp", "harp", F("m"), "0 2 3 4 5 4", .5, .7, 41)
    sing(s, "vln", "violins", a, F.a3, .84, 8, 0); sing(s, "fl", "flute", a, F.a3, .8, 8, 1); sing(s, "vln", "violins", b2, F.b2, .84, 8); sing(s, "oboe", "oboe", b2, F.b2, .78, 8); sing(s, "horn", "horn", "Bb3:h. | D4:h. | C4:h. | F4:h. | D4:h. | Eb4:h. | F4:h Eb4:q | D4:h. | ", F.b2, .76, 8); sing(s, "oboe", "oboe", a, F.a4, .82, 8); sing(s, "cel", "celesta", a, F.a4, .7, 8, 1)
    pluck(s, "harp", "harp", F("out")[:3], w, .5, .62, 41); zite_call(s, "harp", "harp", F.out + 3, "Bb3", .7, .5); zite_call(s, "cel", "celesta", F.out + 3, "Bb4", .66, .5, .25)
    pad(s, [("pad", "violas", 53, 65, "any"), ("pad", "violins", 60, 72, "any"), ("pad", "cellos", 38, 50, "bass")], {"a2": .56, "b": .62, "m": .66, "a3": .74, "b2": .76, "a4": .62, "out": .52}); low(s, "bass", "bass", F("a", "a2", "b", "m", "a3", "b2", "a4"), "r.f", 1, .72); drums(s, "drum", F("a2", "b", "a3", "b2", "a4"), "f - n - n -", .5, -.06)
    s.mix(2.0, 5000); return s


# ---------------------------------------------------------------- Goldsands: D with the flat second, oboe and strumstick over hand drums

GA = "D5:q. Eb5:e F#5:e Eb5:e D5:q | C5:q. Bb4:e A4:h | Bb4:q. C5:e D5:e C5:e Bb4:q | A4:h. r:q | D5:q. Eb5:e F#5:e Eb5:e D5:q | G5:q. F#5:e Eb5:h | F#5:e Eb5:e D5:q C5:e Bb4:e C5:q | D5:h. r:q | "
GB = "A5:q. Bb5:e A5:e G5:e F#5:q | G5:q. A5:e G5:e F#5:e Eb5:q | F#5:q. G5:e F#5:e Eb5:e D5:q | Eb5:q D5:h. | Bb4:q. C5:e D5:e Eb5:e F#5:q | G5:q F#5:e Eb5:e D5:h | C5:e D5:e Eb5:q D5:e C5:e Bb4:q | A4:h. r:q | "


@song("goldsands", "Golden Sands", -28.5, [25, 70])
def goldsands():
    a, b_ = "D D Gm D D Eb Cm D", "D Eb D Cm Gm Gm Cm D"
    F = Form("in: D D Eb D | a: %s | a2: %s | b: %s | m: Gm F Eb D Gm F Eb D | a3: %s | b2: %s | a4: %s | out: Eb D Eb D D" % (a, a, b_, a, b_, a)); s = begin("goldsands", 108, F, seed=61)
    s.part("oud", -3, -.3, -9); s.part("oboe", -1, .1, -6); s.part("fl", -3, -.1, -5); s.part("vln", -4, .2, -6); s.part("harp", -9, .35, -7); s.part("cel", -12, .4, -5); s.part("pad", -14, 0, -5); s.part("bass", -8, 0, -12); s.part("drum", -4, .05, -9); s.part("tamb", -14, -.4, -9); s.part("choir", -11, 0, -3)
    o = "0 1 2 1 3 2 1 2"; pluck(s, "oud", "dulcimer", F("in", "a", "a2", "b", "m", "a3", "b2", "a4"), o, .5, .72, 50, .8); zite_call(s, "cel", "celesta", 1, "D5", .66, 1)
    sing(s, "oboe", "oboe", GA, F.a, .84, 8); sing(s, "oboe", "oboe", GA, F.a2, .84, 8); sing(s, "vln", "violins", "D4:w | F#4:h A4:h | G4:w | F#4:w | A4:w | Bb4:w | G4:h Eb4:h | F#4:w | ", F.a2, .68, 8)
    sing(s, "fl", "flute", GB, F.b, .84, 8); sing(s, "vln", "violins", "D5:h Bb4:h | C5:h A4:h | Bb4:q C5:q D5:q Bb4:q | A4:w | G5:h D5:h | F5:h C5:h | Eb5:q D5:q C5:q Bb4:q | A4:w | ", F.m, .84, 8); pluck(s, "harp", "harp", F("m"), "0 2 3 4 5 4 3 2", .5, .72, 43)
    sing(s, "vln", "violinsf", GA, F.a3, .82, 8); sing(s, "oboe", "oboe", GA, F.a3, .82, 8); sing(s, "fl", "flute", GB, F.b2, .84, 8); sing(s, "vln", "violinsf", GB, F.b2, .76, 8); sing(s, "oboe", "oboe", GA, F.a4, .82, 8); sing(s, "harp", "harp", GA, F.a4, .74, 8)
    pad(s, [("pad", "violas", 50, 62, "any"), ("pad", "cellos", 38, 50, "bass")], {"in": .5, "a2": .58, "b": .6, "m": .7, "a3": .72, "b2": .74, "a4": .6, "out": .55}); pad(s, [("choir", "choirw", 60, 71, "any"), ("choir", "choirm", 46, 58, "any")], {"m": .66, "b2": .66, "out": .55})
    low(s, "bass", "bass", F("a", "a2", "b", "m", "a3", "b2", "a4"), "r..rf.r.", .5, .74); d = "f - h s - s f n h n s n f - s n"; drums(s, "drum", F("a", "a2", "m"), "F - n s - n f n F - n s - n n n", .25, -.04); drums(s, "drum", F("b", "a3", "b2", "a4"), "F - n s n n f n F n n s n s n n", .25); drums(s, "tamb", F("a2", "b", "a3", "b2", "a4"), "- g - g", 1, -.05)
    pluck(s, "oud", "dulcimer", F("out")[:4], "0 - 2 - 3 - 2 -", .5, .64, 50, 1); zite_call(s, "harp", "harp", F.out + 3, "D4", .7, 1); s.mix(1.7, 4400); return s


# ---------------------------------------------------------------- Mistveil: B minor in five, low clarinet and kalimba

VA = "B3:q D4:q F#4:h. | G4:h F#4:h. | E4:q G4:q B4:h. | A#4:w r:q | B3:q D4:q F#4:h. | C5:h B4:h. | A4:q G4:q F#4:q E4:h | F#4:w r:q | "
VB = "F#5:h. D5:q B4:q | C#5:h. B4:h | G4:h. A4:q B4:q | F#4:w r:q | E5:h. D5:q B4:q | C5:h. B4:h | A#4:q B4:q C#5:q E5:h | D5:w r:q | "


@song("mistveil", "Mistveil Marshes", -29.0, [30, 75])
def mistveil():
    a, b_ = "Bm G Em F# Bm C Em F#", "Bm F#m G Bm Em C F# Bm"
    F = Form("in: Bm G Bm F# | a: %s | a2: %s | b: %s | m: Em Em Bm Bm C C F# F# | a3: %s | b2: %s | out: G Em Bm Bm" % (a, a, b_, a, b_)); s = begin("mistveil", 112, F, 5, 71)
    s.part("clar", 0, .1, -6); s.part("bsn", -4, .3, -7); s.part("kal", -6, -.35, -7); s.part("oca", -2, -.1, -4); s.part("pizz", -9, .35, -8); s.part("cel", -11, .4, -4); s.part("gls", -14, 0, -2, wide=.9); s.part("choir", -10, 0, -2, wide=.9); s.part("cello", -4, .2, -6); s.part("pad", -13, 0, -4); s.part("bass", -8, 0, -10); s.part("drum", -12, 0, -7)
    k = "0 2 3 4 3"; pluck(s, "kal", "kalimba", F("in", "a", "a2", "b", "a3", "b2"), k, 1, .74, 59, 3, group=5); pluck(s, "pizz", "pizz", F("a2", "a3"), "- - 3 - 4", 1, .7, 52); zite_call(s, "cel", "celesta", 2, "B4", .66, 1, 0, True)
    sing(s, "clar", "clarinet", VA, F.a, .84, 8); sing(s, "clar", "clarinet", VA, F.a2, .84, 8); sing(s, "bsn", "bassoon", "B2:h D3:h. | E3:h G3:h. | G2:h B2:h. | F#3:w r:q | D3:h F#3:h. | E3:h G3:h. | G3:h E3:h. | C#3:w r:q | ", F.a2, .76, 8)
    sing(s, "oca", "ocarina", VB, F.b, .82, 8, 0); sing(s, "cello", "cellos", "G3:h. F#3:h | E3:w r:q | F#3:h. D3:h | B2:w r:q | G3:h. E3:h | C4:w r:q | A#3:h. B3:h | C#4:w r:q | ", F.m, .84, 8); pluck(s, "cel", "celesta", F("m"), "5 - 4 - 6", 1, .62, 59, 4, group=5); drums(s, "drum", F("m"), "y - - y -", 1, -.05)
    sing(s, "clar", "clarinet", VA, F.a3, .84, 8, 1); sing(s, "bsn", "bassoon", VA, F.a3, .78, 8); sing(s, "oca", "ocarina", VB, F.b2, .84, 8); sing(s, "clar", "clarinet", "D4:w r:q | C#4:w r:q | B3:h. D4:h | D4:w r:q | G4:w r:q | E4:w r:q | E4:h. F#4:h | F#4:w r:q | ", F.b2, .74, 8); sing(s, "choir", "choirw", VB, F.b2, .66, 8)
    pad(s, [("gls", "glasses", 62, 74, "any")], {"in": .6, "a": .56, "m": .66, "out": .6}); pad(s, [("pad", "violas", 50, 62, "any"), ("pad", "violins", 59, 69, "any"), ("pad", "cellos", 38, 50, "bass")], {"a2": .54, "b": .62, "a3": .66, "b2": .72, "out": .52}); pad(s, [("choir", "choirm", 44, 58, "any")], {"m": .7, "b2": .7, "out": .55})
    low(s, "bass", "cellopizz", F("a", "a2", "b", "a3", "b2"), "r..f.", 1, .72, 35); drums(s, "drum", F("a2", "b", "a3", "b2"), "y - n y n", 1, -.04); pluck(s, "kal", "kalimba", F("out"), k, 1, .64, 59, 3, group=5); s.mix(2.8, 3600); return s


# ---------------------------------------------------------------- Frostfang: F sharp minor, glass and high strings, a horn far off

FA = "C#5:h. F#5:q | E5:h C#5:h | D5:h. A5:q | G#5:w | F#5:h. A5:q | B5:h G#5:h | A5:q G#5:q F#5:q E5:q | C#5:w | "
FB = "F#4:h A4:h | C#5:h. B4:q | A4:h B4:q C#5:q | E4:w | D4:h F#4:h | A4:h. G#4:q | F#4:h E4:q G#4:q | F#4:w | "


@song("frostfang", "Frostfang Peaks", -28.5, [30, 75])
def frostfang():
    a, b_ = "F#m A D E D E F#m C#m", "F#m F#m D A D D C#m F#m"
    F = Form("in: F#m D F#m E | a: %s | b: %s | a2: %s | m: D E C#m F#m D E F#m F#m | b2: %s | a3: %s | out: D E F#m F#m" % (a, b_, a, b_, a)); s = begin("frostfang", 80, F, seed=81)
    s.part("psal", -2, -.15, -4); s.part("chm", -6, .3, -4); s.part("cel", -7, -.35, -4); s.part("gls", -11, .1, -2, wide=.9); s.part("vln", -2.5, -.25, -5); s.part("horn", -2, .3, -3); s.part("choir", -7, 0, -2, wide=.9); s.part("harp", -9, -.3, -6); s.part("pad", -13, 0, -4); s.part("low", -9, .1, -7); s.part("drum", -9, 0, -4); s.part("bells", -20, .4, -5); s.part("cym", -21, 0, -3)
    zite_call(s, "cel", "celesta", 1, "F#5", .72, 1, 0, True); zite_call(s, "chm", "chimes", 3, "F#5", .7, 1, 0, True)
    pluck(s, "chm", "chimes", F("a", "a2"), "2 - 4 - 3 - 4 -", .5, .68, 60, 4); pluck(s, "cel", "celesta", F("a", "a2", "a3"), "- 6 - 7 - 6 - 8", .5, .6, 54, 3); sing(s, "psal", "psaltery", FA, F.a, .82, 8)
    sing(s, "horn", "horn", FB, F.b, .84, 8); pluck(s, "harp", "harp", F("b", "b2"), "0 2 3 4 5 4 3 2", .5, .7, 42); sing(s, "vln", "violins", FA, F.a2, .84, 8); sing(s, "psal", "psaltery", FA, F.a2, .68, 8)
    sing(s, "choir", "choirw", "F#5:h. E5:q | E5:h B4:h | C#5:h. E5:q | C#5:w | A5:h. F#5:q | G#5:h E5:h | F#5:w | F#5:w | ", F.m, .82, 8); pluck(s, "chm", "chimes", F("m"), "0 - 2 - 3 - 2 -", .5, .66, 60, 4)
    sing(s, "horn", "hornloud", FB, F.b2, .84, 8); sing(s, "vln", "violinsf", FB, F.b2, .8, 8, 1); sing(s, "vln", "violinsf", FA, F.a3, .86, 8); sing(s, "choir", "choirwa", FA, F.a3, .76, 8); sing(s, "horn", "horn", "F#3:h C#4:h | A3:h E4:h | F#4:h D4:h | E4:w | A3:h D4:h | B3:h E4:h | C#4:h A3:h | C#4:w | ", F.a3, .8, 8)
    pad(s, [("gls", "glasses", 66, 78, "any"), ("gls", "glasses", 59, 70, "any")], {"in": .66, "a": .6, "m": .62, "out": .62}); pad(s, [("pad", "violas", 52, 64, "any"), ("pad", "violins", 61, 73, "any"), ("low", "cellos", 37, 49, "bass")], {"a": .5, "b": .64, "a2": .66, "m": .66, "b2": .8, "a3": .82, "out": .55}); pad(s, [("choir", "choirm", 45, 60, "any")], {"m": .64, "b2": .72, "a3": .74, "out": .55}); pad(s, [("low", "bassbow", 28, 40, "bass")], {"b2": .72, "a3": .76})
    drums(s, "drum", F("b", "m"), "w - - - - - - -", .5, -.04); drums(s, "drum", F("a2"), "w - - - m - - -", .5, -.06); drums(s, "drum", F("b2", "a3"), "W - - w - - w -", .5, -.04); drums(s, "bells", F("a2", "b2", "a3"), "j - j - j - j -", .5, -.06); swell(s, "cym", F.b2, .74); swell(s, "cym", F.a3, .74)
    zite_call(s, "cel", "celesta", F.out + 2, "F#5", .7, 1, 0, True); s.mix(3.4, 4800); return s


# ---------------------------------------------------------------- Stormcoast: A Dorian, six eighths under sail, a fiddle

CA = "A4:q B4:q C5:q E5:h. | D5:h B4:q G4:h. | A4:q B4:q C5:q D5:h E5:q | E5:w. | A4:q B4:q C5:q E5:h. | G5:h E5:q D5:h. | C5:h B4:q G4:h B4:q | A4:w. | "
CB = "A5:h. G5:h E5:q | G5:h. E5:h D5:q | C5:h D5:q E5:h G5:q | D5:w. | A5:h. G5:h E5:q | C6:h. B5:h G5:q | A5:h G5:q E5:h D5:q | E5:w. | "
CB2 = CB.rsplit("|", 3)[0] + "| A5:h G5:q E5:h G5:q | A5:w. | "


@song("stormcoast", "Stormbreaker Coast", -28.0, [25, 70])
def stormcoast():
    a, b_, b2 = "Am G F C Am C G Am", "Am C F G Am C Am Em", "Am C F G Am C G Am"
    F = Form("in: Am G Am G | a: %s | a2: %s | b: %s | b2: %s | m: F C G Am F C G E | a3: %s | a4: %s | b3: %s | b4: %s | m2: F C G Am F C E E | a5: %s | b5: %s | out: F G Am Am" % (a, a, b_, b2, a, a, b_, b2, a, b2)); s = begin("stormcoast", 336, F, 6, 91)
    s.part("fid", -.5, -.15, -7); s.part("whis", -5, .2, -6); s.part("vln", -3, -.3, -6); s.part("horn", -3, .3, -4); s.part("run", -5.5, .3, -9); s.part("harp", -9, -.4, -7); s.part("cel", -12, .4, -5); s.part("men", -9, 0, -4, wide=.9); s.part("pad", -13, 0, -5); s.part("low", -8, .1, -9); s.part("drum", -5, 0, -8); s.part("tamb", -15, .4, -9); s.part("sea", -26, 0, -9, wide=1)
    r_ = "0 2 3 2 3 2"; pluck(s, "run", "spiccato", F("in", "a", "a2", "a3", "a4", "a5"), r_, 1, .7, 40, .7, group=3); pluck(s, "run", "vspiccato", F("b", "b2", "b3", "b4", "b5"), "0 2 3 4 3 2", 1, .72, 45, .7, group=3); zite_call(s, "cel", "celesta", 1, "A4", .7, 3, 0, True)
    sing(s, "fid", "fiddle", CA, F.a, .84, 8); sing(s, "fid", "fiddle", CA, F.a2, .84, 8); sing(s, "whis", "whistle", CA, F.a2, .72, 8, 1); sing(s, "vln", "violins", CB, F.b, .84, 8); sing(s, "vln", "violins", CB2, F.b2, .86, 8); sing(s, "horn", "horn", "A3:w. | C4:w. | F4:h. C4:h. | D4:w. | E4:w. | G4:w. | D4:h. G4:h. | A4:w. | ", F.b2, .8, 8)
    sea = "A4:w. | G4:h. E4:h. | D4:h. G4:h. | A4:w. | C5:w. | E5:h. C5:h. | B4:h. D5:h. | E5:w. | "; sing(s, "horn", "horn", sea, F.m, .86, 8, 0); pluck(s, "harp", "harp", F("m", "m2"), "0 2 3 4 5 4", 1, .74, 41, 4, group=3)
    sing(s, "fid", "fiddlef", CA, F.a3, .84, 8); sing(s, "horn", "horn", CA, F.a4, .82, 8, 0); sing(s, "vln", "violinsf", CA, F.a4, .84, 8, 1); sing(s, "vln", "violinsf", CB, F.b3, .86, 8); sing(s, "vln", "violinsf", CB2, F.b4, .88, 8); sing(s, "horn", "hornloud", "A3:h. E4:h. | G4:w. | F4:h. A4:h. | G4:w. | E4:h. A4:h. | G4:h. E4:h. | D4:h. G4:h. | A4:w. | ", F.b4, .84, 8)
    sing(s, "vln", "violins", sea.rsplit("|", 3)[0] + "| B4:w. | E5:w. | ", F.m2, .84, 8); sing(s, "fid", "fiddlef", CA, F.a5, .86, 8); sing(s, "whis", "whistle", CA, F.a5, .76, 8, 1); sing(s, "vln", "violinsf", CB2, F.b5, .88, 8); sing(s, "fid", "fiddlef", CB2, F.b5, .8, 8)
    pad(s, [("pad", "violas", 52, 64, "any"), ("pad", "violins", 60, 71, "any"), ("low", "cellos", 36, 48, "bass")], {"a2": .56, "b": .7, "b2": .74, "m": .72, "a3": .7, "a4": .78, "b3": .8, "b4": .84, "m2": .72, "a5": .76, "b5": .86, "out": .6}, 4); pad(s, [("men", "choirm", 45, 60, "any"), ("men", "choirm", 40, 52, "bass")], {"m": .7, "b3": .7, "b4": .8, "m2": .74, "b5": .82, "out": .6}, 4)
    drums(s, "drum", F("a", "a2"), "f - n m - n", 1, -.04); drums(s, "drum", F("b", "b2", "a3"), "F - n f n n", 1); drums(s, "drum", F("m", "m2"), "w - - w - -", 1, -.02); drums(s, "drum", F("a4", "b3", "b4", "a5", "b5"), "W - n T n m", 1, -.03); drums(s, "tamb", F("b", "b2", "b3", "b4", "b5"), "- - - g - -", 1, -.04)
    zite_call(s, "cel", "celesta", F.out + 2, "A4", .72, 3, 0, True); sing(s, "fid", "fiddle", "C5:h A4:q F4:h. | D5:h B4:q G4:h. | A4:w. | A4:w. | ", F.out, .76, 4); s.mix(2.3, 4200); return s


# ---------------------------------------------------------------- Evernight: B flat minor, a choir, soft piano, a cello alone

EA = "F4:h. Gb4:q | F4:h Db4:h | Eb4:h. F4:q | C4:w | Db4:h. Eb4:q | F4:h Ab4:h | Gb4:q F4:q Eb4:q C4:q | Bb3:w | "
EB = "Bb4:q F5:q C6:h | Db6:h. C6:q | Ab5:q Gb5:q F5:h | Eb5:w | Gb5:q Ab5:q Bb5:h | C6:h Ab5:h | F5:w | F5:w | "


@song("evernight", "Evernight Kingdom", -28.5, [30, 80])
def evernight():
    a, b_ = "Bbm Bbm Ebm F Gb Db Ebm Bbm", "Bbm Gb Db Ab Ebm Ab F F"
    F = Form("in: Bbm Gb Bbm F | a: %s | b: %s | a2: %s | b2: %s | out: Gb Ebm Bbm Bbm" % (a, b_, a, b_)); s = begin("evernight", 66, F, seed=101)
    s.part("cello", 0, .2, -4); s.part("piano", -5, -.2, -5); s.part("cel", -3, .3, -3); s.part("choir", -3, 0, -1, wide=.95); s.part("men", -7, 0, -1, wide=.95); s.part("gls", -13, 0, -1, wide=.9); s.part("vln", -4, -.3, -4); s.part("pad", -12, 0, -4); s.part("low", -8, .1, -6); s.part("drum", -9, 0, -3); s.part("cym", -22, 0, -2)
    zite_call(s, "cel", "celesta", 1, "Bb4", .72, 1, 0, True); zite_call(s, "cel", "celesta", 3, "Bb4", .7, 1, 0, True); pluck(s, "piano", "pianosoft", F("in", "a"), "0 - 3 - 4 - 3 -", .5, .7, 34, 4)
    sing(s, "cello", "cellos", EA, F.a, .86, 8, -1); sing(s, "cel", "celesta", EB, F.b, .8, 8); pluck(s, "piano", "pianosoft", F("b", "b2"), "0 2 3 4 5 4 3 2", .5, .7, 34, 4); sing(s, "vln", "violins", "Db5:w | Bb4:w | Ab4:w | C5:w | Bb4:w | C5:w | A4:w | C5:w | ", F.b, .7, 8)
    sing(s, "choir", "choirwa", EA, F.a2, .84, 8, 0); sing(s, "vln", "violins", EA, F.a2, .74, 8, 1); pluck(s, "piano", "pianosoft", F("a2"), "0 2 3 4 5 4 3 2", .5, .72, 34, 4)
    sing(s, "choir", "choirwa", EB, F.b2, .84, 8, -1); sing(s, "cel", "celesta", EB, F.b2, .72, 8); sing(s, "vln", "violinsf", EB, F.b2, .74, 8, 0); sing(s, "cello", "cellosf", "Bb2:w | Gb3:h Db4:h | F3:w | Eb3:h C4:h | Gb3:w | Eb3:h Ab3:h | A3:w | F3:w | ", F.b2, .82, 8)
    pad(s, [("men", "choirm", 46, 60, "any"), ("men", "choirm", 41, 53, "bass")], {"in": .62, "a": .6, "b": .66, "a2": .76, "b2": .8, "out": .64}); pad(s, [("choir", "choirw", 60, 72, "any")], {"in": .56, "b": .62, "out": .6}); pad(s, [("gls", "glasses", 65, 77, "any")], {"in": .6, "b": .6, "out": .6}); pad(s, [("pad", "violas", 53, 65, "any"), ("low", "cellos", 34, 46, "bass")], {"a": .5, "b": .62, "a2": .72, "b2": .8, "out": .54}); pad(s, [("low", "bassbow", 28, 40, "bass")], {"b": .6, "a2": .72, "b2": .76, "out": .56})
    drums(s, "drum", F("b", "a2", "b2"), "w - - - - - - -", .5, -.04); swell(s, "cym", F.a2, .74); swell(s, "cym", F.b2, .76); zite_call(s, "cel", "celesta", F.out + 2, "Bb4", .7, 1, 0, True); s.mix(3.8, 3400); return s


# ---------------------------------------------------------------- the small hubs: F, a dance in three

UA = "F4:q A4:q C5:q | D5:h C5:q | Bb4:q A4:q G4:q | A4:h. | F4:q A4:q C5:q | F5:h E5:q | D5:q C5:q B4:q | C5:h. | "
UA2 = "Bb4:q D5:q F5:q | E5:h C5:q | D5:q C5:q A4:q | Bb4:h. | G4:q Bb4:q D5:q | C5:h A4:q | Bb4:q G4:q E4:q | F4:h. | "
UB = "D5:q. E5:e F5:q | E5:q C5:q A4:q | D5:q. E5:e F5:q | A5:h. | G5:q. F5:e E5:q | F5:q D5:q Bb4:q | A4:q B4:q C#5:q | D5:h. | "


@song("hub", "A Lamp in the Window", -29.0, [25, 60])
def hub():
    a, a2, b_ = "F Bb C F F F G7 C", "Bb C F Bb Gm F/C C7 F", "Dm Am Dm F C Bb A Dm"
    F = Form("in: F C F C | a: %s | a2: %s | b: %s | a3: %s | a4: %s | b2: %s | m: Gm Dm Bb F Gm Dm G7 C | a5: %s | a6: %s | out: Bb F C7 F F" % (a, a2, b_, a, a2, b_, a, a2)); s = begin("hub", 138, F, 3, 111)
    s.part("clar", 0, .1, -8); s.part("fid", -1, -.2, -8); s.part("dul", -6, -.35, -9); s.part("pizz", -8, .35, -9); s.part("rec", -3, .2, -8); s.part("cel", -11, .4, -6); s.part("harp", -8, -.3, -8); s.part("pad", -15, 0, -5); s.part("bass", -7, 0, -13); s.part("drum", -9, .1, -9); s.part("tamb", -17, -.4, -9)
    pluck(s, "dul", "dulcimer", F("in", "a", "a2", "a3", "a4", "a5", "a6"), "0 2+3 2+3", 1, .7, 50, .9, group=3); pluck(s, "pizz", "pizz", F("a2", "b", "b2", "a4", "a6"), "- 2 3", 1, .72, 55, group=3); zite_call(s, "cel", "celesta", 1, "F4", .68, 1, 1)
    sing(s, "clar", "clarinet", UA, F.a, .82, 8); sing(s, "clar", "clarinet", UA2, F.a2, .84, 8); sing(s, "fid", "fiddle", UB, F.b, .82, 8); sing(s, "rec", "recorder", UA, F.a3, .8, 8, 1); sing(s, "rec", "recorder", UA2, F.a4, .82, 8, 1); sing(s, "clar", "clarinet", "D4:h. | E4:h. | F4:h. | F4:h. | D4:h. | F4:h. | E4:h. | F4:h. | ", F.a4, .72, 8)
    sing(s, "fid", "fiddle", UB, F.b2, .82, 8); sing(s, "clar", "clarinet", "F4:h. | C4:h. | F4:h. | C5:h. | E4:h. | D4:h. | E4:h. | F4:h. | ", F.b2, .74, 8); sing(s, "cel", "celesta", "D5:h Bb4:q | F5:h D5:q | D5:h C5:q | A4:h. | D5:h G5:q | F5:h D5:q | F5:h D5:q | E5:h. | ", F.m, .78, 8); pluck(s, "harp", "harp", F("m"), "0 2 3 4 3 2", .5, .72, 43)
    sing(s, "fid", "fiddle", UA, F.a5, .8, 8); sing(s, "clar", "clarinet", UA, F.a5, .78, 8); sing(s, "fid", "fiddle", UA2, F.a6, .82, 8); sing(s, "rec", "recorder", UA2, F.a6, .76, 8, 1); sing(s, "clar", "clarinet", "D5:h C5:q | A4:h. | G4:h E4:q | F4:h. | F4:h. | ", F.out, .74, 5)
    pad(s, [("pad", "violas", 52, 64, "any"), ("pad", "cellos", 38, 50, "bass")], {"a2": .5, "b": .58, "a4": .6, "b2": .62, "m": .62, "a5": .62, "a6": .64, "out": .5}); low(s, "bass", "bass", F("a", "a2", "b", "a3", "a4", "b2", "m", "a5", "a6"), "r--", 1, .76); drums(s, "drum", F("a", "a2", "a3"), "f n n", 1, -.03); drums(s, "drum", F("b", "a4", "b2", "a5", "a6"), "f - n - n n", .5, -.02); drums(s, "tamb", F("b", "b2", "a5", "a6"), "- g g", 1, -.06)
    zite_call(s, "harp", "harp", F.out + 3, "F3", .7, .5); s.mix(1.4, 5000); return s
