"""The fights with the bosses, Zithrael's three acts and the ending (Melvin, SD, 2026-12-30). Real drums, a tune from the first bar, and never a bar without something that drives."""
from zite import *


def war(s, part, bars, pat, v=0.0): drums(s, part, bars, pat, .5, v)


# ---------------------------------------------------------------- 1: the beasts. D minor, fast, on the hunt

B1 = "D4:q. F4:e E4:q D4:q | A4:h. G4:q | F4:q. G4:e F4:q E4:q | D4:h C4:h | D4:q. F4:e E4:q D4:q | Bb4:h. A4:q | G4:q F4:q E4:q G4:q | A4:w | "
B2 = "A5:q. G5:e F5:q E5:q | F5:q. E5:e D5:h | G5:q. F5:e E5:q D5:q | E5:q C#5:q A4:h | A5:q. Bb5:e A5:q G5:q | F5:q G5:q A5:h | Bb5:q A5:q G5:q E5:q | D5:w | "
B3 = "D5:h. E5:q | F5:h D5:h | E5:h. F5:q | G5:h E5:h | F5:h. G5:q | A5:h F5:h | G5:h E5:h | A5:w | "


@song("boss_1", "Teeth and Thunder", -27.0)
def boss_1():
    a, b_, m = "Dm F Bb C Dm Gm C A", "Dm Bb C A Dm F Gm Dm", "Bb Bb C C Dm Dm Gm A"
    F = Form("in: Dm Dm Bb A | a: %s | a2: %s | b: %s | br: Dm Dm Bb Bb Gm Gm A A | m: %s | a3: %s | b2: %s | a4: %s | b3: %s" % (a, a, b_, m, a, b_, a, b_)); s = begin("boss_1", 146, F, seed=201)
    s.part("horn", 0, .2, -8); s.part("vln", -2, -.3, -8); s.part("spic", -5, .3, -11); s.part("bone", -4, .35, -9); s.part("cello", -4, .2, -9); s.part("choir", -7, 0, -5, wide=.9); s.part("men", -9, 0, -5, wide=.9); s.part("cel", -11, .4, -6); s.part("pad", -13, 0, -7); s.part("low", -6, .1, -11); s.part("drum", -2, 0, -10); s.part("tick", -14, -.4, -11); s.part("cym", -17, .1, -6)
    o, o2 = "0 0 2 0 0 3 0 2", "0 2 3 2 4 2 3 2"; pluck(s, "spic", "spiccato", F("in", "a", "a2", "br", "a3", "a4"), o, .5, .8, 36, .4); pluck(s, "spic", "vspiccato", F("b", "m", "b2", "b3"), o2, .5, .8, 50, .4); pluck(s, "cello", "cellosf", F("b", "b2", "b3"), "0 0 1 0 0 0 1 0", .5, .74, 36, .45)
    sing(s, "horn", "hornloud", B1, F.a, .86, 8); sing(s, "horn", "hornloud", B1, F.a2, .86, 8); sing(s, "vln", "violinsf", B1, F.a2, .84, 8, 1); sing(s, "vln", "violinsf", B2, F.b, .88, 8); sing(s, "bone", "bone", "D3:h A3:h | Bb3:h F3:h | C4:h G3:h | A3:w | D4:h A3:h | F3:h C4:h | G3:h Bb3:h | D3:w | ", F.b, .82, 8)
    sing(s, "bone", "bone", "D3:q. F3:e E3:q D3:q | A3:w | D3:q. F3:e E3:q D3:q | Bb3:w | G3:q. Bb3:e A3:q G3:q | D4:w | A3:q. C#4:e B3:q A3:q | E4:w | ", F.br, .86, 8); zite_call(s, "cel", "celesta", F.br + 3, "D5", .76, .5, 0, True); zite_call(s, "cel", "celesta", F.br + 7, "D5", .78, .5, 0, True)
    sing(s, "choir", "choirwa", B3, F.m, .86, 8); sing(s, "horn", "hornloud", "Bb3:w | D4:w | C4:w | E4:w | D4:w | F4:w | D4:w | C#4:w | ", F.m, .8, 8)
    sing(s, "horn", "hornstac", B1, F.a3, .8, 8); sing(s, "cello", "cellosf", B1, F.a3, .86, 8); sing(s, "vln", "violinsf", B2, F.b2, .88, 8); sing(s, "horn", "hornloud", B2, F.b2, .82, 8, -1); sing(s, "vln", "violinsf", B1, F.a4, .88, 8, 1); sing(s, "horn", "hornloud", B1, F.a4, .86, 8); sing(s, "vln", "violinsf", B2, F.b3, .9, 8); sing(s, "choir", "choirwa", B2, F.b3, .84, 8, 0)
    pad(s, [("pad", "violas", 50, 62, "any"), ("pad", "violins", 57, 69, "any")], {"in": .7, "a": .6, "a2": .7, "b": .76, "br": .56, "m": .76, "a3": .66, "b2": .8, "a4": .82, "b3": .86}, 4); pad(s, [("men", "choirm", 45, 60, "any"), ("men", "choirm", 40, 52, "bass")], {"m": .78, "b2": .72, "a4": .74, "b3": .82}, 4)
    low(s, "low", "cellosf", F("a", "a2", "b", "br", "m", "a3", "b2", "a4", "b3"), "r..f", 1, .84, 36); low(s, "low", "bassbow", F("a2", "b", "m", "b2", "a4", "b3"), "r...", 1, .8, 28)
    war(s, "drum", F("in", "a"), "W - f f w - f f"); war(s, "drum", F("a2", "a3"), "W f f T w f T t"); war(s, "drum", F("b", "b2", "a4", "b3"), "B f w f W f T t", .02); war(s, "drum", F("br"), "W - - x W - x x", .02); war(s, "drum", F("m"), "B - w f W - w f"); war(s, "tick", F("a2", "b", "a3", "b2", "a4", "b3"), "- r - r - r - r", .02)
    for b in (F.a, F.b, F.m, F.b2, F.b3): swell(s, "cym", b, .8); s.hit("cym", "cymhit", (b - 1) * 4, .84)
    s.mix(1.5, 4400); return s


# ---------------------------------------------------------------- 2: the giants and the stone. G minor, heavy

S1 = "G3:h. Bb3:q | A3:q G3:q D4:h | Eb4:h. D4:q | C4:q Bb3:q A3:h | G3:h. Bb3:q | D4:q C4:q F4:h | Eb4:q D4:q C4:q A3:q | G3:w | "
S2 = "D5:h Eb5:q D5:q | C5:h. Bb4:q | C5:h D5:q C5:q | Bb4:h A4:h | G4:h A4:q Bb4:q | C5:h D5:q Eb5:q | F#5:h. G5:q | A5:w | "
S3 = "G4:q. A4:e Bb4:q D5:q | Eb5:h D5:h | C5:q. D5:e Eb5:q G5:q | F5:h. r:q | G5:q. F5:e Eb5:q D5:q | C5:h Eb5:h | D5:q C5:q Bb4:q A4:q | G4:w | "


@song("boss_2", "The Hill That Walks", -27.0)
def boss_2():
    a, b_, m = "Gm Gm Eb F Gm Bb D7 Gm", "Gm Cm F Gm Gm Cm D D", "Gm Eb Cm Bb Eb Cm D7 Gm"
    F = Form("in: Gm Gm Eb D | a: %s | a2: %s | b: %s | m: %s | a3: %s | b2: %s | m2: %s | a4: %s" % (a, a, b_, m, a, b_, m, a)); s = begin("boss_2", 116, F, seed=211)
    s.part("bone", 0, .25, -7); s.part("horn", -2, -.15, -7); s.part("vln", -2.5, -.3, -8); s.part("spic", -6, .3, -10); s.part("cello", -4, .2, -8); s.part("men", -5, 0, -4, wide=.9); s.part("choir", -8, 0, -4, wide=.9); s.part("cel", -11, .4, -6); s.part("pad", -13, 0, -6); s.part("low", -6, .1, -10); s.part("drum", -1, 0, -8); s.part("anvil", -11, .4, -7); s.part("cym", -17, 0, -5)
    pluck(s, "spic", "spiccato", F("in", "a", "a2", "a3", "a4"), "0 - 0 2 0 - 3 2", .5, .8, 36, .4); pluck(s, "spic", "vspiccato", F("b", "m", "b2", "m2"), "0 2 3 2 4 3 2 3", .5, .78, 48, .4)
    sing(s, "bone", "bone", S1, F.a, .88, 8); sing(s, "bone", "bone", S1, F.a2, .88, 8); sing(s, "horn", "hornloud", S1, F.a2, .84, 8, 1); sing(s, "vln", "violinsf", S2, F.b, .88, 8); sing(s, "horn", "hornloud", "G3:w | Eb4:w | F4:h C4:h | D4:w | Bb3:w | G4:w | F#4:h A3:h | D4:w | ", F.b, .82, 8)
    sing(s, "horn", "hornloud", S3, F.m, .88, 8, -1); sing(s, "vln", "violinsf", S3, F.m, .8, 8); zite_call(s, "cel", "celesta", F.m + 3, "Bb4", .76, .5); sing(s, "men", "choirm", S1, F.a3, .9, 8); sing(s, "cello", "cellosf", S1, F.a3, .86, 8); sing(s, "vln", "violinsf", S2, F.b2, .88, 8); sing(s, "choir", "choirwa", S2, F.b2, .84, 8); sing(s, "bone", "bone", "G3:h D3:h | C3:h G3:h | F3:h C4:h | G3:h D3:h | G3:h Bb3:h | C4:h G3:h | D3:h A3:h | D4:w | ", F.b2, .84, 8)
    sing(s, "vln", "violinsf", S3, F.m2, .9, 8, 0); sing(s, "horn", "hornloud", S3, F.m2, .86, 8, -1); sing(s, "bone", "bone", S1, F.a4, .9, 8); sing(s, "horn", "hornloud", S1, F.a4, .88, 8, 1); sing(s, "vln", "violinsf", S1, F.a4, .86, 8, 2)
    pad(s, [("pad", "violas", 50, 62, "any"), ("pad", "violins", 57, 69, "any")], {"in": .7, "a": .6, "a2": .7, "b": .76, "m": .74, "a3": .7, "b2": .82, "m2": .84, "a4": .86}, 4); pad(s, [("men", "choirm", 43, 58, "any"), ("men", "choirm", 48, 62, "any")], {"b": .66, "b2": .8, "m2": .78, "a4": .82}, 4)
    low(s, "low", "cellosf", F("a", "a2", "b", "m", "a3", "b2", "m2", "a4"), "r.rf", 1, .86, 36); low(s, "low", "bassbow", F("a", "a2", "b", "m", "a3", "b2", "m2", "a4"), "r...", 1, .82, 28)
    war(s, "drum", F("in", "a"), "B - - f W - - f", .02); war(s, "drum", F("a2", "a3"), "B - f f W - T t", .02); war(s, "drum", F("b", "m"), "B - w f W - w T"); war(s, "drum", F("b2", "m2", "a4"), "B f w f W f T T", .02); war(s, "anvil", F("a", "a2", "a3", "a4"), "- - r - - - r -", .1); war(s, "anvil", F("b2", "m2"), "- - r - - - r r", .1)
    for b in (F.a, F.b, F.a3, F.b2, F.m2, F.a4): swell(s, "cym", b, .8); s.hit("cym", "cymhit", (b - 1) * 4, .84)
    s.mix(1.9, 3800); return s


# ---------------------------------------------------------------- 3: the dark ones. E minor, a plucked spider of a tune

V1 = "E4:e F#4:e G4:q B4:q A#4:q | B4:h. r:q | C5:e B4:e A4:q F#4:q D#4:q | E4:h. r:q | E4:e F#4:e G4:q B4:q D5:q | C5:h. B4:q | A4:q C5:q B4:q D#4:q | E4:w | "
V2 = "G5:h. F#5:q | E5:h B4:h | C5:h. D5:q | B4:w | A4:h. C5:q | F#5:h E5:h | D#5:h. F#5:q | B5:w | "


@song("boss_3", "What the Dark Kept", -27.0)
def boss_3():
    a, b_, m = "Em B B7 Em Em C Am Em", "Em Em C G Am F#dim B7 B7", "C C Em Em F F B7 B7"
    F = Form("in: Em Em C B7 | a: %s | a2: %s | b: %s | m: %s | a3: %s | b2: %s | a4: %s | b3: %s" % (a, a, b_, m, a, b_, a, b_)); s = begin("boss_3", 134, F, seed=221)
    s.part("psal", 0, -.2, -7); s.part("cel", -5, .35, -6); s.part("vln", -2, -.3, -7); s.part("trem", -8, .3, -8); s.part("cello", -4, .2, -8); s.part("spic", -6, .3, -10); s.part("choir", -4, 0, -4, wide=.9); s.part("men", -8, 0, -4, wide=.9); s.part("horn", -4, .2, -7); s.part("pad", -13, 0, -6); s.part("low", -6, .1, -10); s.part("drum", -3, 0, -9); s.part("tick", -13, -.4, -9); s.part("cym", -18, 0, -5)
    pluck(s, "spic", "spiccato", F("in", "a", "a2", "a3", "a4"), "0 - 2 0 - 0 3 2", .5, .78, 40, .4); pluck(s, "spic", "vspiccato", F("b", "b2", "b3"), "2 3 4 3 5 4 3 4", .5, .76, 48, .4); zite_call(s, "cel", "celesta", 1, "E5", .76, .5, 0, True); zite_call(s, "cel", "celesta", 3, "E5", .78, .5, 0, True)
    sing(s, "psal", "psalpluck", V1, F.a, .88, 8, 1); sing(s, "cello", "cellosf", V1, F.a, .8, 8); sing(s, "cel", "celesta", V1, F.a, .74, 8, 1); sing(s, "vln", "violinsf", V1, F.a2, .86, 8, 1); sing(s, "psal", "psalpluck", V1, F.a2, .84, 8, 1); sing(s, "choir", "choirwa", V2, F.b, .88, 8); sing(s, "horn", "hornloud", "E3:h B3:h | G3:w | E3:h G3:h | D4:w | C4:h A3:h | C4:w | F#3:h A3:h | D#4:w | ", F.b, .8, 8)
    sing(s, "cello", "cellosf", "E3:q. G3:e C4:h | B3:h G3:h | G3:q. B3:e E4:h | D4:h B3:h | A3:q. C4:e F4:h | E4:h C4:h | D#4:q. F#4:e A4:h | B3:w | ", F.m, .9, 8); pluck(s, "cel", "celesta", F("m"), "4 - 5 - 6 - 5 -", .5, .72, 52); sing(s, "vln", "violinsf", V1, F.a3, .86, 8, 1); sing(s, "horn", "hornloud", V1, F.a3, .82, 8, 0)
    sing(s, "vln", "violinsf", V2, F.b2, .88, 8); sing(s, "choir", "choirwa", V2, F.b2, .84, 8, 0); sing(s, "psal", "psalpluck", V1, F.a4, .88, 8, 1); sing(s, "cello", "cellosf", V1, F.a4, .8, 8); sing(s, "vln", "violinsf", V1, F.a4, .84, 8, 1); sing(s, "choir", "choirwa", "B4:w | F#4:w | A4:w | G4:w | B4:w | E5:w | C5:h B4:h | G4:w | ", F.a4, .8, 8); sing(s, "vln", "violinsf", V2, F.b3, .9, 8, 0); sing(s, "choir", "choirwa", V2, F.b3, .88, 8); sing(s, "horn", "hornloud", V2, F.b3, .82, 8, -1)
    pad(s, [("trem", "cellotrem", 40, 55, "any"), ("trem", "cellotrem", 45, 60, "any")], {"in": .76, "a": .6, "b": .7, "m": .76, "b2": .78, "b3": .82}, 4); pad(s, [("pad", "violas", 50, 62, "any"), ("pad", "violins", 57, 69, "any")], {"a2": .68, "b": .7, "m": .6, "a3": .72, "b2": .8, "a4": .8, "b3": .84}, 4); pad(s, [("men", "choirm", 45, 60, "any"), ("men", "choirm", 40, 52, "bass")], {"m": .78, "b2": .76, "a4": .74, "b3": .82}, 4)
    low(s, "low", "cellosf", F("a", "a2", "b", "a3", "b2", "a4", "b3"), "r..f", 1, .84, 36); low(s, "low", "bassbow", F("a2", "b", "m", "a3", "b2", "a4", "b3"), "r...", 1, .8, 28)
    war(s, "drum", F("in", "a"), "W - f - - f w -"); war(s, "drum", F("a2", "a3"), "W - f f T f w f"); war(s, "drum", F("b", "b2", "b3", "a4"), "B - w f W f T t", .02); war(s, "drum", F("m"), "w - - w w - - -", .06); war(s, "tick", F("a", "a2", "a3", "a4"), "c - - c - - c -", .04); war(s, "tick", F("b", "b2", "b3"), "- r - r - r - r")
    for b in (F.a2, F.b, F.a3, F.b2, F.b3): swell(s, "cym", b, .8); s.hit("cym", "cymhit", (b - 1) * 4, .82)
    s.mix(2.0, 4400); return s


# ---------------------------------------------------------------- Zithrael. His tune is the Zite's call turned round and falling

K1 = "Eb5:h. D5:q | G4:h C5:h | Ab4:h. Bb4:q | G4:w | Eb5:h. D5:q | G4:h Eb5:h | F5:q Eb5:q D5:q B4:q | C5:w | "
K2 = "G5:q. F5:e Eb5:q D5:q | Eb5:h C5:h | Ab5:q. G5:e F5:q Eb5:q | D5:h G5:h | C6:q. Bb5:e Ab5:q G5:q | F5:h Ab5:h | G5:q F5:q Eb5:q D5:q | C5:w | "
KA, KB = "Cm Cm Ab Eb Ab Eb G Cm", "Cm Cm Fm G Ab Fm G Cm"


@song("boss_zithrael", "Zithrael, the First to Fall", -26.8)
def boss_zithrael():
    m = "Ab Ab Bb Bb Cm Cm Fm G"
    F = Form("in: Cm Cm Ab G | a: %s | a2: %s | b: %s | m: %s | a3: %s | b2: %s | m2: %s | a4: %s | b3: %s" % (KA, KA, KB, m, KA, KB, m, KA, KB)); s = begin("boss_zithrael", 140, F, seed=231)
    s.part("choir", 0, 0, -5, wide=.9); s.part("men", -5, 0, -5, wide=.9); s.part("horn", -1.5, .2, -7); s.part("vln", -2, -.3, -8); s.part("spic", -5.5, .3, -10); s.part("bone", -4, .35, -8); s.part("cel", -10, .4, -5); s.part("pad", -13, 0, -6); s.part("low", -5.5, .1, -10); s.part("drum", -2, 0, -9); s.part("tick", -14, -.4, -9); s.part("bell", -12, .3, -3); s.part("cym", -17, 0, -5)
    o = "0 0 2 0 3 0 2 0"; pluck(s, "spic", "spiccato", F("in", "a", "a2", "a3", "a4"), o, .5, .8, 36, .4); pluck(s, "spic", "vspiccato", F("b", "m", "b2", "m2", "b3"), "0 2 3 4 3 2 4 3", .5, .8, 48, .4); zite_call(s, "cel", "celesta", 1, "C5", .8, .5, 0, True); zite_call(s, "cel", "celesta", 3, "C5", .82, .5, 0, True)
    sing(s, "horn", "hornloud", K1, F.a, .88, 8, -1); sing(s, "choir", "choirwa", K1, F.a2, .9, 8); sing(s, "horn", "hornloud", K1, F.a2, .82, 8, -1); sing(s, "vln", "violinsf", K2, F.b, .9, 8); sing(s, "bone", "bone", "C3:h G3:h | C4:w | F3:h C4:h | B3:h G3:h | Ab3:h Eb3:h | F3:h Ab3:h | G3:h D3:h | C3:w | ", F.b, .84, 8)
    u = "C5:h Eb5:h | Ab5:h. G5:q | F5:h D5:h | Bb4:w | Eb5:h G5:h | C6:h. Bb5:q | Ab5:h F5:h | G5:w | "; sing(s, "vln", "violinsf", u, F.m, .86, 8); sing(s, "horn", "hornloud", "Ab3:w | C4:w | Bb3:w | D4:w | C4:w | Eb4:w | F4:h Ab3:h | B3:h D4:h | ", F.m, .82, 8)
    sing(s, "bone", "bone", K1, F.a3, .88, 8, -2); sing(s, "horn", "hornloud", K1, F.a3, .84, 8, -1); sing(s, "choir", "choirwa", K2, F.b2, .88, 8, 0); sing(s, "vln", "violinsf", K2, F.b2, .84, 8); sing(s, "choir", "choirwa", u, F.m2, .88, 8); sing(s, "vln", "violinsf", u, F.m2, .82, 8); sing(s, "horn", "hornloud", K1, F.a4, .88, 8, -1); sing(s, "vln", "violinsf", K1, F.a4, .86, 8); sing(s, "choir", "choirwa", K1, F.a4, .86, 8); sing(s, "vln", "violinsf", K2, F.b3, .92, 8); sing(s, "choir", "choirwa", K2, F.b3, .88, 8); sing(s, "bone", "bone", "C3:h G3:h | C4:w | F3:h C4:h | B3:h G3:h | Ab3:h Eb3:h | F3:h Ab3:h | G3:h D3:h | C3:w | ", F.b3, .86, 8)
    pad(s, [("pad", "violas", 50, 62, "any"), ("pad", "violins", 57, 69, "any")], {"in": .74, "a": .64, "a2": .74, "b": .78, "m": .74, "a3": .74, "b2": .82, "m2": .8, "a4": .84, "b3": .88}, 4); pad(s, [("men", "choirm", 43, 58, "any"), ("men", "choirm", 48, 62, "any")], {"in": .74, "a2": .76, "m": .74, "a3": .8, "b2": .8, "m2": .78, "a4": .84, "b3": .88}, 4)
    low(s, "low", "cellosf", F("a", "a2", "b", "m", "a3", "b2", "m2", "a4", "b3"), "r..f", 1, .86, 36); low(s, "low", "bassbow", F("a", "a2", "b", "m", "a3", "b2", "m2", "a4", "b3"), "r...", 1, .82, 28)
    war(s, "drum", F("in", "a"), "B - f f W - f T"); war(s, "drum", F("a2", "a3"), "B f f T W f T t", .02); war(s, "drum", F("b", "b2", "a4", "b3"), "B f w f W T T t", .03); war(s, "drum", F("m", "m2"), "B - w f W - w T"); war(s, "tick", F("a2", "b", "a3", "b2", "a4", "b3"), "- r - r - r r r")
    for b in (F.a, F.a2, F.b, F.a3, F.b2, F.a4, F.b3): s.hit("cym", "cymhit", (b - 1) * 4, .86); s.note("bell", "chimes", (b - 1) * 4, 6, midi("C4"), .84); swell(s, "cym", b, .8)
    s.mix(2.2, 4200); return s


@song("boss_zithrael_2", "Zithrael: the Night Inside", -28.2)
def boss_zithrael_2():
    """The second act: the light goes out. Slow drums like a heart, the choir alone, his tune on glass; the call comes back broken."""
    a, b_ = "Cm Cm Ab Eb Ab Eb G Cm", "Cm Ab Fm G Cm Ab Fm G"
    F = Form("in: Cm Cm Ab G | a: %s | b: %s | a2: %s | b2: %s | a3: %s" % (a, b_, a, b_, a)); s = begin("boss_zithrael_2", 100, F, seed=241)
    s.part("cel", -1, .25, -4); s.part("choir", 0, 0, -2, wide=.95); s.part("men", -5, 0, -2, wide=.95); s.part("gls", -11, 0, -1, wide=.9); s.part("cello", -2, .2, -6); s.part("trem", -8, -.3, -7); s.part("vln", -4, -.3, -6); s.part("piano", -7, -.2, -6); s.part("low", -6, .1, -8); s.part("drum", -2, 0, -6); s.part("tick", -14, -.4, -5); s.part("cym", -19, 0, -4)
    for b in (F("in")[0], F("in")[2]):
        for i, n in enumerate((0, 7, 13, 15)): s.note("cel", "celesta", (b - 1) * 4 + i, 5, midi("C5") + n, .74, .006)      # the call, its third note a shade flat
    sing(s, "cel", "celesta", K1, F.a, .86, 8); pluck(s, "piano", "pianosoft", F("a", "b", "a2", "b2", "a3"), "0 - 3 - 4 - 3 -", .5, .74, 36, 3); sing(s, "cello", "cellosf", "C3:q. D3:e Eb3:h | G3:h Eb3:h | F3:q. G3:e Ab3:h | G3:w | Eb3:q. F3:e G3:h | C4:h Ab3:h | Ab3:q G3:q F3:q D3:q | G3:w | ", F.b, .88, 8)
    sing(s, "choir", "choirwa", K1, F.a2, .9, 8); sing(s, "vln", "violinsf", "G5:w | Eb5:w | C5:w | Bb4:w | C5:w | G5:w | D5:w | Eb5:w | ", F.a2, .7, 8); sing(s, "vln", "violinsf", "C5:q. D5:e Eb5:h | G5:h Eb5:h | F5:q. G5:e Ab5:h | G5:w | Eb5:q. F5:e G5:h | C6:h Ab5:h | Ab5:q G5:q F5:q D5:q | G5:w | ", F.b2, .88, 8); sing(s, "cello", "cellosf", "C3:w | Eb3:w | F3:w | D3:w | C4:w | Ab3:w | F3:w | B2:w | ", F.b2, .82, 8)
    sing(s, "choir", "choirwa", K1, F.a3, .92, 8); sing(s, "vln", "violinsf", K1, F.a3, .86, 8); sing(s, "cel", "celesta", K1, F.a3, .76, 8, 1)
    pad(s, [("men", "choirm", 43, 58, "any"), ("men", "choirm", 48, 62, "any")], {"in": .74, "a": .64, "b": .72, "a2": .78, "b2": .8, "a3": .86}); pad(s, [("gls", "glasses", 63, 75, "any")], {"in": .7, "a": .66, "b": .6}); pad(s, [("trem", "cellotrem", 43, 58, "any")], {"in": .7, "b": .7, "a2": .7, "b2": .78, "a3": .8}, 4); pad(s, [("low", "bassbow", 28, 40, "bass"), ("low", "cellos", 36, 48, "bass")], {"a": .66, "b": .72, "a2": .76, "b2": .8, "a3": .84})
    war(s, "drum", F("in", "a"), "B w - - - - - -", .02); war(s, "drum", F("b"), "B w - - w - - w", .02); war(s, "drum", F("a2"), "B w - - W - - w", .03); war(s, "drum", F("b2", "a3"), "B w - f W - w f", .03); war(s, "tick", F("a", "b"), "- - - - c - - -", .02)
    for b in (F.a2, F.b2, F.a3): swell(s, "cym", b, .8)
    s.mix(3.2, 3400); return s


@song("boss_zithrael_3", "Zithrael: the Heart of the Zite", -26.5)
def boss_zithrael_3():
    """The third act: faster, his tune in the brass, and between its lines the title's tune breaks through in C major, longer each time, until it has the whole orchestra."""
    ZT = "C4:q G4:q D5:h | E5:h. D5:q | C5:q. B4:e A4:q G4:q | A4:h G4:h | C4:q G4:q D5:h | E5:q. F5:e G5:h | F5:q E5:q D5:q C5:q | D5:w | "; ZE = "C4:q G4:q D5:h | E5:h. D5:q | C5:q. B4:e A4:q C5:q | G5:h E5:h | F5:q. E5:e D5:q A4:q | C5:q. B4:e A4:q F4:q | G4:h D5:h | C5:w | "
    za, zb = "C Am F C/E C Em7 F G", "C Am F C/E Dm7 F G C"
    F = Form("in: Cm Ab Fm G | a: %s | z: %s | b: %s | a2: %s | z2: %s | b2: %s | z3: %s | z4: %s" % (KA, za, KB, KA, za, KB, za, zb)); s = begin("boss_zithrael_3", 152, F, seed=251)
    s.part("vln", 0, -.3, -7); s.part("horn", -1, .2, -7); s.part("choir", -2, 0, -4, wide=.9); s.part("men", -6, 0, -4, wide=.9); s.part("bone", -4, .35, -8); s.part("spic", -6, .3, -10); s.part("harp", -8, -.4, -7); s.part("cel", -9, .4, -5); s.part("pad", -12, 0, -6); s.part("low", -5.5, .1, -10); s.part("drum", -2, 0, -9); s.part("tick", -14, -.4, -9); s.part("bell", -12, .3, -3); s.part("cym", -16, 0, -5)
    pluck(s, "spic", "spiccato", F("in", "a", "a2"), "0 0 2 0 3 0 2 0", .5, .82, 36, .4); pluck(s, "spic", "vspiccato", F("z", "b", "z2", "b2", "z3", "z4"), "0 2 3 4 3 2 4 3", .5, .8, 48, .4); zite_call(s, "cel", "celesta", 1, "C5", .84, .5, 0, True)
    sing(s, "horn", "hornloud", K1, F.a, .9, 8, -1); sing(s, "bone", "bone", K1, F.a, .84, 8, -2); sing(s, "vln", "violinsf", ZT, F.z, .88, 8, 1); sing(s, "cel", "celesta", ZT, F.z, .74, 8, 1); sing(s, "vln", "violinsf", K2, F.b, .9, 8); sing(s, "horn", "hornloud", "C4:w | Eb4:w | F4:w | D4:w | Eb4:w | C4:w | D4:h B3:h | C4:w | ", F.b, .82, 8); sing(s, "choir", "choirwa", K1, F.a2, .9, 8); sing(s, "horn", "hornloud", K1, F.a2, .88, 8, -1); sing(s, "bone", "bone", K1, F.a2, .84, 8, -2)
    sing(s, "vln", "violinsf", ZT, F.z2, .9, 8, 1); sing(s, "horn", "hornloud", ZT, F.z2, .86, 8); sing(s, "vln", "violinsf", K2, F.b2, .9, 8); sing(s, "choir", "choirwa", K2, F.b2, .86, 8); sing(s, "vln", "violinsf", ZT, F.z3, .92, 8, 1); sing(s, "horn", "hornloud", ZT, F.z3, .88, 8); sing(s, "choir", "choirwa", "G4:w | A4:w | C5:h A4:h | C5:h B4:h | G4:w | B4:h G4:h | A4:h C5:h | B4:w | ", F.z3, .84, 8)
    sing(s, "vln", "violinsf", ZE, F.z4, .94, 8, 1); sing(s, "horn", "hornloud", ZE, F.z4, .9, 8); sing(s, "choir", "choirwa", "C5:w | C5:h E5:h | C5:h A4:h | C5:w | D5:h F5:h | C5:h A4:h | B4:h D5:h | E5:w | ", F.z4, .88, 8); sing(s, "bone", "bone", "C3:h G3:h | A3:h E3:h | F3:h A3:h | E3:h G3:h | D3:h A3:h | F3:h C4:h | G3:h G2:h | C3:w | ", F.z4, .86, 8); pluck(s, "harp", "harp", F("z", "z2", "z3", "z4"), "0 2 4 5 7 5 4 2", .5, .8, 40)
    pad(s, [("pad", "violas", 50, 62, "any"), ("pad", "violins", 57, 69, "any")], {"in": .76, "a": .7, "z": .74, "b": .78, "a2": .8, "z2": .82, "b2": .84, "z3": .86, "z4": .9}, 4); pad(s, [("men", "choirm", 43, 58, "any"), ("men", "choirm", 48, 62, "any")], {"a": .74, "a2": .8, "z2": .78, "b2": .82, "z3": .86, "z4": .9}, 4)
    B = F("a", "z", "b", "a2", "z2", "b2", "z3", "z4"); low(s, "low", "cellosf", B, "r..f", 1, .86, 36); low(s, "low", "bassbow", B, "r...", 1, .82, 28); war(s, "drum", F("in", "a"), "B f f T W f T t", .02); war(s, "drum", F("z", "z2"), "B - w f W - w T"); war(s, "drum", F("b", "a2", "b2"), "B f w f W T T t", .03); war(s, "drum", F("z3", "z4"), "B - w T W - T T", .04); war(s, "tick", F("a", "b", "a2", "b2"), "- r - r - r r r"); war(s, "tick", F("z", "z2", "z3", "z4"), "- - g - - - g -", .04)
    for b in (F.a, F.z, F.b, F.a2, F.z2, F.b2, F.z3, F.z4): s.hit("cym", "cymhit", (b - 1) * 4, .88); swell(s, "cym", b, .8)
    for b in (F.z, F.z2, F.z3, F.z4): s.note("bell", "chimes", (b - 1) * 4, 6, midi("C5"), .86)
    s.mix(2.4, 4600); return s


# ---------------------------------------------------------------- the ending: the sky is whole again

@song("ending", "The Sky Is Whole", -27.5, [600, 900])
def ending():
    import lands as L
    F = Form("in: Dadd9 Gadd9 Dadd9 A7sus | a: %s | b: %s | m: %s | b2: %s | out: Gadd9 D/F# Gadd9 Dadd9 Dadd9" % (L.ZA, L.ZB, L.ZC, L.ZB)); s = begin("ending", 70, F, seed=261)
    s.part("piano", -3, -.2, -6); s.part("cel", -7, .3, -4); s.part("rec", -1, .1, -6); s.part("cello", -2, .25, -6); s.part("vln", -2, -.3, -6); s.part("horn", -3, .3, -4); s.part("choir", -4, 0, -2, wide=.95); s.part("men", -8, 0, -2, wide=.95); s.part("harp", -8, -.4, -6); s.part("pad", -13, 0, -5); s.part("low", -9, .1, -7); s.part("drum", -11, 0, -4); s.part("cym", -21, 0, -3)
    pluck(s, "piano", "pianosoft", F("in", "a", "b"), "0 2 3 4 5 4 3 2", .5, .66, 36, 3); zite_call(s, "cel", "celesta", 1, "D5", .7, 1); zite_call(s, "cel", "celesta", 3, "D5", .72, 1); sing(s, "rec", "tenorrec", L.Z1, F.a, .82, 8); sing(s, "cello", "cellos", L.Z2, F.b, .86, 8, -1); sing(s, "rec", "recorder", L.Z2, F.b, .72, 8, 0)
    sing(s, "choir", "choirw", L.ZM, F.m, .86, 8); sing(s, "horn", "horn", L.ZM, F.m, .8, 8, -1); sing(s, "vln", "violinsf", L.Z2, F.b2, .9, 8, 1); sing(s, "choir", "choirwa", L.Z2, F.b2, .86, 8); sing(s, "horn", "hornloud", "D4:h A3:h | B3:h D4:h | G3:h B3:h | F#4:h A4:h | G4:h E4:h | B3:h D4:h | A3:h C#4:h | D4:w | ", F.b2, .82, 8); pluck(s, "harp", "harp", F("m", "b2", "out"), "0 2 4 5 7 5 4 2", .5, .74, 38)
    pad(s, [("pad", "violas", 53, 66, "any"), ("pad", "violins", 60, 74, "any"), ("low", "cellos", 36, 50, "bass")], {"a": .54, "b": .66, "m": .76, "b2": .86, "out": .58}); pad(s, [("men", "choirm", 45, 60, "any"), ("men", "choirm", 40, 52, "bass")], {"m": .72, "b2": .82, "out": .62}); pad(s, [("choir", "choirw", 62, 74, "any")], {"b": .5, "out": .62}); pad(s, [("low", "bassbow", 28, 40, "bass")], {"m": .7, "b2": .8, "out": .56})
    drums(s, "drum", F("b", "m"), "w - - - m - - -", .5, -.08); drums(s, "drum", F("b2"), "B - - f w - f -", .5, -.02); swell(s, "cym", F.m, .7); swell(s, "cym", F.b2, .78); s.hit("cym", "cymhit", (F.b2 - 1) * 4, .82); zite_call(s, "cel", "celesta", F.out + 2, "D5", .72, 1); zite_call(s, "piano", "pianosoft", F.out + 3, "D4", .68, 1); s.mix(3.0, 4200); return s
