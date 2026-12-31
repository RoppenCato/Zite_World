class_name Loot
extends RefCounted
## What falls when something falls. Owner: Norm. Curt calls roll once for each that falls: the promises (a piece after so many without, a boss's trinket) are counted here and kept with the sheet.
##   {"coins": 12, "items": [items out of Items.make]}            rank "": as its row says
## Only what his class can wear ever falls (Robin, 2026-12-30).
## of(mob_id): what may fall from it for him who plays, for the Book of Beasts: {"level": [a, b], "leans": ["warrior_hands", ...], "gear": [ids], "odds": {"common": 58.0, ...} percent, "chance": of a piece at all, "things": [{"id", "share"}], "own": [ids only this one has: trinket, bag, mount]}

const CHANCE := 0.11                 ## a piece from an ordinary mob (one in nine)
const PROMISE := 18                  ## so many without one, and the next has it
const HIS := 0.6                     ## so many of ten he can wear at once if there is such a tier; the others may be a level or two ahead of him. All are for his class (Robin, 2026-12-30)
const THINGS := 0.6                  ## a material from so many of ten
const LEANS := 0.6                   ## so many of the pieces of a kind are of the two or three sorts it leans to ("leans" in mobs.json)
const BAGS := 0.004                  ## a bag, from whoever carries bags
const CARRY := ["goblin", "kobold", "human"]
const SOON := 5                      ## while he still wears what a tier behind him made: about so many pieces a level that take its place, the weapon first
const NEAR := 3                      ## only from mobs no more than so many levels under him
const ODDS := {
	"": {"common": 58.0, "uncommon": 30.0, "rare": 9.4, "epic": 2.3, "legendary": 0.3},
	"elite": {"uncommon": 55.0, "rare": 34.0, "epic": 9.5, "legendary": 1.5},
	"rare": {"rare": 78.0, "epic": 19.0, "legendary": 3.0},
	"boss": {"rare": 74.0, "epic": 22.0, "legendary": 4.0}}

static func roll(mob_id: String, level: int, rank: String, dice: RandomNumberGenerator) -> Dictionary:
	var m := Rules.mob(mob_id, level, rank)
	rank = m.rank
	var luck := 1.0 + float(Sheet.stats().luck) / 100.0
	var falls := float(Data.table("curves").get("falls", 1.0))
	var o := {"coins": 0, "items": []}
	if rank != "" or dice.randf() < 0.75: o.coins = maxi(1, roundi(float(m.coins) * Rules.weight(mob_id) * dice.randf_range(0.8, 1.7) * luck))
	match rank:
		"boss":
			for i in 2 + (1 if dice.randf() < 0.5 else 0): o.items.append(piece(level, "boss", dice, i == 0))
			_bag_of(o, m.get("bag", ""), dice)
			var t: String = m.get("trinket", "")
			if t:
				var had := int(Sheet.promise.get(t, 0))
				if dice.randf() < 0.5 or had == 1 or had == 0 and mob_id == "zithrael":      # the last of them keeps nothing back: the heart of the Zite, the first time
					o.items.append(Items.make(t))
					Sheet.promise[t] = 2
				elif had == 0: Sheet.promise[t] = 1
		"rare":
			o.items.append(piece(level, "rare", dice, true, mob_id))
			for t: String in Data.table("trinkets"):
				if not t.begins_with("_") and Data.table("trinkets")[t]["from"] == mob_id and not Sheet.has_any(t): o.items.append(Items.make(t))
		_:
			Sheet.promise.dry = int(Sheet.promise.get("dry", 0)) + 1
			var old := lags() if level >= Sheet.level - NEAR else ([] as Array[String])
			Sheet.promise.late = int(Sheet.promise.get("late", 0)) + 1 if old else 0
			if old and int(Sheet.promise.late) >= wait_for_new():
				Sheet.promise.late = 0
				Sheet.promise.dry = 0
				o.items.append(instead(old, rank, dice))
				return _more(o, m, level, rank, dice)
			var chance := CHANCE * falls * (1.0 + (luck - 1.0) * 0.5) * (2.5 if rank == "elite" else 1.0) * clampf(Rules.weight(mob_id), 0.5, 1.4)
			if int(Sheet.promise.dry) > PROMISE / falls or dice.randf() < chance:
				Sheet.promise.dry = 0
				o.items.append(piece(level, rank, dice, false, mob_id))
			elif dice.randf() < 0.004: _by_chance(o, level, dice)
	return _more(o, m, level, rank, dice)

## A boss's own bag: one in four, and the third time at the latest.
static func _bag_of(o: Dictionary, id: String, dice: RandomNumberGenerator) -> void:
	if id == "": return
	var had := int(Sheet.promise.get(id, 0))      # so often without it; 9: he had one
	if dice.randf() < 0.25 or had == 2:
		o.items.append(Items.make(id))
		Sheet.promise[id] = 9
	elif had < 2: Sheet.promise[id] = had + 1

## The largest bag that somebody of that level carries.
static func bag_for(level: int) -> String:
	var n := 0
	while n < 6 and int(Data.table("goods")["bag_%d" % (n + 1)].level) <= level: n += 1
	return "bag_%d" % n if n > 0 else ""

## What lies there besides: materials, a potion, a bag.
static func _more(o: Dictionary, m: Dictionary, level: int, rank: String, dice: RandomNumberGenerator) -> Dictionary:
	var falls := float(Data.table("curves").get("falls", 1.0))
	var things := THINGS * falls if rank != "boss" else 0.0
	while dice.randf() < things:      # over 1.0: one for certain and perhaps another
		var j := junk(m.get("loot", ""), level, dice)
		if j: o.items.append(Items.make(j))
		things -= 1.0
	if rank == "" and dice.randf() < 0.03 * falls: o.items.append(Items.make(potion(level, dice)))
	if rank != "boss" and m.get("race", "") in CARRY and bag_for(level) and dice.randf() < BAGS * falls: o.items.append(Items.make(bag_for(level)))
	return o

## One piece as somebody of that level drops it, for his class. his: worn already at his level if there is such a tier.
static func piece(level: int, rank: String, dice: RandomNumberGenerator, his := false, mob_id := "") -> Dictionary:
	his = his or dice.randf() < HIS
	var tier := Items.tier_of(level)
	if rank == "" and dice.randf() < 0.2 and not his: tier = maxi(0, tier - 1)
	while his and tier > 0 and Items.tier_level(tier) > Sheet.level and Items.tier_level(tier - 1) >= Sheet.level - 5: tier -= 1
	return Items.make("%s_%02d" % [_kind(Sheet.cls, dice, Rules._row(mob_id).get("leans", [])), tier], rarity(rank, dice), dice)

## The slots in which he has nothing of his own tier yet, worn or in his bag; the weapon first. An epic piece one tier lower is still good enough.
static func lags() -> Array[String]:
	var tier := Items.tier_of(Sheet.level)
	var has := {}
	var great := 0      # two-handed weapons of his tier: who holds two lacks the second as well
	var all: Array = Sheet.gear.values()
	for q: Variant in Sheet.bag: if q: all.append(q.item)
	for i: Dictionary in all:
		if i.get("cls", "") != Sheet.cls or not i.has("tier"): continue
		if tier == 0 and i.slot == "weapon" and i.rarity == "common": continue      # what he set out with: the first one he finds shall be seen
		if int(i.tier) >= tier or int(i.tier) == tier - 1 and i.rarity in ["epic", "legendary"]:
			has[i.slot] = true
			if Sheet._great(i): great += 1
	var both: bool = int(Sheet.gear.get("weapon", {}).get("hands", 1)) == 2
	if both and (not Sheet.two_great() or great > 1): has.offhand = true
	elif both: has.erase("offhand")
	var l: Array[String] = []
	for s: String in ["weapon", "chest", "legs", "head", "shoulders", "hands", "feet", "offhand"]:
		if has.has(s): continue
		l.append(s)
	return l

## So many of his own level he fells until the next of them.
static func wait_for_new() -> int: return clampi(roundi(Rules.kills_in(Sheet.level) / float(SOON)), 3, 14)

## A piece of his own tier for one of the slots that lag behind. A weapon is of the kind he holds: one hand or two.
static func instead(old: Array[String], rank: String, dice: RandomNumberGenerator) -> Dictionary:
	var slot := old[0] if old[0] == "weapon" else old[dice.randi() % old.size()]
	var id := "%s_%s" % [Sheet.cls, slot]
	if slot in ["weapon", "offhand"]:
		var K: Dictionary = Data.table("items").gear.kinds
		var hands := int(Sheet.gear.get("weapon", {}).get("hands", 2))
		if hands == 2 and Sheet.two_great(): slot = "weapon"      # the one for his other hand
		var can: Array = Data.table("classes")[Sheet.cls].kinds.filter(func(k: String) -> bool: return K[k].slot == slot and (slot == "offhand" or int(K[k].hands) == hands))
		if Items.tier_of(Sheet.level) == 0 and slot == "weapon":
			var others: Array = Data.table("classes")[Sheet.cls].kinds.filter(func(k: String) -> bool: return K[k].slot == slot and k != Sheet.gear.get("weapon", {}).get("kind", ""))
			if Sheet.cls == "warrior": can = others
			id = can[dice.randi() % can.size()]
			return Items.make(id + "_00", "uncommon", dice)
		id = can[dice.randi() % can.size()]
	return Items.make("%s_%02d" % [id, Items.tier_of(Sheet.level)], rarity(rank, dice), dice)

## A slot, "weapon" or a kind of weapon as the ids say it: "warrior_hands"; "weapon": every weapon of that class.
static func _sorts(cls: String, lean: String) -> Array:
	var K: Dictionary = Data.table("items").gear.kinds
	if K.has(lean):      # the other class's axe is his wand, its staff his great weapon, its shield his orb
		if K[lean].cls == cls: return [lean]
		return Data.table("classes")[cls].kinds.filter(func(k: String) -> bool: return K[k].slot == K[lean].slot and int(K[k].get("hands", 1)) == int(K[lean].get("hands", 1)))
	if lean in ["weapon", "offhand"]: return Data.table("classes")[cls].kinds.filter(func(k: String) -> bool: return K[k].slot == lean)
	return [cls + "_" + lean]

static func _kind(cls: String, dice: RandomNumberGenerator, leans := []) -> String:
	if leans and dice.randf() < LEANS:
		var can := _sorts(cls, leans[dice.randi() % leans.size()])
		if can: return can[dice.randi() % can.size()]
	if dice.randf() < 0.26:
		var k: Array = Data.table("classes")[cls].kinds
		return k[dice.randi() % k.size()]
	var S: Array[String] = ["head", "shoulders", "chest", "hands", "legs", "feet"]
	return cls + "_" + S[dice.randi() % 6]

static func rarity(rank: String, dice: RandomNumberGenerator) -> String:
	var O: Dictionary = ODDS.get(rank, ODDS[""])
	var x := dice.randf() * 100.0
	for r: String in O:
		x -= O[r]
		if x < 0.0: return r
	return O.keys()[0]

static func junk(kind: String, level: int, dice: RandomNumberGenerator) -> String:
	if kind == "": return ""      # what has nothing of its own to leave (an egg, a tomb of ice)
	var can: Array[String] = []
	var G := Data.table("goods")
	for g: String in G:
		if G[g] is Dictionary and G[g].get("loot", "") == kind and level >= int(G[g].levels[0]) and level <= int(G[g].levels[1]): can.append(g)
	return can[dice.randi() % can.size()] if can else ""

## The potion for a level: "potion_health_3"; magicians find mana as well.
static func potion(level: int, dice: RandomNumberGenerator = null, kind := "") -> String:
	if kind == "": kind = "mana" if Sheet.cls == "magician" and dice and dice.randf() < 0.5 else "health"
	return "potion_%s_%d" % [kind, size(level)]
## Which of the six sizes of potion, food and drink suits a level.
static func size(level: int) -> int:
	var i := 1
	while i < 6 and int(Data.table("goods")["potion_health_%d" % (i + 1)].level) <= level: i += 1
	return i

## The trinkets of quests that he left lying (he picked something else, or never went): now and then one he has not, from LATE levels after it on.
const LATE := 10
static func _by_chance(o: Dictionary, level: int, dice: RandomNumberGenerator) -> void:
	var can: Array[String] = []
	var T := Data.table("trinkets")
	for t: String in T:
		if T[t] is Dictionary and T[t]["from"] == "quest" and int(T[t].level) + LATE <= level and not Sheet.has_any(t): can.append(t)
	if can: o.items.append(Items.make(can[dice.randi() % can.size()]))

# ---------------------------------------------------------------- the Book of Beasts

static func of(mob_id: String) -> Dictionary:
	var m := Rules._row(mob_id)
	if m.is_empty(): return {}
	var rank: String = m.get("rank", "")
	var l := _levels(mob_id, m)
	var falls := float(Data.table("curves").get("falls", 1.0))
	var o := {"level": l, "leans": [], "gear": [], "odds": (ODDS.get(rank, ODDS[""]) as Dictionary).duplicate(), "chance": 1.0, "things": [], "own": []}
	if rank == "": o.chance = CHANCE * falls * clampf(Rules.weight(mob_id), 0.5, 1.4)
	for q: String in m.get("leans", []): o.leans.append_array(_sorts(Sheet.cls, q))
	for t in range(Items.tier_of(l[0]), Items.tier_of(l[1]) + 1):
		for q: String in ["weapon", "offhand", "head", "shoulders", "chest", "hands", "legs", "feet"]: for k: String in _sorts(Sheet.cls, q): o.gear.append("%s_%02d" % [k, t])
	if rank != "boss":
		var G := Data.table("goods")
		var can: Array = G.keys().filter(func(g: String) -> bool: return G[g] is Dictionary and G[g].get("loot", "") == m.get("loot", "") and int(G[g].levels[0]) <= l[1] and int(G[g].levels[1]) >= l[0])
		for g: String in can: o.things.append({"id": g, "share": minf(1.0, THINGS * falls) / can.size()})
		if rank == "": o.things.append({"id": potion(l[0]), "share": 0.03 * falls})
		if m.get("race", "") in CARRY and bag_for(l[1]): o.things.append({"id": bag_for(l[1]), "share": BAGS * falls})
	var T := Data.table("trinkets")
	for t: String in T: if T[t] is Dictionary and T[t]["from"] == mob_id: o.own.append(t)
	if m.has("bag"): o.own.append(m.bag)
	return o

## From which level to which it lives in the world.
static func _levels(mob_id: String, m: Dictionary) -> Array:
	if m.has("level"): return [int(m.level), int(m.level)]
	var a := 99
	var b := 0
	for q: Dictionary in Data.table("zones").areas:
		for w: Dictionary in q.get("mobs", []):
			if w.id != mob_id: continue
			a = mini(a, int(w.levels[0]))
			b = maxi(b, int(w.levels[1]))
	return [a, b] if b > 0 else [1, 1]
