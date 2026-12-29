class_name RpgLoot
## What a fallen beast leaves, as a list: {what: "gold", n} | {what: "piece", piece} | {what: "stone", n} | {what: "flask", of} | {what: "gem", of, step} ; and how the hero takes each.
## The chances are items.json, drops. Two things keep bad luck short: after `none_in_a_row` beasts with nothing the next has a piece, and every plain piece makes the next one likelier to be rare.

const DEARER := 0.08               ## each piece in a row that is not rare adds so much of their weight to rare and epic (mine)

## b: RpgRules.beast_stats. Counts it on the sheet (none, plain) and draws from the sheet's own luck.
static func fall(sheet: RpgSheet, b: Dictionary) -> Array:
	var D := sheet.D
	var d := sheet.d
	var r := sheet.r
	var I: Dictionary = D.items.drops
	var o := [{"what": "gold", "n": maxf(1.0, roundf(b.gold * r.between(0.7, 1.3) * (1.0 + sheet.stats().sum.gold)))}]
	var boss: bool = b.rank == "boss" or b.rank == "last"
	d.none += 1
	var sure: bool = boss or d.none >= I.none_in_a_row
	if r.one() < I.stone * minf(20.0, b.drop): o.append({"what": "stone", "n": 1})
	if r.one() < I.potion: o.append({"what": "flask", "of": "health" if r.one() < 0.65 else "mana"})
	if r.one() < I.gem * minf(20.0, b.drop): o.append(gem(sheet, b.level))
	if not sure and r.one() > I.piece * b.drop: return o
	d.none = 0
	for k in 2 if boss else 1:
		var his: bool = true if k == 0 and boss else r.one() < I.for_his_class
		var ask := {"cls": d.cls, "his": his, "level": maxf(1.0, b.level - I.level_below + r.one() * (I.level_below + I.level_above)), "rarity": (("epic" if r.one() < 0.25 else "rare") if b.rank != "common" else rarity(sheet))}
		var p := RpgRules.roll_piece(D, r, ask)
		d.plain = 0 if ask.rarity in ["rare", "epic"] else d.plain + 1
		o.append({"what": "piece", "piece": p})
	return o

## Common to epic by weight, the rare ones a little likelier after each that was not.
static func rarity(sheet: RpgSheet) -> String:
	var R: Dictionary = sheet.D.items.rarities
	var more: float = 1.0 + DEARER * sheet.d.plain
	var w := func(k: String) -> float: return R[k].weight * (more if k in ["rare", "epic"] else 1.0)
	var all := 0.0
	for k: String in R: all += w.call(k)
	var x := sheet.r.one() * all
	for k: String in R:
		x -= w.call(k)
		if x < 0.0: return k
	return "common"

static func gem(sheet: RpgSheet, level: float) -> Dictionary:
	return {"what": "gem", "of": sheet.r.pick(sheet.D.items.gems).id, "step": clampi(int(level / 20.0), 0, 2)}

## A named piece of a boss, in his class's own kind where the slot is a weapon.
static func named(sheet: RpgSheet, id: String) -> Dictionary:
	var N: Dictionary = sheet.D.by.named[id]
	var p := RpgRules.roll_piece(sheet.D, sheet.r, {"cls": sheet.d.cls, "slot": N.slot, "level": N.level, "rarity": "named"})
	p.level = int(N.level)
	p["named"] = id
	return p

## He takes it. Returns what became of it: "" taken, "sold" the bag was full and it went for half the shop's price (never left lying, never slowed).
static func take(sheet: RpgSheet, l: Dictionary) -> String:
	var d := sheet.d
	match l.what:
		"gold": d.gold += l.n
		"stone": d.stones += l.n
		"flask": d.flasks[l.of] = mini(int(sheet.D.items.potions.carry), d.flasks[l.of] + 1)
		"gem": sheet.add_gem(l.of, l.step)
		"piece":
			if not sheet.room(l.piece):
				d.gold += roundf(RpgTrade.worth(sheet, l.piece) * 0.5)
				return "sold"
			d.bag.append(l.piece)
	return ""
