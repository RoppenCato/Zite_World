class_name Craft
extends RefCounted
## What a smith, a tailor and a scribe make for him out of what falls. Owner: Norm. data/recipes.json: the materials of each tier for each of the three, and how many a piece wants.
## What others may call is written here first, and stays.
##   list(who, cls)     [{"id", "item": the whole item, "needs": [{"id", "n", "have"}], "coins", "why": "" or a short reason}]      who: "smith", "tailor", "scribe"; only what that class can use, by level
##   make(id)           pays, takes the materials, lays it in the bag, tells Bus.crafted; why not, or ""
##   needs(id)          [{"id", "n"}]      coins(id)      who_makes(id) "smith"      users(material) ["smith", "tailor"]: who can use it      made_of(material): the ids of what it goes into

static func _r() -> Dictionary: return Data.table("recipes")

static func ids(who: String) -> Array[String]:
	var o: Array[String] = []
	if not _r().who.has(who): return o
	for b: String in _r().bags: if who == "tailor": o.append(b)
	for t in range(1, 13): for k: String in _r().who[who].makes: o.append("made_%s_%02d" % [k, t])
	return o

static func list(who: String, cls: String) -> Array:
	var L := []
	for id in ids(who):
		var i := Items.make(id)
		if i.cls != "" and i.cls != cls: continue
		var n := needs(id)
		for q: Dictionary in n: q.have = Sheet.count(q.id)
		L.append({"id": id, "item": i, "needs": n, "coins": coins(id), "why": why_not(id)})
	L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return at_level(a.id) < at_level(b.id))
	return L

static func who_makes(id: String) -> String:
	for w: String in _r().who: if id in ids(w): return w
	return ""

## The level it is made at.
static func at_level(id: String) -> int: return int(Data.table("goods")[id].level) if _r().bags.has(id) else Items.tier_level(int(id.right(2)))

static func needs(id: String) -> Array:
	var o := []
	if _r().bags.has(id):
		for m: String in _r().bags[id]: o.append({"id": m, "n": int(_r().bags[id][m])})
		return o
	var who := who_makes(id)
	if who == "": return o
	var W: Dictionary = _r().who[who]
	var mats: Array = W.mats[int(id.right(2)) - 1]
	var n: Array = W.makes[id.trim_prefix("made_").left(-3)]
	for i in n.size(): if int(n[i]) > 0: o.append({"id": mats[i], "n": int(n[i])})
	return o

## So many coins for the work: hangs on how much goes into it.
static func coins(id: String) -> int:
	var n := 0
	for q: Dictionary in needs(id): n += int(q.n)
	return maxi(1, roundi(Rules.coins(at_level(id)) * float(_r().work) * n))

static func why_not(id: String) -> String:
	var n := needs(id)
	if n.is_empty(): return "Nobody can make that"
	var i := Items.make(id)
	if i.cls != "" and i.cls != Sheet.cls: return Sheet.why_not(i)
	if at_level(id) > Sheet.level: return "Needs level %d" % at_level(id)
	for q: Dictionary in n: if Sheet.count(q.id) < int(q.n): return "Not enough materials"
	if Sheet.coins < coins(id): return "Not enough coins"
	return ""

static func make(id: String) -> String:
	var no := why_not(id)
	if no: return no
	var i := Items.make(id)
	var was := Sheet._as_it_is()
	for q: Dictionary in needs(id): Sheet._out(q.id, int(q.n))
	if Sheet.bag_free() < 1: return Sheet._back(was, "Your bag is full")
	for q: Dictionary in needs(id): Bus.it.lost.emit(Items.make(q.id), int(q.n))
	Sheet.gain_coins(-coins(id))
	Sheet.give(i)
	Bus.it.crafted.emit(i)
	return ""

static func users(material: String) -> Array[String]:
	var o: Array[String] = []
	for w: String in _r().who: if _r().who[w].mats.any(func(m: Array) -> bool: return material in m) and not w in o: o.append(w)
	if not "tailor" in o and _r().bags.values().any(func(b: Dictionary) -> bool: return b.has(material)): o.append("tailor")
	return o

static func made_of(material: String) -> Array[String]:
	var o: Array[String] = []
	for w: String in _r().who: for id in ids(w): if needs(id).any(func(q: Dictionary) -> bool: return q.id == material): o.append(id)
	return o
