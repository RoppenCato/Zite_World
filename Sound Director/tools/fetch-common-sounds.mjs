#!/usr/bin/env node
// fetch-common-sounds: takes sounds and music out of Baldr's library into a game, with their levels and their credits.
//   node tools/fetch-common-sounds.mjs --list wolf night           every sound with these words (none: the packs)
//   node tools/fetch-common-sounds.mjs step_grass hit_leather world/doors music/calm --to ../game/sounds
// A name takes one sound with all its takes ("step_*" several), pack/set a whole set. In the folder come the files, an index.json (files, gain, seconds,
// loop, rest, what it is) and a CREDITS.md with the lines a game must carry. Run again to add more. Nothing is downloaded, nothing in Baldr changed.
// Baldr is found by itself (BALDR=<folder> says where).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

function baldr() {
  const tries = [process.env.BALDR]; let d = path.dirname(fileURLToPath(import.meta.url));
  for (let i = 0; i < 8; i++, d = path.dirname(d)) tries.push(d, path.join(d, 'Baldr'));
  tries.push('C:/dev/Baldr'); return tries.find((t) => t && fs.existsSync(path.join(t, 'library/sounds/index.json')));
}
const ROOT = baldr(); if (!ROOT) { console.error('Baldr is not found: BALDR=<its folder>'); process.exit(1); }
const all = JSON.parse(fs.readFileSync(path.join(ROOT, 'library/sounds/index.json'), 'utf8')).sounds.map((s) => ({ ...s, at: s.files[0].split('/').slice(2, -1).join('/').replace(/\/game$/, '') }));
const args = process.argv.slice(2), k = args.indexOf('--to'), to = k < 0 ? null : args.splice(k, 2)[1], list = args.includes('--list'), want = args.filter((a) => a !== '--list');
const len = (s) => (s.seconds ? `${s.seconds[0].toFixed(1)}${s.seconds[1] - s.seconds[0] > 0.05 ? ' to ' + s.seconds[1].toFixed(1) : ''} s` : '');
if (list) {
  if (!want.length) { const n = {}; for (const s of all) n[s.at] = (n[s.at] || 0) + 1; for (const [p, c] of Object.entries(n)) console.log(p.padEnd(34) + c); }
  else for (const s of all) if (want.every((w) => `${s.name} ${s.use} ${s.at} ${s.group}${s.loop ? ' loop' : ''}`.toLowerCase().includes(w.toLowerCase()))) console.log(`${s.at}/${s.name}`.padEnd(44) + `${s.files.length} file${s.files.length > 1 ? 's' : ' '}  ${len(s).padEnd(14)}${s.loop ? 'loop  ' : ''}${s.use || ''}`);
  process.exit(0);
}
if (!want.length || !to) { console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').slice(1, 7).join('\n')); process.exit(1); }
const picked = new Map(); let bad = 0;
for (const w of want) {
  const re = new RegExp('^' + w.replace(/[.+^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*') + '$'), L = all.filter((s) => s.at === w || s.at.startsWith(w + '/') || re.test(s.at + '/' + s.name) || re.test(s.name));
  if (!L.length) { console.log('!! nothing called ' + w); bad++; continue; }
  for (const s of L) { const had = picked.get(s.name); if (!had) picked.set(s.name, s); else if (had !== s) console.log(`   ${s.name} is also in ${s.at}: the one from ${had.at} is taken`); }      // the newest pack comes first in the list
}
fs.mkdirSync(to, { recursive: true });
const J = path.join(to, 'index.json'), index = fs.existsSync(J) ? JSON.parse(fs.readFileSync(J, 'utf8')) : { about: 'Taken from Baldr\'s library by fetch-common-sounds.mjs. gain: how loud beside the others; play a sound\'s files in turn, never the same twice running.', sounds: {} };
let n = 0, bytes = 0;
for (const s of picked.values()) {
  const files = s.files.map((f) => { const src = path.join(ROOT, f), name = path.basename(f); fs.copyFileSync(src, path.join(to, name)); n++; bytes += fs.statSync(src).size; return name; });
  const own = path.join(ROOT, 'library/sounds', s.at, 'set.json'), more = fs.existsSync(own) ? JSON.parse(fs.readFileSync(own, 'utf8')).sounds[s.name] || {} : {}, keep = Object.fromEntries(['idle', 'redline', 'layers', 'peak_ms', 'far'].filter((q) => more[q]).map((q) => [q, more[q]]));      // an engine's revs, where a sound's loudest moment lies
  index.sounds[s.name] = { files, gain: s.gain ?? 1, ...(s.seconds ? { seconds: s.seconds } : {}), ...(s.loop ? { loop: true } : {}), ...(s.rest ? { rest: s.rest } : {}), use: s.use || '', from: s.at, ...(s.from ? { origin: s.from } : {}), ...keep };
}
fs.writeFileSync(J, JSON.stringify(index, null, 1) + '\n');
// the credits: the library's own lines for what was taken
const read = (f) => fs.readFileSync(path.join(ROOT, 'library/sounds', f), 'utf8').split('\n'), mine = Object.values(index.sounds), marks = new Set(mine.flatMap((s) => String(s.origin || '').split(/[, ]+/))), files = mine.filter((s) => s.from.startsWith('driving')).flatMap((s) => s.files);
const rows = read('CREDITS.md').filter((l) => { const m = /^\| \*\*(\w)\*\* \|/.exec(l); return m && marks.has(m[1]); }), roads = files.length ? read('driving/CREDITS.md').filter((l) => files.some((f) => l.includes(f))) : [], older = [...new Set(mine.filter((s) => !s.origin && !s.from.startsWith('driving')).map((s) => s.from))];
fs.writeFileSync(path.join(to, 'CREDITS.md'), ['# Where these sounds come from', '', 'Written by fetch-common-sounds.mjs. Those marked CC BY must be named where the game shows its credits; the others deserve it.', '', ...(rows.length ? ['| Mark | Who and what | Licence |', '| --- | --- | --- |', ...rows, ''] : []), ...(roads.length ? [...roads, ''] : []), ...(older.length ? [`From ${older.join(', ')}: see library/sounds/CREDITS.md in Baldr.`, ''] : [])].join('\n'));
console.log(`${picked.size} sounds, ${n} files, ${(bytes / 1e6).toFixed(1)} MB in ${to}; ${mine.length} in its index.json`); process.exit(bad ? 1 : 0);
