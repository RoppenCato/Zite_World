class_name Loot
extends RefCounted
## What falls when something falls. Owner: Norm. Curt calls roll once for each that falls: the promises (a piece after so many without, a boss's trinket) are counted here and kept with the sheet.
##   {"coins": 12, "items": [items out of Items.make]}            rank "": as its row says

const CHANCE := 0.11                 ## a piece from an ordinary mob (one in nine)
const PROMISE := 18                  ## so many without one, and the next has it
const HIS := 0.6                     ## so many of ten are for his class
const JUNK := 0.38
const ODDS := {
	"": {"common": 58.0, "uncommon": 30.0, "rare": 9.4, "epic": 2.3, "legendary": 0.3},
	"elite": {"uncommon": 55.0, "rare": 34.0, "epic": 9.5, "legendary": 1.5},
	"rare": {"rare": 78.0, "epic": 19.0, "legendary": 3.0},
	"boss": {"uncommon": 34.0, "rare": 46.0, "epic": 17.0, "legendary": 3.0}}

static func roll(mob_id: String, level: int, rank: String, dice: RandomNumberGenerator) -> Dictionary:
	var m := Rules.mob(mob_id, level, rank)
	rank = m.rank
	var luck := 1.0 + float(Sheet.stats().luck) / 100.0
	var o := {"coins": 0, "items": []}
	if rank != "" or dice.randf() < 0.75: o.coins = maxi(1, roundi(float(m.coins) * Rules.weight(mob_id) * dice.randf_range(0.8, 1.7) * luck))
	match rank:
		"boss":
			for i in 2 + (1 if dice.randf() < 0.5 else 0): o.items.append(piece(level, "boss", dice, i == 0))
			var t: String = m.get("trinket", "")
			if t:
				var had := int(Sheet.promise.get(t, 0))
				if dice.randf() < 0.5 or had == 1: 
					o.items.append(Items.make(t))
					Sheet.promise[t] = 2
				elif had == 0: Sheet.promise[t] = 1
			if mob_id == "zithrael" and Sheet.count("mount_starwyrm") == 0: o.items.append(Items.make("mount_starwyrm"))
		"rare":
			o.items.append(piece(level, "rare", dice, true))
			for t: String in Data.table("trinkets"):
				if not t.begins_with("_") and Data.table("trinkets")[t]["from"] == mob_id and not Sheet.has_any(t): o.items.append(Items.make(t))
		_:
			Sheet.promise.dry = int(Sheet.promise.get("dry", 0)) + 1
			var chance := CHANCE * (1.0 + (luck - 1.0) * 0.5) * (2.5 if rank == "elite" else 1.0) * clampf(Rules.weight(mob_id), 0.5, 1.4)
			if int(Sheet.promise.dry) > PROMISE or dice.randf() < chance:
				Sheet.promise.dry = 0
				o.items.append(piece(level, rank, dice))
			elif dice.randf() < 0.004: _by_chance(o, level, dice)
	if rank != "boss" and dice.randf() < JUNK:
		var j := junk(m.get("loot", ""), level, dice)
		if j: o.items.append(Items.make(j))
	if rank == "" and dice.randf() < 0.03: o.items.append(Items.make(potion(level, dice)))
	return o

## One piece as somebody of that level drops it. his: for his class and worn already at his level if there is such a tier.
static func piece(level: int, rank: String, dice: RandomNumberGenerator, his := false) -> Dictionary:
	his = his or dice.randf() < HIS
	var tier := Items.tier_of(level)
	if rank == "" and dice.randf() < 0.2 and not his: tier = maxi(0, tier - 1)
	while his and tier > 0 and Items.tier_level(tier) > Sheet.level and Items.tier_level(tier - 1) >= Sheet.level - 5: tier -= 1
	var cls: String = Sheet.cls if his else ("warrior" if dice.randf() < 0.5 else "magician")
	return Items.make("%s_%02d" % [_kind(cls, dice), tier], rarity(rank, dice), dice)

static func _kind(cls: String, dice: RandomNumberGenerator) -> String:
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
