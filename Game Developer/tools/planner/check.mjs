// The planner's thinking tried on the game's own data, without a screen:   node tools/planner/check.mjs       a line with !! is a fault
import fs from 'node:fs';
import { apply, describe, editsOf, fileOf, firstFree, gameOf, hints, markdown, neat, places, pretty, put, remove, same, settle, stamp, told, unsaved } from './plan.mjs';

const data = n => JSON.parse(fs.readFileSync(new URL(`../../game/data/${n}.json`, import.meta.url)));
const raw = () => ({ abilities: data('abilities'), talents: data('talents'), classes: data('classes'), numbers: {} });
let tried = 0, faults = 0;
const want = (ok, what) => { tried++; if (!ok) { faults++; console.log('!! ' + what); } };
const clone = v => JSON.parse(JSON.stringify(v));

const G = gameOf(raw()), known = Object.keys(G.items);
const T = Object.values(G.items).filter(t => t.what === 'talent'), S = Object.values(G.items).filter(t => t.what === 'skill');
want(T.length > 0 && S.length > 0 && Object.keys(G.classes).length === 2, 'the game is read');
for (const t of T) want(!/[{}]/.test(told(t)) && t.x.length !== 1 + +t.points, `${t.name}: its words have their numbers`);
for (const s of S) want(s.levels.every(Boolean) && s.cost && s.cast && s.wait && s.range, `${s.name}: all its fields are filled`);
want(!Object.keys(settle(G, {}, known).E).length && !describe(G, {}).length, 'untouched: nothing differs');
for (const c of Object.values(G.classes)) for (const t of c.trees) want(!hints(apply(G, {}), t).length, `${t}: the game's own tree breaks none of its rules: ${hints(apply(G, {}), t).map(h => h.words)}`);

// his wishes
const [a, b] = T.filter(t => t.tree === T[0].tree), s = S.find(s => s.levels.length > 2), gone = T.find(t => t.tree !== a.tree);
const E = {};
put(G, E, a.key, 'words', 'About twice as mutch, X %'); put(G, E, a.key, 'x', a.x.map((v, i) => i ? v : '99')); put(G, E, b.key, 'row', 9); put(G, E, s.key, 'cost', 'about half'); put(G, E, s.key, 'note', 'What I want');
remove(G, E, gone.key);
E['talent:new_1'] = { state: 'new', item: { what: 'talent', id: 'new_1', cls: a.cls, tree: a.tree, name: 'Iron  Will', row: 6, col: 0, points: '3', words: 'X % less harm', x: ['1', '2', '3'], y: [], z: [], needs: [a.id], gives: '', icon: 'book', note: '' } };
put(G, E, b.key, 'needs', ['new_1']);
const file = JSON.parse(pretty(fileOf(G, E, '2026-01-01T10:00:00')));
want(stamp(editsOf(file)) === stamp(E), 'out of the file as it went in');
want(markdown(G, E, file.saved).includes('About twice as mutch') && file.whole[a.cls].trees[a.tree].talents.some(t => t.name === 'Iron  Will'), 'his words stand in the words and in the whole');
want(stamp(settle(G, E, known).E) === stamp(E), 'opened again over the same game: the same');

// the game has gone on: one wish built, one number of his row changed beside his, one thing changed by both, the new talent built
const r = raw(), at = id => Object.values(r.talents).flatMap(t => t.talents || []).find(t => t.id === id);
at(b.id).row = 9; at(a.id).text = 'The game says otherwise, {v} %'; at(a.id).each[1] = 77;
r.talents[a.tree].talents.push({ id: 'iron_will', name: 'Iron Will', icon: 'book', row: 6, col: 0, max: 3, each: [1, 2, 4], text: '{v} % less harm', needs: a.id });
r.talents[gone.tree].talents = r.talents[gone.tree].talents.filter(t => t.id !== gone.id);
const G2 = gameOf(r), n = settle(G2, E, known), R2 = apply(G2, n.E);
want(!n.E[b.key]?.fields.row && n.built.some(x => x.key === b.key), 'what is built is no wish any more');
want(R2[a.key].words === 'About twice as mutch, X %' && R2[a.key].changed.words.clash, 'both changed it: his words stay, and it is said');
want(R2[a.key].x[0] === '99' && (a.x.length < 2 || R2[a.key].x[1] === '77') && !R2[a.key].changed.x.clash, 'of a row of numbers only his own are his');
want(!n.E['talent:new_1'] && n.E['talent:iron_will'] && Object.keys(n.E['talent:iron_will'].fields).join() === 'x', 'the new talent is known again by its name; only what is otherwise is left');
want(n.E[b.key].fields.needs.to[0] === 'iron_will', 'who needs it needs the one in the game');
want(!n.E[gone.key], 'the removed one is gone from both');
want(n.E[s.key].fields.note.to === 'What I want', 'a note stays until it is marked');
const m = clone(file.changes).map(c => ({ ...c, built: true })), all = settle(G2, E, known, m);
want(!Object.keys(all.E).length, 'marked as built: nothing is left: ' + Object.keys(all.E));
want(settle(G2, { ...clone(E), [s.key]: { ...clone(E[s.key]), fields: { ...clone(E[s.key].fields), note: { to: 'More', was: '' } } } }, known, m).E[s.key]?.fields.note.to === 'More', 'what he wrote after the marking stays');
const r3 = raw(); r3.talents[a.tree].talents = r3.talents[a.tree].talents.filter(t => t.id !== a.id);
const G3 = gameOf(r3), n3 = settle(G3, E, known); want(apply(G3, n3.E)[a.key]?.state === 'gone' && describe(G3, n3.E).some(d => d.key === a.key), 'a talent the game took away: his words are kept');

// what he had not saved
const at0 = '2026-01-01T10:00:00', ms = Date.parse(at0);
want(unsaved({ at: ms + 200, over: at0 }, at0), 'written right after a save: it is kept');
want(!unsaved({ at: ms - 300, over: '2026-01-01T09:00:00' }, at0), 'a draft from before the save is not taken instead of it');
want(unsaved({ at: ms + 9000, over: '2026-01-01T09:00:00' }, at0) && unsaved({ at: 1, over: '' }, '') && !unsaved(null, at0), 'the younger of two windows, the very first draft, and none');

// small things
const E2 = {}; put(G, E2, a.key, 'words', a.words + ' '); want(E2[a.key], 'a space is kept while he writes'); neat(G, E2); want(!E2[a.key], 'and is no wish when he saves');
put(G, E2, a.key, 'row', b.row); put(G, E2, a.key, 'col', b.col); const P = places(apply(G, E2), a.tree); want(new Set(P.map(p => p.row + ',' + p.col)).size === P.length && P.some(p => p.pushed), 'two on one place: both are seen');
want(firstFree(apply(G, E2), a.tree).length === 2 && same(['1', ''], ['1']), 'a free place is found');
console.log(`PLANNER: ${tried} tried, ${faults} faults`);
process.exit(faults ? 1 : 0);
