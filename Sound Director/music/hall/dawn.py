"""The Dawn Stair (Melvin, SD, 2026-12-30): one quiet loop while he climbs, three voices that may come in on it in any order, and the forty seconds when the great crystal opens.
Every crystal is a note of the Zite's call: fire D, frost A, thunder E. The fourth, F sharp, is what makes it whole and what makes it major: it is in none of the four loops. It comes when the great one opens."""
from zite import *
PLAN = "a: D5 G/D C D5 | b: C Am7 G Dsus/A | c: Am7 D5 G Dsus/A | d: C Am7 D5 D5"
BPM = 63


def stair(name, seed): return begin(name, BPM, Form(PLAN), seed=seed)      # all four: 16 bars, the same length to the sample


@song("dawn_stair", "The Dawn Stair", -32.0)
def climb():
    s = stair("dawn_stair", 401); F = s.F; s.part("harp", 0, -.15, -5); s.part("cel", -6, .35, -2); s.part("pad", -8, 0, -3); s.part("low", -7, .1, -5); s.part("glass", -13, -.3, 0)
    pluck(s, "harp", "harp", F("a", "c"), "0 - 2 - 3 - 4 -", .5, .62, 38, 3.2); pluck(s, "harp", "harp", F("b", "d")[:7], "0 - 2 - 3 - 2 -", .5, .6, 38, 3.2)
    pad(s, [("pad", "violas", 50, 62, "any"), ("low", "cellos", 36, 50, "bass")], {"a": .42, "b": .5, "c": .52, "d": .44}, 7.5, (.4, .5))
    for bar, L in ((2, ("D5", "A5")), (6, ("D5", "A5", "E6")), (11, ("D5", "A5")), (16, ("D5", "A5", "E6"))):      # the call, and it never gets to its end
        for i, n in enumerate(L): s.note("cel", "celesta", (bar - 1) * 4 + 1 + i, 4, midi(n), .68 + .02 * i, .01)
    s.note("glass", "glasses", 0, 7, midi("A4"), .6, .01, (.5, .5)); s.note("glass", "glasses", 32, 7, midi("E5"), .56, .01, (.5, .5)); s.mix(3.4, 4200); return s


@song("dawn_fire", "The Dawn Stair: the voice of fire", -33.0)
def fire():
    s = stair("dawn_fire", 402); F = s.F; s.part("horn", 0, -.25, -3); s.part("cello", -4, .25, -5); s.part("drum", 0, 0, -5)
    A = "D4:h. E4:q | G4:h A4:h | G4:q E4:q D4:h | D4:h. r:q | E4:h. G4:q | A4:h C5:h | B4:q A4:q G4:h | A4:h. r:q | "; B = "A4:h. C5:q | D5:h C5:h | B4:h G4:h | A4:h. r:q | G4:h. A4:q | G4:h E4:h | D4:w | r:w | "
    sing(s, "horn", "horn", A, F.a, .78, 8); sing(s, "horn", "horn", B, F.c, .82, 8); sing(s, "cello", "cellos", A, F.a, .74, 8, -1); sing(s, "cello", "cellos", B, F.c, .8, 8, -1)
    drums(s, "drum", F("a", "b", "c", "d"), "f - - m - - - -", .5, -.14); s.mix(3.0, 4000); return s


@song("dawn_frost", "The Dawn Stair: the voice of frost", -35.0)
def frost():
    s = stair("dawn_frost", 403); F = s.F; s.part("glass", 0, .3, -2); s.part("flute", -3, .15, -3); s.part("cel", -7, -.35, -2)
    A = "r:h A5:h | B5:h G5:h | E5:w | r:h A5:q D6:q | E6:h. D6:q | C6:h A5:h | B5:w | D6:h E6:h | "; B = "E6:h. D6:q | A5:w | D6:h B5:h | E6:h D6:h | C6:h. D6:q | A5:h G5:h | A5:w | A5:h r:h | "
    sing(s, "glass", "glasses", A, F.a, .78, 8); sing(s, "glass", "glasses", B, F.c, .8, 8); sing(s, "flute", "flute", A, F.a, .7, 8); sing(s, "flute", "flute", B, F.c, .74, 8)
    pluck(s, "cel", "celesta", F("a", "b", "c", "d"), "- - 5 - - 4 - 3", .5, .62, 48, 2.0, .0); s.mix(3.6, 5200); return s


@song("dawn_thunder", "The Dawn Stair: the voice of thunder", -32.5)
def thunder():
    s = stair("dawn_thunder", 404); F = s.F; s.part("men", 0, 0, -3, wide=.95); s.part("trem", -3, .2, -4); s.part("bone", -4, -.3, -3); s.part("drum", 6, 0, -1)
    pad(s, [("men", "choirm", 50, 62, "any"), ("men", "choirm", 45, 57, "any"), ("men", "choirm", 40, 51, "bass")], {"a": .64, "b": .72, "c": .76, "d": .66}, 7.5, (.4, .5)); pad(s, [("trem", "cellotrem", 45, 60, "any")], {"b": .5, "c": .56}); pad(s, [("bone", "bonesoft", 38, 50, "bass")], {"c": .56, "d": .5})
    for b in range(1, 17, 2):      # far off, over the sea of sand
        for i, (at, v) in enumerate(((2.0, .5), (2.5, .54), (3.0, .6), (3.33, .62), (3.67, .66), (4.0, .74))): s.hit("drum", "warsoft", (b - 1) * 4 + at, v)
    s.mix(3.4, 3600); return s


@song("dawn_opens", "It Has Never Flown Before", -25.0, [900, 1200])
def opens():
    F = Form("in: D5 Dsus | o: D Bm G D/A D/F# G | fall: Gadd9 A | fly: D G Dadd9 | end: D"); s = begin("dawn_opens", 72, F, seed=405)
    s.part("one", 0, -.2, -3); s.part("choir", -1, 0, -2, wide=.95); s.part("men", -5, 0, -2, wide=.95); s.part("vln", 0, -.3, -5); s.part("horn", 0, .3, -4); s.part("pad", -7, 0, -4); s.part("low", -5, .1, -6); s.part("harp", -3, -.35, -5); s.part("cel", 0, .35, -3); s.part("small", 1, .1, -4); s.part("drum", 3, 0, -4); s.part("cym", -9, 0, -3)
    # gathering: the three it has, one after another, and a breath
    for i, (inst, n, at, long) in enumerate((("horn", "D4", 0, 7), ("glasses", "A4", 2, 5.2), ("violins", "E5", 4, 3.2))): s.note("one", inst, at, long, midi(n), .8 + .03 * i, .01, (.7, .98))
    s.note("low", "cellotrem", 0, 7.2, midi("D3"), .7, .01, (.8, .98)); s.note("low", "bassbow", 0, 7.2, midi("D2"), .7, .01, (.7, .98)); swell(s, "cym", F.o, .74)
    for i, n in enumerate(("D3", "A3", "D4", "E4", "A4", "D5", "E5", "A5", "D6", "E6")): s.note("harp", "harp", 5.6 + i * .16, 1.2, midi(n), .64 + .02 * i, .004)
    # it opens: the fourth note is there, and with it the whole chord
    T = "F#5:h. E5:q | D5:h A4:h | B4:q D5:q G5:h | F#5:h E5:h | F#5:h. A5:q | B5:h A5:h | "
    sing(s, "vln", "violinsf", T, F.o, .92, 6, 0); sing(s, "choir", "choirwa", T, F.o, .9, 6); sing(s, "horn", "hornloud", T, F.o, .84, 6, -1)
    pad(s, [("men", "choirm", 50, 62, "any"), ("men", "choirm", 42, 54, "bass"), ("pad", "violas", 55, 67, "any"), ("pad", "violins", 62, 74, "any"), ("low", "cellosf", 36, 50, "bass"), ("low", "bone", 38, 50, "bass")], {"o": .84}); pad(s, [("low", "bassbow", 28, 40, "bass")], {"o": .8})
    pluck(s, "harp", "harp", F("o"), "0 2 4 5 7 6 5 4", .5, .8, 38, 2.4); s.hit("drum", "bdrumhard", 8, .94); s.hit("cym", "cymhit", 8, .86); drums(s, "drum", F("o"), "B - - f w - f -", .5, -.03); swell(s, "cym", F.o + 4, .68)
    zite_call(s, "cel", "celesta", F.o, "D6", .86, .25, .0); zite_call(s, "cel", "celesta", F.o + 4, "D6", .82, .5, 0)
    # and out of it something small falls: down, down, and it catches itself
    pad(s, [("pad", "violins", 62, 76, "any"), ("pad", "violas", 55, 67, "any")], {"fall": .46, "fly": .56, "end": 0}); a = (F.fall - 1) * 4
    for i, n in enumerate(("F#7", "E7", "D7", "B6", "A6", "F#6", "E6", "D6", "B5", "A5", "F#5")): s.note("cel", "celesta", a + .5 + .26 * i + .012 * i * i, 1.6, midi(n), .8 - .012 * i, .006)
    for at, long, n, v in ((4.5, .3, "D5", .7), (4.9, .3, "F#5", .72), (5.25, .45, "E5", .7), (6.0, .3, "F#5", .74), (6.3, .3, "A5", .78), (6.6, 1.0, "B5", .8)): s.note("small", "ocarina", a + at, long, midi(n), v, .008)
    # it flies: the great tune, as small as it is itself
    sing(s, "small", "ocarina", "F#5:h. E5:q | D5:h A5:q B5:q | A5:w | ", F.fly, .82, 3); sing(s, "one", "flute", "r:w | r:h F#5:q G5:q | F#5:w | ", F.fly, .74, 3); pluck(s, "harp", "harp", F("fly")[:2], "0 2 3 4 5 4 3 2", .5, .66, 43, 2.4)
    pad(s, [("low", "cellos", 36, 50, "bass")], {"fly": .5}); zite_call(s, "harp", "harp", F.fly + 2, "D4", .7, .5, 0); zite_call(s, "cel", "celesta", F.fly + 2, "D6", .72, .5, 2, ring=4); s.mix(3.0, 4800)
    k = int(5.0 * SR); s.out[-k:] *= (np.cos(np.linspace(0, np.pi / 2, k)) ** 1.5)[:, None]; return s
