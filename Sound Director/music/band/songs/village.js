// "Village": the calm kind, to copy. F major, 84, 1:09, a tune written for Baldr (2026-12-29; nobody has heard it, only measured).
// What holds for the kind: one voice sings a hook of two bars that comes back, a harp walks under it and never stops, soft strings hold the
// chords, a second voice answers in the middle, and the tune returns with one thing new. Full from the first bar, no drums that march.
const TUNE = ['c5:1 a4:0.5 c5:0.5 d5:1.5 c5:0.5', 'a#4:1 d5:0.5 c5:0.5 a#4:1 g4:1', 'a4:1 f4:0.5 a4:0.5 c5:1.5 a4:0.5', 'g4:3 r:1', 'a4:1 d5:0.5 e5:0.5 f5:1.5 e5:0.5', 'd5:1 c5:0.5 a#4:0.5 d5:2', 'c5:1 a#4:0.5 a4:0.5 g4:1 e4:1', 'f4:3 r:1'];
const ANSWER = ['a4:1.5 g4:0.5 f4:1 d4:1', 'e4:2 c4:2', 'd4:1 f4:1 a#4:1 a4:1', 'a4:3 r:1', 'a#4:1.5 a4:0.5 g4:1 a#4:1', 'a4:2 f4:2', 'e4:1 g4:1 c5:1 d5:1', 'c5:3 r:1'];
const A = 'F A# F C Dm A# C F', B = 'Dm Am A# F Gm Dm C C', HARP = '1.5.8.5.15835.5.', BASS = '1...5...';
module.exports = { bpm: 84, sub: 2, seed: 7, room: [-6, 240, 2200], floor: { harp: 53, piano_soft: 65 }, sections: [
  { say: 'the tune, on a flute', n: 8, ch: A, g: { harp: HARP, bass: BASS }, pad: { violas: ['a3', 'f3'] }, lead: [{ who: 'flute', t: TUNE, slur: true }] },
  { say: 'an oboe answers', n: 8, ch: B, g: { harp: '1.5.3.5.', bass: BASS, shaker: '-.o.-.o.' }, pad: { violas: ['a3', 'f3'], cellos_many: 'd3' }, lead: [{ who: 'oboe', t: ANSWER, slur: true }] },
  { say: 'the tune again, a piano beside it', n: 8, ch: A, g: { harp: HARP, bass: BASS, shaker: '-.o.-.o.', frame_soft: 'x.......', piano_soft: '..8...5.' }, pad: { violas: ['a3', 'f3'], violins: 'c5', cellos_many: 'f2' }, lead: [{ who: 'flute', t: TUNE, slur: true, v: 1 }] } ] };
