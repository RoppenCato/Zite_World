// The planner's page. The thinking (what differs, what is built, the words) is in plan.mjs; here is what is seen and pressed. Owner: Hugo.
// G the game as it is, E his edits, R his whole right side = E over G. Every press changes E by edit(), move() and the like, each a step that Undo takes back.
import { FROM, GROWS, apply, bringBack, describe, editsOf, firstFree, firstNumber, gameOf, hints, letters, levelOf, neat, places, pointsOf, put, remove, same, schoolName, schools, settle, spot, stamp, told, unsaved, undoOne, TOP } from '/plan.mjs';

const $ = s => document.querySelector(s);
function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'class') e.className = v;
    else if (k === 'style') e.style.cssText = v;
    else if (k === 'value') e.value = v;
    else e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...kids.flat(3).filter(k => k !== null && k !== undefined && k !== false));
  return e;
}
const pic = (n, o = {}) => h('img', { src: `/icons/${n || 'book'}.png`, alt: '', draggable: 'false', ...o });
const ink = { physical: '#6b4a22', fire: '#b03d0c', frost: '#1c6a94', thunder: '#5b40b8', nature: '#2f6f22', shadow: '#7334b0', holy: '#8a6100' }, light = { physical: '#e9d8b8', fire: '#ff9a55', frost: '#7fd8ff', thunder: '#c0abff', nature: '#86e07a', shadow: '#c08fff', holy: '#ffe58a' };

let raw, G, E = {}, R = {}, saved = '[]', savedAt = '', rev = '', built = [], where = '', other = null, numbers = '';
const ui = { page: 'talents', cls: 'warrior', tree: '', sel: null, more: {}, ...JSON.parse(localStorage.zite_planner_view || '{}') };
let past = [], next = [], last = { tag: '', t: 0 }, live = [];

// ---------------------------------------------------------------- the server, and what is kept

async function ask(at, body) {
  const r = await fetch('/api/' + at, body ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) } : undefined);
  const o = await r.json();
  if (r.status === 409) return { again: o };
  if (!r.ok) throw new Error(o.error);
  return o;
}
const marks = p => (p?.changes || []).filter(c => c.built);
const dirty = () => stamp(E) !== saved;

async function begin() {
  const [g, p] = await Promise.all([ask('game'), ask('plan')]);
  raw = g; G = gameOf(raw); numbers = g.numbersState; rev = p.rev; where = p.file; savedAt = p.plan?.saved || '';
  const own = JSON.parse(localStorage.zite_planner_draft || 'null');
  const draft = [p.draft, own?.where === where ? own : null].filter(Boolean).sort((a, b) => b.at - a.at)[0];
  const from = p.plan ? editsOf(p.plan) : {};
  const useDraft = unsaved(draft, savedAt);
  const s = settle(G, useDraft ? draft.E : from, (useDraft ? draft.known : p.plan?.known) || Object.keys(G.items), marks(p.plan));
  E = s.E; built = s.built;
  saved = stamp(useDraft ? settle(G, from, p.plan?.known || Object.keys(G.items), marks(p.plan)).E : E);
  if (!G.classes[ui.cls]) ui.cls = Object.keys(G.classes)[0];
  R = apply(G, E); render();
  if (built.length) toast(`${built.length} of your wishes ${built.length === 1 ? 'is' : 'are'} in the game now. "Changes" shows which.`);
  if (numbers === 'making') again();
}
/** The game has changed while the page is open, or has its numbers ready: the left side follows, his side stays his. */
async function look() {
  let g; try { g = await ask('game'); } catch { return; }
  numbers = g.numbersState;
  if (g.stamp !== raw.stamp) {
    const known = Object.keys(G.items), clean = !dirty();
    raw = g; G = gameOf(raw);
    const s = settle(G, E, known); E = s.E; built.push(...s.built);
    if (clean) saved = stamp(E);
    R = apply(G, E); render();
  } else head();
  if (numbers === 'making') again();
}
let clock; const again = () => { clearTimeout(clock); clock = setTimeout(look, 1200); };
addEventListener('focus', look);

let slow;
function keep() {      // nothing he writes is lost when the page or the black window is shut
  const d = { E, at: Date.now(), over: savedAt, known: Object.keys(G.items), where };
  localStorage.zite_planner_draft = JSON.stringify(d);
  clearTimeout(slow); slow = setTimeout(() => ask('draft', d).catch(() => {}), 700);
}
async function save(over) {
  document.activeElement?.blur?.();
  clearTimeout(slow); neat(G, E);
  try {
    let o = await ask('save', { E, rev, over });
    if (o.again) {
      if (o.again.plan?.saved !== savedAt && !over) { other = o.again; return head(); }      // another window wrote: he says which
      E = settle(G, E, Object.keys(G.items), marks(o.again.plan)).E;      // only marked as built meanwhile
      o = await ask('save', { E, rev: o.again.rev, over: true });
    }
    rev = o.rev; savedAt = o.plan.saved; saved = stamp(E); other = null;
    localStorage.removeItem('zite_planner_draft');
    R = apply(G, E); render();
    const n = o.plan.changes.length;
    toast(n ? `Saved: ${n} ${n === 1 ? 'thing differs' : 'things differ'} from the game. Tell Roland when you want it built.` : 'Saved. Nothing differs from the game.');
  } catch (e) { toast(e.message === 'Failed to fetch' ? 'Not saved: the black window is shut. Start Plan.bat again and press Save here. What you wrote is kept.' : 'Not saved: ' + e.message, true); keep(); }
}
let gone;
function toast(s, bad) { const t = $('#toast'); t.textContent = s; t.className = 'up' + (bad ? ' bad' : ''); clearTimeout(gone); gone = setTimeout(() => t.className = '', bad ? 12000 : 5000); }

// ---------------------------------------------------------------- steps

const view = () => ({ page: ui.page, cls: ui.cls, tree: ui.tree, sel: ui.sel });
function step(tag) {
  const t = Date.now();
  if (tag !== last.tag || t - last.t > 2500 || !past.length) { past.push({ E: JSON.stringify(E), view: view() }); if (past.length > 300) past.shift(); }
  last = { tag, t }; next = [];
}
function back(a, b) {
  if (!a.length) return;
  const s = a.pop(); b.push({ E: JSON.stringify(E), view: s.view });
  E = JSON.parse(s.E); Object.assign(ui, s.view); last = { tag: '', t: 0 };
  R = apply(G, E); if (ui.sel && !R[ui.sel]) ui.sel = null; keep(); render();
}
const done = full => { R = apply(G, E); if (ui.sel && !R[ui.sel]) ui.sel = null; keep(); full ? render() : soft(); };
function edit(key, f, v, i) {
  step(key + f + (i ?? ''));
  let to = v;
  if (i !== undefined) { to = [...(R[key][f] || [])]; while (to.length <= i) to.push(''); to[i] = v; }
  put(G, E, key, f, to); done();
}
function act(tag, fn) { step(tag + Date.now()); fn(); done(true); }

function move(key, row, col, tree) {
  const t = R[key], P = places(R, t.tree), me = P.find(p => p.t.key === key), to = tree || t.tree;
  const there = (tree ? places(R, tree) : P).find(p => p.row === row && p.col === col && p.t.state !== 'removed');
  if (there?.t.key === key) return;
  act('move', () => {
    if (there && me && !tree) { put(G, E, there.t.key, 'row', me.row); put(G, E, there.t.key, 'col', me.col); }
    if (tree) put(G, E, key, 'tree', to);
    put(G, E, key, 'row', row); put(G, E, key, 'col', col);
  });
}
/** One thing as in the game; whoever stands on its place takes the one it leaves. */
function asGame(key) {
  const g = G.items[key], t = R[key];
  act('back', () => {
    const o = t?.what === 'talent' && g && places(R, g.tree).find(p => p.row === g.row && p.col === g.col && p.t.key !== key && p.t.state !== 'removed');
    undoOne(G, E, key);
    if (o && t.tree === g.tree) { put(G, E, o.t.key, 'row', t.row); put(G, E, o.t.key, 'col', t.col); }
  });
}
const fresh = what => { let n = 1; while (R[`${what}:new_${n}`] || G.items[`${what}:new_${n}`]) n++; return `new_${n}`; };
function newTalent(row, col) {
  const id = fresh('talent'), key = 'talent:' + id;
  act('new', () => { E[key] = { state: 'new', item: { what: 'talent', id, cls: ui.cls, tree: ui.tree, name: '', row, col, points: '3', words: '', x: [], y: [], z: [], needs: [], gives: '', icon: 'book', note: '' } }; ui.sel = key; });
  $('.panel .name textarea')?.focus();
}
function newSkill(level) {
  const id = fresh('skill'), key = 'skill:' + id;
  if (level === undefined) { const has = new Set(Object.values(R).filter(s => s.what === 'skill' && s.cls === ui.cls && s.state !== 'removed').flatMap(s => s.levels.map(firstNumber))); level = 2; while (level < TOP && has.has(level)) level++; }
  act('new', () => { E[key] = { state: 'new', item: { what: 'skill', id, cls: ui.cls, name: '', levels: [String(level)], from: 'trainer', cost: '', cast: '', wait: '', range: '', words: '', school: ui.cls === 'warrior' ? 'physical' : 'fire', great: false, icon: 'book', n_dmg: [''], note: '' } }; });
  show(key); document.querySelector(`.card[data-key="${key}"] .name textarea`)?.focus({ preventScroll: true });
}
function discard(key) {
  act('remove', () => {
    remove(G, E, key);
    if (E[key]) return;
    const id = key.split(':')[1];
    for (const o of Object.values(R)) if (o.gives === id && o.key !== key) put(G, E, o.key, 'gives', '');
  });
}
function restore(key) {
  const t = R[key];
  act('restore', () => {
    if (t.what === 'talent' && places(R, t.tree).aside.includes(t)) { const [r, c] = firstFree(R, t.tree); bringBack(G, E, key); put(G, E, key, 'row', r); put(G, E, key, 'col', c); } else bringBack(G, E, key);
  });
}

// ---------------------------------------------------------------- the fields he writes in

const textOf = (key, f, v) => f === 'needs' ? (v || []).map(n => R['talent:' + n]?.name || G.items['talent:' + n]?.name || n).join(', ') || 'nothing' : f === 'gives' ? (G.items['skill:' + v]?.name || 'no skill') : f === 'tree' ? G.items['tree:' + v]?.name : f === 'from' ? FROM[v] : f === 'school' ? schoolName(v, R[key]?.cls) : Array.isArray(v) ? v.join(', ') || 'nothing' : v === '' || v === null || v === undefined ? 'nothing' : String(v);

/** A place to write in. o: i (which of a row of numbers), line (Enter leaves it), ph, label, was (says beneath what the game has), then (after leaving it), quiet (no way back beside it) */
function field(key, f, o = {}) {
  const el = h('textarea', { rows: 1, spellcheck: 'false', placeholder: o.ph, 'data-id': `${key}|${f}|${o.i ?? ''}`, 'aria-label': o.say || o.label || o.ph || f });
  const w = h('div', { class: 'f ' + (o.class || '') }, o.label && h('label', {}, o.label), el), note = h('div');
  const val = t => String((o.i === undefined ? t[f] : t[f]?.[o.i]) ?? '');
  const first = val(R[key]);
  el.value = first;
  el.addEventListener('input', () => { edit(key, f, el.value, o.i); tall(el); });
  el.addEventListener('keydown', e => { if (o.line && e.key === 'Enter') { e.preventDefault(); el.blur(); } });
  if (o.then) el.addEventListener('change', () => setTimeout(() => o.then(el.value)));
  if (o.i === undefined && !o.quiet) w.append(note);
  const sync = () => {
    const t = R[key]; if (!t) return;
    const v = val(t), c = t.changed[f], diff = !!c && (o.i === undefined || !same(v, c.was?.[o.i] ?? ''));
    if (el.value !== v) el.value = v;
    tall(el);
    w.classList.toggle('chg', diff);
    if (o.i !== undefined) { el.title = diff ? 'In the game: ' + (c.was?.[o.i] || 'nothing') : ''; return; }
    if (o.quiet) return;
    note.replaceChildren(...wasOf(key, f, c, o.was));
  };
  sync(); live.push(sync);
  return w;
}
function wasOf(key, f, c, words) {
  if (!c) return [];
  if (c.clash) return [h('div', { class: 'clash' }, 'The game has changed this since you wrote it. It now has: ', h('b', {}, textOf(key, f, c.was)), ' ', h('button', { class: 'lk', onclick: () => act('b', () => undoOne(G, E, key, f)) }, "Take the game's"), h('button', { class: 'lk', onclick: () => act('b', () => { E[key].fields[f].was = structuredClone(G.items[key][f] ?? null); }) }, 'Keep mine'))];
  const b = h('button', { class: words ? 'lk' : 'back', title: 'In the game: ' + textOf(key, f, c.was), onclick: () => act('b', () => undoOne(G, E, key, f)) }, words ? 'Put back' : '↶ put back');
  return words ? [h('div', { class: 'was' }, 'In the game: ', h('b', {}, textOf(key, f, c.was)), ' ', b)] : [b];
}
const tall = el => { if (!CSS.supports('field-sizing', 'content')) { el.style.height = 'auto'; el.style.height = el.scrollHeight + 3 + 'px'; } };
function choose(key, f, options, o = {}) {
  const el = h('select', { 'data-id': `${key}|${f}|`, 'aria-label': o.label || f, onchange: () => act('c', () => o.set ? o.set(el.value) : put(G, E, key, f, el.value)) }, options.map(([v, n]) => h('option', { value: v }, n)));
  el.value = R[key][f];
  const w = h('div', { class: 'f ' + (o.class || '') + (R[key].changed[f] ? ' chg' : '') }, o.label && h('label', {}, o.label), el);
  if (!o.quiet) w.append(...wasOf(key, f, R[key].changed[f], o.was));
  return w;
}
const iconButton = key => h('div', { class: 'f' + (R[key].changed.icon ? ' chg' : '') }, h('button', { class: 'icon', 'aria-label': 'Choose another picture', onclick: () => pickIcon(key) }, pic(R[key].icon), h('span', {}, 'Change')));

/** What stands on a thing he touched, and the way back in one click. */
function tags(key) {
  const t = R[key]; if (!t) return [];
  const clash = Object.values(t.changed).some(c => c.clash);
  if (t.state === 'new') return [h('span', { class: 'tag new' }, 'new')];
  if (t.state === 'gone') return [h('span', { class: 'tag gone', title: 'The game no longer has this one. Your words are kept.' }, 'not in the game')];
  if (t.state === 'removed') return [h('button', { class: 'tag removed', title: 'Bring it back', onclick: e => { e.stopPropagation(); restore(key); } }, 'removed', arrow())];
  if (t.state !== 'changed') return [];
  const only = Object.keys(t.changed).every(f => ['row', 'col', 'tree'].includes(f));
  return [h('button', { class: 'tag' + (clash ? ' look' : ''), title: (clash ? 'The game has changed this too since you wrote it. ' : '') + 'Click: all of it back as in the game', onclick: e => { e.stopPropagation(); asGame(key); } }, (clash ? 'look' : only ? 'moved' : 'changed'), arrow())];
}
const arrow = () => h('span', { class: 'ar' }, ' ↶');

// ---------------------------------------------------------------- the top

function head() {
  const n = Object.keys(E).length, un = dirty();
  $('#top').replaceChildren(
    h('h1', {}, 'Zite World planner'),
    ...[['talents', 'Talents'], ['skills', 'Skills']].map(([p, name]) => h('button', { class: 't big' + (ui.page === p ? ' on' : ''), 'aria-pressed': ui.page === p, onclick: () => { ui.page = p; render(); } }, name)),
    h('span', { class: 'bar' }),
    ...Object.values(G.classes).map(c => h('button', { class: 't' + (ui.cls === c.id ? ' on' : ''), 'aria-pressed': ui.cls === c.id, onclick: () => { if (ui.cls !== c.id) { ui.cls = c.id; ui.tree = ''; ui.sel = null; render(); } } }, pic(c.icon), c.name)),
    h('span', { class: 'gap' }),
    h('button', { class: 'b', disabled: !past.length, onclick: () => back(past, next), title: 'Ctrl Z' }, 'Undo'),
    h('button', { class: 'b', disabled: !next.length, onclick: () => back(next, past), title: 'Ctrl Y' }, 'Redo'),
    h('button', { class: 't' + (n ? ' on' : ''), onclick: drawer }, n === 1 ? '1 change' : `${n} changes`),
    h('span', { id: 'state', class: un ? 'un' : '' }, un ? 'Not saved yet' : savedAt ? 'Saved ' + when(savedAt) : 'As in the game'),
    h('button', { class: 'b go', onclick: () => save(), title: 'Ctrl S' }, 'Save'));
  $('#warn')?.remove();
  if (other) $('#main').prepend(h('div', { class: 'warn', id: 'warn' }, h('span', {}, 'This plan was saved in another window meanwhile. Which one shall stand?'), h('button', { class: 'b', onclick: () => { localStorage.removeItem('zite_planner_draft'); step('other'); E = settle(G, editsOf(other.plan), other.plan.known).E; saved = stamp(E); rev = other.rev; savedAt = other.plan.saved; other = null; done(true); } }, 'The other one'), h('button', { class: 'b', onclick: () => { rev = other.rev; other = null; save(true); } }, 'This one')));
}
const when = s => { const d = new Date(s), t = s.slice(11, 16); return d.toDateString() === new Date().toDateString() ? t : `${d.getDate()} ${d.toLocaleString('en', { month: 'short' })} ${t}`; };

function soft() { head(); for (const f of live) f(); }
function render() {
  const a = document.activeElement, id = a?.dataset?.id, sel = id && a.tagName === 'TEXTAREA' ? [a.selectionStart, a.selectionEnd] : null;
  const rolls = [...document.querySelectorAll('[data-roll]')].map(e => [e.dataset.roll, e.scrollTop]);
  localStorage.zite_planner_view = JSON.stringify(view());
  live = []; $('.tipc')?.remove();
  if (ui.page === 'talents') talents(); else skills();
  head();
  for (const [k, y] of rolls) { const e = document.querySelector(`[data-roll="${CSS.escape(k)}"]`); if (e) e.scrollTop = y; }
  if (id) { const e = document.querySelector(`[data-id="${CSS.escape(id)}"]`); if (e) { e.focus({ preventScroll: true }); if (sel) e.setSelectionRange(...sel); } }
}

// ---------------------------------------------------------------- talents

const grid = () => {
  const all = [...places(R, ui.tree), ...Object.values(G.items).filter(t => t.what === 'talent' && t.tree === ui.tree)], m = ui.more?.[ui.tree] || [0, 0];
  return { rows: Math.max(7, ...all.map(p => p.row + 1)) + m[0], cols: Math.max(3, ...all.map(p => p.col + 1)) + m[1] };
};
function talents() {
  const trees = G.classes[ui.cls].trees;
  if (!trees.includes(ui.tree)) ui.tree = trees[0];
  if (ui.sel && R[ui.sel]?.tree !== ui.tree) ui.sel = null;
  const tabs = h('div', { class: 'tabs' }, trees.map(t => {
    const n = Object.keys(E).filter(k => R[k]?.tree === t && R[k].what === 'talent' || k === 'tree:' + t).length;
    return h('button', { class: 't' + (t === ui.tree ? ' on' : ''), 'data-tree': t, 'aria-pressed': t === ui.tree, onclick: () => { ui.tree = t; ui.sel = null; render(); } }, pic(R['tree:' + t].icon), R['tree:' + t].name, n ? h('i', { title: 'changed here' }, n) : null);
  }), h('span', { class: 'say' }, 'Click a talent to change it. Drag it to move it. Drag the small dot under it to draw an arrow.'));
  const box = side => h('section', { class: (side ? 'parch' : 'board') + ' tree', 'data-side': side ? 'his' : 'game' });
  const a = box(0), b = box(1), p = h('aside', { class: 'parch panel', 'data-roll': 'panel ' + (ui.sel || ui.tree) });
  $('#main').replaceChildren(tabs, h('div', { class: 'trees' }, a, b, p));
  panel(p);
  const both = redraw = () => { drawTree(a, G.items, false); drawTree(b, R, true); };
  both(); document.fonts.ready.then(() => requestAnimationFrame(() => redraw === both && both()));      // measured again when its letters are there
  live.push(() => { const y = b.querySelector('.grow')?.scrollTop; drawTree(b, R, true); b.querySelector('.grow').scrollTop = y; });
  // the two sides roll together
  for (const [x, y] of [[a, b], [b, a]]) x.addEventListener('scroll', e => { const o = y.querySelector('.grow'); if (o && Math.abs(o.scrollTop - e.target.scrollTop) > 1) o.scrollTop = e.target.scrollTop; }, true);
}
let redraw = null, wait;
addEventListener('resize', () => { clearTimeout(wait); wait = setTimeout(() => ui.page === 'talents' && redraw?.(), 80); });

function drawTree(box, side, his) {
  const T = side['tree:' + ui.tree], { rows, cols } = grid();
  const items = his ? R : Object.fromEntries(Object.entries(G.items).map(([k, v]) => [k, { ...v, state: 'same', changed: {} }]));
  const P = places(items, ui.tree), at = new Map(P.map(p => [p.row + ',' + p.col, p])), H = his ? hints(R, ui.tree) : [];
  const main = h('div', { class: 'grid' });
  box.replaceChildren(h('div', { class: 'hd' }, h('span', { class: 'side' }, his ? 'Yours' : 'In the game'), h('h2', {}, T.name), h('p', { title: T.words }, T.words)), h('div', { class: 'grow', 'data-roll': his ? 'his' : 'game' }, main));
  const roll = box.querySelector('.grow');
  if (his) {
    const more = (i, w) => h('button', { class: 'lk', onclick: () => { const m = (ui.more ||= {})[ui.tree] ||= [0, 0]; m[i]++; render(); } }, w);
    box.append(h('div', { class: 'under' }, P.aside.length ? ['Removed:', ...P.aside.map(t => h('span', { class: 'chip' }, pic(t.icon), t.name, h('button', { class: 'lk', onclick: () => restore(t.key) }, 'bring back')))] : null, h('span', { style: 'flex:1' }), more(0, '+ one more row'), more(1, '+ one more column')));
  } else box.append(h('div', { class: 'under' }, h('button', { class: 'lk', style: 'visibility:hidden' }, '.')));
  const colw = (roll.clientWidth - 40) / cols, wide = colw > 250;
  box.classList.toggle('tight', !wide);
  const em = parseFloat(getComputedStyle(document.documentElement).fontSize), rh = Math.max(wide ? em * 6.2 : 82, Math.floor((roll.clientHeight - 10) / rows)), px = wide ? Math.min(68, Math.round(rh * .46)) : Math.min(52, Math.round(rh * .53));
  main.style.cssText = `grid-template-columns:repeat(${cols},minmax(0,1fr));grid-auto-rows:${rh}px;--px:${px}px;--lines:${Math.floor((rh - em * 1.75) / (em * .86 * 1.24))}`;
  const was = his ? new Map(Object.values(G.items).filter(g => g.what === 'talent' && g.tree === ui.tree && (R[g.key].row !== g.row || R[g.key].col !== g.col || R[g.key].tree !== g.tree)).map(g => [g.row + ',' + g.col, g])) : new Map();
  for (let r = 0; r < rows; r++) {
    main.append(h('span', { class: 'asks', style: `top:${r * rh + px / 2 - 3}px`, title: `Row ${r + 1} opens after ${r * 5} points in this tree` }, r ? String(r * 5) : ''));
    for (let c = 0; c < cols; c++) {
      const p = at.get(r + ',' + c), cell = h('div', { class: 'cell', 'data-row': r, 'data-col': c });
      if (p) cell.append(...tile(p.t, his, H));
      else if (his) { const g = was.get(r + ',' + c); cell.append(h('button', { class: 'plus', onclick: () => newTalent(r, c) }, '+ New talent', g && h('span', {}, `${R[g.key].name} was here`))); }
      main.append(cell);
    }
  }
  arrows(main, P, his, wide, rh);
}
function tile(t, his, H) {
  const hint = H.filter(x => x.key === t.key), n = pointsOf(t);
  const e = h('div', { class: `tal ${t.state}` + (ui.sel === t.key ? ' sel' : ''), 'data-key': t.key, role: 'button', tabindex: 0, 'aria-label': t.name || 'New talent',
    onkeydown: e => { if (e.target === e.currentTarget && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); pick(t.key); } },
    onmouseenter: ev => tip(t, ev.currentTarget), onmouseleave: () => tip() },
  h('div', { class: 'pic' }, pic(t.icon), h('span', { class: 'pts' }, `0/${firstNumber(t.points) === null ? t.points || '?' : n}`)),
  h('div', { class: 'says' }, h('div', { class: 'nm' + (t.name ? '' : ' none') }, t.name || 'No name yet'), h('div', { class: 'wd' }, told(t))),
  his && h('div', { class: 'fr' }, tags(t.key), hint.length ? h('span', { class: 'tag look', title: hint.map(x => x.words).join('\n') }, '!') : null));
  if (!his) { e.addEventListener('click', () => pick(t.key)); return [e]; }
  e.addEventListener('pointerdown', ev => { if (!ev.button && !ev.target.closest('button')) dragTile(ev, t.key); });
  if (t.state !== 'removed') e.append(h('button', { class: 'knob', tabindex: -1, title: 'Drag this to the talent that needs it', 'aria-label': 'Draw an arrow from ' + t.name, onpointerdown: ev => dragArrow(ev, t) }));
  return [e];
}
function pick(key) { ui.sel = key; render(); if (R[key]?.state === 'removed') return; }

/** The arrows as the game's board draws them: along the row of the one that is needed, then down. Where the words stand beside the pictures (wide) they run beneath the words. */
function arrows(main, P, his, wide, rh) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), o = main.getBoundingClientRect(), by = new Map(P.filter(p => p.t.state !== 'removed').map(p => [p.t.id, p]));
  const box = id => { const e = main.querySelector(`.tal[data-key="talent:${CSS.escape(id)}"]`), a = e.querySelector('.pic').getBoundingClientRect(), b = e.getBoundingClientRect(); return { x: a.left + a.width / 2 - o.left, y: a.top + a.height / 2 - o.top, half: a.width / 2, top: a.top - o.top, foot: (wide ? a.bottom : b.bottom) - o.top }; };
  const line = (d, cls, to) => { const e = document.createElementNS(NS, 'path'); e.setAttribute('d', d); e.setAttribute('class', cls); if (to) e.setAttribute('transform', to); svg.append(e); };
  main.prepend(svg);
  for (const p of by.values()) for (const id of p.t.needs || []) {
    if (!by.has(id)) continue;
    const q = by.get(id), a = box(id), b = box(p.t.id), nu = his && !(G.items[p.t.key]?.needs || []).includes(id) ? ' nu' : '';
    let d, end, turn, mid;
    if (wide && (q.row === p.row || q.row < p.row && q.col !== p.col)) {      // under the words of its own row, then down, or up beside it
      const y = (q.row + 1) * rh - 7, up = q.row === p.row, s = Math.sign(b.x - a.x); end = [b.x, up ? b.foot + 14 : b.top - 13]; turn = up ? 180 : 0;
      d = `M${a.x} ${a.foot + 2}V${y - 10}Q${a.x} ${y} ${a.x + s * 10} ${y}H${b.x - s * 10}Q${b.x} ${y} ${b.x} ${y + (up ? -10 : 10)}V${end[1]}`; mid = [(a.x + b.x) / 2, y];
    } else if (q.row === p.row) { const s = Math.sign(b.x - a.x); end = [b.x - s * (b.half + 12), a.y]; d = `M${a.x + s * (a.half + 5)} ${a.y}H${end[0]}`; turn = s > 0 ? -90 : 90; mid = [(a.x + b.x) / 2, a.y + 15]; }
    else if (q.row < p.row) {
      end = [b.x, b.top - 13]; turn = 0;
      if (q.col === p.col) { const y = Math.min(a.foot + 1, end[1] - 6); d = `M${a.x} ${y}V${end[1]}`; mid = [a.x + 17, (y + end[1]) / 2 + 4]; }
      else { const s = Math.sign(b.x - a.x); d = `M${a.x + s * (a.half + 5)} ${a.y}H${b.x - s * 12}Q${b.x} ${a.y} ${b.x} ${a.y + 12}V${end[1]}`; mid = [b.x + 17, a.y + 16]; }
    } else { end = [b.x, b.foot + 14]; d = `M${a.x} ${a.top - 5}V${(a.top + b.foot) / 2 + 6}H${b.x}V${end[1]}`; turn = 180; mid = [(a.x + b.x) / 2 + 16, (a.top + b.foot) / 2 + 6]; }
    line(d, 'ln' + nu); line('M-7.5 -1H7.5L0 9.5Z', 'tip' + nu, `translate(${end}) rotate(${turn})`);
    if (his) main.append(h('button', { class: 'cut', style: `left:${mid[0]}px;top:${mid[1]}px;transform:translate(-50%,-50%)`, title: `Cut the arrow: ${p.t.name || 'this one'} no longer needs ${q.t.name}`, 'aria-label': `Cut the arrow from ${q.t.name} to ${p.t.name}`, onclick: () => act('cut', () => put(G, E, p.t.key, 'needs', p.t.needs.filter(n => n !== id))) }, '×'));
  }
}

function drag(ev, start, over, drop) {
  const x0 = ev.clientX, y0 = ev.clientY; let on = false, aim = null;
  const mark = e => { if (aim !== e) { aim?.classList.remove('aim'); (aim = e)?.classList.add('aim'); } };
  const mv = e => {
    if (!on && Math.hypot(e.clientX - x0, e.clientY - y0) < 6) return;
    if (!on) { on = true; tip(); document.body.classList.add('dragging'); start?.(); }
    mark(over(e, document.elementFromPoint(e.clientX, e.clientY)) || null);
  };
  const end = (e, ok) => {
    removeEventListener('pointermove', mv); removeEventListener('pointerup', up); removeEventListener('keydown', esc, true); removeEventListener('pointercancel', no);
    document.body.classList.remove('dragging'); const a = aim; mark(null); drop(ok ? a : null, on, e);
  };
  const up = e => end(e, true), no = e => end(e, false), esc = e => { if (e.key === 'Escape') { e.stopPropagation(); no(e); } };
  addEventListener('pointermove', mv); addEventListener('pointerup', up); addEventListener('pointercancel', no); addEventListener('keydown', esc, true);
  ev.preventDefault();
}
function lifted(icon) { const g = pic(icon, { class: 'lift', style: 'left:-99px' }); return { g, on: () => document.body.append(g), to: e => { g.style.left = e.clientX + 'px'; g.style.top = e.clientY + 'px'; }, off: () => g.remove() }; }
function dragTile(ev, key) {
  const L = lifted(R[key].icon);
  drag(ev, L.on, (e, u) => { L.to(e); return u?.closest('[data-side=his] .cell') || u?.closest('.t[data-tree]'); }, (to, on) => {
    L.off();
    if (!on) return pick(key);
    if (!to) return;
    ui.sel = key;
    if (!to.dataset.tree) return move(key, +to.dataset.row, +to.dataset.col);
    if (to.dataset.tree === R[key].tree) return;
    const [r, c] = firstFree(R, to.dataset.tree); ui.tree = to.dataset.tree; move(key, r, c, to.dataset.tree);
  });
}
function dragArrow(ev, t) {
  ev.stopPropagation();
  const main = ev.target.closest('.grid'), o = main.getBoundingClientRect(), svg = main.querySelector('svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path'), a = ev.target.getBoundingClientRect(), x = a.left + a.width / 2 - o.left, y = a.top + a.height / 2 - o.top;
  p.setAttribute('class', 'ln draw');
  drag(ev, () => svg.append(p), (e, u) => { p.setAttribute('d', `M${x} ${y}L${e.clientX - o.left} ${e.clientY - o.top}`); const c = u?.closest('[data-side=his] .cell'), k = c?.querySelector('.tal')?.dataset.key; return k && k !== t.key && R[k].state !== 'removed' ? c : null; }, to => {
    p.remove();
    const k = to?.querySelector('.tal').dataset.key;
    if (k && !R[k].needs.includes(t.id)) act('arrow', () => put(G, E, k, 'needs', [...R[k].needs, t.id]));
  });
}

let tipAt;
function tip(t, e) {      // the whole card beside it, where the tree has no room for the words; never over the page he writes on
  clearTimeout(tipAt); $('.tipc')?.remove();
  if (!t || !e || ui.sel === t.key || document.body.classList.contains('dragging')) return;
  tipAt = setTimeout(() => {
    if (!e.isConnected) return;
    const wd = e.querySelector('.wd'); if (wd.clientHeight && wd.scrollHeight <= wd.clientHeight + 2) return;
    const n = pointsOf(t), c = h('div', { class: 'board tipc' }, h('h3', {}, t.name || 'No name yet'), h('small', {}, `${n} ${n === 1 ? 'point' : 'points'}` + (t.needs?.length ? ', needs ' + textOf(t.key, 'needs', t.needs) : '')), h('p', {}, told(t)));
    document.body.append(c);
    const r = e.getBoundingClientRect(), w = c.offsetWidth, edge = $('.panel').getBoundingClientRect().left;
    c.style.left = (r.right + 6 + w < edge ? r.right + 6 : r.left - w - 6) + 'px'; c.style.top = Math.max(6, Math.min(innerHeight - c.offsetHeight - 8, r.top)) + 'px';
  }, 220);
}

// ---------------------------------------------------------------- the page beside the trees

const upd = (e, fn) => { const f = () => e.replaceChildren(...[fn()].flat(3).filter(Boolean)); f(); live.push(f); return e; };
function panel(p) {
  const t = ui.sel && R[ui.sel];
  if (!t) return treePanel(p);
  const key = t.key, n = pointsOf(t);
  const again = () => { if (R[key] && pointsOf(R[key]) !== p.querySelectorAll('.nums[data-l=X] .f').length) render(); };
  if (t.state === 'removed') {
    p.append(h('div', { class: 'row' }, pic(t.icon, { class: 'icon' }), h('h2', { style: 'flex:1;align-self:center' }, t.name)), h('div', { class: 'hint' }, 'You removed this one. It is gone when the plan is built.'), h('div', { class: 'reads' }, told(t)), note(key), h('div', { class: 'foot' }, h('button', { class: 'lk', onclick: () => restore(key) }, 'Bring it back')));
    return;
  }
  const more = d => act('points', () => put(G, E, key, 'points', String(Math.max(1, pointsOf(R[key]) + d))));
  const nums = l => h('div', { class: 'nums', 'data-l': l }, h('b', {}, l), Array.from({ length: n }, (_, i) => h('div', {}, h('div', { class: 'at' }, i ? i + 1 : n > 1 ? '1 point' : 'its point'), field(key, l.toLowerCase(), { i, line: true, say: `${l} at ${i + 1}` }))));
  const wasNums = l => upd(h('div'), () => wasOf(key, l.toLowerCase(), R[key]?.changed[l.toLowerCase()], true));
  const shown = letters(t), addL = ['X', 'Y', 'Z'].find(l => !shown.includes(l) && !(ui.letters?.[key] || []).includes(l)), L = ['X', 'Y', 'Z'].filter(l => shown.includes(l) || (ui.letters?.[key] || []).includes(l));
  const others = Object.values(R).filter(o => o.what === 'talent' && o.tree === t.tree && o.key !== key && o.state !== 'removed' && !t.needs.includes(o.id)).sort((a, b) => a.row - b.row || a.col - b.col);
  const need = h('select', { 'aria-label': 'Needs', onchange: e => e.target.value && act('need', () => put(G, E, key, 'needs', [...t.needs, e.target.value])) }, h('option', { value: '' }, t.needs.length ? '+ another' : '+ choose one'), others.map(o => h('option', { value: o.id }, o.name || 'No name yet')));
  p.append(...[
    h('div', { class: 'row' }, iconButton(key), field(key, 'name', { class: 'name', line: true, ph: 'Name it', was: true, say: 'Name' })),
    upd(h('div', { class: 'hints', style: 'display:grid;gap:.3rem' }), () => [...(R[key]?.state === 'gone' ? [h('div', { class: 'hint' }, 'The game no longer has this talent. Your words are kept.')] : []), ...hints(R, ui.tree).filter(x => x.key === key).map(x => h('div', { class: 'hint' }, x.words))]),
    h('div', {}, field(key, 'words', { class: 'big', label: 'What it does', ph: 'Say it as you like. X can stand for a number that grows with the points: "X % more harm".', was: true, then: () => { if (letters(R[key]).join() !== shown.join()) render(); } })),
    h('div', { class: 'row' },
      h('div', {}, h('span', { class: 'lb' }, 'Points'), h('div', { class: 'pts3' }, h('button', { class: 'rd', 'aria-label': 'One point less', onclick: () => more(-1) }, '−'), field(key, 'points', { line: true, quiet: true, say: 'Points', then: again }), h('button', { class: 'rd', 'aria-label': 'One point more', onclick: () => more(1) }, '+')), h('div', {}, wasOf(key, 'points', t.changed.points, true))),
      h('div', { style: 'flex:1;min-width:15rem' }, L.length ? h('span', { class: 'lb' }, 'What each point gives') : null, L.map(l => [nums(l), wasNums(l)]), addL ? h('button', { class: 'lk', onclick: () => { ((ui.letters ||= {})[key] ||= []).push(addL); render(); } }, L.length ? `+ a number more, ${addL}` : '+ numbers for each point') : null)),
    upd(h('div', { class: 'reads' }), () => { const q = R[key]; if (!q || !q.words) return h('span', {}, 'Here you see how it reads in the game.'); const m = pointsOf(q); return [h('div', {}, m > 1 ? h('b', {}, '1 point  ') : null, told(q, 1)), m > 1 && h('div', {}, h('b', {}, `${m} points  `), told(q, m))]; }),
    h('div', {}, h('span', { class: 'lb' }, 'Needs first (the arrow into it)'), h('div', { class: 'chips' }, t.needs.map(id => { const o = R['talent:' + id]; return h('span', { class: 'chip' }, pic(o?.icon), o?.name || id, h('button', { class: 'lk bad', 'aria-label': 'Cut this arrow', title: 'Cut this arrow', onclick: () => act('cut', () => put(G, E, key, 'needs', t.needs.filter(n => n !== id))) }, '×')); }), need), h('div', {}, wasOf(key, 'needs', t.changed.needs, true))),
    h('div', { class: 'row' },
      choose(key, 'tree', G.classes[t.cls].trees.map(x => [x, R['tree:' + x].name]), { label: 'Tree', was: true, set: v => { const [r, c] = firstFree(R, v); put(G, E, key, 'tree', v); if (G.items[key]?.tree === v) { put(G, E, key, 'row', G.items[key].row); put(G, E, key, 'col', G.items[key].col); } else { put(G, E, key, 'row', r); put(G, E, key, 'col', c); } ui.tree = v; } }),
      choose(key, 'gives', [['', 'no skill'], ...Object.values(R).filter(s => s.what === 'skill' && s.cls === t.cls && s.state !== 'removed').map(s => [s.id, s.name || 'No name yet'])], { label: 'Gives the skill', was: true })),
    t.changed.row || t.changed.col ? h('div', { class: 'was' }, 'In the game: ', h('b', {}, spot(t.changed.row?.was ?? t.row, t.changed.col?.was ?? t.col)), ' ', t.tree === G.items[key]?.tree ? h('button', { class: 'lk', onclick: () => move(key, G.items[key].row, G.items[key].col) }, 'Put back') : null) : null,
    note(key),
    h('div', { class: 'foot' }, upd(h('span'), () => R[key]?.state === 'changed' ? h('button', { class: 'lk', onclick: () => asGame(key) }, 'All of it back as in the game') : null), h('button', { class: 'lk bad', onclick: () => discard(key) }, 'Remove this talent'), h('span', { style: 'flex:1' }), h('button', { class: 'lk', onclick: () => { ui.sel = null; render(); } }, 'Close'))].filter(Boolean));
}
const note = key => field(key, 'note', { class: 'big', label: 'What I want', ph: 'Anything the fields above do not cover', quiet: true });

function treePanel(p) {
  const key = 'tree:' + ui.tree, T = R[key];
  p.append(h('div', { class: 'row' }, pic(T.icon, { class: 'icon' }), field(key, 'name', { class: 'name', line: true, was: true, say: 'Name of the tree' })),
    field(key, 'words', { label: 'What the tree is about', was: true }), field(key, 'note', { class: 'big', label: 'What I want for the whole tree', ph: 'Anything', quiet: true }),
    upd(h('div', { style: 'display:grid;gap:.4rem' }), () => { const H = hints(R, ui.tree); return H.length ? [h('h3', {}, 'What the game would stumble over'), ...H.map(x => h('button', { class: 'hint', onclick: () => pick(x.key) }, x.words))] : null; }),
    upd(h('div', { style: 'display:grid;gap:.6rem' }), () => { const D = describe(G, E, true).filter(d => d.tree === ui.tree); return [h('h3', {}, D.length ? 'What you changed here' : 'Nothing is changed here yet'), ...D.map(one)]; }));
}
/** One thing he changed, in words, with the way to it and the way back. */
const one = d => h('div', { class: `done ${d.clash ? 'look' : d.state}` }, h('h4', {}, h('span', {}, d.name), h('button', { class: 'lk', onclick: () => show(d.key) }, 'Show'), d.state === 'new' ? h('button', { class: 'lk bad', onclick: () => { discard(d.key); if ($('.drawer')) drawer(); } }, 'Remove') : h('button', { class: 'lk', onclick: () => { d.state === 'removed' ? restore(d.key) : d.state === 'gone' ? act('b', () => delete E[d.key]) : asGame(d.key); if ($('.drawer')) drawer(); } }, d.state === 'removed' ? 'Bring back' : d.state === 'gone' ? 'Let it go' : 'Put back')), d.says.map(s => h('p', {}, s)));

function show(key) {
  const t = R[key]; if (!t) return;
  $('#over').replaceChildren(); ui.cls = t.cls;
  if (t.what === 'talent') { ui.page = 'talents'; ui.tree = t.tree; ui.sel = key; return render(); }
  if (t.what === 'tree') { ui.page = 'talents'; ui.tree = t.id; ui.sel = null; return render(); }
  ui.page = 'skills'; render();
  const e = document.querySelector(`.parch.card[data-key="${CSS.escape(key)}"]`); if (!e) return;
  e.scrollIntoView({ block: 'center' }); e.classList.remove('lit'); requestAnimationFrame(() => e.classList.add('lit'));
}

// ---------------------------------------------------------------- skills

const part = s => s.from === 'talent' ? 'talent' : 'level';
function skills() {
  const mine = o => Object.values(o).filter(s => s.what === 'skill' && s.cls === ui.cls);
  const list = h('div', { class: 'list', 'data-roll': 'skills ' + ui.cls }), strip = h('div', { class: 'strip board' });
  drawStrip(strip); live.push(() => drawStrip(strip));
  $('#main').replaceChildren(strip,
    h('div', { class: 'key' }, h('span', {}, 'A picture: a new skill comes'), h('span', {}, h('i', { class: 'sw dot' }), 'a new rank'), h('span', {}, h('i', { class: 'sw hat' }), 'nothing comes: click to put a skill there'), h('span', {}, 'Drag a picture to another level to move it'), h('span', { class: 'gap' }), numbers === 'making' ? h('span', {}, 'The game is working out its numbers ...') : numbers === 'old' ? h('span', { title: 'They could not be worked out anew; the black window says why' }, 'The numbers are from an earlier state of the game') : h('span', {}, 'Harm is told in plain gear of that level, without talents'), h('button', { class: 'b', onclick: () => newSkill() }, '+ New skill')),
    list);
  list.append(h('div', { class: 'pair hd' }, h('span', {}, 'In the game'), h('span'), h('span', {}, 'Yours')));
  const game = mine(G.items).map(s => ({ ...s, state: 'same', changed: {} })), his = mine(R);
  for (const which of ['level', 'talent']) {
    const g = game.filter(s => part(s) === which), r = his.filter(s => part(s) === which);
    if (which === 'talent') list.append(h('div', { class: 'part' }, 'Skills that a talent gives'));
    const L = [...new Set([...g, ...r].map(levelOf))].sort((a, b) => (a ?? -1) - (b ?? -1));
    for (const l of L) {
      const a = g.filter(s => levelOf(s) === l), b = r.filter(s => levelOf(s) === l);
      [...new Set([...a, ...b].map(s => s.key))].forEach((key, i) => {
        const x = a.find(s => s.key === key), y = b.find(s => s.key === key), o = R[key], gl = G.items[key];
        list.append(h('div', { class: 'pair' },
          x ? card(x, false) : h('div', { class: 'gap2' }, gl ? `${gl.name} is at level ${levelOf(gl)} in the game` : 'Not in the game yet'),
          h('div', { class: 'lvl' }, i ? '' : l ?? '?', i ? '' : h('small', {}, l === null ? 'no level' : 'level')),
          y ? card(y, true) : h('div', { class: 'gap2' }, `${o.name || 'It'} ${part(o) !== which ? (part(o) === 'talent' ? 'comes from a talent now' : 'is learnt by level now') : 'moved to level ' + (levelOf(o) ?? '?')}`, h('button', { class: 'lk', style: 'color:var(--crystal)', onclick: () => show(key) }, 'Show'))));
      });
    }
  }
  const all = 'class:' + ui.cls;
  list.append(h('div', { class: 'pair', style: 'margin-top:1rem' }, h('div'), h('div'), h('div', { class: 'parch card' }, field(all, 'note', { class: 'big', label: `What I want for all the skills of the ${R[all].name}`, ph: 'Anything', quiet: true }))));
}
/** One skill. The game's is only read; his is the same card with every word a place to write. */
function card(s, his) {
  const key = s.key, F = (f, o = {}) => his ? field(key, f, o) : h('div', { class: 'f ' + (o.class || '') }, h('div', { class: 'v' }, String((o.i === undefined ? s[f] : s[f]?.[o.i]) || (o.i === undefined ? 'none' : '–'))));
  const n = Math.max(s.levels.length, 1), rows = Object.keys(GROWS).filter(k => s['n_' + k] || G.items[key]?.['n_' + k]);
  const lb = (w, f) => h('span', { class: 'lb2' }, w, his && s.changed[f] ? wasOf(key, f, s.changed[f]) : null);
  const table = h('div', { class: 'ranks', style: `grid-template-columns:4.6rem repeat(${n},minmax(0,1fr))` },
    lb('Level', 'levels'), Array.from({ length: n }, (_, i) => F('levels', { i, line: true, class: 'lev', say: `Level of rank ${i + 1}`, then: i ? undefined : () => { render(); show(key); } })),
    rows.map(k => [lb(GROWS[k], 'n_' + k), Array.from({ length: n }, (_, i) => F('n_' + k, { i, line: true, say: `${GROWS[k]} at rank ${i + 1}` }))]));
  const ranks = d => act('ranks', () => { for (const f of ['levels', ...rows.map(k => 'n_' + k)]) { const v = [...(s[f] || [])]; while (v.length < n) v.push(''); d > 0 ? v.push('') : v.pop(); put(G, E, key, f, v); } });
  const c = h('div', { class: (his ? 'parch' : 'board') + ` card ${s.state}`, 'data-key': key, style: `--c:${light[s.school]}` },
    his && upd(h('div', { class: 'mark' }), () => tags(key)),
    h('div', { class: 'in' },
      his ? iconButton(key) : pic(s.icon, { class: 'pic2' }),
      h('div', {},
        h('div', { class: 'ttl' }, F('name', { class: 'name', line: true, ph: 'Name it', say: 'Name' }),
          his ? h('button', { class: 'star' + (s.great ? ' on' : ''), title: s.great ? 'One of the great ones' : 'Make it one of the great ones', 'aria-pressed': s.great, onclick: () => act('g', () => put(G, E, key, 'great', !s.great)) }, '★') : s.great ? h('span', { class: 'star', title: 'One of the great ones' }, '★') : null,
          his ? [choose(key, 'school', schools(s.cls), { quiet: true, label: '' }), choose(key, 'from', Object.entries(FROM), { quiet: true })] : h('span', { class: 'kind' }, `${schoolName(s.school, s.cls)}, ${givenBy(s)}`),
          his ? h('button', { class: 'lk bad', title: 'Remove this skill', 'aria-label': 'Remove this skill', onclick: () => discard(key) }, 'Remove') : null),
        h('div', { class: 'facts' }, [['Cost', 'cost'], ['Cast', 'cast'], ['Wait', 'wait'], ['Reach', 'range']].map(([w, f]) => h('div', {}, h('span', { class: 'lb2' }, w), F(f, { line: true, ph: 'none', say: w }))))),
      h('div', { class: 'rk' }, table, his ? h('div', { class: 'add' }, h('button', { class: 'lk', onclick: () => ranks(1) }, '+ a rank'), n > 1 ? h('button', { class: 'lk bad', onclick: () => ranks(-1) }, 'take the last rank away') : null) : null),
      h('div', { class: 'tx' }, F('words', { ph: 'What it does', say: 'What it does' })),
      his ? h('div', { class: 'nt' }, field(key, 'note', { ph: 'What I want: anything the fields do not cover', quiet: true, say: 'What I want' })) : null));
  if (s.state === 'removed') c.querySelectorAll('textarea,select').forEach(e => e.disabled = true);
  return c;
}
const givenBy = s => { if (s.from !== 'talent') return FROM[s.from].toLowerCase(); const t = Object.values(G.items).find(t => t.gives === s.id); return t ? `from the talent ${t.name}` : 'from a talent'; };

function drawStrip(box) {
  const S = Object.values(R).filter(s => s.what === 'skill' && s.cls === ui.cls && s.state !== 'removed' && part(s) === 'level');
  box.replaceChildren(...Array.from({ length: TOP }, (_, i) => {
    const l = i + 1, first = S.filter(s => levelOf(s) === l), ranks = S.filter(s => s.levels.slice(1).some(v => firstNumber(v) === l)), bare = !first.length && !ranks.length;
    return h('button', { class: 'lv' + (bare ? ' bare' : ''), 'data-level': l, title: `Level ${l}` + (first.length ? '\nNew: ' + first.map(s => s.name || 'No name yet').join(', ') : '') + (ranks.length ? '\nNew ranks: ' + ranks.map(s => s.name).join(', ') : '') + (bare ? ': nothing comes. Click to put a new skill here' : ''),
      onclick: () => { if (bare) return newSkill(l); const e = first[0] || ranks[0]; show(e.key); } },
    first.map(s => pic(s.icon, { class: s.state === 'same' ? '' : 'chg', onpointerdown: ev => dragSkill(ev, s.key) })), h('span', { class: 'dots' }, ranks.slice(0, 6).map(() => h('i'))), l % 5 && l !== 1 ? h('span', {}, l) : h('b', {}, l));
  }));
}
function dragSkill(ev, key) {
  if (ev.button) return;
  const L = lifted(R[key].icon);
  drag(ev, L.on, (e, u) => { L.to(e); return u?.closest('.lv'); }, (to, on) => {
    L.off();
    if (!on || !to) return;
    addEventListener('click', e => { e.stopPropagation(); e.preventDefault(); }, { capture: true, once: true }); setTimeout(() => dispatchEvent(new Event('click')), 60);      // the press that ends a drag is no click
    if (levelOf(R[key]) === +to.dataset.level) return;
    act('level', () => put(G, E, key, 'levels', [to.dataset.level, ...R[key].levels.slice(1)])); show(key);
  });
}

// ---------------------------------------------------------------- over it: all changes, the pictures

const veil = (kid, off = () => $('#over').replaceChildren()) => { $('#over').replaceChildren(h('div', { class: 'veil', onpointerdown: e => { if (e.target === e.currentTarget) off(); } }, kid)); };
function drawer() {
  const D = describe(G, E, true), shut = () => $('#over').replaceChildren();
  veil(h('div', { class: 'parch drawer', role: 'dialog', 'aria-label': 'What you changed' }, h('h2', {}, h('span', {}, D.length ? `${D.length} ${D.length === 1 ? 'thing differs' : 'things differ'} from the game` : 'Nothing differs from the game'), h('button', { class: 'lk', onclick: shut }, 'Close')),
    built.length ? [h('h3', {}, 'Built since you were last here'), ...built.map(b => h('div', { class: 'done new' }, h('h4', {}, b.name), h('p', {}, b.says)))] : null,
    Object.values(G.classes).map(c => { const l = D.filter(d => d.cls === c.id); return l.length ? [h('h3', {}, c.name), ...l.map(one)] : null; }).flat(3).filter(Boolean),
    h('p', { class: 'was' }, savedAt ? `Saved in ${where}` : `Save writes it to ${where}`)));
}
function pickIcon(key) {
  const have = raw.icons || [], ours = new Set(Object.values(G.items).map(i => i.icon)), S = $('#over');
  const all = h('div', { class: 'all' }), find = h('input', { placeholder: 'Find a picture: fire, sword, wolf ...', 'aria-label': 'Find a picture', oninput: () => draw() });
  const b = n => h('button', { class: R[key].icon === n ? 'on' : '', title: n, onclick: () => { S.replaceChildren(); act('icon', () => put(G, E, key, 'icon', n)); } }, pic(n, { loading: 'lazy' }), n.replace(/^[wm]_/, '').replace(/_/g, ' '));
  const draw = () => { const q = find.value.toLowerCase().trim().split(/\s+/), hit = have.filter(n => q.every(w => n.replace(/_/g, ' ').includes(w))); const A = hit.filter(n => ours.has(n)), B = hit.filter(n => !ours.has(n) && !/^made_/.test(n)); all.replaceChildren(...(A.length ? [h('h3', {}, 'Talents and skills'), ...A.map(b)] : []), ...(B.length ? [h('h3', {}, 'All the others'), ...B.map(b)] : []), ...(hit.length ? [] : [h('p', {}, 'No picture of that name. Write in "What I want" which picture you would like.')])); };
  draw(); veil(h('div', { class: 'parch pick', role: 'dialog', 'aria-label': 'Choose a picture' }, h('div', { class: 'row' }, find, h('button', { class: 'lk', onclick: () => S.replaceChildren() }, 'Close')), all)); find.focus();
}

addEventListener('keydown', e => {
  const k = e.key.toLowerCase();
  if ((e.ctrlKey || e.metaKey) && !e.altKey) {
    if (k === 's') { e.preventDefault(); save(); } else if (k === 'z' && !e.shiftKey) { e.preventDefault(); back(past, next); } else if (k === 'y' || k === 'z') { e.preventDefault(); back(next, past); }
  } else if (k === 'escape') { if ($('#over').children.length) $('#over').replaceChildren(); else if (document.activeElement?.matches('textarea,select')) document.activeElement.blur(); else if (ui.sel) { ui.sel = null; render(); } }
});
document.addEventListener('pointerdown', e => { if (ui.sel && ui.page === 'talents' && e.target.matches('.grow,.grid,.cell,.tree,.trees')) { ui.sel = null; setTimeout(render); } });

begin().catch(e => $('#main').replaceChildren(h('div', { class: 'warn' }, h('span', {}, 'The planner cannot read the game: ' + e.message), h('button', { class: 'b', onclick: () => location.reload() }, 'Try again'))));
