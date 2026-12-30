// The planner's small server: shows the page, reads the game's data fresh each time it is asked, and writes Robin's plan. Only this computer can reach it, and it writes in one folder only. Owner: Hugo.
//
//   node tools/planner/server.mjs                     what Plan.bat starts: serves and opens the browser
//        --out <folder>  another folder than docs/plans      --game <folder>  another game than game/      --port 8907      --no-open
//   node tools/planner/server.mjs built all           his saved wishes are built: they no longer count when he opens the page (or their keys: built talent:heavy_hand skill:w_charge)
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { editsOf, fileOf, gameOf, markdown, pretty, stamp } from './plan.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '..', '..');
const args = process.argv.slice(2);
const opt = (n, or) => { const i = args.indexOf('--' + n); return i < 0 ? or : args[i + 1]; };
const GAME = path.resolve(opt('game', path.join(ROOT, 'game'))), OUT = path.resolve(opt('out', path.join(ROOT, 'docs', 'plans')));
const FILE = path.join(OUT, 'talents-and-skills.json'), WORDS = path.join(OUT, 'talents-and-skills.md'), DRAFT = path.join(OUT, '.draft.json'), NUMBERS = path.join(OUT, '.numbers.json');
const FIRST_PORT = +opt('port', 8907);

const read = f => { try { return fs.readFileSync(f, 'utf8'); } catch { return null; } };
const json = f => { try { return JSON.parse(read(f)); } catch { return null; } };
const hash = s => createHash('sha1').update(s ?? '').digest('hex').slice(0, 12);
function write(f, s) {      // whole or not at all: the old one stands until the new one lies there
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f + '.tmp', s);
  fs.renameSync(f + '.tmp', f);
}
const now = () => { const d = new Date(); return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 19); };

// ---------------------------------------------------------------- the game's data

function dataFile(n) {
  const s = read(path.join(GAME, 'data', n + '.json'));
  try { return JSON.parse(s); } catch { throw new Error(`game/data/${n}.json cannot be read just now. Is somebody writing in it? Try again in a moment.`); }
}
const icons = () => { try { return fs.readdirSync(path.join(GAME, 'ui', 'icons')).filter(f => f.endsWith('.png')).map(f => f.slice(0, -4)); } catch { return []; } };

// What a skill does in numbers the game itself writes out (numbers.gd), again whenever something it reckons with has changed.
let making = null, failed = '';
function numbersStamp() {
  const rules = path.join(GAME, 'src', 'rules');
  let l = []; try { l = fs.readdirSync(rules).filter(f => f.endsWith('.gd')).map(f => path.join(rules, f)); } catch { /* a copy of the data alone */ }
  return hash([...['abilities', 'talents', 'classes', 'curves', 'items'].map(n => path.join(GAME, 'data', n + '.json')), ...l, path.join(HERE, 'numbers.gd')].map(read).join('\n'));
}
function numbers() {
  const stamp = numbersStamp(), have = json(NUMBERS);
  if (have?.stamp === stamp) return { numbers: have.numbers, state: 'fresh', stamp };
  if (!making && failed !== stamp) make(stamp);
  return { numbers: have?.numbers || {}, state: making ? 'making' : 'old', stamp: have?.stamp || '' };
}
function godot() {
  if (process.env.GODOT) return process.env.GODOT;
  for (const d of ['engine', '../engine', '../../engine', '../../../../engine', 'C:/dev/Baldr/engine', 'C:/dev/SG 3D/engine']) {      // the same places as tools/godot.sh
    const at = path.resolve(ROOT, d);
    try { const f = fs.readdirSync(at).filter(f => /^Godot_v4.*_console\.exe$/.test(f)).sort().at(-1); if (f) return path.join(at, f); } catch { /* not there */ }
  }
  return null;
}
function make(stamp) {
  const exe = godot();
  const no = why => { failed = stamp; making = null; console.log('The numbers of the skills could not be brought up to date: ' + why); };
  if (!exe) return no('no Godot found.');
  if (!fs.existsSync(path.join(GAME, '.godot', 'global_script_class_cache.cfg'))) return no('start the game once first (Play.bat).');
  const p = spawn(exe, ['--headless', '--log-file', path.join(os.tmpdir(), 'zite_planner.log'), '--path', GAME, '--script', path.join(HERE, 'numbers.gd'), '--', 'quiet=1'], { windowsHide: true, stdio: ['ignore', 'pipe', 'ignore'] });
  making = p;
  try { os.setPriority(p.pid, 10); } catch { /* it is quick anyway */ }
  const clock = setTimeout(() => p.kill(), 90000);
  let s = '';
  p.stdout.setEncoding('utf8').on('data', d => s += d);
  p.on('error', e => no(e.message));
  p.on('close', () => {
    clearTimeout(clock);
    if (failed === stamp) return;
    const l = s.split('\n').find(l => l.startsWith('NUMBERS:'));
    if (!l) return no('the game gave none.');
    write(NUMBERS, JSON.stringify({ stamp, numbers: JSON.parse(l.slice(8)) }));
    making = null;
  });
}
function game() {
  const raw = { abilities: dataFile('abilities'), talents: dataFile('talents'), classes: dataFile('classes') }, n = numbers(), pics = icons();
  return { ...raw, numbers: n.numbers, numbersState: n.state, icons: pics, stamp: hash(JSON.stringify(raw) + n.stamp + pics.length) };
}

// ---------------------------------------------------------------- his plan

const plan = () => { const s = read(FILE); return { rev: s === null ? '' : hash(s), plan: s === null ? null : JSON.parse(s) }; };
/** Lays the saved plan before this one into earlier/ and writes the new one, for Claude (json) and for a person (md). */
function save(E) {
  const old = plan(), at = now(), G = gameOf(game());
  const file = fileOf(G, E, at);
  if (old.plan && stamp(editsOf(old.plan)) !== stamp(E)) {
    const name = path.join(OUT, 'earlier', String(old.plan.saved || at).replace('T', '_').replace(/:/g, '-'));
    write(name + '.json', read(FILE));
    if (read(WORDS) !== null) write(name + '.md', read(WORDS));
  }
  write(FILE, pretty(file) + '\n');
  write(WORDS, markdown(G, E, at));
  fs.rmSync(DRAFT, { force: true });
  console.log(`Saved ${at.slice(11, 16)}: ${file.changes.length} ${file.changes.length === 1 ? 'change' : 'changes'}.`);
  return plan();
}

if (args[0] === 'built') {
  const p = plan().plan, which = args.slice(1).filter((a, i, l) => !a.startsWith('--') && !(l[i - 1] || '').startsWith('--'));
  if (!p) { console.log('Nothing is saved in ' + FILE); process.exit(1); }
  if (!which.length) { console.log('Which? "all", or some of:\n' + p.changes.map(c => `  ${c.key}${c.built ? '  (built)' : ''}`).join('\n')); process.exit(1); }
  const hit = p.changes.filter(c => which.includes('all') || which.includes(c.key));
  for (const c of hit) c.built = true;
  const lost = which.filter(w => w !== 'all' && !p.changes.some(c => c.key === w));
  if (hit.length) write(FILE, pretty(p) + '\n');
  console.log(`${hit.length} marked as built` + (lost.length ? `; not in the plan: ${lost.join(', ')}` : ''));
  process.exit(lost.length ? 1 : 0);
}

// ---------------------------------------------------------------- the server

const KINDS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.png': 'image/png', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };
const PAGE = { '/': 'index.html', '/page.js': 'page.js', '/page.css': 'page.css', '/plan.mjs': 'plan.mjs' };
const SELF = hash([...Object.values(PAGE), 'server.mjs', 'numbers.gd'].map(f => read(path.join(HERE, f))).join('\n'));      // which planner this is: a newer one takes an older one's place
let port = FIRST_PORT;

const server = http.createServer(async (q, a) => {
  const say = (code, o) => { a.writeHead(code, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }); a.end(JSON.stringify(o)); };
  try {
    const mine = [`127.0.0.1:${port}`, `localhost:${port}`];
    if (!mine.includes(q.headers.host)) return say(403, { error: 'Only from this computer' });      // no other site may reach it through his browser
    const at = new URL(q.url, 'http://x').pathname;
    if (q.method === 'POST') {
      if (q.headers.origin && !mine.includes(q.headers.origin.replace('http://', '')) || q.headers['content-type'] !== 'application/json') return say(403, { error: 'Only from the page itself' });
      let s = '';
      for await (const d of q.setEncoding('utf8')) if ((s += d).length > 2e7) return say(413, { error: 'Too much' });
      const b = JSON.parse(s || '{}');
      if (at === '/api/draft') { write(DRAFT, JSON.stringify(b)); return say(200, { ok: true }); }
      if (at === '/api/save') {
        const is = plan();
        if (is.plan && is.rev !== b.rev && !b.over) return say(409, is);      // somebody wrote in it meanwhile: the page looks what
        return say(200, save(b.E));
      }
      if (at === '/api/quit') { say(200, { ok: true }); console.log('A newer planner takes over.'); return setTimeout(() => process.exit(0), 100); }
      return say(404, { error: 'Nothing here' });
    }
    if (at === '/api/who') return say(200, { planner: ROOT, game: GAME, out: OUT, self: SELF });
    if (at === '/api/game') return say(200, game());
    if (at === '/api/plan') return say(200, { ...plan(), draft: json(DRAFT), file: path.relative(path.dirname(ROOT), FILE) });
    const m = at.match(/^\/(icons|art|fonts)\/([\w-]+\.(png|ttf|woff2))$/);
    const f = m ? path.join(GAME, 'ui', m[1], m[2]) : PAGE[at] ? path.join(HERE, PAGE[at]) : null;
    if (!f || !fs.existsSync(f)) { a.writeHead(404); return a.end(); }
    a.writeHead(200, { 'content-type': KINDS[path.extname(f)], 'cache-control': m ? 'max-age=600' : 'no-store' });
    fs.createReadStream(f).pipe(a);
  } catch (e) { console.log(e.message); if (!a.headersSent) say(500, { error: e.message }); }
});

const url = () => `http://127.0.0.1:${port}/`;
const open = () => { if (!args.includes('--no-open')) spawn(process.platform === 'win32' ? 'explorer.exe' : process.platform === 'darwin' ? 'open' : 'xdg-open', [url()], { detached: true, stdio: 'ignore' }).unref(); };
const ask = (p, how) => fetch(`http://127.0.0.1:${p}/api/${how ? 'quit' : 'who'}`, { signal: AbortSignal.timeout(1500), ...how }).then(r => r.json()).catch(() => null);

server.on('error', async e => {
  if (e.code !== 'EADDRINUSE') { console.log(e.message); process.exit(1); }
  const who = await ask(port);
  if (who?.planner === ROOT && who.game === GAME && who.out === OUT) {
    if (who.self === SELF) { console.log('The planner is open already: ' + url()); open(); return setTimeout(() => process.exit(0), 800); }
    await ask(port, { method: 'POST', headers: { 'content-type': 'application/json' }, body: '{}' });
    return setTimeout(() => server.listen(port, '127.0.0.1'), 500);
  }
  if (++port > FIRST_PORT + 20) { console.log('No free place to listen on.'); process.exit(1); }
  server.listen(port, '127.0.0.1');
});
server.on('listening', () => {
  console.log(`The planner is open in your browser: ${url()}\nYour plan is saved in ${FILE}\n\nClose this window when you are done.`);
  numbers();
  open();
});
server.listen(port, '127.0.0.1');
