// The planner's thinking, without a screen: what the game has, what Robin wants otherwise, the two laid together, and both in plain words. Used by the page (page.js), the server (server.mjs) and the check (check.mjs). Owner: Hugo.
//
//   gameOf({abilities, talents, classes, numbers})   the game as a flat list of things: {"talent:heavy_hand": {...}, "skill:w_charge": {...}, "tree:warlord": {...}}
//   E, his edits                                     {"talent:heavy_hand": {state: "changed" | "new" | "removed", fields: {row: {to, was}}, base, item}}   ("item" whole only when new)
//   settle(G, E, known, marked)                      his edits over the game as it is now: what has been built drops out, what both changed is kept and shown
//   apply(G, E)                                      his whole right side
//   describe(G, E)   markdown(...)                   the same in words
//   hints(R, tree)   places(R, tree)                 what the game's rules would not like, said gently; who stands where

export const ROW_ASKS = 5;            // points in the rows above that open the next one: Talents.asks in game/src/rules/talents.gd
export const TOP = 60;

const SCHOOLS = { physical: 'Steel', fire: 'Fire', frost: 'Frost', thunder: 'Thunder', nature: 'Nature', shadow: 'Shadow', holy: 'Light' };
export const schoolName = (s, cls) => s === 'holy' && cls === 'magician' ? 'Arcane' : SCHOOLS[s] || s || '';
export const schools = cls => Object.keys(SCHOOLS).map(s => [s, schoolName(s, cls)]);
export const FROM = { trainer: 'From a trainer', talent: 'From a talent', quest: 'From a quest' };

/** What grows with the ranks, by the name of its hole in the game's text. */
export const GROWS = { dmg: 'Harm', dot: 'Over time', goes: 'Each strike', burst: 'Burst', extra: 'More each', shield: 'Shield', heal: 'Heals %', v: '%', gain: 'Rage' };
const HARM = ['dmg', 'dot', 'goes', 'burst', 'extra', 'shield', 'heal'];

export const TALENT_FIELDS = ['name', 'tree', 'row', 'col', 'needs', 'points', 'words', 'x', 'y', 'z', 'gives', 'icon', 'note'];
export const SKILL_FIELDS = ['name', 'levels', 'from', 'cost', 'cast', 'wait', 'range', 'words', 'school', 'great', 'icon', 'note', ...Object.keys(GROWS).map(k => 'n_' + k)];
export const TREE_FIELDS = ['name', 'words', 'note'];

// ---------------------------------------------------------------- the game

const short = x => typeof x === 'number' ? String(Math.round(x * 100) / 100) : String(x ?? '');

export function gameOf(raw) {
  const items = {}, classes = {}, N = raw.numbers || {};
  for (const [id, c] of Object.entries(raw.classes || {})) if (c && c.trees) {
    classes[id] = { id, name: c.name || id, icon: c.icon, trees: c.trees.filter(t => raw.talents?.[t]?.talents) };
    items['class:' + id] = { key: 'class:' + id, what: 'class', id, cls: id, name: c.name || id, words: c.text || '', note: '' };
  }
  const given = {};
  for (const [tree, t] of Object.entries(raw.talents || {})) if (t && t.talents) {
    items['tree:' + tree] = { key: 'tree:' + tree, what: 'tree', id: tree, cls: t.cls, name: t.name || tree, words: t.text || '', icon: t.icon, colour: '#' + (t.colour || 'c9a24a'), note: '' };
    for (const q of t.talents) {
      if (q.gives) given[q.gives] = q.id;
      items['talent:' + q.id] = talentOf(q, tree, t.cls, N.talents?.[q.id]);
    }
  }
  for (const [id, a] of Object.entries(raw.abilities || {})) if (a && a.ranks) items['skill:' + id] = skillOf(id, a, N.skills?.[id], given[id]);
  return { classes, items };
}

/** The game's text says {v}, {w}, {dmg}; he reads X, Y, Z in the order they come, with their numbers for each point beside. */
function talentOf(q, tree, cls, harm) {
  const n = Math.max(1, +q.max || 1), holes = {};
  const from = { v: q.each, w: q.also, dmg: harm || Array(n).fill('') };
  let words = String(q.text || '').replace(/\{(\w+)\}/g, (_, k) => {
    holes[k] ??= 'XYZ'[Object.keys(holes).length] || k;
    return holes[k];
  });
  const o = { key: 'talent:' + q.id, what: 'talent', id: q.id, cls, tree, name: q.name || q.id, row: +q.row || 0, col: +q.col || 0, points: String(n), words, x: [], y: [], z: [], needs: [].concat(q.needs || []), gives: q.gives || '', icon: q.icon || q.id, note: '' };
  for (const [k, l] of Object.entries(holes)) if (o[l.toLowerCase()]) o[l.toLowerCase()] = (from[k] || []).slice(0, n).map(short);
  o.holes = Object.fromEntries(Object.entries(holes).map(([k, l]) => [l, k]));
  return o;
}

function skillOf(id, a, rows, talent) {
  const o = {
    key: 'skill:' + id, what: 'skill', id, cls: a.cls, name: a.name || id, icon: a.icon || id, school: a.school || 'physical', great: !!a.great, levels: a.ranks.map(r => short(r.level)),
    from: a.talent || talent ? 'talent' : a.quest ? 'quest' : 'trainer', cost: costOf(a), cast: castOf(a), wait: +a.wait ? waitOf(+a.wait) : 'none', range: rangeOf(a), note: '', raw: String(a.text || ''), holes: rows?.[0]?.holes || {},
  };
  const keys = new Set(rows ? rows.flatMap(r => Object.keys(r.holes)) : []);
  for (const k of Object.keys(GROWS)) {
    if (!keys.has(k)) continue;
    const l = rows.map(r => r.holes[k] || '');
    if (HARM.includes(k) || l.some(v => v !== l[0])) o['n_' + k] = l;
  }
  o.words = fill(o);
  return o;
}
const costOf = a => {
  const mage = a.cls === 'magician', gain = a.ranks[0].gain ?? a.gain, cost = a.ranks[0].cost ?? a.cost;
  if (+cost) return mage ? `${short(cost)} % of mana` : `${short(cost)} rage`;
  return +gain ? `gives ${short(gain)} rage` : 'none';
};
const castOf = a => a.kind === 'swing' ? 'by itself' : a.kind === 'passive' ? 'always at work' : a.kind === 'channel' ? `held for ${short(+a.cast || a.goes?.of)} s` : +a.cast ? `${short(a.cast)} s` : 'at once';
const waitOf = s => s < 120 ? `${short(s)} s` : `${short(s / 60)} min`;
const rangeOf = a => {
  const r = +a.range || 0;
  if (a.aim === 'self') return 'yourself';
  if (a.aim === 'round') return `round you, ${short(a.aoe?.r ?? a.goes?.r)} m`;
  if (r > 0 && r <= 5) return 'a blow away';
  return a.min_range ? `${short(a.min_range)} to ${short(r)} m` : r ? `${short(r)} m` : 'none';
};

/** The skill's words with the numbers of its first rank in them; his own numbers where he wrote others. */
export function fill(s) {
  return (s.raw || '').replace(/\{(\w+)\}/g, (_, k) => {
    const v = s['n_' + k]?.[0] || s.holes?.[k];
    return v ? v : '…';
  });
}
/** A talent's words with the numbers in them: of one point, or of all of them, 3/6/9. */
export function told(t, point = 0) {
  const n = pointsOf(t);
  return (t.words || '').replace(/\b([XYZ])\b/g, (w, l) => {
    const v = (t[l.toLowerCase()] || []).slice(0, n).map(s => String(s ?? '').trim());
    if (!v.some(Boolean)) return w;
    if (point) return v[point - 1] || w;
    return v.every(s => s === v[0]) ? v[0] : v.map(s => s || '?').join('/');
  });
}
export const letters = t => ['X', 'Y', 'Z'].filter(l => new RegExp(`\\b${l}\\b`).test(t.words || '') || (t[l.toLowerCase()] || []).some(v => String(v ?? '').trim()));
export const firstNumber = s => { const m = String(s ?? '').match(/\d+/); return m ? +m[0] : null; };
export const pointsOf = t => Math.min(20, Math.max(1, firstNumber(t.points) ?? 1));
export const levelOf = s => { const n = firstNumber(s.levels?.[0]); return n === null ? null : Math.min(TOP, Math.max(1, n)); };

// ---------------------------------------------------------------- his edits

const flat = v => typeof v === 'string' ? v.replace(/\s+/g, ' ').trim().replace(/\.$/, '') : v;
export function same(a, b) {
  if (Array.isArray(a) || Array.isArray(b)) {
    const x = trimmed(a), y = trimmed(b);
    return x.length === y.length && x.every((v, i) => same(v, y[i]));
  }
  return (flat(a) ?? '') === (flat(b) ?? '');
}
const trimmed = l => { const o = [...(l || [])]; while (o.length && (o.at(-1) ?? '') === '') o.pop(); return o; };
const clone = v => v === undefined ? undefined : JSON.parse(JSON.stringify(v));
export const fieldsOf = what => what === 'talent' ? TALENT_FIELDS : what === 'skill' ? SKILL_FIELDS : TREE_FIELDS;

/** Writes one wish down; the same as the game has it: no wish. */
export function put(G, E, key, f, to) {
  const e = E[key], g = G.items[key];
  if (e?.state === 'new') { e.item[f] = clone(to); return; }
  const was = e?.fields[f] ? e.fields[f].was : clone(g?.[f] ?? null);
  const at = e || (E[key] = { state: 'changed', fields: {}, base: clone(g) });
  // his skill's words follow his numbers by themselves: only what he wrote himself is a wish
  if (g && JSON.stringify(to) === JSON.stringify(g[f] ?? null)) delete at.fields[f];
  else at.fields[f] = { to: clone(to), was };
  tidy(E, key);
}
/** Before it is saved: what differs from the game by a space or an empty place only is no wish. */
export function neat(G, E) {
  for (const [key, e] of Object.entries(E)) {
    if (e.state === 'new' || !G.items[key]) continue;
    for (const [f, q] of Object.entries(e.fields)) if (same(q.to, G.items[key][f])) delete e.fields[f];
    tidy(E, key);
  }
}
const tidy = (E, key) => { if (E[key]?.state === 'changed' && !Object.keys(E[key].fields).length) delete E[key]; };

export function remove(G, E, key) {
  const e = E[key];
  if (e?.state === 'new') { delete E[key]; for (const k of Object.keys(E)) unneed(G, E, k, key.split(':')[1]); return; }
  E[key] = { state: 'removed', fields: e?.fields || {}, base: clone(G.items[key] || e?.base) };
}
function unneed(G, E, key, id) {
  const now = itemOf(G, E, key);
  if (now?.needs?.includes(id)) put(G, E, key, 'needs', now.needs.filter(n => n !== id));
}
export function bringBack(G, E, key) { if (E[key]?.state === 'removed') { E[key].state = 'changed'; tidy(E, key); } }
/** One thing as the game has it, or one field of it. */
export function undoOne(G, E, key, f) {
  if (!E[key] || E[key].state === 'new') return;
  if (f) { delete E[key].fields[f]; tidy(E, key); } else delete E[key];
}

function itemOf(G, E, key) {
  const e = E[key], g = G.items[key];
  if (!e) return g ? { ...g, state: 'same', changed: {} } : null;
  if (e.state === 'new') return { ...e.item, key, state: 'new', changed: {} };
  const o = { ...(g || e.base), key, state: g ? e.state : 'gone', changed: {} };
  for (const [f, q] of Object.entries(e.fields)) {
    o[f] = clone(q.to);
    o.changed[f] = { was: g ? g[f] : q.was, clash: !!g && !same(q.was, g[f]) };
  }
  if (o.what === 'skill' && !e.fields.words) o.words = fill(o);
  return o;
}
export function apply(G, E) {
  const R = {};
  for (const key of new Set([...Object.keys(G.items), ...Object.keys(E)])) { const o = itemOf(G, E, key); if (o) R[key] = o; }
  return R;
}

/** Opened again over the game as it is now. known: the things the game had when he last wrote. marked: what the builder has said is built (its entries of the saved file).
 *  Gives {E, built: [{key, name, says}]}; nothing he wrote drops out that is not in the game or marked. */
export function settle(G, E0, known = [], marked = []) {
  let E = clone(E0);
  const built = [], had = new Set(known);
  const say = (key, says) => built.push({ key, name: G.items[key]?.name || E0[key]?.item?.name || E0[key]?.base?.name || key, says });
  for (const m of [...marked].sort((a, b) => (a.state === 'new') - (b.state === 'new'))) {      // the new ones last: their names change what others need
    const e = E[m.key];
    if (!e) continue;
    if (e.state === 'new') { if (JSON.stringify(e.item) === JSON.stringify(m.item)) { say(m.key, 'new, built'); m.is ? rename(E, m.key, m.is) : adopt(G, E, m.key, had); delete E[m.key]; } continue; }
    const f = Object.keys(e.fields).filter(k => m.fields?.[k] && JSON.stringify(m.fields[k].to) === JSON.stringify(e.fields[k].to));
    for (const k of f) delete e.fields[k];
    if (f.length || e.state === 'removed' && m.state === 'removed') say(m.key, 'built');
    if (m.state === 'removed') e.state = 'changed';
    tidy(E, m.key);
  }
  for (const key of Object.keys(E)) {
    const e = E[key];
    if (e.state !== 'new') continue;
    const twin = twinOf(G, e.item, had);
    if (!twin) continue;
    const g = G.items[twin], fields = {};
    for (const f of fieldsOf(g.what)) if (e.item[f] !== undefined && !same(e.item[f], g[f]) && !same(e.item[f], '') && !same(e.item[f], [])) fields[f] = { to: e.item[f], was: clone(g[f] ?? null) };
    rename(E, key, twin);
    delete E[key];
    E[twin] = { state: 'changed', fields, base: clone(g) };
    say(twin, 'new, and now in the game');
    tidy(E, twin);
  }
  for (const key of Object.keys(E)) {
    const e = E[key], g = G.items[key];
    if (e.state === 'new') continue;
    if (!g) { if (e.state === 'removed') { say(key, 'removed'); delete E[key]; } continue; }
    e.base = clone(g);
    const done = [];
    for (const [f, q] of Object.entries(e.fields)) {
      const now = g[f] ?? null;
      if (Array.isArray(q.to) && Array.isArray(q.was) && Array.isArray(now) && q.to.length === q.was.length && now.length === q.was.length)      // of a row of numbers only those he touched are his
        for (let i = 0; i < now.length; i++) if (same(q.to[i], q.was[i])) q.to[i] = q.was[i] = now[i];
      if (same(q.to, now)) { delete e.fields[f]; done.push(f); }
    }
    if (done.length && e.state !== 'removed') say(key, done.map(f => FIELD_NAMES[f] || f).join(', '));
    tidy(E, key);
  }
  return { E, built };
}
const twinOf = (G, item, had) => Object.keys(G.items).find(k => !had.has(k) && G.items[k].what === item.what && G.items[k].cls === item.cls && (flat(item.name) || '').toLowerCase() === flat(G.items[k].name).toLowerCase() && flat(item.name));
function adopt(G, E, key, had) { const twin = twinOf(G, E[key].item, had); if (twin) rename(E, key, twin); }
/** A new thing has got its name in the game: who needs it or gives it means the game's. */
function rename(E, key, to) {
  const a = key.split(':')[1], b = to.includes(':') ? to.split(':')[1] : to;
  const swap = v => Array.isArray(v) ? v.map(n => n === a ? b : n) : v === a ? b : v;
  for (const e of Object.values(E)) for (const f of ['needs', 'gives']) {
    if (e.item?.[f]) e.item[f] = swap(e.item[f]);
    if (e.fields?.[f]) e.fields[f].to = swap(e.fields[f].to);
  }
}

// ---------------------------------------------------------------- a tree as it stands

/** Who stands where: [{t, row, col, pushed}]. Two on one place: the one he put there stays, the other goes to the nearest free place, to be seen. Removed ones only where nobody else wants to stand; the rest under "aside". */
export function places(R, tree) {
  const all = Object.values(R).filter(t => t.what === 'talent' && t.tree === tree);
  const at = new Map(), k = (r, c) => r + ',' + c, out = [], aside = [];
  const his = t => (t.changed.row || t.changed.col || t.changed.tree || t.state === 'new') ? 0 : 1;
  const there = all.filter(t => t.state !== 'removed').sort((a, b) => his(a) - his(b));
  const late = [];
  for (const t of there) at.has(k(t.row, t.col)) ? late.push(t) : (at.set(k(t.row, t.col), t), out.push({ t, row: t.row, col: t.col }));
  for (const t of late) { const [r, c] = freePlace(at, t.row, t.col); at.set(k(r, c), t); out.push({ t, row: r, col: c, pushed: at.get(k(t.row, t.col)) }); }
  for (const t of all.filter(t => t.state === 'removed')) at.has(k(t.row, t.col)) ? aside.push(t) : (at.set(k(t.row, t.col), t), out.push({ t, row: t.row, col: t.col }));
  out.aside = aside;
  return out;
}
function freePlace(at, row, col) {
  let best = null;
  for (let r = 0; r < 12; r++) for (let c = 0; c < 6; c++) {
    if (at.has(r + ',' + c)) continue;
    const d = Math.abs(r - row) * 3 + Math.abs(c - col) + (c > 2 ? 4 : 0) + (r > 6 ? 9 : 0);
    if (!best || d < best[2]) best = [r, c, d];
  }
  return best;
}
export function firstFree(R, tree) {
  const taken = new Map(places(R, tree).filter(p => p.t.state !== 'removed').map(p => [p.row + ',' + p.col, p.t]));
  return freePlace(taken, 3, 1).slice(0, 2);
}

/** What the game's rules would not like, in plain words. Never forbidden. */
export function hints(R, tree) {
  const P = places(R, tree), live = P.filter(p => p.t.state !== 'removed'), by = new Map(live.map(p => [p.t.id, p])), at = new Map(live.map(p => [p.row + ',' + p.col, p.t])), out = [];
  const nm = t => t.name || 'The one without a name';
  const say = (t, words) => out.push({ key: t.key, words });
  for (const p of live) {
    if (p.pushed) say(p.t, `${nm(p.t)} and ${nm(p.pushed)} want the same place, so ${nm(p.t)} stands beside it for now.`);
    const needs = p.t.needs || [];
    if (needs.length > 1) say(p.t, `${nm(p.t)} has ${needs.length} arrows into it. The game knows one so far, so this needs building first.`);
    for (const id of needs) {
      const o = by.get(id);
      if (!o) { const x = R['talent:' + id]; say(p.t, x && x.state !== 'removed' ? `${nm(p.t)} needs ${nm(x)}, which stands in another tree.` : `${nm(p.t)} needs ${x ? nm(x) : id}, which is removed.`); continue; }
      if (o.row > p.row) { say(p.t, `The arrow from ${nm(o.t)} to ${nm(p.t)} goes up. In the game a talent needs one above it or beside it.`); continue; }
      for (let r = o.row, c = o.col, n = 0; n < 40 && (r !== p.row || c !== p.col); n++) {
        c !== p.col ? c += Math.sign(p.col - c) : r++;
        if ((r !== p.row || c !== p.col) && at.has(r + ',' + c)) { say(p.t, `The arrow from ${nm(o.t)} to ${nm(p.t)} runs through ${nm(at.get(r + ',' + c))}.`); break; }
      }
    }
    if (p.t.state !== 'same') for (const l of letters(p.t)) {
      const v = (p.t[l.toLowerCase()] || []).slice(0, pointsOf(p.t)).filter(s => String(s ?? '').trim()).length;
      if (v && v < pointsOf(p.t)) say(p.t, `${nm(p.t)} has ${pointsOf(p.t)} points, and ${l} has a number for ${v} of them.`);
    }
  }
  const last = Math.max(-1, ...live.map(p => p.row));
  for (let r = 1, sum = 0; r <= last; r++) {
    sum += live.filter(p => p.row === r - 1).reduce((s, p) => s + pointsOf(p.t), 0);
    const first = live.find(p => p.row === r);
    if (first && sum < r * ROW_ASKS) out.push({ key: first.t.key, words: `Row ${r + 1} opens after ${r * ROW_ASKS} points, and the rows above it hold only ${sum}.` });
  }
  return out;
}

// ---------------------------------------------------------------- in words

export const FIELD_NAMES = { name: 'name', tree: 'tree', row: 'row', col: 'place', needs: 'arrows', points: 'points', words: 'words', x: 'X', y: 'Y', z: 'Z', gives: 'the skill it gives', icon: 'picture', note: 'what I want', levels: 'levels', from: 'where it comes from', cost: 'cost', cast: 'cast', wait: 'wait', range: 'reach', school: 'kind of harm', great: 'great one', ...Object.fromEntries(Object.entries(GROWS).map(([k, v]) => ['n_' + k, v.toLowerCase()])) };
export const spot = (row, col) => `row ${row + 1}, ${['left', 'middle', 'right'][col] || 'place ' + (col + 1)}`;
const list = v => (v || []).map(s => String(s ?? '') || '-').join(', ') || 'nothing';
const q = s => `"${String(s ?? '').trim()}"`;

/** you: told to himself on the page; else told of him, for whoever builds it. */
export function describe(G, E, you = false) {
  const R = apply(G, E), out = [];
  const nameOf = id => R['talent:' + id]?.name || R['skill:' + id]?.name || id;
  for (const key of Object.keys(E)) {
    const e = E[key], o = R[key], L = [];
    if (!o) continue;
    const treeName = id => R['tree:' + id]?.name || id;
    if (e.state === 'new') {
      if (o.what === 'talent') {
        L.push(`New talent in ${treeName(o.tree)}, ${spot(o.row, o.col)}, ${o.points || '?'} points`);
        if (o.words) L.push('What it does: ' + told(o));
        for (const l of letters(o)) L.push(`${l} at each point: ${list(o[l.toLowerCase()])}`);
        if (o.needs?.length) L.push('Needs ' + o.needs.map(nameOf).join(' and '));
        if (o.gives) L.push('Gives the skill ' + nameOf(o.gives));
      } else {
        L.push(`New skill for the ${G.classes[o.cls]?.name || o.cls}, level ${o.levels?.filter(Boolean).join(', ') || '?'}, ${FROM[o.from]?.toLowerCase() || o.from}`);
        if (o.words) L.push('What it does: ' + o.words.trim());
        for (const f of ['cost', 'cast', 'wait', 'range']) if (o[f]) L.push(`${cap(FIELD_NAMES[f])}: ${o[f]}`);
        for (const k of Object.keys(GROWS)) if (o['n_' + k]?.some(Boolean)) L.push(`${GROWS[k]} by rank: ${list(o['n_' + k])}`);
        if (o.great) L.push('One of the great ones');
        L.push('Kind of harm: ' + schoolName(o.school, o.cls));
      }
      if (o.icon) L.push('Picture: ' + o.icon);
    } else {
      const c = e.fields, g = G.items[key] || e.base || {};
      if (e.state === 'removed') L.push('Removed');
      if (!G.items[key]) L.push(`The game no longer has this one; ${you ? 'your' : 'his'} words are kept`);
      if (c.name) L.push(`New name ${q(c.name.to)} (was ${q(c.name.was)})`);
      if (c.tree) L.push(`Moved from the tree ${treeName(c.tree.was)} to ${treeName(o.tree)}, ${spot(o.row, o.col)}`);
      else if (c.row || c.col) L.push(`Moved from ${spot(c.row ? c.row.was : g.row, c.col ? c.col.was : g.col)} to ${spot(o.row, o.col)}`);
      if (c.needs) {
        for (const n of o.needs) if (!(c.needs.was || []).includes(n)) L.push(`Needs ${nameOf(n)} now (new arrow)`);
        for (const n of c.needs.was || []) if (!o.needs.includes(n)) L.push(`No longer needs ${nameOf(n)} (arrow cut)`);
      }
      if (c.points) L.push(`Points: ${c.points.to} (was ${c.points.was})`);
      for (const f of ['x', 'y', 'z']) if (c[f]) L.push(`${f.toUpperCase()} at each point: ${list(c[f].to)} (was ${list(c[f].was)})`);
      if (c.words) L.push(`Words: ${q(c.words.to)} (was ${q(c.words.was)})`);
      if (c.levels) L.push(`Learnt at ${list(c.levels.to)} (was ${list(c.levels.was)})`);
      if (c.from) L.push(`${FROM[c.from.to]} (was ${(FROM[c.from.was] || '').toLowerCase()})`);
      for (const f of ['cost', 'cast', 'wait', 'range']) if (c[f]) L.push(`${cap(FIELD_NAMES[f])}: ${c[f].to || 'none'} (was ${c[f].was})`);
      for (const k of Object.keys(GROWS)) if (c['n_' + k]) L.push(`${GROWS[k]} by rank: ${list(c['n_' + k].to)} (was ${list(c['n_' + k].was)})`);
      if (c.school) L.push(`Kind of harm: ${schoolName(c.school.to, o.cls)} (was ${schoolName(c.school.was, o.cls)})`);
      if (c.great) L.push(c.great.to ? 'One of the great ones now' : 'No longer one of the great ones');
      if (c.gives) L.push(c.gives.to ? `Gives the skill ${nameOf(c.gives.to)}` : 'Gives no skill any more');
      if (c.icon) L.push(`Picture: ${c.icon.to} (was ${c.icon.was})`);
      for (const [f, w] of Object.entries(o.changed)) if (w.clash) L.push(`(The game has changed ${FIELD_NAMES[f] || f} since ${you ? 'you' : 'he'} wrote this. It now has: ${Array.isArray(w.was) ? list(w.was) : f === 'row' || f === 'col' ? spot(g.row, g.col) : w.was || 'nothing'})`);
    }
    if (o.note?.trim()) L.push((you ? 'What I want: ' : 'What he wants: ') + o.note.trim());
    out.push({ key, what: o.what, id: o.id, cls: o.cls, tree: o.what === 'talent' ? o.tree : o.what === 'tree' ? o.id : undefined, name: o.name || '(no name yet)', state: o.state, clash: Object.values(o.changed || {}).some(w => w.clash), says: L });
  }
  const order = d => [Object.keys(G.classes).indexOf(d.cls), { class: 0, tree: 1, talent: 1, skill: 2 }[d.what], (G.classes[d.cls]?.trees || []).indexOf(d.tree), d.what === 'tree' ? 0 : 1, d.what === 'talent' ? R[d.key].row * 10 + R[d.key].col : d.what === 'skill' ? levelOf(R[d.key]) ?? 0 : 0];
  return out.sort((a, b) => { const x = order(a), y = order(b); for (let i = 0; i < x.length; i++) if (x[i] !== y[i]) return x[i] - y[i]; return a.key < b.key ? -1 : 1; });
}
const cap = s => s ? s[0].toUpperCase() + s.slice(1) : s;

export function markdown(G, E, saved) {
  const D = describe(G, E), o = [`# Robin's plan for the talents and the skills`, '', `Saved ${saved.replace('T', ' ').slice(0, 16)}. ${D.length ? `${D.length} ${D.length === 1 ? 'thing differs' : 'things differ'} from the game.` : 'Nothing differs from the game.'} Written by the planner (Plan.bat); how to build from it: tools/planner/README.md.`];
  let part = '';
  for (const d of D) {
    const cls = G.classes[d.cls]?.name || d.cls;
    const p = d.what === 'skill' ? `${cls}: skills` : d.what === 'class' ? cls : `${cls}: the tree ${G.items['tree:' + d.tree]?.name || d.tree}`;
    if (p !== part) { o.push('', `## ${p}`, ''); part = p; }
    const one = d.says.map(s => s.replace(/\s*\n+\s*/g, ' / '));
    o.push(one.length === 1 ? `- **${d.name}**: ${one[0]}` : `- **${d.name}**\n${one.map(s => '  - ' + s).join('\n')}`);
  }
  return o.join('\n') + '\n';
}

/** What is saved: his wishes one by one, and his whole right side. */
export function fileOf(G, E, saved) {
  const R = apply(G, E), says = Object.fromEntries(describe(G, E).map(d => [d.key, d]));
  const bare = t => Object.fromEntries(Object.entries(t).filter(([k, v]) => !['key', 'what', 'cls', 'changed', 'raw', 'holes', 'state', 'tree'].includes(k) && !(Array.isArray(v) && !v.length) && v !== '').concat(t.state === 'same' ? [] : [['state', t.state]]));
  const live = Object.values(R).filter(t => t.state !== 'removed');
  return {
    _: "Robin's wishes for talents and skills, written by the planner (Plan.bat). How to read it and build from it: tools/planner/README.md. In plain words: talents-and-skills.md.",
    saved,
    changes: Object.keys(says).map(key => {
      const e = E[key], d = says[key], o = { key, what: d.what, id: d.id, class: d.cls, tree: d.tree, name: d.name, state: e.state, says: d.says, built: false };
      if (e.state === 'new') o.item = e.item; else { o.fields = e.fields; o.base = e.base; }
      return o;
    }),
    whole: Object.fromEntries(Object.values(G.classes).map(c => [c.id, {
      trees: Object.fromEntries(c.trees.map(t => [t, { ...bare(R['tree:' + t]), talents: places(R, t).filter(p => p.t.state !== 'removed').map(p => bare(p.t)).sort((a, b) => a.row - b.row || a.col - b.col) }])),
      skills: live.filter(s => s.what === 'skill' && s.cls === c.id).sort((a, b) => (levelOf(a) ?? 0) - (levelOf(b) ?? 0)).map(bare),
    }])),
    known: Object.keys(G.items),
  };
}
/** Is what he had not saved to be taken before what is saved? Yes if it was written over this very save, however soon after;
 *  if over another one (a second window saved meanwhile), then only if it is the younger. The saved time has whole seconds. */
export const unsaved = (draft, savedAt) => !!draft && ((draft.over ?? null) === (savedAt || '') || !savedAt || draft.at > Date.parse(savedAt) + 1500);
/** Two states of his edits are the same when these are. */
export const stamp = E => JSON.stringify(Object.keys(E).sort().map(k => [k, E[k].state, E[k].item, Object.keys(E[k].fields || {}).sort().map(f => [f, E[k].fields[f].to])]));
/** His edits out of a saved file. */
export const editsOf = file => Object.fromEntries((file?.changes || []).map(c => [c.key, c.state === 'new' ? { state: 'new', item: c.item } : { state: c.state, fields: c.fields || {}, base: c.base }]));

/** JSON that a person can read: what is short stands on one line. */
export function pretty(v, wide = 150, tab = '') {
  const line = inline(v);
  if (typeof v !== 'object' || v === null || tab && line.length + tab.length <= wide) return line;
  const t = tab + '\t';
  if (Array.isArray(v)) {
    if (v.every(x => typeof x !== 'object')) return line;
    return `[\n${v.map(x => t + pretty(x, wide, t)).join(',\n')}\n${tab}]`;
  }
  return `{\n${Object.entries(v).filter(([, x]) => x !== undefined).map(([k, x]) => `${t}${JSON.stringify(k)}: ${pretty(x, wide, t)}`).join(',\n')}\n${tab}}`;
}
const inline = v => Array.isArray(v) ? `[${v.map(inline).join(', ')}]` : v && typeof v === 'object' ? `{${Object.entries(v).filter(([, x]) => x !== undefined).map(([k, x]) => `${JSON.stringify(k)}: ${inline(x)}`).join(', ')}}` : JSON.stringify(v ?? null);
