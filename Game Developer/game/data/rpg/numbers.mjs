// Fetches the numbers of the role-playing game and writes the answers its rules give, so that the same rules in GDScript (src/rpg/rules.gd) can be held against them.
//
//   node game/data/rpg/numbers.mjs        run it again whenever a number has changed
//
// In Baldr itself the source is genres/rpg/: it is copied here first. In a game made from Baldr that folder is not there, and the files beside this one are the source: change them here.
import { copyFileSync, existsSync, readdirSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { join, dirname } from 'node:path'

const here = dirname(fileURLToPath(import.meta.url))
const from = join(here, '../../../../../genres/rpg')
if (existsSync(join(from, 'rules.mjs'))) {
  for (const f of readdirSync(from)) if (/\.(json|mjs)$/.test(f)) copyFileSync(join(from, f), join(here, f))
  console.log(`fetched from ${from}`)
}

const R = await import(new URL('./rules.mjs', import.meta.url))
const D = R.load()
const slots = D.items.slots
const out = { luck: [], rows: [], heroes: [], pieces: [], xp: [], beasts: [], forge: [] }
const flat = (s) => ({ attack: s.attack, crit: s.crit, armour: s.armour, hp: s.hp, mana: s.mana, haste: s.haste, dodge: s.dodge, stat: s.stat, sum: s.sum })

for (const seed of [0, 1, 7, 12345, 987654321, 4294967295]) { const r = R.luck(seed); out.luck.push({ seed, gives: Array.from({ length: 8 }, () => r()) }) }
for (let l = 1; l <= D.levels.levels.length; l++) out.rows.push({ ...R.levelRow(l), par_attack: R.parAttack(l), par_health: R.parHealth(l), blows: R.CURVE.blows(l), points: R.skillPoints(D, l), tier: R.tierOf(D, l).name })
// heroes of every class, naked and in rolled pieces with a plus, a gem, ranks and a buff
for (const c of D.classes.classes) for (const level of [1, 2, 5, 9, 13, 20, 27, 34, 41, 48, 55, 60]) {
  const seed = level * 131 + c.id.length
  const r = R.luck(seed)
  const h = { cls: c.id, level, gear: {}, ranks: {} }
  out.heroes.push({ cls: c.id, level, gear: {}, ranks: {}, buffs: [], is: flat(R.heroStats(D, h)) })
  for (const slot of slots) {
    if (r() < 0.2) continue
    const p = R.rollPiece(D, r, { level: Math.max(1, level - Math.floor(r() * 5)), cls: c.id, slot, rarity: r() < 0.5 ? undefined : ['fine', 'rare', 'epic', 'named'][Math.floor(r() * 4)] })
    p.plus = Math.floor(r() * 11)
    if (r() < 0.4) { const g = D.items.gems[Math.floor(r() * D.items.gems.length)]; p.gem = { [g.gives]: g.steps[Math.floor(r() * 6)] } }
    h.gear[slot] = p
  }
  for (const s of D.skills.skills) if (s.class === c.id && s.level <= level) h.ranks[s.id] = 1 + Math.floor(r() * D.skills.ranks)
  const buffs = D.skills.skills.filter((s) => s.class === c.id && s.kind === 'buff' && s.level <= level).map((s) => ({ gives: s.gives, times: R.rankUp(D, h.ranks[s.id]) }))
  out.heroes.push({ ...h, buffs, is: flat(R.heroStats(D, h, buffs)) })
}
for (let i = 0; i < 160; i++) {
  const cls = D.classes.classes[i % D.classes.classes.length].id, level = 1 + ((i * 7) % 60)
  const ask = { level, cls, slot: i % 3 ? undefined : slots[i % 8], rarity: i % 5 ? undefined : 'epic', his: i % 4 !== 0 }
  const p = R.rollPiece(D, R.luck(i * 977 + 3), ask)
  out.pieces.push({ seed: i * 977 + 3, ask, is: p, price: R.piecePrice(D, p) })
}
for (let h = 1; h <= 60; h += 3) for (let d = -16; d <= 14; d += 2) if (h + d > 0 && h + d <= 60) out.xp.push([h, h + d, R.xpFor(h, h + d, 100), R.above(h, h + d), R.through(h * 3.7, h + d)])
for (const b of D.beasts.beasts) for (const rank of b.boss ? ['boss', 'last'] : ['common', 'champion', 'rare']) { const s = R.beastStats(D, b, rank); out.beasts.push([b.id, rank, s.hp, s.hit, s.xp, s.gold, s.drop]) }
for (let seed = 1; seed <= 24; seed++) {
  const r = R.luck(seed * 31)
  let piece = { kind: 'sword', slot: 'weapon', level: 5, rarity: 'fine', plus: 0, warm: 0, gives: {} }
  const tries = []
  for (let i = 0; i < 16; i++) { const f = R.forge(D, r, piece, seed % 3 === 0 && piece.plus >= 3); piece = f.piece; tries.push([f.ok, f.chance, piece.plus, piece.warm]) }
  out.forge.push({ seed: seed * 31, bold: seed % 3 === 0, tries })
}
const line = (k, v) => `${JSON.stringify(k)}: [\n${v.map((x) => JSON.stringify(x)).join(',\n')}]`
writeFileSync(join(here, 'answers.json'), `{\n${Object.entries(out).map(([k, v]) => line(k, v)).join(',\n')}\n}\n`)
console.log(`answers.json: ${Object.entries(out).map(([k, v]) => `${v.length} ${k}`).join(', ')}`)
