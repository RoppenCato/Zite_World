// Checks the tables of the role-playing game and plays them through: how long each level takes each class, what comes in and goes out.
//
//   node genres/rpg/check.mjs              the checks, then the tables (about 20 s)
//   node genres/rpg/check.mjs --quick      one run a class instead of nine
//   node genres/rpg/check.mjs --fit        first works out the xp of every level from `minutes` in levels.json, and writes it there
//   node genres/rpg/check.mjs --to 20      only to level 20
//   node genres/rpg/check.mjs --hand 0.5   he steps aside half as often as the bot
//
// `minutes` is what a level shall take a person. The bot never looks at a flower: its time is multiplied by PERSON.
import { writeFileSync } from 'node:fs'
import { load, luck, levelRow, heroStats, beastStats, rollPiece, piecePrice, tierOf, rankUp, skillPoints, through, above, xpFor, forge, CURVE } from './rules.mjs'

const arg = (n, or) => { const i = process.argv.indexOf(`--${n}`); return i < 0 ? or : (process.argv[i + 1]?.startsWith('--') || process.argv[i + 1] === undefined ? true : process.argv[i + 1]) }
const D = load()
const CAP = Math.min(D.levels.levels.length, Number(arg('to', 60)))
export const PERSON = 1.6 // a bot reached level 5 of another game of ours in 16 minutes where a person was reckoned to need 30 (Drok)
const DT = 0.05
let HAND = Number(arg('hand', 1))

// ------------------------------------------------------------------ the tables hold together
function faults() {
  const out = []
  const bad = (t) => out.push(t)
  const ids = (list, what) => { const s = new Set(); for (const x of list) { if (s.has(x.id)) bad(`${what} ${x.id} stands twice`); s.add(x.id) } return s }
  const cls = ids(D.classes.classes, 'class'), beasts = ids(D.beasts.beasts, 'beast'), zones = ids(D.zones.zones, 'zone'), shops = ids(D.shops.shops, 'shop')
  ids(D.skills.skills, 'skill'); ids(D.items.kinds, 'kind'); ids(D.items.named, 'named piece'); ids(D.zones.quests, 'quest')
  for (const c of D.classes.classes) {
    const mine = D.skills.skills.filter((s) => s.class === c.id).sort((a, b) => a.level - b.level)
    if (mine.length !== 12) bad(`${c.id} has ${mine.length} skills, not 12`)
    for (const s of mine) if (!c.branches.includes(s.branch)) bad(`${s.id}: no branch ${s.branch}`)
    for (const b of c.branches) if (mine.filter((s) => s.branch === b).length !== 4) bad(`${c.id}: the branch ${b} is not four skills`)
    mine.forEach((s, i) => { if (i && s.level - mine[i - 1].level > 8) bad(`${c.id}: nothing new between ${mine[i - 1].level} and ${s.level}`) })
    if (!mine.some((s) => s.level <= 10 && s.targets > 2)) bad(`${c.id} has nothing against a group before level 10`)
    if (Math.abs(Object.values(c.spend).reduce((a, b) => a + b, 0) - 1) > 1e-9) bad(`${c.id}: spend is not 1`)
    if (!D.classes.weapons[c.weapon]) bad(`${c.id}: no weapon ${c.weapon}`)
  }
  for (const s of D.skills.skills) if (!D.skills.kinds[s.kind]) bad(`${s.id}: no kind ${s.kind}`)
  for (const b of D.beasts.beasts) {
    const z = D.zones.zones.find((q) => q.id === b.zone)
    if (!z) bad(`${b.id}: no zone ${b.zone}`)
    else if (b.level < z.levels[0] || b.level > z.levels[1] + 1) bad(`${b.id} (${b.level}) does not suit ${z.id} (${z.levels})`)
    if (!D.beasts.ways[b.way]) bad(`${b.id}: no way ${b.way}`)
  }
  for (let l = 1; l <= 60; l++) if (D.beasts.beasts.filter((b) => !b.boss && b.level >= l - 4 && b.level <= l + 2).length < 2) bad(`level ${l}: fewer than two kinds to hunt`)
  const seen = new Set([D.zones.zones[0].id]), go = [D.zones.zones[0]]
  while (go.length) for (const n of go.pop().road) { const z = D.zones.zones.find((q) => q.id === n); if (!z) bad(`a road to ${n}, which is not there`); else if (!seen.has(n)) { seen.add(n); go.push(z) } }
  for (const z of D.zones.zones) {
    if (!seen.has(z.id)) bad(`no road leads to ${z.id}`)
    for (const n of z.road) if (!D.zones.zones.find((q) => q.id === n)?.road.includes(z.id)) bad(`the road ${z.id} to ${n} goes one way only`)
    for (const s of z.shops ?? []) if (!shops.has(s)) bad(`${z.id}: no shop ${s}`)
    if (z.kind !== 'town' && D.beasts.beasts.filter((b) => b.zone === z.id && b.boss).length !== 1) bad(`${z.id} has no boss, or two`)
  }
  for (const q of D.zones.quests) if (!beasts.has(q.of) || !zones.has(q.zone)) bad(`${q.id} asks for what is not there`)
  for (const n of D.items.named) if (!beasts.has(n.from) || !D.items.slots.includes(n.slot)) bad(`${n.id}: from ${n.from}, slot ${n.slot}`)
  for (const k of D.items.kinds) { if (!D.items.slots.includes(k.slot)) bad(`${k.id}: no slot ${k.slot}`); for (const c of k.class ?? []) if (!cls.has(c)) bad(`${k.id}: no class ${c}`) }
  for (const c of cls) for (const s of D.items.slots) if (!D.items.kinds.some((k) => k.slot === s && (!k.class || k.class.includes(c)))) bad(`${c} has nothing for ${s}`)
  const F = D.items.forge
  if (F.chance.length !== F.plus || F.stones.length !== F.plus || F.price_kills.length !== F.plus) bad('the forge: a row is too short')
  if (Object.values(D.items.rarities).reduce((s, r) => s + r.weight, 0) !== 100) bad('the rarities are not 100 together')
  for (const L of D.levels.levels) { const w = levelRow(L.level); for (const k in w) if (L[k] !== w[k]) { bad(`levels.json, ${L.level}: ${k} is ${L[k]}, the curve says ${w[k]} (run --fit)`); break } }
  D.levels.levels.forEach((L, i, a) => { if (i > 1 && i < 59 && L.xp <= a[i - 1].xp) bad(`level ${L.level} asks for less than the one before`) })
  return out
}

// ------------------------------------------------------------------ one fight
/** Plays a hero against a pack. Changes h.hp, h.mana, h.flasks, h.buffs; returns { t, won }. */
function fight(h, pack, r, clock) {
  let S = heroStats(D, h, h.buffs)
  const far = S.W.reach > 6
  const foes = pack.map((b, i) => ({ ...b, left: b.hp, max: b.hp, at: (far ? 13 : 4) + i * 1.3, next: 0.4 + r() * 1.2, dazed: 0, burn: [], called: 0 }))
  const boss = foes[0].rank === 'boss' || foes[0].rank === 'last'
  let t = 0, busy = 0, lands = null, flask = 0, drink = 0, manaDrink = 0, call = h.call, turn = 0
  const base = 1.0
  const deal = (f, dmg) => {
    const d = above(h.level, f.level)
    const crit = r() < S.crit ? 1.8 : 1
    const x = dmg * crit * (0.92 + 0.16 * r()) * (1 - 0.04 * d)
    f.left -= x
    h.hp = Math.min(S.hp, h.hp + Math.min(x * S.sum.leech, S.hp * 0.02))
  }
  while (t < 900) {
    t += DT
    // the hero
    const alive = foes.filter((f) => f.left > 0)
    if (!alive.length) break
    if (h.hp <= 0) return { t, won: false }
    h.mana = Math.min(S.mana, h.mana + DT * (S.mana * 0.010 + 0.6) * (1 + S.sum.mana_back) * 1.0)
    h.hp = Math.min(S.hp, h.hp + DT * S.hp * (S.sum.regen + (h.helper?.heals ?? 0)))
    if (drink > 0) { h.hp = Math.min(S.hp, h.hp + (S.hp * D.items.potions.health.heals * DT) / 3); drink -= DT }
    if (manaDrink > 0) { h.mana = Math.min(S.mana, h.mana + (S.mana * D.items.potions.mana.fills * DT) / 3); manaDrink -= DT }
    flask -= DT
    if (flask <= 0 && h.hp < S.hp * 0.42 && h.flasks.health > 0) { h.flasks.health--; h.drunk.health++; drink = 3; flask = D.items.potions.health.wait }
    else if (flask <= 0 && h.mana < S.mana * 0.15 && h.flasks.mana > 0) { h.flasks.mana--; h.drunk.mana++; manaDrink = 3; flask = D.items.potions.mana.wait }
    if (lands) { lands.in -= DT; if (lands.in <= 0) { const L = lands; lands = null; for (const f of L.who) if (f.left > 0) { deal(f, S.attack * L.power); if (L.stun && !boss) f.dazed = L.stun; if (L.secs) f.burn.push({ left: L.secs, dps: S.attack * L.power }) } } }
    busy -= DT
    if (busy <= 0) {
      const near = alive.filter((f) => f.at <= (far ? 22 : 2.9)).sort((a, b) => a.at - b.at)
      if (!near.length) for (const f of alive) f.at = Math.max(0.5, f.at - 5.5 * DT) // nobody within reach: he runs to them
      if (near.length) {
        const sum = (power, n) => near.slice(0, n).reduce((s, f) => s + Math.min(power * S.attack, f.left * 1.05), 0)
        let best = { v: sum(base, S.W.targets), power: base, n: S.W.targets, s: null }
        for (const s of h.active) {
          if (h.wait[s.id] > clock + t || h.mana < s.mana) continue
          const up = rankUp(D, h.ranks[s.id])
          if (s.kind === 'heal') { if (h.hp < S.hp * 0.55) { best = { v: 1e9, s, heal: s.share * up }; break } continue }
          if (s.kind === 'buff') { if (!h.buffs.some((b) => b.id === s.id) && (s.secs > 60 || alive.length > 2 || boss)) { best = { v: 1e9, s, buff: up }; break } continue }
          if (s.kind === 'call') { if (!(call?.id === s.id && call.until > clock + t) && !(call && call.power > s.power)) { best = { v: 1e9, s, call: up }; break } continue }
          const p = s.power * up * (s.kind === 'dot' ? s.secs : 1)
          const v = sum(p, s.targets) * (h.mana > S.mana * 0.3 || boss ? 1 : 0.75) - s.mana * S.attack * 0.02
          if (v > best.v * 1.12) best = { v, power: s.power * up, n: s.targets, s }
        }
        const s = best.s
        busy = (s && best.v === 1e9 ? 0.5 : S.W.swing) / S.haste
        if (s) {
          h.mana -= s.mana
          h.wait[s.id] = clock + t + (s.wait ?? 0)
          h.used[s.id] = (h.used[s.id] ?? 0) + 1
          if (best.heal) h.hp = Math.min(S.hp, h.hp + S.hp * best.heal)
          if (best.call) { call = h.call = { id: s.id, power: s.power * best.call * (1 + S.sum.call), until: clock + t + s.secs } }
          if (s.gives && s.kind !== 'passive') { h.buffs = h.buffs.filter((b) => b.id !== s.id).concat({ id: s.id, gives: s.gives, times: rankUp(D, h.ranks[s.id]), until: clock + t + s.secs }); S = heroStats(D, h, h.buffs) }
        }
        if (best.power) lands = { in: S.W.lands / S.haste, who: near.slice(0, best.n), power: best.power, stun: s?.stun, secs: s?.kind === 'dot' ? s.secs : 0 }
      }
    }
    if (call && call.until > clock + t) alive[0].left -= S.attack * call.power * DT
    if (h.helper) alive[alive.length - 1].left -= S.attack * h.helper.deals * DT
    if (h.buffs.some((b) => b.until < clock + t)) { h.buffs = h.buffs.filter((b) => b.until >= clock + t); S = heroStats(D, h, h.buffs) }
    // the beasts: two at a time at most, half a second between two blows
    turn -= DT
    let striking = 0
    for (const f of alive) {
      if (f.left <= 0) continue
      for (const b of f.burn) if (b.left > 0) { f.left -= b.dps * DT; b.left -= DT }
      if (f.dazed > 0) { f.dazed -= DT; continue }
      if (f.at > f.way.reach) { f.at -= f.way.run * DT; continue }
      if (striking >= 2) continue
      striking++
      f.next -= DT
      if (f.next <= 0 && turn <= 0) {
        f.next = f.way.every * (0.85 + 0.3 * r())
        turn = 0.5
        if (r() < (h.helper?.bears ?? 0)) continue
        if (r() < (S.dodge + (f.way.told > 0.7 ? 0.12 : 0)) * HAND) continue
        h.hp -= f.hit * through(S.armour, f.level) * (1 + 0.04 * above(h.level, f.level)) * (0.9 + 0.2 * r())
      }
      if (f.way === D.beasts.ways.caller && f.called < 3 && f.left < f.max * (0.75 - 0.25 * f.called)) {
        f.called++
        for (let k = 0; k < 2; k++) foes.push({ ...f, rank: 'common', way: D.beasts.ways.quick, left: f.max / 60, max: f.max / 60, hit: f.hit / 3, at: 8, next: 1, burn: [], dazed: 0, called: 9 })
      }
    }
  }
  return { t, won: t < 900 }
}

// ------------------------------------------------------------------ a whole life
function play(cls, lead, seed, need, cap = CAP, helper = null) {
  const r = luck(seed * 7919 + cls.length * 31 + lead)
  const C = D.classes.classes.find((c) => c.id === cls)
  const order = [C.branches[lead], ...C.branches.filter((_, i) => i !== lead)]
  const h = { cls, level: 1, xp: 0, gold: 30, gear: {}, ranks: {}, active: [], buffs: [], wait: {}, used: {}, flasks: { health: 6, mana: 3 }, drunk: { health: 0, mana: 0 }, call: null, hp: 1, mana: 1, stones: 0, helper }
  h.gear.weapon = { ...rollPiece(D, r, { level: 1, cls, rarity: 'common', slot: 'weapon' }) }
  const skills = D.skills.skills.filter((s) => s.class === cls)
  let clock = 0, dry = 0, lastNew = 0, town = 0, noPiece = 0, wish = 0
  const book = {}
  const beaten = new Set(), quests = new Map(), later = [], tried = {}
  const rows = Array.from({ length: cap + 1 }, () => ({ t: 0, kills: 0, falls: 0, flasks: 0, worn: 0, dry: 0, in: { beasts: 0, sold: 0, quests: 0 }, out: { flasks: 0, pieces: 0, forge: 0, wishes: 0, wage: 0 } }))
  const bosses = []
  const row = () => rows[h.level]
  const news = () => { dry = Math.max(row().dry, clock - lastNew); row().dry = dry; lastNew = clock }
  const learn = () => {
    // the leading branch first, always one point into what is new, the big blow of the row before the rest
    let left = skillPoints(D, h.level) - Object.values(h.ranks).reduce((a, b) => a + b, 0)
    const open = skills.filter((s) => s.level <= h.level)
    while (left > 0) {
      const fresh = open.find((s) => !h.ranks[s.id])
      const pick = fresh ?? open.filter((s) => h.ranks[s.id] < D.skills.ranks).sort((a, b) => order.indexOf(a.branch) - order.indexOf(b.branch) || b.level - a.level)[0]
      if (!pick) break
      h.ranks[pick.id] = (h.ranks[pick.id] ?? 0) + 1
      left--
    }
    h.active = skills.filter((s) => h.ranks[s.id] && s.kind !== 'passive')
  }
  const power = () => { const s = heroStats(D, h); return s.attack * (1 + s.crit * 0.8) * s.haste * (1 + s.sum.leech * 4) * Math.sqrt(s.hp / through(s.armour, h.level)) * (1 + s.sum.gold * 0.1 + s.sum.mana * 0.08) }
  const tryOn = (p) => {
    if (p.level > h.level) { later.push(p); return true }
    const old = h.gear[p.slot], before = power()
    h.gear[p.slot] = p
    if (power() > before * 1.004) { row().worn++; news(); if (old && old.level > 0) sell(old); return true }
    h.gear[p.slot] = old
    return false
  }
  const pay = (what, n) => { if (h.gold < n) return false; h.gold -= n; row().out[what] += n; return true }
  const sell = (p) => { const n = piecePrice(D, p) * D.shops.buy; h.gold += n; row().in.sold += n }
  const full = () => { const s = heroStats(D, h, h.buffs); h.hp = s.hp; h.mana = s.mana }
  const gain = (xp) => {
    h.xp += xp
    while (h.level < cap && h.xp >= need[h.level]) {
      h.xp -= need[h.level]
      news(); h.level++; learn(); full()
      for (const p of later.splice(0)) if (!tryOn(p)) sell(p)
      if (D.items.tiers.some((q) => q.level === h.level)) town = 1e9
    }
  }
  const found = (b, n = 1) => {
    noPiece++
    const I = D.items.drops
    const sure = b.rank === 'boss' || b.rank === 'last' || noPiece >= I.none_in_a_row
    if (r() < I.stone * Math.min(20, b.drop)) h.stones++
    if (r() < I.potion) h.flasks.health++
    if (!sure && r() > I.piece * b.drop) return
    noPiece = 0
    for (let k = 0; k < n; k++) {
      const his = k === 0 && n > 1 ? true : r() < I.for_his_class
      const p = rollPiece(D, r, { cls, his, level: Math.max(1, b.level - I.level_below + r() * (I.level_below + I.level_above)), rarity: b.rank !== 'common' ? (r() < 0.25 ? 'epic' : 'rare') : undefined })
      const K = D.items.kinds.find((q) => q.id === p.kind)
      if ((K.class && !K.class.includes(cls)) || !tryOn(p)) sell(p)
    }
  }
  const shop = () => {
    town = 0
    clock += 55
    const g = CURVE.gold(h.level)
    const P = D.items.potions
    const want = { health: Math.min(24, 8 + Math.round(h.level / 4)), mana: Math.min(16, 4 + Math.round(h.level / 5)) }
    const belt = (part) => { for (const k of ['health', 'mana']) while (h.flasks[k] < want[k] * part && pay('flasks', P[k].price_kills * g)) h.flasks[k]++ }
    belt(0.4)
    const T = tierOf(D, h.level)
    for (const slot of ['weapon', 'body', 'off', 'head', 'hands', 'feet', 'ring', 'amulet']) {
      const old = h.gear[slot]
      if (old && T.level - old.level < 5) continue
      if (old && T.level - old.level < 10 && ['ring', 'amulet', 'hands', 'feet'].includes(slot)) continue
      const p = rollPiece(D, r, { level: T.level, cls, slot, rarity: r() < D.shops.stall.fine ? 'fine' : 'common' })
      const price = piecePrice(D, p)
      if (h.gold > price * 1.15) { const had = h.gold; h.gold -= price; if (tryOn(p)) row().out.pieces += price; else h.gold = had }
    }
    belt(1)
    const W = D.shops.wishes[wish]
    if (W && h.level >= W.level && h.gold > W.price_kills * g * 1.1 && pay('wishes', W.price_kills * g)) { wish++; news() }
    const save = W && h.level >= W.level - 4 ? 0.8 : 0.45 // what he keeps back for the next great wish
    // the market: a rare piece for the weakest place, when he can pay it without a sigh
    const old = D.items.slots.map((q) => h.gear[q]).filter(Boolean).filter((q) => T.level - q.level >= 5 || ['common', 'fine'].includes(q.rarity)).sort((a, b) => a.level - b.level)[0]
    if (old) {
      const p = rollPiece(D, r, { level: T.level, cls, slot: old.slot, rarity: 'rare' })
      const price = piecePrice(D, p) * (1 + D.shops.market.moves * (r() * 2 - 1))
      if (h.gold * (1 - save) > price * 1.5) { h.gold -= price; if (tryOn(p)) row().out.pieces += price; else h.gold += price }
    }
    let purse = h.gold * (1 - save)
    for (const slot of ['weapon', 'body', 'off', 'head']) for (let k = 0; k < 6; k++) {
      const p = h.gear[slot], F = D.items.forge
      if (!p || p.plus >= F.plus || p.level < T.level - 5) break
      const cost = F.price_kills[p.plus] * CURVE.gold(p.level)
      if (h.stones < F.stones[p.plus] || purse < cost) break
      h.stones -= F.stones[p.plus]; purse -= cost; pay('forge', cost)
      const got = forge(D, r, p)
      h.gear[slot] = got.piece
      if (got.ok) news()
    }
  }
  learn(); full()
  let guard = 0
  while (h.level < cap && guard++ < 60000) {
    // a boss of his level, once, when he is whole
    const boss = D.beasts.beasts.find((b) => b.boss && b.level <= h.level && !beaten.has(b.id) && (tried[b.id] ?? 0) < h.level)
    let pack
    if (boss) { tried[boss.id] = h.level; clock += 40; full(); pack = [beastStats(D, boss, boss.id === 'one_below' ? 'last' : 'boss')] } else {
      const kinds = D.beasts.beasts.filter((b) => !b.boss && b.level <= h.level + 1 && b.level >= h.level - 5)
      const open = (b) => { const q = D.zones.quests.find((x) => x.of === b.id); return q && !quests.get(q.id)?.done ? 2.5 : 1 }
      const w = kinds.map((b) => open(b) / (1 + Math.abs(b.level - h.level + 0.5)))
      let x = r() * w.reduce((a, b) => a + b, 0)
      const kind = kinds[w.findIndex((v) => (x -= v) < 0)] ?? kinds[0]
      const z = D.zones.zones.find((q) => q.id === kind.zone)
      const n = z.herd[0] + Math.floor(r() * (z.herd[1] - z.herd[0] + 1))
      const champ = r() < D.beasts.ranks.champion.chance * n
      pack = Array.from({ length: n }, (_, i) => beastStats(D, kind, i === 0 && champ ? 'champion' : 'common'))
      clock += D.zones.rules.camp_apart / 6.0 + n * 0.5
    }
    row().from ??= clock
    const start = clock, lv = h.level
    const f = fight(h, pack, r, clock)
    clock += f.t
    if (boss) bosses.push({ id: boss.id, level: h.level, t: f.t, won: f.won })
    if (!f.won) {
      if (!boss) row().falls++
      clock += 35; h.gold *= 0.95; full(); h.buffs = []; h.call = null
    } else {
      const S = heroStats(D, h, h.buffs)
      for (const b of pack) {
        row().kills++
        const g = b.gold * (0.7 + 0.6 * r()) * (1 + S.sum.gold)
        h.gold += g; row().in.beasts += g
        if (h.helper) { const w = g * h.helper.wage; h.gold -= w; row().out.wage += w }
        found(b, boss ? 2 : 1)
        const q = D.zones.quests.find((x) => x.of === b.row.id)
        if (q && !quests.get(q.id)?.done) {
          const s = quests.get(q.id) ?? { n: 0 }
          s.n++
          quests.set(q.id, s)
          if (s.n >= q.count) {
            s.done = true
            const pay = q.gold_kills * CURVE.gold(q.level)
            h.gold += pay; row().in.quests += pay; news()
            if (q.kind === 'bring') h.stones += 3
            const p = q.kind === 'fell' ? rollPiece(D, r, { level: q.level, cls, rarity: 'fine' }) : q.kind === 'boss' ? { ...rollPiece(D, r, { level: q.level, cls, rarity: 'rare' }), rarity: 'named' } : null
            if (p && !tryOn(p)) sell(p)
            gain(need[Math.min(q.level, cap)] * q.share)
          }
        }
        book[b.row.id] = (book[b.row.id] ?? 0) + 1
        if (b.rank !== 'common' || D.beasts.book.steps.includes(book[b.row.id])) news()
        gain(xpFor(h.level, b.level, b.xp))
      }
      if (boss) beaten.add(boss.id)
      const S2 = heroStats(D, h, h.buffs)
      const rest = Math.max(0, (0.55 - h.hp / S2.hp) / 0.05, (0.35 - h.mana / S2.mana) / 0.05) // sits down until it is worth going on
      clock += rest
      h.hp = Math.min(S2.hp, h.hp + S2.hp * (0.03 * 5 + 0.05 * rest)); h.mana = Math.min(S2.mana, h.mana + S2.mana * (0.02 * 5 + 0.05 * rest))
    }
    town += clock - start
    if (town > 900 || (h.flasks.health < 2 && h.gold > 8 * D.items.potions.health.price_kills * CURVE.gold(h.level))) shop()
    rows[lv].t += clock - start + (pack.length > 1 ? D.zones.rules.camp_apart / 6 + pack.length * 0.5 : 40)
  }
  if (cap === 60) { // the last one, with what he has at the end
    const b = D.beasts.beasts.find((x) => x.id === 'one_below')
    full()
    const f = fight(h, [beastStats(D, b, 'last')], r, clock)
    bosses.push({ id: b.id, level: h.level, t: f.t, won: f.won })
  }
  return { rows, bosses, h, beaten, quests }
}

// ------------------------------------------------------------------ many lives, and what they say
const NAMES = D.classes.classes.map((c) => c.id)
const mean = (a) => a.reduce((x, y) => x + y, 0) / Math.max(1, a.length)
const LEADS = arg('quick') ? [0] : [0, 1, 2]
const SEEDS = arg('quick') ? [1] : [1, 2, 3]

function many(need, seeds = SEEDS, leads = LEADS) {
  const all = {}
  for (const c of NAMES) { all[c] = []; for (const l of leads) for (const s of seeds) all[c].push({ lead: l, ...play(c, l, s, need) }) }
  return all
}
const minutes = (runs, l) => (mean(runs.map((q) => q.rows[l].t)) / 60) * PERSON

if (arg('fit')) {
  // xp of a level = kills it shall take x xp of a beast; the kills come from the minutes wished and the pace the bots show
  const want = D.levels.levels.map((L) => L.minutes)
  let kills = want.map((m) => m * 4)
  const table = () => { const n = [0]; kills.forEach((k, i) => n.push(Math.round((k * CURVE.xp(i + 1)) / 5) * 5)); return n }
  for (let turn = 0; turn < 10; turn++) {
    const all = many(table(), [turn + 1], arg('quick') ? [0] : [0, 1, 2])
    const took = want.map((_, i) => (i + 1 < want.length ? mean(NAMES.map((c) => minutes(all[c], i + 1))) : 0))
    const round = (list, i) => { let q = 0; for (let k = Math.max(0, i - 2); k <= Math.min(want.length - 2, i + 2); k++) q += list[k] / (1 + Math.abs(k - i)); return q } // a quest may carry him over a level: look at five together
    const raw = kills.map((k, i) => k * Math.min(1.8, Math.max(0.5, round(want, i) / round(took, i))))
    kills = raw.map((_, i) => { // a smooth line through what was found
      let q = 0, w = 0
      for (let k = -2; k <= 2; k++) if (raw[i + k] !== undefined) { const g = 1 / (1 + k * k); q += raw[i + k] * g; w += g }
      return q / w
    })
    for (let i = 1; i < kills.length; i++) kills[i] = Math.max(kills[i], kills[i - 1] * 0.95)
    kills[0] = raw[0]
    if (arg('say')) console.log('turn', turn, [1, 2, 3, 5, 10, 20, 40].map((l) => `${l}: ${kills[l - 1].toFixed(0)} k ${mean(NAMES.map((c) => minutes(all[c], l))).toFixed(1)}/${want[l - 1]}`).join('  '))
  }
  const n = table()
  const opens = (l) => [...D.beasts.beasts.filter((b) => b.level === l && b.boss).map((b) => `boss: ${b.name}`), ...D.zones.zones.filter((z) => z.levels[0] === l).map((z) => z.name), ...(D.items.tiers.some((t) => t.level === l) && l > 1 ? [`${tierOf(D, l).name} pieces`] : []), ...(D.skills.skills.some((s) => s.level === l) ? ['a new skill'] : []), ...D.classes.deeds.filter((d) => d.level === l).map((d) => d.name), ...D.shops.wishes.filter((w) => w.level === l).map((w) => w.name.split(':')[0])]
  const head = JSON.stringify({ about: D.levels.about, cap: 60 }, null, 2).slice(0, -2)
  D.levels.levels = D.levels.levels.map((L) => ({ level: L.level, minutes: L.minutes, xp: n[L.level], ...levelRow(L.level), opens: opens(L.level) }))
  writeFileSync(new URL('./levels.json', import.meta.url), head + ',\n  "levels": [\n' + D.levels.levels.map((x) => '    ' + JSON.stringify(x)).join(',\n') + '\n  ]\n}\n')
  console.log('levels.json written\n')
}

const wrong = faults()
if (wrong.length) { console.log(wrong.map((f) => 'WRONG  ' + f).join('\n')); process.exitCode = 1 } else console.log('The tables hold together.')

const need = [0, ...D.levels.levels.map((L) => L.xp)]
const all = many(need)
const pad = (x, n) => String(x).padStart(n)
const marks = [1, 2, 3, 5, 8, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 59].filter((l) => l < CAP)
console.log(`\nMinutes a level takes a person (the bot's time x ${PERSON})`)
console.log(pad('level', 6) + pad('wished', 8) + NAMES.map((n) => pad(n, 9)).join('') + pad('kills', 8) + pad('xp', 9))
for (const l of marks) console.log(pad(l, 6) + pad(D.levels.levels[l - 1].minutes, 8) + NAMES.map((n) => pad(minutes(all[n], l).toFixed(1), 9)).join('') + pad(Math.round(mean(NAMES.map((n) => mean(all[n].map((q) => q.rows[l].kills))))), 8) + pad(need[l], 9))
const until = (runs, l) => { let s = 0; for (let k = 1; k < l; k++) s += minutes(runs, k); return s / 60 }
console.log('\nHours to reach a level')
for (const l of [5, 10, 20, 30, 40, 50, 60].filter((x) => x <= CAP)) console.log(pad(l, 6) + pad('', 8) + NAMES.map((n) => pad(until(all[n], l).toFixed(1), 9)).join(''))
console.log('\nBy the branch he leads with: hours to the end, falls a run')
for (const n of NAMES) console.log(pad(n, 9) + '  ' + LEADS.map((l) => { const q = all[n].filter((x) => x.lead === l); return `${D.classes.classes.find((c) => c.id === n).branches[l]} ${until(q, CAP).toFixed(1)} h, ${mean(q.map((x) => x.rows.reduce((s, w) => s + w.falls, 0))).toFixed(1)}` }).join('   '))

console.log('\nMoney, all classes, told in kills of the level (what one ordinary beast gives)')
console.log(pad('levels', 8) + ['beasts', 'sold', 'quests', '| flasks', 'pieces', 'forge', 'wishes', '| left', 'spent %'].map((x) => pad(x, 9)).join(''))
for (let a = 1; a < CAP; a += 10) {
  const s = { beasts: 0, sold: 0, quests: 0, flasks: 0, pieces: 0, forge: 0, wishes: 0 }
  let n = 0
  for (const c of NAMES) for (const q of all[c]) { n++; for (let l = a; l < Math.min(a + 10, CAP); l++) { const g = CURVE.gold(l); for (const k in q.rows[l].in) s[k] += q.rows[l].in[k] / g; for (const k of ['flasks', 'pieces', 'forge', 'wishes']) s[k] += q.rows[l].out[k] / g } }
  const inn = s.beasts + s.sold + s.quests, out = s.flasks + s.pieces + s.forge + s.wishes
  console.log(pad(`${a}-${Math.min(a + 9, CAP - 1)}`, 8) + [s.beasts, s.sold, s.quests, s.flasks, s.pieces, s.forge, s.wishes, inn - out].map((x) => pad(Math.round(x / n), 9)).join('') + pad(Math.round((out / inn) * 100), 9))
}
console.log('\nBosses at the first level they may be met: won at the first try, seconds, all classes')
for (const b of D.beasts.beasts.filter((x) => x.boss && (x.level < CAP || CAP === 60))) {
  const tries = NAMES.flatMap((n) => all[n].map((q) => q.bosses.find((x) => x.id === b.id))).filter(Boolean)
  const least = NAMES.map((n) => [n, mean(all[n].map((q) => (q.bosses.find((x) => x.id === b.id)?.won ? 100 : 0)))]).sort((x, y) => x[1] - y[1])[0]
  console.log(pad(b.level, 4) + '  ' + b.name.padEnd(24) + pad(Math.round(mean(tries.map((x) => (x.won ? 100 : 0)))), 4) + ' %' + pad(Math.round(mean(tries.filter((x) => x.won).map((x) => x.t))), 6) + ' s' + `   hardest for the ${least[0]} (${Math.round(least[1])} %)`)
}
console.log('\nThe longest while with nothing new (a level, a piece worn, a quest, a boss, a champion, a plus, a page of the book), minutes for a person, middle run / worst run')
for (let a = 1; a < CAP; a += 10) { const x = NAMES.flatMap((n) => all[n].map((q) => (Math.max(...q.rows.slice(a, a + 10).map((w) => w.dry)) / 60) * PERSON)).sort((p, q) => p - q); console.log(pad(`${a}-${Math.min(a + 9, CAP - 1)}`, 8) + pad(x[Math.floor(x.length / 2)].toFixed(1), 8) + ' / ' + x.at(-1).toFixed(1)) }
const worn = NAMES.map((n) => mean(all[n].map((q) => q.rows.reduce((s, w) => s + w.worn, 0))))
console.log(`\nPieces put on in a whole life: ${worn.map((w, i) => `${NAMES[i]} ${Math.round(w)}`).join(', ')}`)
const per = (n, f) => (mean(all[n].map(f)) / until(all[n], CAP)).toFixed(1)
console.log(`Health flasks an hour: ${NAMES.map((n) => `${n} ${per(n, (q) => q.h.drunk.health)}`).join(', ')}`)
console.log(`Mana flasks an hour: ${NAMES.map((n) => `${n} ${per(n, (q) => q.h.drunk.mana)}`).join(', ')}`)
console.log(`Falls in ten hours: ${NAMES.map((n) => `${n} ${(per(n, (q) => q.rows.reduce((s, w) => s + w.falls, 0)) * 10).toFixed(0)}`).join(', ')}`)
if (HAND === 1) {
  HAND = 0.4
  const poor = NAMES.map((n) => { const q = play(n, 0, 9, need); return [q.rows.reduce((s, w) => s + w.falls, 0) / until([q], CAP) * 10, until([q], CAP), q.h.drunk.health / until([q], CAP)] })
  HAND = 1
  console.log(`A clumsy hand (steps aside 0.4 times as often): falls in ten hours ${NAMES.map((n, i) => `${n} ${poor[i][0].toFixed(0)}`).join(', ')}; health flasks an hour ${poor.map((q) => q[2].toFixed(0)).join(', ')}; ${mean(poor.map((q) => q[1])).toFixed(0)} h to the end`)
}
if (!arg('quick') && CAP > 25) {
  const alone = mean(NAMES.map((n) => until([play(n, 0, 5, need)], CAP)))
  for (const p of D.helpers.hired) console.log(`With ${p.name} from the first day: ${(mean(NAMES.map((n) => until([play(n, 0, 5, need, CAP, p)], CAP))) / alone * 100).toFixed(0)} % of the time alone`)
}
