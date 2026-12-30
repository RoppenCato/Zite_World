class_name Items
extends RefCounted
## Things: made by tier, slot, rarity and element out of data/items.json, data/trinkets.json, data/goods.json. Owner: Norm.
## An item is plain data: {"id": "sword_04", "kind": "sword", "slot": "weapon", "tier": 4, "level": 20, "rarity": "epic", "element": "flaming" or "", "name": "Flaming Runesplitter", "icon": "sword_04", "model": "sword_04",
##   "cls": "warrior", "stats": {"strength": 12, ...}, "dmg": [31, 47], "speed": 2.6, "worth": 120, "seed": 1234, "text": "", "bound": false}
## What others may call is written here first, and stays.
## kind: a weapon's kind, "armour", "trinket", "potion", "food", "drink", "junk", "mount", "charm", "quest". slot "" when it is not worn. stack: how many lie in one place. worth: what a seller pays; he asks price(item).
## The same id, rarity, element and seed give the same piece always; a save keeps only these (thin), so that new numbers reach old saves.

const RARITY := ["common", "uncommon", "rare", "epic", "legendary"]
const COLOURS := {"common": Color("e8e6df"), "uncommon": Color("5fd35f"), "rare": Color("4aa3ff"), "epic": Color("b45cff"), "legendary": Color("ff9a2e")}
const JUNK := Color("9d9a92")
const ELEMENTS := ["flaming", "frozen", "thundering"]
const NAMES := {"strength": "Strength", "intellect": "Intellect", "stamina": "Stamina", "armour": "Armour", "crit": "% Critical", "haste": "% Haste", "crit_harm": "% Critical harm", "leech": "% of harm heals you", "guard": "% less harm taken", "luck": "% more coins", "run": "% Running speed"}
const SLOTS := {"head": "Head", "shoulders": "Shoulders", "chest": "Chest", "hands": "Hands", "legs": "Legs", "feet": "Feet", "weapon": "Weapon", "offhand": "Off hand", "trinket": "Trinket"}

static func _g() -> Dictionary: return Data.table("items").gear

## "sword_04", "warrior_chest_04", "magician_head_12", "trk_...", "potion_health_3", "food_2", junk, quest things. With dice an epic weapon may get an element, and the piece its own small luck.
static func make(id: String, rarity := "common", dice: RandomNumberGenerator = null, element := "") -> Dictionary:
	var seed_ := int(dice.randi()) if dice else 0
	if element == "" and dice and rarity in ["epic", "legendary"] and _is_weapon(id):
		if dice.randf() < (0.4 if rarity == "epic" else 0.8): element = ELEMENTS[dice.randi() % ELEMENTS.size()]
	return _build(id, rarity, seed_, element)

static func _is_weapon(id: String) -> bool:
	var k: Dictionary = _g().kinds.get(id.get_slice("_", 0), {})
	return k.get("slot", "") == "weapon"

## What a save keeps of a thing, and the thing out of it again.
static func thin(item: Dictionary) -> Dictionary:
	if item.is_empty(): return {}
	var o := {"id": item.id, "rarity": item.rarity, "seed": item.get("seed", 0), "element": item.get("element", "")}
	if item.get("bound", false): o.bound = true
	return o
static func whole(t: Dictionary) -> Dictionary:
	if t.is_empty(): return {}
	var o := _build(t.id, t.get("rarity", "common"), int(t.get("seed", 0)), t.get("element", ""))
	if t.get("bound", false): o.bound = true
	return o

static func _build(id: String, rarity: String, seed_: int, element: String) -> Dictionary:
	if id.begins_with("trk_"): return _trinket(id)
	var part := id.split("_")
	if part.size() == 2 and _g().kinds.has(part[0]) and part[1].is_valid_int(): return _gear(id, part[0], int(part[1]), rarity, seed_, element)
	if part.size() == 3 and _g().pieces.has(part[0]) and _g().pieces[part[0]].has(part[1]) and part[2].is_valid_int(): return _gear(id, part[0] + "_" + part[1], int(part[2]), rarity, seed_, "")
	return _good(id)

static func tier_level(tier: int) -> int: return int(_g().tiers[clampi(tier, 0, 12)].level)
static func tier_of(level: int) -> int: return clampi(floori(level / 5.0), 0, 12)

static func _gear(id: String, kind: String, tier: int, rarity: String, seed_: int, element: String) -> Dictionary:
	var G := _g()
	tier = clampi(tier, 0, 12)
	var T: Dictionary = G.tiers[tier]
	var R: Dictionary = G.rarity[rarity]
	var K: Dictionary = G.kinds.get(kind, {})
	var armour := K.is_empty()
	var cls: String = kind.get_slice("_", 0) if armour else str(K.cls)
	var slot: String = kind.get_slice("_", 1) if armour else str(K.slot)
	var Q: Dictionary = G.slots[slot] if armour else K
	var dice := RandomNumberGenerator.new()
	dice.seed = hash("%s:%s:%d" % [id, rarity, seed_])
	var luck := (func() -> float: return 1.0 + float(G.roll) * (dice.randf() * 2.0 - 1.0)) if seed_ else (func() -> float: return 1.0)
	var grown := pow(float(G.growth), tier) * float(R.x)
	var main := "strength" if cls == "warrior" else "intellect"
	var s := {}
	s[main] = maxi(1, _up(float(G.whole) * float(Q.main) * grown * luck.call(), rarity))
	s["stamina"] = maxi(1, _up(float(G.whole) * float(Q.stamina) * grown * luck.call(), rarity))
	if armour: s["armour"] = maxi(1, _up(float(G.armour[cls]) * float(Q.armour) * grown, rarity))
	elif K.has("armour"): s["armour"] = _up(float(K.armour) * grown, rarity)
	# further gifts, more of them with rarity
	var gifts: Array = G.gifts.keys()
	var two: bool = int(K.get("hands", 1)) == 2 and not armour
	for i in int(R.get("more", 0)):
		var g: String = gifts.pop_at(dice.randi() % gifts.size())
		var x: float = lerpf(float(G.gifts[g][0]), float(G.gifts[g][1]), tier / 12.0) * float(R.part) * (1.8 if two else 1.0) * luck.call()
		s[g] = maxf(0.1, snappedf(x, 0.1))
	var o := {"id": id, "kind": "armour" if armour else kind, "slot": slot, "tier": tier, "level": int(T.level), "rarity": rarity, "element": element, "icon": id, "model": "%s_%02d" % [cls, tier] if armour else id, "cls": cls, "stats": s, "seed": seed_, "text": "", "bound": false, "stack": 1}
	if armour: o.name = "%s of the %s" % [G.pieces[cls][slot][tier], T[cls]]
	else: o.name = str(K.names[tier])
	if K.has("dps"):
		o.speed = float(K.speed)
		o.dps = float(K.dps) * grown
		o.dmg = [maxi(1, roundi(o.dps * o.speed * 0.8)), maxi(2, roundi(o.dps * o.speed * 1.2))]
		o.hands = int(K.hands)
		if element:      # "The Flaming Long Dawn": the article stays in front
			var the := "The " if str(o.name).begins_with("The ") else ""
			o.name = "%s%s %s" % [the, G.elements[element].name, str(o.name).trim_prefix("The ")]
	if K.has("spell"): o.spell = float(K.spell) * grown
	o.worth = maxi(1, roundi(Rules.coins(o.level) * float(G.slots[slot].price) * float(R.worth) * (0.6 if K.get("hands", 0) == 1 and slot == "weapon" else 1.0)))
	return o

## Whole points; from uncommon on never rounded down, so that a better colour is a better number at level 1 too.
static func _up(x: float, rarity: String) -> int: return roundi(x) if rarity == "common" else ceili(x - 0.05)

static func _trinket(id: String) -> Dictionary:
	var t: Dictionary = Data.table("trinkets").get(id, {})
	if t.is_empty(): return _unknown(id)
	var G := _g()
	var grown := float(G.whole) * pow(float(G.growth), float(t.level) / 5.0)
	var s := {}
	for k: String in t.stats:
		if k == "main": s["main"] = maxi(1, ceili(float(t.stats[k]) * grown))
		elif k == "stamina": s[k] = maxi(1, ceili(float(t.stats[k]) * grown))
		else: s[k] = float(t.stats[k])
	return {"id": id, "kind": "trinket", "slot": "trinket", "tier": tier_of(int(t.level)), "level": int(t.level), "rarity": t.rarity, "element": "", "name": t.name, "icon": id, "model": "", "cls": "", "stats": s, "worth": roundi(Rules.coins(int(t.level)) * 8.0 * float(G.rarity[t.rarity].worth)), "seed": 0, "text": t.text, "bound": false, "stack": 1, "use": t.has("use")}

static func _good(id: String) -> Dictionary:
	var g: Dictionary = Data.table("goods").get(id, {})
	if g.is_empty():
		var q: Dictionary = _quest_thing(id)
		return _unknown(id) if q.is_empty() else {"id": id, "kind": "quest", "slot": "", "tier": 0, "level": 1, "rarity": "common", "element": "", "name": q.get("name", id), "icon": q.get("icon", id), "model": "", "cls": "", "stats": {}, "worth": 0, "seed": 0, "text": q.get("text", ""), "bound": true, "stack": 99}
	var l := int(g.get("level", 1))
	if g.has("levels"): l = roundi((float(g.levels[0]) + float(g.levels[1])) / 2.0)
	var junk: bool = g.kind == "junk"
	var pay := Rules.coins(l) * float(g.get("price", 0.0)) * (1.0 if junk else 0.25)
	return {"id": id, "kind": g.kind, "slot": "", "tier": tier_of(l), "level": 1 if junk else l, "rarity": g.get("rarity", "common"), "element": "", "name": g.name, "icon": g.get("icon", id), "model": "", "cls": g.get("cls", ""), "stats": {}, "worth": maxi(1, roundi(pay)) if float(g.get("price", 0.0)) > 0.0 else 0, "seed": 0, "text": g.get("text", ""), "bound": false, "stack": int(g.get("stack", 1)), "use": g.has("use") or g.kind == "mount"}

static func _quest_thing(id: String) -> Dictionary:
	if not FileAccess.file_exists("res://data/quests.json"): return {}
	var q: Variant = Data.table("quests").get("things", {})
	return q.get(id, {}) if q is Dictionary else {}

static func _unknown(id: String) -> Dictionary:
	push_warning("Items: there is no %s" % id)
	return {"id": id, "kind": "junk", "slot": "", "tier": 0, "level": 1, "rarity": "common", "element": "", "name": id.capitalize(), "icon": id, "model": "", "cls": "", "stats": {}, "worth": 0, "seed": 0, "text": "", "bound": false, "stack": 20}

## What a seller asks for it: four times what he pays (docs/folk-ids.md, 5).
static func price(item: Dictionary) -> int:
	var g: Dictionary = Data.table("goods").get(item.id, {})
	if g.has("price") and g.kind != "junk": return maxi(1, roundi(Rules.coins(item.level) * float(g.price)))
	return maxi(1, int(item.worth) * int(_g().ask))

## Every id there is a row for: for shops, tests, icons.
static func ids() -> Array[String]:
	var o: Array[String] = []
	for t in 13:
		for k: String in _g().kinds: o.append("%s_%02d" % [k, t])
		for c: String in _g().pieces: for s: String in _g().pieces[c]: o.append("%s_%s_%02d" % [c, s, t])
	for n: String in ["trinkets", "goods"]: for k: String in Data.table(n): if not k.begins_with("_"): o.append(k)
	return o

static func colour(item: Dictionary) -> Color: return JUNK if item.get("kind", "") == "junk" else COLOURS.get(item.get("rarity", "common"), Color.WHITE)

# ---------------------------------------------------------------- the card

const PALE := Color("b9b3a4")
const GOOD := Color("7fe07a")
const BAD := Color("ff6b5a")

## What the card shows: {"title", "colour", "lines": [{"l", "r", "colour"}], "text", "compare": [{"stat", "by"}]}. compare: against what he wears in that place ("with": its name), only for a piece of his class.
static func card(item: Dictionary) -> Dictionary:
	if item.is_empty(): return {}
	var L: Array[Dictionary] = []
	var add := func(l: String, r := "", c := Color.WHITE) -> void: L.append({"l": l, "r": r, "colour": c})
	var kind: String = item.kind
	if item.slot == "": add.call({"potion": "Potion", "food": "Food", "drink": "Drink", "junk": "To sell", "mount": "Mount", "charm": "Charm", "quest": "For a quest"}.get(kind, ""), "", PALE)
	elif item.has("dmg") or kind in ["shield", "orb"]: add.call(str(_g().kinds[kind].name), "Speed %.1f" % item.speed if item.has("speed") else "", PALE)
	else: add.call(SLOTS[item.slot], {"warrior": "Plate", "magician": "Cloth"}.get(item.cls, "") if kind == "armour" else "", PALE)
	if item.has("dmg"): add.call("%s to %s harm" % [Rules.num(item.dmg[0]), Rules.num(item.dmg[1])], "%.1f a second" % item.dps)
	if item.has("spell"): add.call("+%.1f harm a second" % item.spell)
	var S: Dictionary = item.stats
	for k: String in ["armour", "main", "strength", "intellect", "stamina", "crit", "haste", "crit_harm", "leech", "guard", "luck", "run"]:
		if S.has(k): add.call(said(k, S[k]), "", Color.WHITE if k in ["armour", "main", "strength", "intellect", "stamina"] else GOOD)
	var text: String = item.text
	if item.element:
		var e := _worth_of(item)
		add.call(str(_g().elements[item.element].text).format(e), "", Rules.SCHOOLS[_g().elements[item.element].school])
	if kind == "trinket": text = _trinket_words(item.id)
	elif text.contains("{"):
		var u := Rules.use_of(item.id)
		text = text.format({"heal": Rules.num(float(u.get("heal", 0))), "mana": Rules.num(float(u.get("mana", 0)))})
	if int(item.level) > 1: add.call("Needs level %d" % item.level, "", BAD if Sheet.level < int(item.level) else PALE)
	if item.cls and item.cls != Sheet.cls: add.call({"warrior": "Only for warriors", "magician": "Only for magicians"}[item.cls], "", BAD)
	if int(item.worth) > 0: add.call("Sells for", Rules.num(item.worth), PALE)
	var o := {"title": item.name, "colour": colour(item), "lines": L, "text": text, "compare": [], "with": ""}
	if item.slot and (item.cls == "" or item.cls == Sheet.cls): _compare(o, item)
	return o

## "+12 Strength", "+1.4 % Critical".
static func said(stat: String, x: float) -> String:
	if stat == "main": stat = "strength" if Sheet.cls == "warrior" else "intellect"
	var n: String = NAMES.get(stat, stat)
	return "+%s%s%s" % [Rules._short(x) if n.begins_with("%") else Rules.num(x), "" if n.begins_with("%") else " ", " " + n if n.begins_with("%") else n]

static func _worth_of(item: Dictionary) -> Dictionary:
	var e: Dictionary = _g().elements[item.element]
	var p := float(Sheet.stats().power)
	return {"dot": Rules.num(float(e.get("per", 0.0)) * p), "dmg": Rules.num(float(e.get("per", 0.0)) * p), "v": Rules.num(float(e.get("harm", 0.0)) * 100.0)}

static func _trinket_words(id: String) -> String:
	var t: Dictionary = Data.table("trinkets")[id]
	var d := {}
	for part: String in ["does", "use"]:
		if not t.has(part): continue
		var q: Dictionary = t[part]
		d.merge(q)
		if q.has("own"): d.merge(q.own)
		if q.has("per"):
			d.dmg = Rules.num(float(q.per) * float(Sheet.stats().power))
			d.dot = d.dmg
		for k: String in ["chance", "share"]: if q.has(k): d[k] = float(q[k]) * 100.0
	for k: String in d: if d[k] is float: d[k] = Rules._short(d[k])
	return str(t.text).format(d)

static func _compare(o: Dictionary, item: Dictionary) -> void:
	var slot: String = item.slot
	if slot == "trinket": slot = "trinket1"
	var old: Dictionary = Sheet.gear.get(slot, {})
	if not old.is_empty() and old.id == item.id and old.get("seed", 0) == item.get("seed", 0) and old.rarity == item.rarity: return
	var new_one := _sums(item)
	var was := _sums(old)
	if item.get("hands", 1) == 2 and Sheet.gear.has("offhand"): for k: String in _sums(Sheet.gear.offhand): was[k] = float(was.get(k, 0.0)) + float(_sums(Sheet.gear.offhand)[k])
	o["with"] = old.get("name", "")
	for k: String in ["Harm a second", "strength", "intellect", "stamina", "armour", "crit", "haste", "crit_harm", "leech", "guard", "luck", "run"]:
		var by := float(new_one.get(k, 0.0)) - float(was.get(k, 0.0))
		if absf(by) >= 0.05: o.compare.append({"stat": NAMES.get(k, k), "by": snappedf(by, 0.1)})

static func _sums(item: Dictionary) -> Dictionary:
	var o := {}
	if item.is_empty(): return o
	for k: String in item.stats: o[("strength" if Sheet.cls == "warrior" else "intellect") if k == "main" else k] = float(item.stats[k])
	if item.has("dps"): o["Harm a second"] = float(item.dps)
	if item.has("spell"): o["Harm a second"] = float(item.spell)
	return o

## One number for how good a piece is to its class: to sort, to choose, for a small arrow in the bag. Not shown.
static func score(item: Dictionary) -> float:
	if item.is_empty() or item.slot == "": return 0.0
	var s := 0.0
	var W := {"main": 0.1, "strength": 0.1, "intellect": 0.1, "stamina": 0.05, "armour": 0.02}
	var p := Rules.curve("par_power", float(item.level))
	for k: String in item.stats: s += float(item.stats[k]) * (float(W[k]) if W.has(k) else p * (0.01 if k != "crit_harm" else 0.002))
	return s + float(item.get("dps", 0.0)) + float(item.get("spell", 0.0))
