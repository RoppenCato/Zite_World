class_name RpgTrade
## Shops, the forge, gems and the warehouse: what each thing costs and what is done to the sheet. Prices are told in kills (shops.json), so that they stay right when the money is changed.
## Everything returns "" when it was done, or in few words why not.

const MELTS := {"common": 0, "fine": 1, "rare": 3, "epic": 8, "named": 15}      ## stones out of a melted piece (mine)
const GEM_KILLS := 14.0            ## what the jeweller asks for a gem of the first step; the next three times as much (mine)

static func kills(sheet: RpgSheet, n: float) -> float: return maxf(1.0, roundf(n * RpgRules.gold(sheet.d.level)))
static func pay(sheet: RpgSheet, n: float) -> bool:
	if sheet.d.gold < n: return false
	sheet.d.gold -= n
	return true
static func short(sheet: RpgSheet, n: float) -> String: return "%d gold short" % ceili(n - sheet.d.gold)

static func price(sheet: RpgSheet, p: Dictionary) -> float: return roundf(RpgRules.piece_price(sheet.D, p) * (1.0 + 0.25 * p.plus))
## What a shop gives for it.
static func worth(sheet: RpgSheet, p: Dictionary) -> float: return maxf(1.0, roundf(price(sheet, p) * sheet.D.shops.buy))

# ---- the stalls ----

## What lies on a shop's stall: few pieces, his class, his level, new ones every quarter of an hour he plays. The same quarter shows the same. [{piece, price} | {gem, step, price}], null where one was bought.
static func stall(sheet: RpgSheet, shop: String) -> Array:
	var D := sheet.D
	var d := sheet.d
	var key := _key(sheet, shop)
	var r := RpgRules.Luck.new(RpgRules.seed_of([d.seed, key]))
	var S: Dictionary = D.shops.stall
	var o := []
	var sells: Array = D.by.shops[shop].get("sells", []).filter(func(q: String) -> bool: return q in D.items.slots)
	for i in int(S.pieces):
		if sells.is_empty(): break
		var x := r.one()
		var p := RpgRules.roll_piece(D, r, {"level": d.level + (2 if i == 5 else 0), "cls": d.cls, "slot": sells[i % sells.size()], "rarity": "rare" if x < S.rare else ("fine" if x < S.rare + S.fine else "common")})
		o.append({"piece": p, "price": price(sheet, p)})
	if "gem" in D.by.shops[shop].get("sells", []):
		for i in 3: o.append({"gem": r.pick(D.items.gems).id, "step": 0, "price": kills(sheet, GEM_KILLS)})
	for i: int in d.sold.get(key, []): if i < o.size(): o[i] = null
	return o

static func _key(sheet: RpgSheet, shop: String) -> String: return "%s %s %d %d" % [sheet.d.zone, shop, sheet.d.level, int(sheet.d.played / (sheet.D.shops.stall.again_minutes * 60.0))]

static func buy(sheet: RpgSheet, shop: String, i: int) -> String:
	var l: Variant = stall(sheet, shop)[i]
	if l == null: return "sold"
	if l.has("piece") and not sheet.room(l.piece): return "your bag is full"
	if not pay(sheet, l.price): return short(sheet, l.price)
	if l.has("piece"): sheet.d.bag.append(l.piece)
	else: sheet.add_gem(l.gem, l.step)
	var key := _key(sheet, shop)
	if sheet.d.sold.size() > 12: sheet.d.sold = {}      # stalls long gone
	sheet.d.sold[key] = sheet.d.sold.get(key, []) + [i]
	return ""

## A flask, for a price that goes with his level: "health", "mana", "recall".
static func flask_price(sheet: RpgSheet, of: String) -> float: return kills(sheet, sheet.D.items.potions[of].price_kills)
static func buy_flask(sheet: RpgSheet, of: String, n := 1) -> String:
	n = mini(n, int(sheet.D.items.potions.carry) - sheet.d.flasks[of])
	if n < 1: return "you carry %d already" % sheet.D.items.potions.carry
	var cost := flask_price(sheet, of) * n
	if not pay(sheet, cost): return short(sheet, cost)
	sheet.d.flasks[of] += n
	return ""

static func sell(sheet: RpgSheet, p: Dictionary) -> float:
	var i := RpgSheet._at(sheet.d.bag, p)
	if i < 0: return 0.0
	sheet.d.bag.remove_at(i)
	sheet.d.back.push_front(p)
	if sheet.d.back.size() > RpgSheet.BACK: sheet.d.back.resize(RpgSheet.BACK)
	var n := worth(sheet, p)
	sheet.d.gold += n
	return n
## What he sold by mistake, for what he got.
static func buy_back(sheet: RpgSheet, i: int) -> String:
	var p: Dictionary = sheet.d.back[i]
	if not sheet.room(p): return "your bag is full"
	if not pay(sheet, worth(sheet, p)): return short(sheet, worth(sheet, p))
	sheet.d.back.remove_at(i)
	sheet.d.bag.append(p)
	return ""
## Everything in the bag that is plain or fine and no better than what he wears: what "sell the rest" sells.
static func junk(sheet: RpgSheet) -> Array:
	return sheet.d.bag.filter(func(p: Dictionary) -> bool: return p.rarity in ["common", "fine"] and p.plus == 0 and not p.has("gem") and (sheet.D.by.kinds[p.kind].has("class") and not sheet.d.cls in sheet.D.by.kinds[p.kind]["class"] or sheet.better(p) <= 0.0))

# ---- the forge ----

static func forge_costs(sheet: RpgSheet, p: Dictionary) -> Dictionary:
	var F: Dictionary = sheet.D.items.forge
	if p.plus >= F.plus: return {}
	return {"stones": int(F.stones[int(p.plus)]), "gold": maxf(1.0, roundf(F.price_kills[int(p.plus)] * RpgRules.gold(p.level))), "chance": minf(1.0, F.chance[int(p.plus)] + p.warm), "bold": minf(1.0, F.chance[int(p.plus)] * 0.5 + p.warm) if p.plus >= 3 else 0.0}

## One try. {ok, chance} or {why}. The piece itself changes; a miss takes the stones and the price, never the piece and never a plus, and leaves it warm.
static func forge(sheet: RpgSheet, p: Dictionary, bold := false) -> Dictionary:
	var c := forge_costs(sheet, p)
	if c.is_empty(): return {"why": "it cannot be made better"}
	if bold and p.plus < 3: return {"why": "the bold blow from +3 on"}
	if sheet.d.stones < c.stones: return {"why": "%d forging stones short" % (c.stones - sheet.d.stones)}
	if not pay(sheet, c.gold): return {"why": short(sheet, c.gold)}
	sheet.d.stones -= c.stones
	var f := RpgRules.forge(sheet.D, sheet.r, p, bold)
	p.plus = f.piece.plus
	p.warm = f.piece.warm
	sheet.changed()
	return {"ok": f.ok, "chance": f.chance}

## A fine piece or better into stones. How many, 0 if it cannot be.
static func melt(sheet: RpgSheet, p: Dictionary) -> int:
	var n: int = MELTS[p.rarity]
	var i := RpgSheet._at(sheet.d.bag, p)
	if n < 1 or i < 0: return 0
	sheet.d.bag.remove_at(i)
	sheet.d.stones += n + int(p.plus / 2.0)
	return n + int(p.plus / 2.0)

# ---- gems ----

static func sockets(sheet: RpgSheet, p: Dictionary) -> int: return int(sheet.D.items.sockets[p.rarity])
## Sets a gem into the piece; when every socket is full, in the place of the first, which comes back to him.
static func set_gem(sheet: RpgSheet, p: Dictionary, id: String, step: int) -> String:
	if sockets(sheet, p) < 1: return "it has no socket"
	if not sheet.d.gems.has(id) or sheet.d.gems[id][step] < 1: return "you have none"
	var in_: Array = p.get("gems", [])
	if in_.size() >= sockets(sheet, p):
		var out: Array = in_.pop_front()
		sheet.add_gem(out[0], int(out[1]))
	in_.append([id, step])
	sheet.d.gems[id][step] -= 1
	p["gems"] = in_
	var sum := {}      # what the rules read
	for q: Array in in_:
		var G: Dictionary = sheet.D.by.gems[q[0]]
		sum[G.gives] = float(sum.get(G.gives, 0.0)) + G.steps[int(q[1])]
	p["gem"] = sum
	sheet.changed()
	return ""
static func mix_price(sheet: RpgSheet) -> float: return kills(sheet, sheet.D.items.mix.price_kills)
## Three of a kind make one of the next step, one time in ten two. How many came, 0 if it could not be.
static func mix(sheet: RpgSheet, id: String, step: int) -> int:
	var M: Dictionary = sheet.D.items.mix
	var l: Array = sheet.d.gems.get(id, [])
	if step + 1 >= l.size() or l[step] < M.same or not pay(sheet, mix_price(sheet)): return 0
	l[step] -= int(M.same)
	var n := 2 if sheet.r.one() < M.chance_of_two else 1
	l[step + 1] += n
	return n

# ---- wishes, helpers, the gate ----

static func wish_price(sheet: RpgSheet, w: Dictionary) -> float: return roundf(w.price_kills * RpgRules.gold(w.level))
static func wish(sheet: RpgSheet, w: Dictionary) -> String:
	if w.name in sheet.d.wishes: return "it is yours"
	if sheet.d.level < w.level: return "at level %d" % w.level
	if not pay(sheet, wish_price(sheet, w)): return short(sheet, wish_price(sheet, w))
	sheet.d.wishes.append(w.name)
	return ""

static func gate_price(sheet: RpgSheet) -> float: return kills(sheet, sheet.D.zones.rules.gate_price_kills)

## Hires one, or lets him go with "". He takes a share of the gold found, nothing at once.
static func hire(sheet: RpgSheet, id: String) -> String:
	if id != "" and sheet.d.level < sheet.D.by.hired[id].from_level: return "at level %d" % sheet.D.by.hired[id].from_level
	sheet.d.helper = id
	return ""
