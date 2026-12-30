class_name Sheet
extends RefCounted
## Who the hero is: name, class, look, level, talents, what he knows, wears and carries. This is what is saved. Owner: Norm. Whatever changes here is told through Bus.
## What others may call is written here first, and stays.
## Experience comes by itself out of Bus.felled. Coins and pieces come from whoever lays them down (Loot.roll: gain_coins, give).

const SLOTS := ["head", "shoulders", "chest", "hands", "legs", "feet", "weapon", "offhand", "trinket1", "trinket2"]
const BAG := 48
const BAR := 24
const VERSION := 1

static var made := false                     ## there is a hero
static var name := "Wanderer"
static var cls := "warrior"                  ## "warrior" or "magician"
static var look := {}                        ## {"sex": "m"/"f", "hair": 0, "hair_colour": 0, "beard": 0, "skin": 0, "face": 0, "eyes": 0}
static var level := 1
static var xp := 0
static var coins := 0
static var gear := {}                        ## slot -> item
static var bag: Array = _blank(BAG, {})      ## BAG places: {} or {"item": item, "n": 1}
static var known := {}                       ## ability id -> rank
static var points := {}                      ## talent id -> points
static var bar: Array = _blank(BAR, "")      ## 24 places: "" or an ability id, "item:<id>", "potion:<id>", "mount:<id>"
static var promise := {}                     ## what Loot owes him: "dry" kills without a piece, a trinket's id: 1 owed, 2 had
static var stamp := 0                        ## goes up with every change that touches his numbers

static var _began := false

## The game calls this at the start of every scene, after Save.load_settings(). The first time there is no hero yet, and Save is told of the sheet; again it does no harm: the hero stays who he is, and what a new game begins with stays as well.
## Never out of a _static_init: Save's own statics may not stand yet, and then it forgets what it was told.
static func start() -> void:
	if not Bus.it.felled.is_connected(_felled): Bus.it.felled.connect(_felled)
	if not Bus.it.aura_on.is_connected(_aura): Bus.it.aura_on.connect(_aura)
	if not Bus.it.aura_off.is_connected(_aura): Bus.it.aura_off.connect(_aura)
	if _began and Save.parts.has("sheet"): return
	_began = true
	_empty()
	Save.keep("sheet", _give, _take, VERSION)
	Save._remember("sheet")      # at once: a new game begins with nobody, also when a hero is made in this same frame

static func _blank(n: int, what: Variant) -> Array:
	var a := []
	for i in n: a.append({} if what is Dictionary else what)
	return a

static func _empty() -> void:
	made = false
	name = "Wanderer"
	cls = "warrior"
	look = {}
	level = 1
	xp = 0
	coins = 0
	gear = {}
	bag = _blank(BAG, {})
	known = {}
	points = {}
	bar = _blank(BAR, "")
	promise = {}
	stamp += 1

## A new hero of level 1 with his first things.
static func make(name_: String, cls_: String, look_: Dictionary) -> void:
	if not _began: start()      # a test without the game
	_empty()
	name = name_
	cls = cls_
	look = look_.duplicate(true)
	made = true
	var C: Dictionary = Data.table("classes")[cls]
	for id: String in Rules.abilities(cls):
		if int(Rules.ability(id).ranks[0].level) == 1: known[id] = 1
	for id: String in C.first.wear:
		var i := Items.make(id)
		gear[i.slot] = i
	for id: String in C.first.bag: _lay_in(Items.make(id), int(C.first.bag[id]))
	coins = int(C.first.coins)
	for i in C.first.bar.size(): bar[i] = C.first.bar[i]
	bar[9] = "potion:potion_health_1"
	if cls == "magician": bar[10] = "potion:potion_mana_1"
	_new_hero()

static func _new_hero() -> void:
	stamp += 1
	Bus.it.made.emit()
	Bus.it.stats_changed.emit()

# ---------------------------------------------------------------- his numbers

## Something changed that touches his numbers: everything is reckoned anew when next asked. Combat calls it when it changes an aura of the hero without telling Bus.
static func stale() -> void:
	stamp += 1

static func _changed() -> void:
	stamp += 1
	Bus.it.stats_changed.emit()

static func _aura(u: Unit, a: Dictionary) -> void:
	if u != null and u == Combat.hero and (a.has("stats") or a.has("mods") or a.has("shield")): _changed()

## What lies on the hero now.
static func auras() -> Array[Dictionary]:
	if Combat.hero: return Combat.hero.auras
	var none: Array[Dictionary] = []
	return none

static var _stats := {}
static var _stats_at := -1
static var _charges := 0
static var trial_charges := -1               ## the balance bot's own count of Static Charges; -1: Combat's
## {"hp", "mana", "strength", "intellect", "stamina", "crit", "haste" (percent), "armour", "dps": [least, most, seconds] of one swing, "run": times his pace} and
## "power" (harm a second out of weapon and Strength or Intellect: every skill is reckoned from it), "crit_mult", "leech", "guard", "guard_spell", "luck" (percent), "block": {"chance" percent, "share"}, "held": the share of a plain blow his armour takes off at his level,
## "swing_haste", "rage_swing", "rage_taken", "ebb" (percent, warriors), "regen": {"fight", "calm", "calm_after", "mana_fight", "mana_calm"} (shares a second), "reach" (metres more).
static func stats() -> Dictionary:
	var ch := 0
	if talent("surge") > 0: ch = Combat.charges() if trial_charges < 0 else trial_charges
	if _stats_at == stamp and ch == _charges: return _stats
	if ch != _charges: stamp += 1
	_charges = ch
	_stats_at = stamp
	var T := Data.table("classes")
	var C: Dictionary = T[cls]
	var s := {"strength": 0.0, "intellect": 0.0, "stamina": 0.0, "armour": 0.0, "crit": float(T.crit), "haste": 0.0, "crit_harm": 0.0, "leech": 0.0, "guard": 0.0, "guard_spell": 0.0, "luck": 0.0, "run": 0.0, "swing_haste": 0.0, "rage_swing": 0.0, "rage_taken": 0.0, "ebb": 0.0, "reach": 0.0, "block": 0.0, "mana_fight": 0.0, "mend": 0.0,
		"strength_pct": 0.0, "intellect_pct": 0.0, "stamina_pct": 0.0, "armour_pct": 0.0}
	for k: String in C.base: s[k] += float(C.base[k][0]) * pow(float(C.base[k][1]), level - 1)
	var dps := 1.0
	var speed := 2.0
	for slot: String in gear:
		var i: Dictionary = gear[slot]
		for k: String in i.stats: s[C.main if k == "main" else k] += float(i.stats[k])
		if slot == "weapon":
			dps = i.dps
			speed = i.speed
	if gear.has("offhand"): dps += float(gear.offhand.get("spell", 0.0))
	var R := Talents.rows()
	for t: String in points:
		var row: Dictionary = R.get(t, {})
		if row.has("stats") and (not row.has("while") or auras().any(func(a: Dictionary) -> bool: return a.id in row["while"])):
			for k: String in row.stats: s[k] += float(row.stats[k]) * Talents.of(t)
	if ch > 0: s.haste += Talents.of("surge") * ch
	for a in auras():
		if a.has("stats"): for k: String in a.stats: s[k] = float(s.get(k, 0.0)) + float(a.stats[k]) * float(a.get("stacks", 1))
	for k: String in ["strength", "intellect", "stamina", "armour"]: s[k] = roundf(s[k] * (1.0 + s[k + "_pct"] / 100.0))
	var o := {"hp": roundf(float(C.hp[0]) * pow(float(C.hp[1]), level - 1) + s.stamina * float(T.hp_each)), "mana": 0.0}
	if C.power == "mana": o.mana = roundf(float(C.mana[0]) * pow(float(C.mana[1]), level - 1) + s.intellect * float(T.mana_each))
	o.power = dps + float(s[C.main]) * float(T.power_each)
	o.crit_mult = float(T.crit_mult) + s.crit_harm / 100.0
	o.run = 1.0 + s.run / 100.0
	o.dps = [o.power * speed * 0.8, o.power * speed * 1.2, speed]
	o.held = 1.0 - Rules.share_through(s.armour, level)
	var shield: bool = gear.get("offhand", {}).get("kind", "") == "shield"
	o.block = {"chance": 10.0 + s.block if shield else 0.0, "share": 0.4}
	o.regen = C.regen.duplicate()
	o.regen.calm = float(o.regen.calm) * (1.0 + s.mend / 100.0)      # out of battle: his wounds close so much faster
	if C.power == "mana": o.regen.mana_fight = float(o.regen.mana_fight) + s.mana_fight
	for k: String in ["strength", "intellect", "stamina", "armour", "crit", "haste", "leech", "guard", "guard_spell", "luck", "swing_haste", "rage_swing", "rage_taken", "ebb", "reach"]: o[k] = s[k]
	_stats = o
	return o

## What he holds: "two_hands", "shield", or a weapon by its family: "sword" is the greatsword too.
static func holds(what: String) -> bool:
	var w: Dictionary = gear.get("weapon", {})
	match what:
		"two_hands": return int(w.get("hands", 1)) == 2
		"shield": return gear.get("offhand", {}).get("kind", "") == "shield"
	return str(w.get("kind", "")).ends_with(what)

# ---------------------------------------------------------------- growing

static func _felled(u: Unit, _by: Unit) -> void:
	if not made or u == null or not u.foe or u.id == "hero" or Rules._row(u.id).is_empty(): return
	var x := roundi(Rules.xp_for(u.level, level, u.rank) * Rules.weight(u.id))
	if x > 0: gain_xp(x, u.name)

static func gain_xp(n: int, why := "") -> void:
	if n <= 0 or level >= Rules.MAX_LEVEL: return
	xp += n
	Bus.it.xp.emit(n, why)
	while level < Rules.MAX_LEVEL and xp >= Rules.xp_to(level):
		xp -= Rules.xp_to(level)
		level += 1
		_given_skills()
		_changed()
		Bus.it.level_up.emit(level)
	if level >= Rules.MAX_LEVEL: xp = 0

## Tests, and the play word `lvl`: he is of that level at once.
static func set_level(l: int) -> void:
	level = clampi(l, 1, Rules.MAX_LEVEL)
	xp = 0
	_given_skills()
	_changed()
	Bus.it.level_up.emit(level)

static func gain_coins(n: int) -> void:
	coins = maxi(0, coins + n)
	Bus.it.coins.emit(n, coins)

# ---------------------------------------------------------------- the bag

## Into the bag; false: it is full (then nothing is taken).
static func give(item: Dictionary, n := 1) -> bool:
	if item.is_empty() or n <= 0 or _room(item) < n: return false
	_lay_in(item, n)
	Bus.it.got.emit(item, n)
	return true

static func _room(item: Dictionary) -> int:
	var most := int(item.get("stack", 1))
	var r := 0
	for p: Dictionary in bag:
		if p.is_empty(): r += most
		elif most > 1 and p.item.id == item.id: r += maxi(0, most - int(p.n))
	return r

static func _lay_in(item: Dictionary, n: int) -> void:
	var most := int(item.get("stack", 1))
	if most > 1:
		for p: Dictionary in bag:
			if n > 0 and not p.is_empty() and p.item.id == item.id:
				var k := mini(n, most - int(p.n))
				p.n = int(p.n) + k
				n -= k
	for i in BAG:
		if n <= 0: return
		if bag[i].is_empty():
			var k := mini(n, most)
			bag[i] = {"item": item, "n": k}
			n -= k

## Out of the bag, by id; false: he has not so many (then none is taken).
static func take(id: String, n := 1) -> bool:
	if n <= 0 or count(id) < n: return false
	var left := n
	var what := {}
	for i in range(BAG - 1, -1, -1):
		if left <= 0: break
		if bag[i].is_empty() or bag[i].item.id != id: continue
		what = bag[i].item
		var k := mini(left, int(bag[i].n))
		left -= k
		bag[i].n = int(bag[i].n) - k
		if int(bag[i].n) <= 0: bag[i] = {}
	Bus.it.lost.emit(what, n)
	return true

static func count(id: String) -> int:
	var c := 0
	for p: Dictionary in bag: if not p.is_empty() and p.item.id == id: c += int(p.n)
	return c
static func has_any(id: String) -> bool: return wears(id) or count(id) > 0
static func bag_free() -> int:
	var c := 0
	for p: Dictionary in bag: if p.is_empty(): c += 1
	return c

## One place laid onto another (dragging).
static func move(from: int, to: int) -> void:
	if from == to or from < 0 or to < 0 or from >= BAG or to >= BAG or bag[from].is_empty(): return
	var a: Dictionary = bag[from]
	var b: Dictionary = bag[to]
	if not b.is_empty() and a.item.id == b.item.id and int(a.item.get("stack", 1)) > 1:
		var k := mini(int(a.n), int(a.item.stack) - int(b.n))
		b.n = int(b.n) + k
		a.n = int(a.n) - k
		if int(a.n) <= 0: bag[from] = {}
	else:
		bag[to] = a
		bag[from] = b
	Bus.it.got.emit({}, 0)

## Sorted: pieces by slot and tier, then potions, food, the rest.
static func sort_bag() -> void:
	var L: Array = bag.filter(func(p: Dictionary) -> bool: return not p.is_empty())
	var K := ["mount", "charm", "quest", "trinket", "potion", "food", "drink", "junk"]
	var key := func(p: Dictionary) -> String: return "%02d%02d%d%s" % [K.find(p.item.kind) if p.item.kind in K else 20 + SLOTS.find(p.item.slot), 20 - int(p.item.tier), 9 - Items.RARITY.find(p.item.rarity), p.item.id]
	L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return key.call(a) < key.call(b))
	bag = _blank(BAG, {})
	for p: Dictionary in L: _lay_in(p.item, int(p.n))
	Bus.it.got.emit({}, 0)

# ---------------------------------------------------------------- wearing

## Why he may not wear or use it; "" when he may.
static func why_not(item: Dictionary) -> String:
	if item.cls and item.cls != cls: return {"warrior": "Only a warrior can use that", "magician": "Only a magician can use that"}[item.cls]
	if int(item.level) > level: return "Needs level %d" % item.level
	return ""

## From a place in the bag; gives why not, or "". slot: only for a trinket ("trinket2").
static func wear(place: int, slot := "") -> String:
	if place < 0 or place >= BAG or bag[place].is_empty(): return "Nothing there"
	var item: Dictionary = bag[place].item
	if item.slot == "": return "That is not worn"
	var no := why_not(item)
	if no: return no
	var where: String = item.slot
	if where == "trinket":
		if wears(item.id): return "You wear that already"
		where = slot if slot in ["trinket1", "trinket2"] else ("trinket1" if not gear.has("trinket1") else "trinket2" if not gear.has("trinket2") else "trinket1")
	elif slot and slot != where: return "That does not go there"
	var off := ""
	if where == "weapon" and int(item.hands) == 2 and gear.has("offhand"): off = "offhand"
	if where == "offhand" and gear.has("weapon") and int(gear.weapon.hands) == 2: off = "weapon"
	if off and gear.has(where) and bag_free() < 1: return "Your bag is full"
	bag[place] = {"item": gear[where], "n": 1} if gear.has(where) else {}
	if off:
		_lay_in(gear[off], 1)
		gear.erase(off)
	gear[where] = item
	if off: Bus.it.worn.emit(off, {})
	Bus.it.worn.emit(where, item)
	_changed()
	return ""

static func unwear(slot: String) -> String:
	if not gear.has(slot): return "Nothing there"
	if bag_free() < 1: return "Your bag is full"
	_lay_in(gear[slot], 1)
	gear.erase(slot)
	Bus.it.worn.emit(slot, {})
	_changed()
	return ""

static func wears(id: String) -> bool: return gear.values().any(func(i: Dictionary) -> bool: return i.get("id", "") == id)

## A whole suit at once (the play word `gear 40 epic`, and the bot): everything of his class he can wear at a level. two_hands: greatsword or staff, else sword and shield, wand and orb.
static func outfit(at_level: int, rarity := "common", two_hands := true, element := "") -> void:
	var t := Items.tier_of(at_level)
	for s: String in ["head", "shoulders", "chest", "hands", "legs", "feet"]: gear[s] = Items.make("%s_%s_%02d" % [cls, s, t], rarity)
	var w := ("greatsword" if two_hands else "sword") if cls == "warrior" else ("staff" if two_hands else "wand")
	gear.weapon = Items.make("%s_%02d" % [w, t], rarity, null, element)
	if two_hands: gear.erase("offhand")
	else: gear.offhand = Items.make("%s_%02d" % ["shield" if cls == "warrior" else "orb", t], rarity)
	for s: String in SLOTS: if gear.has(s) or s == "offhand": Bus.it.worn.emit(s, gear.get(s, {}))
	_changed()

# ---------------------------------------------------------------- buying and selling

## Sells what lies in a place; gives what he got for it (0: nobody buys that).
static func sell(place: int, n := 0) -> int:
	if place < 0 or place >= BAG or bag[place].is_empty() or int(bag[place].item.worth) <= 0: return 0
	var item: Dictionary = bag[place].item
	n = int(bag[place].n) if n <= 0 else mini(n, int(bag[place].n))
	bag[place].n = int(bag[place].n) - n
	if int(bag[place].n) <= 0: bag[place] = {}
	Bus.it.lost.emit(item, n)
	gain_coins(int(item.worth) * n)
	return int(item.worth) * n
## All junk at once; gives what he got.
static func sell_junk() -> int:
	var c := 0
	for i in BAG: if not bag[i].is_empty() and bag[i].item.kind == "junk": c += sell(i)
	return c
## Buys; gives why not, or "". cost: for one, or what Items.price says.
static func buy(item: Dictionary, n := 1, cost := -1) -> String:
	if cost < 0: cost = Items.price(item)
	if coins < cost * n: return "Not enough coins"
	if not give(item, n): return "Your bag is full"
	gain_coins(-cost * n)
	return ""

# ---------------------------------------------------------------- learning

## What a trainer who teaches up to a level has for him, by level: [{"id", "rank", "level", "cost", "ok": bool, "why"}]: the next rank of each skill.
static func can_learn(trainer_level: int) -> Array:
	var L := []
	for id in Rules.abilities(cls):
		var a := Rules.ability(id)
		var r := int(known.get(id, 0)) + 1
		if a.has("talent") or r > a.ranks.size(): continue
		var at := int(a.ranks[r - 1].level)
		if at > trainer_level: continue
		var cost := Rules.learn_cost(at)
		var why := "Needs level %d" % at if at > level else "Not enough coins" if cost > coins else ""
		L.append({"id": id, "rank": r, "level": at, "cost": cost, "ok": why == "", "why": why})
	L.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.level < y.level)
	return L

## Learns and pays; gives why not, or "". A new skill goes to the first free place of the bar.
static func learn(id: String, rank: int) -> String:
	var a := Rules.ability(id)
	if a.is_empty() or a.cls != cls: return "Not a skill of your class"
	if a.has("talent"): return "That comes from a talent"
	if rank != int(known.get(id, 0)) + 1 or rank > a.ranks.size(): return "Not that rank"
	var at := int(a.ranks[rank - 1].level)
	if at > level: return "Needs level %d" % at
	var cost := Rules.learn_cost(at) if at > 1 else 0
	if cost > coins: return "Not enough coins"
	if cost > 0: gain_coins(-cost)
	_know(id, rank)
	return ""

static func _know(id: String, rank: int) -> void:
	var first := not known.has(id)
	known[id] = rank
	_changed()
	Bus.it.learned.emit(id, rank)
	if first and Rules.ability(id).kind != "passive" and not id in bar:
		var i := bar.find("")
		if i >= 0:
			bar[i] = id
			Bus.it.bar_changed.emit()

## Everything his level allows, for nothing (the play word `learn all`, and the bot).
static func learn_all() -> void:
	for id in Rules.abilities(cls):
		var a := Rules.ability(id)
		if a.has("talent"): continue
		var r := 0
		for q: Dictionary in a.ranks: if int(q.level) <= level: r += 1
		if r > int(known.get(id, 0)): _know(id, r)

static func set_bar(i: int, what: String) -> void:
	if i < 0 or i >= BAR: return
	bar[i] = what
	Bus.it.bar_changed.emit()

# ---------------------------------------------------------------- talents

static func points_free() -> int:
	var s := 0
	for t: String in points: s += int(points[t])
	return level - 1 - s
static func talent(id: String) -> int: return int(points.get(id, 0))

static func _may_change() -> String: return "Not while you fight" if Combat.hero and Combat.hero.in_fight else ""

static func put_talent(id: String) -> String:
	var no := Talents.why_not(id)
	if no: return no
	points[id] = talent(id) + 1
	_talents()
	return ""
static func take_talent(id: String) -> String:
	var no := _may_change()
	if no == "": no = Talents.why_stays(id)
	if no: return no
	points[id] = talent(id) - 1
	if points[id] <= 0: points.erase(id)
	_talents()
	return ""
static func reset_talents() -> void:
	if points.is_empty() or _may_change(): return
	points = {}
	_talents()

static func _talents() -> void:
	_given_skills()
	stamp += 1
	Bus.it.talents_changed.emit()
	Bus.it.stats_changed.emit()

## Skills that a talent gives come and go with it; their rank grows with his level by itself.
static func _given_skills() -> void:
	var gone := false
	for id in Rules.abilities(cls):
		var a := Rules.ability(id)
		if not a.has("talent"): continue
		if talent(a.talent) <= 0:
			if known.erase(id):
				for i in bar.size():
					if bar[i] == id:
						bar[i] = ""
						gone = true
			continue
		var r := 0
		for q: Dictionary in a.ranks: if int(q.level) <= level: r += 1
		r = maxi(1, r)
		if int(known.get(id, 0)) != r: _know(id, r)
	if gone: Bus.it.bar_changed.emit()

# ---------------------------------------------------------------- what is saved

static func _give() -> Dictionary:
	var g := {}
	for s: String in gear: g[s] = Items.thin(gear[s])
	var b := []
	for i in bag.size(): if not bag[i].is_empty(): b.append([i, Items.thin(bag[i].item), int(bag[i].n)])
	return {"made": made, "name": name, "cls": cls, "look": look.duplicate(true), "level": level, "xp": xp, "coins": coins, "gear": g, "bag": b, "known": known.duplicate(), "points": points.duplicate(), "bar": bar.duplicate(), "promise": promise.duplicate()}

static func _take(d: Dictionary) -> void:
	_empty()
	made = d.get("made", false)
	name = d.get("name", name)
	cls = d.get("cls", cls)
	look = (d.get("look", {}) as Dictionary).duplicate(true)
	level = clampi(int(d.get("level", 1)), 1, Rules.MAX_LEVEL)
	xp = int(d.get("xp", 0))
	coins = int(d.get("coins", 0))
	for s: String in d.get("gear", {}): if s in SLOTS: gear[s] = Items.whole(d.gear[s])
	for q: Array in d.get("bag", []): if int(q[0]) < BAG: bag[int(q[0])] = {"item": Items.whole(q[1]), "n": int(q[2])}
	known = (d.get("known", {}) as Dictionary).duplicate()
	for id: String in known.keys(): if Rules.ability(id).is_empty(): known.erase(id)
	points = (d.get("points", {}) as Dictionary).duplicate()
	for t: String in points.keys(): if not Talents.rows().has(t) or int(points[t]) > int(Talents.rows()[t].max): points.erase(t)      # a talent that is no more gives its points back
	if points_free() < 0: points = {}
	var again := true
	while again:      # the trees have changed since: what no longer stands by the rules gives its points back, and only that
		again = false
		for t: String in points.keys():
			if not Talents.holds(t):
				points.erase(t)
				again = true
	var b: Array = d.get("bar", [])
	for i in mini(BAR, b.size()): bar[i] = b[i]
	promise = (d.get("promise", {}) as Dictionary).duplicate()
	_given_skills()
	_new_hero()
	Bus.it.talents_changed.emit()
	Bus.it.bar_changed.emit()

## "Level 4 warrior": for the list of saved games.
static func about() -> String: return "%s, level %d %s" % [name, level, cls]
