class_name Bag
extends RefCounted
## What he has: PLACES places, of which the first ten are the belt (keys 1 to 0), what he wears (`gear`), and his coins. What things there are is a table: game/data/items.json.
##
##   Bag.give("apple", 3) -> int      how many there was no room for;   a row of its own, as a monster leaves it: Bag.give({"it": "sword", "name": "Sword of the wolf", "rare": "rare", "sums": {"blow": 14}, "level": 4})
##   Bag.has("apple") -> int          Bag.take("apple", 2) -> bool          Bag.coins
##   Bag.use(i)                       puts it on, eats it, or takes it in hand: what the row says
##   Bag.sum("blow") -> float         what all he wears adds up to (the hero asks by itself)
##   Bag.changed (signal: Bag.tell.changed.connect(...))      after every change
##   Bag.uses.scroll = func(q): ...   what happens when a thing of that sort is used; true: one is used up.  Bag.may = func(q) -> String      why he may not wear it ("Needs level 5"), "" when he may
##
## A thing in a place is a Dictionary: {"it": its row in items.json, "n": how many} and whatever of its own it has, which goes before the row's (Bag.row). It is kept in the save as it is.

class Teller extends RefCounted:
	signal changed

const PLACES := 40
const BELT := 10
## Where on him a thing goes, by its sort, and the faint picture of an empty place.
const GEAR := {"head": "helm", "neck": "necklace", "body": "tunic", "cloak": "cloak", "hands": "gloves", "ring": "ring", "legs": "trousers", "feet": "boots", "hand": "sword", "off": "shield"}
const SORTS := {"weapon": "hand", "shield": "off"}

static var tell := Teller.new()
static var places: Array[Dictionary] = []
static var gear := {}
static var coins := 0
static var uses := {}
static var may := func(_q: Dictionary) -> String: return ""
static var _wait := {}                 ## sort -> [seconds left, of]
static var _at := 0.0

static func start() -> void:
	places.clear()
	for i in PLACES: places.append({})
	gear = {}
	coins = 0
	_wait.clear()
	uses.clear()
	may = func(_q: Dictionary) -> String: return ""
	tell = Teller.new()
	uses["food"] = _eat
	var h: Hero = Main.it.hero
	if h:
		_from_him(h)
		h.adds.append(func(n: String) -> float: return sum(n))
	var B: Dictionary = Ui.idea.get("bag", table().get("_begin", {}))
	for n: String in B:
		if n == "coins": coins = int(B[n])
		else: _lay_in({"it": n, "n": int(B[n])})
	Save.keep("bag", func() -> Dictionary: return {"places": places.duplicate(true), "gear": gear.duplicate(true), "coins": coins}, func(d: Dictionary) -> void:
		places.assign(d.places.duplicate(true))
		places.resize(PLACES)
		for i in PLACES: if not places[i] is Dictionary: places[i] = {}
		gear = d.gear.duplicate(true)
		coins = int(d.coins)
		_dress()
		tell.changed.emit())

static func table() -> Dictionary: return Data.table("items")

## A thing with all that is known of it: its own, then its row's.
static func row(q: Dictionary) -> Dictionary:
	if q.is_empty(): return {}
	var r: Dictionary = (table().get(q.get("it", ""), {}) as Dictionary).merged(q, true)
	if not r.has("name"): r.name = str(q.get("it", "")).capitalize()
	if not r.has("icon"): r.icon = str(q.get("it", ""))
	return r

static func where(q: Dictionary) -> String:
	var s := str(row(q).get("sort", ""))
	return SORTS.get(s, s if GEAR.has(s) else "")

## "Two-handed axe", "Worn on the head": what the row says ("kind"), or its sort.
static func sort_words(q: Dictionary) -> String: return str(q.get("kind", {"head": "Head", "neck": "Neck", "body": "Body", "cloak": "Cloak", "hands": "Hands", "ring": "Ring", "legs": "Legs", "feet": "Feet", "weapon": "Weapon", "shield": "Shield", "food": "To eat or drink", "stuff": ""}.get(q.get("sort", ""), str(q.get("sort", "")))))

static func worn_like(q: Dictionary) -> Dictionary:
	var w := where(q)
	return row(gear[w]) if w and gear.has(w) and not is_same(gear[w], q) and gear[w] != _bare(q) else {}

static func _bare(q: Dictionary) -> Dictionary:
	var o := q.duplicate()
	for k: String in ["foot", "price"]: o.erase(k)
	return o

static func sum(n: String) -> float:
	var t := 0.0
	for w: String in gear: t += float(row(gear[w]).get("sums", {}).get(n, 0.0))
	return t

# ---- in and out ----

static func give(what: Variant, n := 1, tells := true) -> int:
	var q: Dictionary = what.duplicate(true) if what is Dictionary else {"it": str(what), "n": n}
	if not q.has("n"): q.n = n
	var r := row(q)
	var left := _lay_in(q)
	if tells and left < int(r.n): Ui.got(r.name, r.icon, int(r.n) - left, r.get("rare", "common"))
	if tells and left: Ui.say("The bag is full", "bad")
	tell.changed.emit()
	return left

static func _lay_in(q: Dictionary) -> int:
	var n := int(q.get("n", 1))
	var most := int(row(q).get("stack", 1))
	if most > 1:
		for p in places:
			if p.is_empty() or not _same(p, q): continue
			var m := mini(n, most - int(p.n))
			if m <= 0: continue
			p.n = int(p.n) + m
			n -= m
			if n == 0: return 0
	var order := range(BELT, PLACES) + range(BELT)
	if row(q).get("belt", false): order = range(PLACES)
	for i: int in order:
		if not places[i].is_empty(): continue
		var p := q.duplicate(true)
		p.n = mini(n, most)
		places[i] = p
		n -= int(p.n)
		if n == 0: return 0
	return n

static func _same(a: Dictionary, b: Dictionary) -> bool:
	if a.size() != b.size(): return false
	for k: String in a: if k != "n" and (not b.has(k) or a[k] != b[k]): return false
	return true

static func has(n: String) -> int:
	var t := 0
	for p in places: if p.get("it", "") == n: t += int(p.n)
	return t

static func take(n: String, many := 1) -> bool:
	if has(n) < many: return false
	for p in places:
		if p.get("it", "") != n: continue
		var m := mini(many, int(p.n))
		p.n = int(p.n) - m
		many -= m
		if p.n == 0: p.clear()
		if many == 0: break
	tell.changed.emit()
	return true

static func pay(n: int) -> bool:
	if coins < n: return false
	coins -= n
	tell.changed.emit()
	return true

static func earn(n: int, at: Variant = null) -> void:
	coins += n
	if at is Vector3: Ui.number(at, "+%d" % n, "coin")
	Snd.play("coin", 0.6)
	tell.changed.emit()

static func move(a: int, b: int) -> void:
	if a == b: return
	var most := int(row(places[a]).get("stack", 1))
	if most > 1 and not places[b].is_empty() and _same(places[a], places[b]):
		var m := mini(int(places[a].n), most - int(places[b].n))
		places[b].n = int(places[b].n) + m
		places[a].n = int(places[a].n) - m
		if places[a].n == 0: places[a] = {}
	else:
		var q := places[a]
		places[a] = places[b]
		places[b] = q
	tell.changed.emit()

static func drop(i: int) -> void:
	places[i] = {}
	tell.changed.emit()

## Like with like, the best first; the belt is left as it is.
static func sort() -> void:
	var l: Array = []
	for i in range(BELT, PLACES):
		if not places[i].is_empty(): l.append(places[i])
		places[i] = {}
	var order := ["weapon", "shield", "head", "neck", "body", "cloak", "hands", "ring", "legs", "feet", "food", "stuff"]
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var x := row(a)
		var y := row(b)
		var i := order.find(x.get("sort", "stuff"))
		var j := order.find(y.get("sort", "stuff"))
		return i < j if i != j else float(x.get("price", 0)) > float(y.get("price", 0)) if x.get("price", 0) != y.get("price", 0) else x.name < y.name)
	for q: Dictionary in l: _lay_in(q)
	tell.changed.emit()

# ---- on him ----

## Puts on what lies in a place; what he had on comes back there. where_: a certain place on him.
static func wear(i: int) -> bool:
	var q := places[i]
	var w := where(q)
	if w == "": return false
	var no: String = may.call(row(q))
	if no:
		Ui.say(no, "bad")
		return false
	var old: Dictionary = gear.get(w, {})
	var out := {}
	if w == "hand" and row(q).get("both", false) and gear.has("off"): out = gear.off      # both hands on it: the shield goes into the bag
	elif w == "off" and gear.has("hand") and row(gear.hand).get("both", false): out = gear.hand
	places[i] = old
	gear[w] = q
	if not out.is_empty():
		gear.erase("off" if w == "hand" else "hand")
		_lay_in(out)
	Snd.play("armour_on" if w in ["body", "legs", "hands", "feet"] else "helm_on" if w == "head" else "take", 0.6)
	_dress()
	tell.changed.emit()
	return true

static func strip(w: String, to := -1) -> bool:
	if not gear.has(w): return false
	if to >= 0 and places[to].is_empty(): places[to] = gear[w]
	elif _lay_in(gear[w]):
		Ui.say("The bag is full", "bad")
		return false
	gear.erase(w)
	_dress()
	tell.changed.emit()
	return true

## What his gear says he has on and in hand.
static func _dress() -> void:
	var h: Hero = Main.it.hero
	if h == null: return
	var on := []
	var dye := {}
	for w: String in gear:
		var r := row(gear[w])
		if not r.has("wear"): continue
		on.append(r.wear)
		if r.has("tint"): dye[r.wear] = r.tint
	h.dress(on, dye)
	h.wield(row(gear.hand).get("weapon", "") if gear.has("hand") else "", row(gear.off).get("shield", "") if gear.has("off") else "")

## He begins with what the idea gave him: the rows of items.json that are what he has on.
static func _from_him(h: Hero) -> void:
	var T := table()
	for n: String in T:
		if n.begins_with("_"): continue
		var r: Dictionary = T[n]
		var w := where({"it": n})
		if w == "" or gear.has(w) or r.has("rare") or r.has("tint"): continue
		if r.has("weapon") and r.weapon == h.weapon or r.has("shield") and h.shield and r.shield == h.shield or r.has("wear") and r.wear in h.wear: gear[w] = {"it": n, "n": 1}

static func use(i: int) -> void:
	var q := places[i]
	if q.is_empty(): return
	var r := row(q)
	if where(q):
		wear(i)
		return
	var s := str(r.get("sort", ""))
	if not uses.has(s) or waits(s) > 0.0: return
	if uses[s].call(r):
		if r.has("wait"): _wait[s] = [Main.it.now() + float(r.wait), float(r.wait)]
		q.n = int(q.n) - 1
		if q.n <= 0: places[i] = {}
		tell.changed.emit()

static func waits(s: String) -> float: return maxf(0.0, float(_wait[s][0]) - Main.it.now()) if _wait.has(s) else 0.0

static func _eat(r: Dictionary) -> bool:
	var h: Hero = Main.it.hero
	var S: Dictionary = r.get("sums", {})
	if S.has("heal"):
		if h.hp >= h.hp_max and not S.has("breath"): return false
		h.heal(float(S.heal))
		Ui.number(h.at + Vector3(0, 1.9, 0), "+%d" % int(S.heal), "heal")
	if S.has("breath"): h.breath = minf(h.breath_max, h.breath + float(S.breath))
	Snd.play("take", 0.7)
	return true

## What the belt shows in its place.
static func on_belt(i: int) -> Dictionary:
	var q := places[i] if i < places.size() else {}
	if q.is_empty(): return {}
	var r := row(q)
	var s := str(r.get("sort", ""))
	if _wait.has(s) and waits(s) > 0.0: r = r.merged({"left": waits(s), "of": _wait[s][1]}, true)
	return r
