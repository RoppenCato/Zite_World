class_name RpgRules
## The numbers of the role-playing game as pure functions: genres/rpg/rules.mjs line for line, so that what the simulator there says holds here too. No screen, no clock, no luck of its own.
## tests/rpg_rules.gd holds the two side by side: change one, change the other, run it.
##
## D is every table at once (`RpgRules.data()`), with `D.by.<table>[id]` for looking one row up.

const TABLES: Array[String] = ["levels", "classes", "skills", "beasts", "items", "shops", "zones", "helpers"]
const MASK := 0xFFFFFFFF
const HIT := 0.19                  ## a beast's blow, before armour, as a share of a hero's health (CURVE.hit)

static var _d := {}

static func data() -> Dictionary:
	if not _d.is_empty(): return _d
	for n in TABLES: _d[n] = Data.table("rpg/" + n)
	_d["by"] = {"classes": _by(_d.classes.classes), "skills": _by(_d.skills.skills), "beasts": _by(_d.beasts.beasts), "kinds": _by(_d.items.kinds), "gems": _by(_d.items.gems), "named": _by(_d.items.named),
		"affixes": _by(_d.items.affixes), "shops": _by(_d.shops.shops), "zones": _by(_d.zones.zones), "quests": _by(_d.zones.quests), "hired": _by(_d.helpers.hired)}
	return _d

static func _by(rows: Array) -> Dictionary:
	var o := {}
	for q: Dictionary in rows: o[q.id] = q
	return o

## The same seed gives the same luck, here and in rules.mjs. What stands in `a` is all of it: it can be kept in a save.
class Luck extends RefCounted:
	var a := 0
	func _init(from := 0) -> void: a = from & MASK
	## 0 up to, never quite, 1
	func one() -> float:
		a = (a + 0x6d2b79f5) & MASK
		var t := ((a ^ (a >> 15)) * (1 | a)) & MASK
		t = ((t + (((t ^ (t >> 7)) * (61 | t)) & MASK)) & MASK) ^ t
		return float((t ^ (t >> 14)) & MASK) / 4294967296.0
	func below(n: int) -> int: return int(one() * n)
	func pick(l: Array) -> Variant: return l[below(l.size())]
	func between(least: float, most: float) -> float: return least + (most - least) * one()

## A seed out of words and numbers that belong together: the stall of a smith in a town in a quarter of an hour.
static func seed_of(l: Array) -> int:
	var s := 2166136261
	for x: Variant in l:
		for c in str(x).to_utf8_buffer(): s = ((s ^ c) * 16777619) & MASK
		s = ((s ^ 124) * 16777619) & MASK
	return s

# ---- the curves: everything that grows, grows here ----

static func weapon(l: float) -> float: return 8.0 * pow(1.055, l - 1.0)            ## attack of a plain weapon of level l
static func armour(l: float) -> float: return 10.0 * pow(1.045, l - 1.0)           ## a whole plain suit
static func xp(l: float) -> float: return 10.0 * pow(1.06, l - 1.0)                ## one ordinary beast
static func gold(l: float) -> float: return 4.0 * pow(1.055, l - 1.0)
static func blows(l: float) -> float: return 3.0 + 12.0 * pow((l - 1.0) / 59.0, 0.9)      ## plain blows a hero of the level needs for an ordinary beast
static func par_attack(l: float) -> float: return weapon(l) * (1.0 + 0.005 * (16.0 + 2.5 * (l - 1.0)))
static func par_health(l: float) -> float: return (115.0 + 26.0 * (l - 1.0)) * (1.0 + 0.005 * (11.0 + 1.5 * (l - 1.0)))

static func level_row(l: int) -> Dictionary:
	return {"level": l, "beast_hp": floorf(par_attack(l) * blows(l) + 0.5), "beast_hit": par_health(l) * HIT, "beast_xp": floorf(xp(l) + 0.5), "gold_kill": gold(l), "weapon": weapon(l), "armour": armour(l)}

static func tier_of(D: Dictionary, level: float) -> Dictionary:
	var got: Dictionary = D.items.tiers[0]
	for t: Dictionary in D.items.tiers: if t.level <= level: got = t
	return got

static func rank_up(D: Dictionary, rank: int) -> float: return 1.0 + D.skills.up * (rank - 1) if rank > 0 else 0.0
static func skill_points(D: Dictionary, l: int) -> int: return int((l - 1) * D.classes.points.skill_per_level + 1 + floorf(l / float(D.classes.points.skill_extra_every)))

# ---- pieces ----

## A piece rolled: {kind, slot, level, rarity, plus, warm, gives: {attack: 0.04, ...}}. ask: {level, cls, rarity, slot, his (true: only what his class can wear)}
static func roll_piece(D: Dictionary, r: Luck, ask: Dictionary) -> Dictionary:
	var slot: Variant = ask.get("slot")
	var his: bool = ask.get("his", true)
	var fits := []
	for k: Dictionary in D.items.kinds: if (slot == null or k.slot == slot) and (not his or not k.has("class") or ask.cls in k["class"]): fits.append(k)
	var kind: Dictionary = fits[r.below(fits.size())]
	var R: Dictionary = D.items.rarities
	var rarity: Variant = ask.get("rarity")
	if rarity == null:
		var all := 0.0
		for k: String in R: all += R[k].weight
		var x := r.one() * all
		for k: String in R:
			x -= R[k].weight
			if x < 0.0:
				rarity = k
				break
	var gives := {}
	var can := []
	for a: Dictionary in D.items.affixes: if kind.slot in a.on: can.append(a)
	for i in int(R[rarity].affixes):
		if can.is_empty(): break
		var a: Dictionary = can.pop_at(r.below(can.size()))
		gives[a.gives] = float(gives.get(a.gives, 0.0)) + a.base + a.range * r.one()
	return {"kind": kind.id, "slot": kind.slot, "level": int(tier_of(D, ask.level).level), "rarity": rarity, "plus": 0, "warm": 0.0, "gives": gives}

static func piece_price(D: Dictionary, p: Dictionary) -> float: return D.shops.piece_price_kills[p.slot] * gold(p.level) * D.items.rarities[p.rarity].price

# ---- who he is ----

const SUM := {"attack": 0.0, "crit": 0.0, "armour": 0.0, "hp": 0.0, "mana": 0.0, "haste": 0.0, "leech": 0.0, "gold": 0.0, "dodge": 0.0, "regen": 0.0, "mana_back": 0.0, "call": 0.0}

## Everything the hero is, from {cls, level, gear, ranks}. buffs: [{gives, times}] of what is on him now.
## own (not in rules.mjs): the points he has spent by his own hand; without it they lie as his class suggests.
static func hero_stats(D: Dictionary, h: Dictionary, buffs := []) -> Dictionary:
	var C: Dictionary = D.by.classes[h.cls]
	var W: Dictionary = D.classes.weapons[C.weapon]
	var spent: float = (h.level - 1) * D.classes.points.stat_per_level
	var own: Variant = h.get("own")
	var stat := {}
	for k: String in C.start: stat[k] = C.start[k] + (float(own.get(k, 0.0)) if own is Dictionary else spent * C.spend.get(k, 0.0))
	var sum := SUM.duplicate()
	var arm := weapon(1.0) * 0.9
	var suit := 0.0
	for slot: String in h.gear:
		var p: Variant = h.gear[slot]
		if p == null: continue
		var K: Dictionary = D.by.kinds[p.kind]
		var worth: float = D.items.rarities[p.rarity].stat * (1.0 + D.items.forge.adds * p.plus)
		if slot == "weapon": arm = weapon(p.level) * worth
		if K.has("armour"): suit += armour(p.level) * K.armour * worth
		if K.has("attack"): sum.attack += K.attack
		if K.has("mana"): sum.mana += K.mana
		_add(sum, p.gives, 1.0)
		if p.has("gem"): _add(sum, p.gem, 1.0)
	for s: Dictionary in D.skills.skills: if s.kind == "passive" and s["class"] == h.cls and h.ranks.get(s.id, 0): _add(sum, s.gives, rank_up(D, int(h.ranks[s.id])))
	for b: Dictionary in buffs: _add(sum, b.gives, b.times)
	return {"C": C, "W": W, "stat": stat, "sum": sum,
		"attack": arm * W.damage * (1.0 + 0.005 * stat[C.main]) * (1.0 + sum.attack),
		"crit": minf(0.6, 0.05 + 0.0005 * stat.grace + sum.crit),
		"armour": suit * (1.0 + 0.002 * stat.vigour) * (1.0 + sum.armour),
		"hp": (C.hp + C.hp_level * (h.level - 1)) * (1.0 + 0.005 * stat.vigour) * (1.0 + sum.hp),
		"mana": (C.mana + C.mana_level * (h.level - 1)) * (1.0 + 0.005 * stat.mind) * (1.0 + sum.mana),
		"haste": 1.0 + sum.haste, "dodge": minf(0.8, C.dodge + sum.dodge)}

static func _add(sum: Dictionary, g: Dictionary, times: float) -> void: for k: String in g: sum[k] = float(sum.get(k, 0.0)) + g[k] * times

# ---- a blow, and what it is worth ----

## The share of a blow that comes through armour, struck by a beast of level l.
static func through(suit: float, l: float) -> float: return 1.0 / (1.0 + suit / (1.5 * armour(l)))
## Harder above him, never a wall: a level above costs 4 % of what he deals and adds 4 % to what he takes.
static func above(hero: float, beast: float) -> float: return clampf(beast - hero, 0.0, 12.0)
static func xp_for(hero: float, beast: float, n: float) -> float:
	var d := beast - hero
	if d >= 0.0: return n * (1.0 + 0.05 * minf(5.0, d))
	return n * maxf(0.1, 1.0 if d >= -5.0 else 1.0 + 0.12 * (d + 5.0))

static func beast_stats(D: Dictionary, row: Dictionary, rank := "common") -> Dictionary:
	var L: Dictionary = D.levels.levels[int(row.level) - 1]
	var way: Dictionary = D.beasts.ways[row.way]
	var R: Dictionary = D.beasts.ranks[rank]
	var soft := rank == "boss" or rank == "last"      # a heavy boss is heavier, not twice as long
	return {"row": row, "way": way, "rank": rank, "level": int(row.level), "hp": L.beast_hp * (sqrt(way.hp) if soft else way.hp) * R.hp, "hit": L.beast_hit * (sqrt(way.hit) if soft else way.hit) * R.hit,
		"xp": L.beast_xp * way.xp * R.xp, "gold": L.gold_kill * way.gold * R.gold, "drop": R.drop}

## One try at the forge. The piece as it is after stands in `piece`: a miss never takes anything from it.
static func forge(D: Dictionary, r: Luck, piece: Dictionary, bold := false) -> Dictionary:
	var F: Dictionary = D.items.forge
	if piece.plus >= F.plus: return {"piece": piece, "ok": false, "chance": 0.0}
	var step := mini(2, int(F.plus) - int(piece.plus)) if bold else 1
	var chance := minf(1.0, F.chance[int(piece.plus)] * (0.5 if bold else 1.0) + piece.warm)
	var ok := r.one() < chance
	var after := piece.duplicate(true)
	after.plus = int(piece.plus) + (step if ok else 0)
	after.warm = 0.0 if ok else piece.warm + F.warmth
	return {"ok": ok, "chance": chance, "piece": after}
