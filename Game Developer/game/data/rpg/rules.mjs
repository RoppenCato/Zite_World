// The numbers of the old-school role-playing game as pure functions: no screen, no clock, no luck of their own.
// check.mjs plays with them; a game in another language copies them (they are short on purpose) and reads the same json files.
import { readFileSync } from 'node:fs'

const read = (name) => JSON.parse(readFileSync(new URL(`./${name}.json`, import.meta.url), 'utf8'))
export const load = () => Object.fromEntries(['levels', 'classes', 'skills', 'beasts', 'items', 'shops', 'zones', 'helpers'].map((n) => [n, read(n)]))

/** The same seed gives the same luck. */
export function luck(seed) {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

// ---- the curves: everything that grows, grows here
export const CURVE = {
  weapon: (l) => 8 * 1.055 ** (l - 1), // attack of a plain weapon of level l
  armour: (l) => 10 * 1.045 ** (l - 1), // a whole plain suit
  xp: (l) => 10 * 1.06 ** (l - 1), // one ordinary beast
  gold: (l) => 4 * 1.055 ** (l - 1),
  blows: (l) => 3 + 12 * ((l - 1) / 59) ** 0.9, // plain blows a hero of the level needs for an ordinary beast
  hit: 0.19 // a beast's blow, before armour, as a share of a hero's health
}
/** The hero everything is measured against: points spent as a class suggests, plain gear of his own level. */
export const parAttack = (l) => CURVE.weapon(l) * (1 + 0.005 * (16 + 2.5 * (l - 1)))
export const parHealth = (l) => (115 + 26 * (l - 1)) * (1 + 0.005 * (11 + 1.5 * (l - 1)))

/** A row of levels.json, all but its xp, which check.mjs --fit works out from the minutes. */
export function levelRow(l) {
  return { level: l, beast_hp: Math.round(parAttack(l) * CURVE.blows(l)), beast_hit: +(parHealth(l) * CURVE.hit).toFixed(1), beast_xp: Math.round(CURVE.xp(l)), gold_kill: +CURVE.gold(l).toFixed(1), weapon: +CURVE.weapon(l).toFixed(1), armour: +CURVE.armour(l).toFixed(1) }
}

export const tierOf = (D, level) => D.items.tiers.findLast((t) => t.level <= level)
export const rankUp = (D, rank) => (rank > 0 ? 1 + D.skills.up * (rank - 1) : 0)
export const skillPoints = (D, l) => (l - 1) * D.classes.points.skill_per_level + 1 + Math.floor(l / D.classes.points.skill_extra_every)

/** A piece rolled: { kind, slot, level, rarity, plus, gives: { attack: 0.04, ... } }. */
export function rollPiece(D, r, { level, cls, rarity, slot, his = true }) {
  const fits = D.items.kinds.filter((k) => (!slot || k.slot === slot) && (!his || !k.class || k.class.includes(cls)))
  const kind = fits[Math.floor(r() * fits.length)]
  const R = D.items.rarities
  if (!rarity) {
    let x = r() * Object.values(R).reduce((s, q) => s + q.weight, 0)
    rarity = Object.keys(R).find((k) => (x -= R[k].weight) < 0)
  }
  const gives = {}
  const can = D.items.affixes.filter((a) => a.on.includes(kind.slot))
  for (let i = 0; i < R[rarity].affixes && can.length; i++) {
    const a = can.splice(Math.floor(r() * can.length), 1)[0]
    gives[a.gives] = (gives[a.gives] ?? 0) + a.base + a.range * r()
  }
  return { kind: kind.id, slot: kind.slot, level: tierOf(D, level).level, rarity, plus: 0, warm: 0, gives }
}

export function piecePrice(D, p) {
  return D.shops.piece_price_kills[p.slot] * CURVE.gold(p.level) * D.items.rarities[p.rarity].price
}

/** Everything the hero is, from his class, level, points, skills and gear. `buffs`: the gives of what is on him now. */
export function heroStats(D, h, buffs = []) {
  const C = D.classes.classes.find((c) => c.id === h.cls)
  const W = D.classes.weapons[C.weapon]
  const spent = (h.level - 1) * D.classes.points.stat_per_level
  const stat = Object.fromEntries(Object.entries(C.start).map(([k, v]) => [k, v + spent * (C.spend[k] ?? 0)]))
  const sum = { attack: 0, crit: 0, armour: 0, hp: 0, mana: 0, haste: 0, leech: 0, gold: 0, dodge: 0, regen: 0, mana_back: 0, call: 0 }
  let weapon = CURVE.weapon(1) * 0.9
  let armour = 0
  const add = (g, times = 1) => { for (const k in g) sum[k] += g[k] * times }
  for (const slot in h.gear) {
    const p = h.gear[slot]
    if (!p) continue
    const K = D.items.kinds.find((k) => k.id === p.kind)
    const worth = D.items.rarities[p.rarity].stat * (1 + D.items.forge.adds * p.plus)
    if (slot === 'weapon') weapon = CURVE.weapon(p.level) * worth
    if (K.armour) armour += CURVE.armour(p.level) * K.armour * worth
    if (K.attack) sum.attack += K.attack
    if (K.mana) sum.mana += K.mana
    add(p.gives)
    if (p.gem) add(p.gem)
  }
  for (const s of D.skills.skills) if (s.kind === 'passive' && s.class === h.cls && h.ranks[s.id]) add(s.gives, rankUp(D, h.ranks[s.id]))
  for (const b of buffs) add(b.gives, b.times)
  return {
    C, W, stat, sum,
    attack: weapon * W.damage * (1 + 0.005 * stat[C.main]) * (1 + sum.attack),
    crit: Math.min(0.6, 0.05 + 0.0005 * stat.grace + sum.crit),
    armour: armour * (1 + 0.002 * stat.vigour) * (1 + sum.armour),
    hp: (C.hp + C.hp_level * (h.level - 1)) * (1 + 0.005 * stat.vigour) * (1 + sum.hp),
    mana: (C.mana + C.mana_level * (h.level - 1)) * (1 + 0.005 * stat.mind) * (1 + sum.mana),
    haste: 1 + sum.haste,
    dodge: Math.min(0.8, C.dodge + sum.dodge)
  }
}

/** The share of a blow that comes through armour, struck by a beast of level l. */
export const through = (armour, l) => 1 / (1 + armour / (1.5 * CURVE.armour(l)))

/** Harder above him, never a wall: a level above costs 4 % of what he deals and adds 4 % to what he takes. */
export const above = (hero, beast) => Math.max(0, Math.min(12, beast - hero))
export const xpFor = (hero, beast, xp) => {
  const d = beast - hero
  if (d >= 0) return xp * (1 + 0.05 * Math.min(5, d))
  return xp * Math.max(0.1, d >= -5 ? 1 : 1 + 0.12 * (d + 5))
}

export function beastStats(D, row, rank = 'common') {
  const L = D.levels.levels[row.level - 1]
  const way = D.beasts.ways[row.way]
  const R = D.beasts.ranks[rank]
  const soft = rank === 'boss' || rank === 'last' ? Math.sqrt : (x) => x // a heavy boss is heavier, not twice as long
  return { row, way, rank, level: row.level, hp: L.beast_hp * soft(way.hp) * R.hp, hit: L.beast_hit * soft(way.hit) * R.hit, xp: L.beast_xp * way.xp * R.xp, gold: L.gold_kill * way.gold * R.gold, drop: R.drop }
}

/** One try at the forge. Returns the piece as it is after: a miss never takes anything from it. */
export function forge(D, r, piece, bold = false) {
  const F = D.items.forge
  if (piece.plus >= F.plus) return { piece, ok: false, chance: 0 }
  const step = bold ? Math.min(2, F.plus - piece.plus) : 1
  const chance = Math.min(1, F.chance[piece.plus] * (bold ? 0.5 : 1) + piece.warm)
  const ok = r() < chance
  return { ok, chance, piece: ok ? { ...piece, plus: piece.plus + step, warm: 0 } : { ...piece, warm: piece.warm + F.warmth } }
}
