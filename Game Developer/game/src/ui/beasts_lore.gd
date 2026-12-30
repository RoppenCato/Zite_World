class_name UiBeastLore
extends RefCounted
## What the Book of Beasts knows: who lives in which land, how many he has felled, what each of them leaves, and who leaves gloves. It draws nothing. Owner: Vera.
##   start()                          once, by Ui, before a save is read
##   lands() all() row(id) levels(id) homes(id) line(id) race(id) named(id) -> ["Skarn", "the Crystal Colossus"]
##   felled(id) known(id)             Sheet's count;  news(): felled for the first time and not yet looked at in the book;  see(id): now he has
##   loot(id)                         Loot.of for his class;  users(material) -> ["smith", "tailor"]
##   find("gloves 20") find_item(id) -> [{"id", "things": [ids], "off": levels from his own}], the nearest to his level first
##   test("green_slime", 57)          so many felled, for a picture

const RACES := {"fae": "Fae", "seafolk": "Sea folk", "giantkin": "Giantkin", "lizardman": "Scaleback"}
const RIBBONS := [10, 50, 100, 500]
const CLOTH := ["uncommon", "rare", "epic", "legendary"]      ## a ribbon has the colour of a rarity: he knows that ladder already
## what people call a thing, beside its own name
const CALLED := {"head": "head helm helmet hat hood cap crown", "shoulders": "shoulders shoulder pauldrons mantle", "chest": "chest robe breastplate armour vest", "hands": "hands hand gloves glove gauntlets mitts", "legs": "legs trousers pants greaves",
	"feet": "feet foot boots boot shoes sandals", "sword": "weapon sword blade one-handed", "axe": "weapon axe one-handed", "mace": "weapon mace hammer one-handed", "greatsword": "weapon greatsword sword two-handed", "greataxe": "weapon greataxe axe two-handed",
	"greatmace": "weapon greatmace mace hammer two-handed", "shield": "shield offhand", "staff": "weapon staff two-handed", "wand": "weapon wand", "orb": "orb offhand", "trinket": "trinket", "bag": "bag bags", "mount": "mount", 
	"material": "material crafting", "potion": "potion", "scroll": "scroll page"}

static var seen := {}                ## who has filled with colour before his eyes already
static var _lands: Array = []
static var _all: Array[String] = []
static var _loot := {}
static var _loot_cls := ""
static var _things := {}
static var _news: Array[String] = []
static var _news_at := -1

static func start() -> void:
	seen = {}
	_loot.clear()
	_things.clear()
	_news_at = -1
	if not Bus.it.made.is_connected(_anew): Bus.it.made.connect(_anew)
	Save.keep("beasts", func() -> Dictionary: return {"seen": seen.keys()}, func(d: Dictionary) -> void:
		seen = {}
		for id: Variant in d.get("seen", []): seen[str(id)] = true
		_news_at = -1)

## Another hero stands there: who waits is reckoned anew.
static func _anew() -> void: _news_at = -1

# ---------------------------------------------------------------- who lives where

## [{"id", "name", "short", "levels", "mobs": [ids by level], "rare": id or "", "bosses": [ids by level]}], the easiest land first; a land where nobody is hunted has no page.
static func lands() -> Array:
	if _lands: return _lands
	for z: Dictionary in Zones.zones():
		var o := {"id": z.id, "name": z.name, "short": str(z.name).trim_prefix("The ").get_slice(" ", 0) if not z.id == "goldsands" else str(z.name), "levels": z.levels, "mobs": [], "rare": "", "bosses": []}
		for a: Dictionary in Zones.areas():
			if a.zone != z.id: continue
			for m: Dictionary in a.get("mobs", []): if not m.id in o.mobs: o.mobs.append(m.id)
			if a.get("rare") is Dictionary: o.rare = a.rare.id
			if a.get("boss", "") is String and a.get("boss", ""): o.bosses.append(a.boss)
		if o.mobs.is_empty() and o.bosses.is_empty(): continue
		var by := func(a: String, b: String) -> bool: return levels(a)[0] + levels(a)[1] * 0.01 < levels(b)[0] + levels(b)[1] * 0.01
		o.mobs.sort_custom(by)
		o.bosses.sort_custom(by)
		_lands.append(o)
	_lands.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a.levels[0]) < int(b.levels[0]))
	return _lands

static func all() -> Array[String]:
	if _all.is_empty():
		for l: Dictionary in lands():
			for id: String in l.mobs + ([l.rare] if l.rare else []) + l.bosses: if not id in _all: _all.append(id)
	return _all

static func of_land(id: String) -> Array:
	for l: Dictionary in lands(): if l.id == id: return l.mobs + ([l.rare] if l.rare else []) + l.bosses
	return []

static func row(id: String) -> Dictionary:
	for t: String in ["mobs", "bosses"]:
		var r: Variant = Data.table(t).get(id)
		if r is Dictionary: return r
	return {}

static func is_boss(id: String) -> bool: return Data.table("bosses").get(id) is Dictionary
static func is_rare(id: String) -> bool: return str(row(id).get("rank", "")) == "rare"
static func homes(id: String) -> Array: return Zones.homes(id)
static func land(id: String) -> String:
	var h := homes(id)
	return str(h[0].zone) if h else ""

static func levels(id: String) -> Array:
	var lo := 99
	var hi := 0
	for h: Dictionary in homes(id):
		lo = mini(lo, int(h.levels[0]))
		hi = maxi(hi, int(h.levels[1]))
	return [lo, hi] if hi else [1, 1]

static func level_words(id: String) -> String:
	var l := levels(id)
	return "Level %d to %d" % l if l[0] != l[1] else "Level %d" % l[0]

static func race(id: String) -> String:
	var r := str(row(id).get("race", ""))
	return RACES.get(r, r.capitalize())

static func line(id: String) -> String: return str(Data.table("beasts").get(id, ""))

## The name as it is called, and what stands behind it: "Skarn", "the Crystal Colossus".
static func named(id: String) -> Array:
	var n := str(row(id).get("name", id))
	if is_boss(id):
		for cut: String in [", ", " the "]:
			var i := n.find(cut)
			if i > 0: return [n.left(i), n.substr(i + cut.length()) if cut == ", " else "the " + n.substr(i + 5)]
	return [n, ""]

# ---------------------------------------------------------------- how many

static func felled(id: String) -> int: return int(Sheet.felled.get(id, 0))
static func known(id: String) -> bool: return felled(id) > 0
static func ribbons(id: String) -> int: return RIBBONS.filter(func(n: int) -> bool: return felled(id) >= n).size()

## Felled for the first time, and he has not looked since. Asked every frame by the small button: reckoned anew only when somebody new was felled.
static func news() -> Array[String]:
	var n := Sheet.felled.size() * 1000 + seen.size()
	if n != _news_at:
		_news_at = n
		_news.clear()
		for id: String in all(): if known(id) and not seen.has(id): _news.append(id)
	return _news

static func see(id: String) -> void:
	seen[id] = true
	_news_at = -1

static func test(id: String, n: int, looked := true) -> void:
	for q: String in all() if id == "all" else [id]:
		if n > 0: Sheet.felled[q] = n
		else: Sheet.felled.erase(q)
		if looked and n > 0: seen[q] = true
		else: seen.erase(q)
	_news_at = -1

# ---------------------------------------------------------------- what they leave

static func loot(id: String) -> Dictionary:
	if _loot_cls != Sheet.cls:
		_loot.clear()
		_loot_cls = Sheet.cls
	if not _loot.has(id):
		_loot[id] = Loot.of(id)
	return _loot[id]

## Of a thing as it is to be shown: the plainest there is of it.
static func thing(id: String) -> Dictionary:
	if not _things.has(id): _things[id] = Items.make(id)
	return _things[id]

## The colour the plainest piece of this one has.
static func plainest(id: String) -> String:
	var odds: Dictionary = loot(id).get("odds", {})
	for r: String in Items.RARITY: if float(odds.get(r, 0.0)) > 0.0: return r
	return "common"

## The pieces for his class: those it leans to first, the rest after them.
static func pieces(id: String) -> Array:
	var L := loot(id)
	var mine: Array = L.get("gear", []).filter(func(g: String) -> bool: return thing(g).get("cls", "") in ["", Sheet.cls])
	var first := mine.filter(func(g: String) -> bool: return leans(id, g))
	return [first, mine.filter(func(g: String) -> bool: return not g in first)]

static func leans(id: String, gear: String) -> bool:
	return (loot(id).get("leans", []) as Array).any(func(k: String) -> bool: return gear == k or gear.begins_with(k + "_") and gear.trim_prefix(k + "_").is_valid_int())

## Which of the craftsmen can do something with a material.
static func users(material: String) -> Array: return Craft.users(material)

# ---------------------------------------------------------------- the search

static var _said := {}
static func _words(id: String) -> String:
	if not _said.has(id): _said[id] = _all_words(id)
	return _said[id]
static func _all_words(id: String) -> String:
	var i := thing(id)
	var kind := str(i.get("kind", ""))
	var o := " " + str(i.get("name", "")).to_lower() + " "
	for k: String in [str(i.get("slot", "")), kind]: o += str(CALLED.get(k, k)) + " "
	return o.replace("'", "")

## One creature more is read for the search; false: all of them are. The book asks once a frame while it is open, so that the first letter typed finds everything ready.
static var _read_to := 0
static func read_on() -> bool:
	if _loot_cls != Sheet.cls: _read_to = 0
	if _read_to >= all().size(): return false
	for g: Array in _leaves(all()[_read_to]): for q: String in g: _words(q)
	_read_to += 1
	return true

## Everything one of them leaves: [ids of pieces for his class, ids of the rest].
static func _leaves(id: String) -> Array:
	var p := pieces(id)
	var L := loot(id)
	return [p[0] + p[1], (L.get("things", []) as Array).map(func(t: Dictionary) -> String: return str(t.id)) + L.get("own", [])]

static func off(id: String) -> int:
	var l := levels(id)
	return maxi(0, maxi(int(l[0]) - Sheet.level, Sheet.level - int(l[1])))

static func find(words: String) -> Array:
	var said: Array[String] = []
	var level := 0
	for w: String in words.to_lower().replace("'", "").replace(",", " ").split(" ", false):
		if w.is_valid_int(): level = clampi(int(w), 1, 60)
		elif not w in ["level", "lvl", "the", "of", "a", "for"]: said.append(w)
	if said.is_empty() and level == 0: return []
	var o := []
	for id: String in all():
		var things := []
		var sure := false
		var L := _leaves(id)
		for g: String in L[0]:
			if level and int(thing(g).level) != Items.tier_level(Items.tier_of(level)): continue
			if said.is_empty() or _all_in(said, _words(g)):
				things.append(g)
				sure = sure or leans(id, g) or is_boss(id)      # a boss leaves two or three, of any kind
		for g: String in L[1]:
			if said and _all_in(said, _words(g)) and (level == 0 or level >= int(levels(id)[0]) and level <= int(levels(id)[1])):
				things.append(g)
				sure = true
		var there: bool = level == 0 or level >= int(levels(id)[0]) and level <= int(levels(id)[1])
		var name_: bool = said and there and _all_in(said, " " + race(id).to_lower() + (" " + str(row(id).get("name", "")).to_lower().replace("'", "") if known(id) else "") + " ")      # the name of one he has not met is not given away
		if things or name_: o.append({"id": id, "things": things, "off": off(id), "sure": sure or name_, "named": name_})
	return _sorted(o)

static func find_item(item: String) -> Array:
	var o := []
	for id: String in all():
		var L := _leaves(id)
		if item in L[1]: o.append({"id": id, "things": [item], "off": off(id), "sure": true, "named": false})
		elif item in L[0]: o.append({"id": id, "things": [item], "off": off(id), "sure": leans(id, item) or is_boss(id), "named": false})
	return _sorted(o)

## Whoever leans to a thing is worth going out for; those who have it only now and then are told only when there is nobody else.
static func _sorted(o: Array) -> Array:
	if o.any(func(q: Dictionary) -> bool: return q.sure): o = o.filter(func(q: Dictionary) -> bool: return q.sure)
	o.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if a.named != b.named: return a.named
		if a.off != b.off: return a.off < b.off
		return levels(a.id)[0] < levels(b.id)[0] if levels(a.id)[0] != levels(b.id)[0] else a.id < b.id)
	return o

static func _all_in(said: Array[String], words: String) -> bool:
	for w in said: if not words.contains(" " + w) and not (w.length() > 3 and w.ends_with("s") and words.contains(" " + w.left(-1))): return false
	return true

# ---------------------------------------------------------------- the pictures

static var _pics := {}
## The still picture of one, read beside the game: null until it is there. now: whoever cannot wait.
static func pic(id: String, now := false) -> Texture2D: return _read("res://ui/beasts/%s.webp" % id, now)
static func view(land_: String, now := false) -> Texture2D: return _read("res://ui/beasts/land_%s.webp" % land_, now)

static func _read(f: String, now: bool) -> Texture2D:
	var q: Variant = _pics.get(f)
	if q is Texture2D: return q
	if q == null and not ResourceLoader.exists(f): return null
	if now:
		_pics[f] = ResourceLoader.load_threaded_get(f) if q else load(f)
		return _pics[f]
	if q == null:
		_pics[f] = "asked"
		ResourceLoader.load_threaded_request(f)
	elif ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_LOADED: _pics[f] = ResourceLoader.load_threaded_get(f)
	return _pics[f] if _pics[f] is Texture2D else null

## The book is shut: only the pictures of the land it was open at stay in memory.
static func let_go(but: String) -> void:
	var L := of_land(but)
	for f: String in _pics.keys(): if _pics[f] is Texture2D and not f.get_file().get_basename() in L: _pics.erase(f)
