// One command run many times, some at once: many seeds of a bot, or a list of tests. A run that says nothing, does not come to its end,
// takes too long or prints a fault counts as a fault. One line a run, then the faults, then the count.
//
//   node tools/many.mjs --n 16 -- node tools/bot.mjs level-1 --seed {n}          seeds 1 to 16
//   node tools/many.mjs --list tests.txt --at 3 --end "BOT:" -- sh tools/run.sh {line}       one run for each line of a file (# begins a remark)
//
//   --at 4        how many at once (half the processor's threads when left out; at most 2 or 3 for a game with a window)
//   --most 90     seconds a run may take
//   --end "text"  what a run prints when it has come to its end; without it, a run must print something and end with 0
//   --fault "!!"  what marks a fault in a line (a pattern); SCRIPT ERROR, Uncaught and NaN are looked for as well
//   --keep file   everything all runs said
//   --from 1      the first seed
// Ends with 1 when there was a fault.

import { spawn, spawnSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { availableParallelism } from 'node:os';

const all = process.argv.slice(2);
const cut = all.indexOf('--');
if (cut < 0 || cut === all.length - 1) {
  console.log('usage: node tools/many.mjs [--n 16 | --list file] [--at 4] [--most 90] [--end text] [--fault pattern] [--keep file] -- command with {n} or {line}');
  process.exit(2);
}
const opt = {};
for (let i = 0; i < cut; i += 2) opt[all[i].replace(/^--/, '')] = all[i + 1];
const command = all.slice(cut + 1);
const from = Number(opt.from ?? 1);
const jobs = opt.list
  ? readFileSync(opt.list, 'utf8').split(/\r?\n/).map((l) => l.trim()).filter((l) => l && !l.startsWith('#'))
  : Array.from({ length: Number(opt.n ?? 16) }, (_, i) => String(from + i));
const atOnce = Math.max(1, Number(opt.at ?? Math.floor(availableParallelism() / 2)));
const most = Number(opt.most ?? 90) * 1000;
const bad = new RegExp(`${opt.fault ?? '!!'}|SCRIPT ERROR|Uncaught|\\bNaN\\b`);
const said = [];
const faults = [];
let next = 0;

/** {n} is put into a word; a word that is only {line} becomes the line's own words. */
const words = (job) => command.flatMap((w) => (w === '{line}' ? job.split(/\s+/) : [w.replaceAll('{n}', job).replaceAll('{line}', job)]));

/** A command may start others (sh, a game): all of them end with it. */
function end(child) {
  if (process.platform === 'win32') spawnSync('taskkill', ['/pid', String(child.pid), '/t', '/f'], { stdio: 'ignore' });
  else try { process.kill(-child.pid, 'SIGKILL'); } catch { child.kill('SIGKILL'); }
}

function run(job) {
  return new Promise((done) => {
    const t0 = Date.now();
    const [head, ...rest] = words(job);
    const child = spawn(head, rest, { stdio: ['ignore', 'pipe', 'pipe'], detached: process.platform !== 'win32', windowsHide: true });
    let out = '';
    let late = false;
    child.stdout.on('data', (d) => (out += d));
    child.stderr.on('data', (d) => (out += d));
    const clock = setTimeout(() => ((late = true), end(child)), most);
    const over = (code, why) => {
      clearTimeout(clock);
      const lines = out.split(/\r?\n/).filter((l) => l.trim());
      const wrong = lines.filter((l) => bad.test(l));
      if (why) wrong.push(why);
      else if (late) wrong.push(`stopped after ${most / 1000} s`);
      else if (!lines.length) wrong.push('said nothing');
      else if (opt.end && !lines.some((l) => l.includes(opt.end))) wrong.push(`did not come to its end (no "${opt.end}")`);
      if (code && !late && !why) wrong.push(`ended with ${code}`);
      const last = (opt.end && lines.filter((l) => l.includes(opt.end)).at(-1)) || lines.at(-1) || '';
      console.log(`${wrong.length ? '!!' : 'ok'}  ${job}  ${((Date.now() - t0) / 1000).toFixed(0)} s  ${last.slice(0, 160)}`);
      for (const w of wrong) faults.push(`${job}: ${w.slice(0, 300)}`);
      said.push(`=== ${job}\n${out}`);
      done();
    };
    child.on('error', (e) => over(1, `could not start: ${e.message}`));
    child.on('close', (code) => over(code));
  });
}

await Promise.all(Array.from({ length: Math.min(atOnce, jobs.length) }, async () => {
  while (next < jobs.length) await run(jobs[next++]);
}));
if (opt.keep) writeFileSync(opt.keep, said.join('\n'));
if (faults.length) console.log(`\nFAULTS\n${faults.join('\n')}`);
const wrongRuns = new Set(faults.map((f) => f.slice(0, f.indexOf(': ')))).size;
console.log(`\nMANY: ${jobs.length} runs, ${jobs.length - wrongRuns} without a fault, ${faults.length} faults`);
process.exit(faults.length || !jobs.length ? 1 : 0);
