class_name Sheet
extends RefCounted
## Who the hero is: name, class, look, level, talents, what he knows, wears and carries. This is what is saved. Owner: Norm. Whatever changes here is told through Bus.
## What others may call is written here first, and stays.
## Two great weapons (Warcrime): everybody asks two_great(), never the talent. second(): the one in his other hand, {} when there is none or it does nothing. wear(place) puts a weapon into the main hand and leaves the second where it is; wear(place, "offhand") into the other; swap_hands().
## news: what he shall be told once (his trees have changed, a hand that could not be emptied): whoever shows it takes it out of the list.
## Experience comes by itself out of Bus.felled. Coins and pieces come from whoever lays them down (Loot.roll: gain_coins, give).

const SLOTS := ["head", "shoulders", "chest", "hands", "legs", "feet", "weapon", "offhand", "trinket1", "trinket2"]
const BAG := 48                             ## the main bag; how long the row is with what hangs on the pegs: bag.size()
const PEGS := 4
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
static var bag: Array = _blank(BAG, {})      ## places: {} or {"item": item, "n": 1}. The main bag's 48 first, then those of each hung bag in the order of the pegs
static var bags: Array = _blank(PEGS, {})    ## what hangs on the pegs: {} or the bag's item
static var felled := {}                      ## mob id -> how many he has felled
static var known := {}                       ## ability id -> rank
static var points := {}                      ## talent id -> points
static var bar: Array = _blank(BAR, "")      ## 24 places: "" or an ability id, "item:<id>", "potion:<id>", "mount:<id>"
static var promise := {}                     ## what Loot owes him: "dry" kills without a piece, a trinket's id: 1 owed, 2 had
static var news: Array[String] = []          ## to be told once: read and emptied by the glass
static var stamp := 0                        ## goes up with every change that touches his numbers

static var _began := false

## The game calls this at the start of every scene, after Save.load_settings(). The first time there is no hero yet, and Save is told of the sheet; again it does no harm: the hero stays who he is, and what a new game begins with stays as well.
## Never out of a _static_init: Save's own statics may not stand yet, and then it forgets what it was told.
static func start() -> void:
	if not Bus.it.felled.is_connected(_felled): Bus.it.felled.connect(_felled)
	if not Bus.it.aura_on.is_connected(_aura): Bus.it.aura_on.connect(_aura)
	if not Bus.it.aura_off.is_connected(_aura): Bus.it.aura_off.connect(_aura)
	for q: Signal in [Bus.it.fight_began, Bus.it.fight_ended]: if not q.is_connected(_calm): q.connect(_calm)
	if not Bus.it.lost.is_connected(_room_again): Bus.it.lost.connect(_room_again)
	if not Bus.it.bags_changed.is_connected(_let_go): Bus.it.bags_changed.connect(_let_go)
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
	bags = _blank(PEGS, {})
	felled = {}
	known = {}
	points = {}
	bar = _blank(BAR, "")
	promise = {}
	news.clear()
	_stays = false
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
	bar[9] = "potion:potion_health"      # the key for the best he has (Extras.HEALS)
	if cls == "magician": bar[10] = "potion:potion_mana"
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
	if u != null and u == Combat.hero and (a.has("stats") or a.has("mods") or a.has("shield") or a.get("id", "") in Talents.whiles()): _changed()

## Some elixirs help only out of battle ("calm" in their aura).
static func _calm() -> void: if auras().any(func(a: Dictionary) -> bool: return a.get("calm", false)): _changed()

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
## "weapon": [least, most]: his WEAPON DAMAGE, which every skill's percents are taken of (of the middle: weapon_damage()): a warrior's is the blow of the weapon in his hand, hers the power of staff, or wand and orb, for three seconds; "off": {} or [least, most, seconds] of the swing of a second great weapon,
## "power" (harm a second out of weapon and Strength or Intellect: what talents and trinkets with `per` are reckoned from), "crit_mult", "leech", "guard", "guard_spell", "luck" (percent), "block": {"chance" percent, "share"}, "held": the share of a plain blow his armour takes off at his level,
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
		"strength_pct": 0.0, "intellect_pct": 0.0, "stamina_pct": 0.0, "armour_pct": 0.0, "hp_pct": 0.0}
	for k: String in C.base: s[k] += float(C.base[k][0]) * pow(float(C.base[k][1]), level - 1)
	var dps := Rules.his_harm()      # bare hands
	var speed := 2.0
	for slot: String in gear:
		var i: Dictionary = gear[slot]
		if slot == "offhand" and _great(i) and second().is_empty(): continue      # it does nothing in his hand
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
		if a.has("stats") and not (a.get("calm", false) and Combat.hero.in_fight): for k: String in a.stats: s[k] = float(s.get(k, 0.0)) + float(a.stats[k]) * float(a.get("stacks", 1))
	for k: String in ["strength", "intellect", "stamina", "armour"]: s[k] = roundf(s[k] * (1.0 + s[k + "_pct"] / 100.0))
	var o := {"hp": roundf((float(C.hp[0]) * pow(float(C.hp[1]), level - 1) + s.stamina * float(T.hp_each)) * (1.0 + s.hp_pct / 100.0)), "mana": 0.0}
	if C.power == "mana": o.mana = roundf(float(C.mana[0]) * pow(float(C.mana[1]), level - 1) + s.intellect * float(T.mana_each))
	o.power = dps + float(s[C.main]) * float(T.power_each) * Rules.his_harm()      # the weapon has it in its own numbers
	o.crit_mult = float(T.crit_mult) + s.crit_harm / 100.0
	o.run = 1.0 + s.run / 100.0
	var part := shot() if cls == "magician" else 1.0
	o.dps = [o.power * speed * 0.8 * part, o.power * speed * 1.2 * part, speed]
	var blow: float = o.power * (speed if cls == "warrior" else float(C.blow.one))
	o.weapon = [blow * 0.8, blow * 1.2] if cls == "warrior" else [blow, blow]
	var two := second()
	o.off = []
	if two:
		var x: float = (o.power - dps + float(two.dps)) * float(two.speed) * Talents.of("warcrime") / 100.0
		o.off = [x * 0.8, x * 1.2, float(two.speed)]
	o.held = 1.0 - Rules.share_through(s.armour, level)
	var shield: bool = gear.get("offhand", {}).get("kind", "") == "shield"
	o.block = {"chance": 10.0 + s.block if shield else 0.0, "share": 0.4}
	o.regen = C.regen.duplicate()
	o.regen.calm = float(o.regen.calm) * (1.0 + s.mend / 100.0)      # out of battle: his wounds close so much faster
	if C.power == "mana": o.regen.mana_fight = float(o.regen.mana_fight) + s.mana_fight
	for k: String in ["strength", "intellect", "stamina", "armour", "crit", "haste", "leech", "guard", "guard_spell", "luck", "swing_haste", "rage_swing", "rage_taken", "ebb", "reach"]: o[k] = s[k]
	_stats = o
	return o

## How much of a magician's power goes into the sparks of what she holds: `shot` of its kind in data/items.json; bare hands as a wand.
static func shot() -> float:
	var K: Dictionary = Data.table("items").gear.kinds
	return float(K.get(gear.get("weapon", {}).get("kind", "wand"), K.wand).get("shot", 0.35))

## The middle of his weapon damage: what the percents on the cards are taken of.
static func weapon_damage() -> float:
	var w: Array = stats().weapon
	return (float(w[0]) + float(w[1])) * 0.5
## So many seconds of his power lie in a blow of the hands he fights with, one or two (classes.json, blow).
static func blow() -> float: return float(Data.table("classes")[cls].blow["two" if int(gear.get("weapon", {}).get("hands", 1)) == 2 else "one"])

## May he hold two two-handed weapons at once?
static func two_great() -> bool: return cls == "warrior" and talent("warcrime") > 0
static func _great(i: Dictionary) -> bool: return i.get("slot", "") == "weapon" and int(i.get("hands", 1)) == 2
## The two-handed weapon in his other hand; {}: there is none, or it does nothing, for he may not hold two.
static func second() -> Dictionary:
	var o: Dictionary = gear.get("offhand", {})
	return o if _great(o) and two_great() and _great(gear.get("weapon", {})) else {}

## What he holds: "two_hands", "shield", or a weapon by its family: "sword" is the greatsword too. hand "offhand": the second great weapon instead of the first.
static func holds(what: String, hand := "weapon") -> bool:
	var w: Dictionary = gear.get("weapon", {}) if hand == "weapon" else second()
	match what:
		"two_hands": return int(w.get("hands", 1)) == 2
		"shield": return gear.get("offhand", {}).get("kind", "") == "shield"
	return str(w.get("kind", "")).ends_with(what)

# ---------------------------------------------------------------- growing

static func _felled(u: Unit, _by: Unit) -> void:
	if not made or u == null or not u.foe or u.id == "hero" or Rules._row(u.id).is_empty(): return
	felled[u.id] = int(felled.get(u.id, 0)) + 1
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
	for i in bag.size():
		if n <= 0: return
		if bag[i].is_empty():
			var k := mini(n, most)
			bag[i] = {"item": item, "n": k}
			n -= k

## Out of the bag, by id; false: he has not so many (then none is taken).
static func take(id: String, n := 1) -> bool:
	if n <= 0 or count(id) < n: return false
	Bus.it.lost.emit(_out(id, n), n)
	return true
static func _out(id: String, n: int) -> Dictionary:
	var left := n
	var what := {}
	for i in range(bag.size() - 1, -1, -1):
		if left <= 0: break
		if bag[i].is_empty() or bag[i].item.id != id: continue
		what = bag[i].item
		var k := mini(left, int(bag[i].n))
		left -= k
		bag[i].n = int(bag[i].n) - k
		if int(bag[i].n) <= 0: bag[i] = {}
	return what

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
	if from == to or from < 0 or to < 0 or from >= bag.size() or to >= bag.size() or bag[from].is_empty(): return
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
	var K := ["mount", "charm", "quest", "trinket", "potion", "elixir", "food", "drink", "scroll", "bag", "material"]
	var key := func(p: Dictionary) -> String: return "%02d%02d%d%s" % [K.find(p.item.kind) if p.item.kind in K else 20 + SLOTS.find(p.item.slot), 20 - int(p.item.tier), 9 - Items.RARITY.find(p.item.rarity), p.item.id]
	L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return key.call(a) < key.call(b))
	bag = _blank(_places(), {})
	for p: Dictionary in L: _lay_in(p.item, int(p.n))
	Bus.it.got.emit({}, 0)

# ---------------------------------------------------------------- bags on pegs

static func _places() -> int:
	var n := BAG
	for b: Dictionary in bags: n += int(b.get("places", 0))
	return n

## The windows of the bag, in order: {"peg": -1 the main one, "from": its first place in `bag`, "n": how many}.
static func windows() -> Array:
	var L := [{"peg": -1, "from": 0, "n": BAG}]
	var at := BAG
	for i in PEGS:
		var n := int(bags[i].get("places", 0))
		if n <= 0: continue
		L.append({"peg": i, "from": at, "n": n})
		at += n
	return L

## Hangs the bag that lies in a place on a peg; -1: the first free one, else that of the smallest bag if the new one is larger. A bag that hung there comes into the bag, what was in it stays in the new one.
## Gives why not, or ""; if not, nothing has changed.
static func hang(place: int, peg := -1) -> String:
	if place < 0 or place >= bag.size() or bag[place].is_empty(): return "Nothing there"
	var new_one: Dictionary = bag[place].item
	if int(new_one.get("places", 0)) <= 0: return "That is not a bag"
	if peg < 0:
		for i in PEGS: if peg < 0 and bags[i].is_empty(): peg = i
	if peg < 0:
		peg = 0
		for i in PEGS: if int(bags[i].places) < int(bags[peg].places): peg = i
		if int(new_one.places) <= int(bags[peg].places): return "The bags you have are no smaller"
	if peg >= PEGS: return "There is no such peg"
	var was := _as_it_is()
	var old: Dictionary = bags[peg]
	bag[place] = {}
	var parts := _parts()
	var inside: Array = parts[peg + 1]
	var n := int(new_one.places)
	var full := inside.filter(func(p: Dictionary) -> bool: return not p.is_empty())
	if full.size() > n: return _back(was, "Empty it first")
	if inside.size() > n and inside.slice(n).any(func(p: Dictionary) -> bool: return not p.is_empty()): inside = full
	inside.resize(mini(inside.size(), n))
	while inside.size() < n: inside.append({})
	parts[peg + 1] = inside
	bags[peg] = new_one
	_joined(parts)
	if old:
		if bag_free() < 1: return _back(was, "Your bag is full")
		if place < bag.size() and bag[place].is_empty(): bag[place] = {"item": old, "n": 1}
		else: _lay_in(old, 1)
	return _hung()

## Takes a bag off its peg into the bag; what is in it goes where there is room. Why not, or "".
static func unhang(peg: int) -> String:
	if peg < 0 or peg >= PEGS or bags[peg].is_empty(): return "Nothing there"
	var was := _as_it_is()
	var old: Dictionary = bags[peg]
	var parts := _parts()
	var inside: Array = parts[peg + 1]
	parts[peg + 1] = []
	bags[peg] = {}
	_joined(parts)
	inside.append({"item": old, "n": 1})
	for p: Dictionary in inside:
		if p.is_empty(): continue
		if _room(p.item) < int(p.n): return _back(was, "Empty it first")
		_lay_in(p.item, int(p.n))
	return _hung()

## Two pegs changed, each bag with what is in it.
static func swap_pegs(a: int, b: int) -> void:
	if a == b or a < 0 or b < 0 or a >= PEGS or b >= PEGS: return
	var parts := _parts()
	var q: Array = parts[a + 1]
	parts[a + 1] = parts[b + 1]
	parts[b + 1] = q
	var h: Dictionary = bags[a]
	bags[a] = bags[b]
	bags[b] = h
	_joined(parts)
	_hung()

## The row cut into the main bag and one part for each peg, and put together again.
static func _parts() -> Array:
	var L := [bag.slice(0, BAG)]
	var at := BAG
	for b: Dictionary in bags:
		var n := int(b.get("places", 0))
		L.append(bag.slice(at, at + n))
		at += n
	return L
static func _joined(parts: Array) -> void:
	bag = []
	for p: Array in parts: bag.append_array(p)
static func _as_it_is() -> Array: return [bag.map(func(p: Dictionary) -> Dictionary: return p.duplicate()), bags.duplicate()]
static func _back(was: Array, why: String) -> String:
	bag = was[0]
	bags = was[1]
	return why
static func _hung() -> String:
	Bus.it.bags_changed.emit()
	Bus.it.got.emit({}, 0)
	return ""

# ---------------------------------------------------------------- scrolls

## Why this scroll does not go on that piece, or "".
static func scroll_fits(scroll_: Dictionary, piece: Dictionary) -> String:
	if scroll_.get("kind", "") != "scroll": return "That is not a scroll"
	if piece.is_empty() or not Items.takes_scrolls(piece): return "No scroll holds on that"
	var q := Items.scrolls(piece)
	if scroll_.id == "scroll_clean": return "" if int(q.lost) > 0 else "Nothing has failed on it"
	if Items.scroll_said(scroll_.id, piece) == "": return "That scroll is for armour" if piece.slot == "weapon" else "That scroll is for weapons"
	if int(piece.level) > int(scroll_.upto): return "Too strong a piece: this scroll serves up to level %d" % scroll_.upto
	return "" if int(q.left) > 0 else "It has no free place"

## Lays the scroll from a place of the bag on a piece: {"bag": place} or {"gear": slot}. It is used up whether it takes or not; the piece is never hurt. dice: for tests.
static func scroll(place: int, where: Dictionary, dice: RandomNumberGenerator = null) -> Dictionary:
	if place < 0 or place >= bag.size() or bag[place].is_empty(): return {"why": "Nothing there", "took": false}
	var s: Dictionary = bag[place].item
	var in_bag := int(where.get("bag", -1))
	var slot: String = where.get("gear", "")
	var piece: Dictionary = gear.get(slot, {}) if slot else bag[in_bag].get("item", {}) if in_bag >= 0 and in_bag < bag.size() else {}
	var no := scroll_fits(s, piece)
	if no: return {"why": no, "took": false}
	var q: Dictionary = Items.scrolls(piece).duplicate(true)
	var took := true
	if s.id == "scroll_clean":
		q.lost = int(q.lost) - 1
		q.left = int(q.left) + 1
	else:
		took = (dice.randf() if dice else randf()) < float(Items._sc().strengths[s.id.get_slice("_", 2)].takes)
		q.left = int(q.left) - 1
		if took: q.took.append(str(s.id).trim_prefix("scroll_"))
		else: q.lost = int(q.lost) + 1
	bag[place].n = int(bag[place].n) - 1
	if int(bag[place].n) <= 0: bag[place] = {}
	var thin := Items.thin(piece)
	thin.scrolls = q
	var new_one := Items.whole(thin)
	if slot: gear[slot] = new_one
	else: bag[in_bag].item = new_one
	Bus.it.lost.emit(s, 1)
	if slot: _changed()
	Bus.it.scrolled.emit(new_one, took)
	return {"why": "", "took": took}

# ---------------------------------------------------------------- wearing

## Why he may not wear or use it; "" when he may.
static func why_not(item: Dictionary) -> String:
	if item.cls and item.cls != cls: return {"warrior": "Only a warrior can use that", "magician": "Only a magician can use that"}[item.cls]
	if int(item.level) > level: return "Needs level %d" % item.level
	if item.get("kind", "") == "elixir" and int(item.get("upto", Rules.MAX_LEVEL)) < level: return "Works only up to level %d" % item.upto
	return ""

## From a place in the bag; gives why not, or "". slot: for a trinket ("trinket2"), or "offhand" for a second two-handed weapon. Without a slot a weapon goes into the main hand.
static func wear(place: int, slot := "") -> String:
	if place < 0 or place >= bag.size() or bag[place].is_empty(): return "Nothing there"
	var item: Dictionary = bag[place].item
	if item.slot == "": return "That is not worn"
	var no := why_not(item)
	if no: return no
	var where: String = item.slot
	if where == "trinket":
		if wears(item.id): return "You wear that already"
		where = slot if slot in ["trinket1", "trinket2"] else ("trinket1" if not gear.has("trinket1") else "trinket2" if not gear.has("trinket2") else "trinket1")
	elif slot == "offhand" and _great(item):
		no = no_second()
		if no: return no
		if gear.has("weapon"): where = "offhand"
	elif slot and slot != where: return "That does not go there"
	var off := ""
	if where == "weapon" and gear.has("offhand") and _great(item) != _great(gear.offhand) or where == "weapon" and _great(gear.get("offhand", {})) and not two_great(): off = "offhand"
	if where == "offhand" and not _great(item) and _great(gear.get("weapon", {})): off = "weapon"
	if off and gear.has(where) and bag_free() < 1: return "Your bag is full"
	bag[place] = {"item": gear[where], "n": 1} if gear.has(where) else {}
	if off:
		_lay_in(gear[off], 1)
		gear.erase(off)
	gear[where] = item
	if off: Bus.it.worn.emit(off, {})
	Bus.it.worn.emit(where, item)
	_changed()
	_let_go()
	return ""

## Why a two-handed weapon cannot go into his other hand, or "".
static func no_second() -> String:
	if not two_great(): return "Two such weapons at once: only with the talent Warcrime"
	if gear.has("weapon") and not _great(gear.weapon): return "Only beside another two-handed weapon"
	return ""

## The two great weapons change hands.
static func swap_hands() -> String:
	if second().is_empty(): return "Nothing to change"
	var w: Dictionary = gear.weapon
	gear.weapon = gear.offhand
	gear.offhand = w
	for h: String in ["weapon", "offhand"]: Bus.it.worn.emit(h, gear[h])
	_changed()
	return ""

static var _stays := false      ## a second great weapon that he may no longer hold, and no room for it: he has been told
## The talent is gone: the second weapon goes into the bag. With a full bag it stays in his hand and does nothing, until there is room.
static func _let_go() -> void:
	if not _great(gear.get("offhand", {})) or two_great():
		_stays = false
		return
	var name_: String = gear.offhand.name
	if bag_free() < 1:
		if not _stays: news.append("Your bag is full: %s stays in your other hand, but does nothing until there is room for it" % name_)
		_stays = true
		return
	_stays = false
	_lay_in(gear.offhand, 1)
	gear.erase("offhand")
	Bus.it.worn.emit("offhand", {})
	Bus.it.got.emit({}, 0)
	_changed()
static func _room_again(_item: Dictionary, _n: int) -> void: _let_go()

static func unwear(slot: String) -> String:
	if not gear.has(slot): return "Nothing there"
	if bag_free() < 1: return "Your bag is full"
	_lay_in(gear[slot], 1)
	gear.erase(slot)
	if slot == "weapon" and _great(gear.get("offhand", {})):      # what was in the other hand is his weapon now
		gear.weapon = gear.offhand
		gear.erase("offhand")
		Bus.it.worn.emit("offhand", {})
	Bus.it.worn.emit(slot, gear.get(slot, {}))
	_changed()
	return ""

static func wears(id: String) -> bool: return gear.values().any(func(i: Dictionary) -> bool: return i.get("id", "") == id)

## A whole suit at once (the play word `gear 40 epic`, and the bot): everything of his class he can wear at a level. two_hands: greatsword or staff, else sword and shield, wand and orb. second: a greatsword in the other hand too, if he may.
static func outfit(at_level: int, rarity := "common", two_hands := true, element := "", second_too := true) -> void:
	var t := Items.tier_of(at_level)
	for s: String in ["head", "shoulders", "chest", "hands", "legs", "feet"]: gear[s] = Items.make("%s_%s_%02d" % [cls, s, t], rarity)
	var w := ("greatsword" if two_hands else "sword") if cls == "warrior" else ("staff" if two_hands else "wand")
	gear.weapon = Items.make("%s_%02d" % [w, t], rarity, null, element)
	if two_hands:
		gear.erase("offhand")
		if second_too and two_great(): gear.offhand = Items.make("%s_%02d" % [w, t], rarity, null, element)
	else: gear.offhand = Items.make("%s_%02d" % ["shield" if cls == "warrior" else "orb", t], rarity)
	for s: String in SLOTS: if gear.has(s) or s == "offhand": Bus.it.worn.emit(s, gear.get(s, {}))
	_changed()

# ---------------------------------------------------------------- buying and selling

## Sells what lies in a place; gives what he got for it (0: nobody buys that).
static func sell(place: int, n := 0) -> int:
	if place < 0 or place >= bag.size() or bag[place].is_empty() or int(bag[place].item.worth) <= 0: return 0
	var item: Dictionary = bag[place].item
	n = int(bag[place].n) if n <= 0 else mini(n, int(bag[place].n))
	bag[place].n = int(bag[place].n) - n
	if int(bag[place].n) <= 0: bag[place] = {}
	Bus.it.lost.emit(item, n)
	gain_coins(int(item.worth) * n)
	return int(item.worth) * n
## All materials at once; gives what he got.
static func sell_junk() -> int:
	var c := 0
	for i in bag.size(): if not bag[i].is_empty() and bag[i].item.kind == "material": c += sell(i)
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
		if a.has("talent") or a.has("quest") or r > a.ranks.size(): continue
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
	if a.has("quest"): return "Nobody can teach you that"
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
		if a.has("talent") or a.has("quest"): continue
		var r := 0
		for q: Dictionary in a.ranks: if int(q.level) <= level: r += 1
		if r > int(known.get(id, 0)): _know(id, r)

## A skill that nobody teaches: a quest gives it (m_dragon). Why not, or "". Its rank grows with his level by itself.
static func gain_skill(id: String) -> String:
	var a := Rules.ability(id)
	if a.is_empty() or a.cls != cls: return "Not a skill of your class"
	if known.has(id): return "You know that already"
	_know(id, _rank_now(a))
	return ""
static func _rank_now(a: Dictionary) -> int:
	var r := 0
	for q: Dictionary in a.ranks: if int(q.level) <= level: r += 1
	return maxi(1, r)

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
	_let_go()
	Bus.it.talents_changed.emit()
	Bus.it.stats_changed.emit()

## Skills that a talent gives come and go with it; their rank grows with his level by itself.
static func _given_skills() -> void:
	var gone := false
	for id in Rules.abilities(cls):
		var a := Rules.ability(id)
		if a.has("quest") and known.has(id) and int(known[id]) != _rank_now(a): _know(id, _rank_now(a))
		if not a.has("talent"): continue
		if talent(a.talent) <= 0:
			if known.erase(id):
				for i in bar.size():
					if bar[i] == id:
						bar[i] = ""
						gone = true
			continue
		var r := _rank_now(a)
		if int(known.get(id, 0)) != r: _know(id, r)
	if gone: Bus.it.bar_changed.emit()

# ---------------------------------------------------------------- what is saved

static func _give() -> Dictionary:
	var g := {}
	for s: String in gear: g[s] = Items.thin(gear[s])
	var b := []
	for i in bag.size(): if not bag[i].is_empty(): b.append([i, Items.thin(bag[i].item), int(bag[i].n)])
	return {"made": made, "name": name, "cls": cls, "look": look.duplicate(true), "level": level, "xp": xp, "coins": coins, "gear": g, "bag": b, "known": known.duplicate(), "points": points.duplicate(), "bar": bar.duplicate(), "promise": promise.duplicate(),
		"bags": bags.map(Items.thin), "felled": felled.duplicate(), "brews": auras().filter(func(a: Dictionary) -> bool: return a.get("keeps", false) and a.has("good")).map(func(a: Dictionary) -> Array: return [a.good, float(a.get("left", 0.0))])}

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
	var hung: Array = d.get("bags", [])
	for i in mini(PEGS, hung.size()):
		var b_ := Items.whole(hung[i])
		if int(b_.get("places", 0)) > 0: bags[i] = b_
	bag = _blank(_places(), {})
	var over := []      # a bag has become smaller since: what lay behind its last place goes where there is room
	for q: Array in d.get("bag", []):
		if int(q[0]) < bag.size(): bag[int(q[0])] = {"item": Items.whole(q[1]), "n": int(q[2])}
		else: over.append(q)
	for q: Array in over: _lay_in(Items.whole(q[1]), int(q[2]))
	felled = (d.get("felled", {}) as Dictionary).duplicate()
	known = (d.get("known", {}) as Dictionary).duplicate()
	for id: String in known.keys(): if Rules.ability(id).is_empty(): known.erase(id)
	points = (d.get("points", {}) as Dictionary).duplicate()
	var had := points.duplicate()
	for t: String in points.keys(): if not Talents.rows().has(t) or int(points[t]) > int(Talents.rows()[t].max): points.erase(t)      # a talent that is no more gives its points back
	if points_free() < 0: points = {}
	var again := true
	while again:      # the trees have changed since: what no longer stands by the rules gives its points back, and only that
		again = false
		for t: String in points.keys():
			if not Talents.holds(t):
				points.erase(t)
				again = true
	var back := 0
	for t: String in had: back += int(had[t]) - int(points.get(t, 0))
	if back > 0: news.append("The talent trees have changed: %s yours again to spend" % ("one point is" if back == 1 else "%d points are" % back))
	var b: Array = d.get("bar", [])
	for i in mini(BAR, b.size()): bar[i] = b[i]
	promise = (d.get("promise", {}) as Dictionary).duplicate()
	_given_skills()
	_let_go()
	_new_hero()
	Bus.it.talents_changed.emit()
	Bus.it.bar_changed.emit()
	_brew_again.call_deferred(d.get("brews", []))

## The elixirs that were at work when the game was saved, with what was left of them; a moment later, when he stands.
static func _brew_again(L: Array) -> void:
	for q: Array in L:
		var a: Dictionary = Rules.use_of(q[0]).get("aura", {})
		if a.is_empty() or Combat.hero == null or float(q[1]) <= 0.0: continue
		Combat.lay(Combat.hero, a)
		for b in Combat.hero.auras: if b.id == a.id: b.left = float(q[1])

## "Level 4 warrior": for the list of saved games.
static func about() -> String: return "%s, level %d %s" % [name, level, cls]
