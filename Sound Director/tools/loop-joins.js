#!/usr/bin/env node
// loop-joins: whether loops click where they close, read in the packed files (from Shooter's studio, 2026-12-28).
//     node tools/loop-joins.js FILE.ogg ...
// Packing (Vorbis at low quality above all) can leave a step at a file's ends that the master does not have. "x" is the bend at the
// join against the largest one in the 200 ms on each side: over 1.5 (!!) it may be heard as a tick in a quiet bed.
'use strict';
const cp = require('child_process'), path = require('path'), K = require('./sfxkit.js');
for (const p of process.argv.slice(2)) {
  const inf = cp.spawnSync(K.FF, ['-hide_banner', '-i', p], { encoding: 'utf8' }).stderr, R = +inf.match(/(\d+) Hz/)[1], ch = /stereo/.test(inf) ? 2 : 1;
  const b = cp.execFileSync(K.FF, ['-v', 'error', '-i', p, '-f', 'f32le', '-'], { maxBuffer: 1 << 30 }), all = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), M = all.length / ch; let w = [0, 1];
  for (let c = 0; c < ch; c++) {
    const at = (i) => all[((i + M) % M) * ch + c], d = (i) => Math.abs(at(i + 1) - 2 * at(i) + at(i - 1)); let a = 0, s = 1e-9;
    for (let i = -2; i < 2; i++) a = Math.max(a, d(i)); for (let i = 20; i < R / 5; i++) s = Math.max(s, d(i), d(-i)); if (a / s > w[0] / w[1]) w = [a, s];
  }
  const r = w[0] / w[1]; console.log((r > 1.5 ? '!! ' : '   ') + path.basename(p).padEnd(34), 'join', w[0].toFixed(4), 'beside', w[1].toFixed(4), 'x' + r.toFixed(1));
}
