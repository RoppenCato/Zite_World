class_name UiBagTools
extends RefCounted
## What the boards know of his things: a place of the bag as cells draw it, what a right click does, where a thing goes on the bar. Owner: Glenn. The rules are Sheet's (Norm), the stall's Trade's (Dale).

static func at(i: int) -> Dictionary:
	var p: Variant = Sheet.bag[i] if i >= 0 and i < Sheet.bag.size() else {}
	return p if p is Dictionary else {}
static func item(i: int) -> Dictionary: return at(i).get("item", {})
static func room() -> int:
	return Sheet.bag_free()

## Sheet.windows: the main bag first, then each peg's that has a bag: [{"peg": -1, "from": 0, "n": 48}, ...]
static func peg(k: int) -> Dictionary: return Sheet.bags[k]
static func is_bag(it: Dictionary) -> bool: return it.get("kind", "") == "bag"

static func hang(i: int, k := -1) -> void: _say(Sheet.hang(i, k), "bag_hang")
static func unhang(k: int) -> void: _say(Sheet.unhang(k), "bag_close")

static func _say(no: String, snd: String) -> void:
	if no: Bus.it.refused.emit(no)
	elif snd == "bag_hang": Snd.play(snd)      # the bag itself, not the board
	else: Ui.sound(snd)
	for n: String in ["bag", "character"]: Ui.fresh(n)

static func cell(i: int) -> Dictionary:
	var p := at(i)
	if p.is_empty(): return {}
	var o := cell_of(p.item, int(p.get("n", 1)))
	if at_stall() and not o.sign and no_use(p.item): o.sign = "coin"
	return UiScrolls.shown(o, p.item)

static func cell_of(it: Dictionary, n := 1) -> Dictionary:
	if it.is_empty(): return {}
	var why := why_not(it)
	return {"icon": icon(it), "n": n, "plus": Items.plus(it) if Items.takes_scrolls(it) else 0, "rarity": it.get("rarity", "common"), "tint": Color(1.0, 0.42, 0.38) if why else Color.WHITE,
		"up": better(it), "sign": _sign(it) if at_stall() else ""}

static func icon(it: Dictionary) -> String: return str(it.get("icon", "")) if it.get("icon", "") else str(it.get("id", ""))

## Why he may not wear or use it; "" when he may.
static func why_not(it: Dictionary) -> String:
	return Sheet.why_not(it) if it.has("cls") else ""

## It is better than what he wears in its place: a small green arrow (UiCells.arrow).
static func better(it: Dictionary) -> bool: return not str(it.get("slot", "")) in ["", "trinket"] and why_not(it) == "" and _beats(it)

# ---------------------------------------------------------------- a great weapon in each hand (the talent Warcrime)

## May he? The one place where the boards ask it.
static func two() -> bool: return Sheet.cls == "warrior" and Talents.of("warcrime") > 0.0
static func great(it: Dictionary) -> bool: return it.get("slot", "") == "weapon" and int(it.get("hands", 1)) == 2
static func pair() -> bool: return great(Sheet.gear.get("weapon", {})) and great(Sheet.gear.get("offhand", {}))
static func worn_now(it: Dictionary) -> bool: return Sheet.gear.values().any(func(o: Dictionary) -> bool: return is_same(o, it))

## What he holds once he has taken this great weapon up, [main hand, off hand]: it goes for the weaker of the two, and is it better than the one in his main hand, that one goes into the other.
static func after(it: Dictionary) -> Array:
	var a: Dictionary = Sheet.gear.get("weapon", {})
	var b: Dictionary = Sheet.gear.get("offhand", {})
	if not two() or not great(a): return [it, b if two() and great(b) else {}]
	if great(b) and Items.score(a) < Items.score(b): return [it, b]
	return [it, a] if Items.score(it) > Items.score(a) else [a, it]
## And which one goes for it: {} when a hand is free.
static func gives_way(it: Dictionary) -> Dictionary:
	if not pair(): return {}
	var n := after(it)
	return Sheet.gear.weapon if not is_same(n[0], Sheet.gear.weapon) and not is_same(n[1], Sheet.gear.weapon) else Sheet.gear.offhand

## Whether he may wear it yet is not asked here. What takes both hands is held against all that he has in the two, or with Warcrime against the weaker one; a shield does not beat a weapon for two hands, that would go out of them.
static func _beats(it: Dictionary) -> bool:
	var both: bool = int(Sheet.gear.get("weapon", {}).get("hands", 1)) == 2
	if it.slot == "offhand" and both: return false
	if great(it) and two() and both: return Items.score(it) > Items.score(gives_way(it)) * 1.005 + 0.01
	var has := Items.score(Sheet.gear.get(it.slot, {}))
	if it.slot == "weapon" and (int(it.get("hands", 1)) == 2 and not both or pair()): has += Items.score(Sheet.gear.get("offhand", {}))
	return Items.score(it) > has * 1.005 + 0.01

# ---------------------------------------------------------------- what is still wanted, and what is only to sell

static func at_stall() -> bool: return "shop" in Ui.shown

static var _cls := ""                ## for whom the two below were read
static var _makes := {}              ## material: ["tailor"], who makes something of it that he can use
static var _asks := []               ## [quest, material], those of his class

static func _read() -> void:
	if _cls == Sheet.cls: return
	_cls = Sheet.cls
	_makes.clear()
	_asks.clear()
	var R := Data.table("recipes")
	for who: String in R.who:
		for k: String in R.who[who].makes:
			if not Items.make("made_%s_01" % k).cls in ["", _cls]: continue
			var n: Array = R.who[who].makes[k]
			for m: Array in R.who[who].mats: for i in n.size(): if int(n[i]) > 0: _made(str(m[i]), who)
	for b: String in R.bags: for m: String in R.bags[b]: _made(m, "tailor")
	for q: String in Quests.table():
		if not Quests.row(q).get("cls", _cls) in ["", _cls]: continue
		for t: Dictionary in Quests.row(q).get("tasks", []): if t.kind == "have": _asks.append([q, Quests.mine(t.of)])

static func _made(m: String, who: String) -> void:
	if not _makes.has(m): _makes[m] = []
	if not who in _makes[m]: _makes[m].append(who)

## Who makes something of it that his class can use: ["smith", "tailor", "scribe"].
static func makers(id: String) -> Array:
	_read()
	return _makes.get(id, [])

## 2: a quest that he has asks for it; 1: one that is still to come will; 0: none.
static func for_quest(id: String) -> int:
	_read()
	var o := 0
	for a: Array in _asks:
		if a[1] != id: continue
		var q := Quests.entry(a[0])
		if q.is_empty(): o = maxi(o, 0 if Quests.done.has(a[0]) else 1)
		else:
			var T: Array = Quests.row(a[0]).tasks
			var deeds := range(T.size()).filter(func(i: int) -> bool: return T[i].kind == "do")
			if deeds.is_empty() or deeds.any(func(i: int) -> bool: return int(q.counts[i]) < int(T[i].n)): return 2      # once it has been made of them, it asks for no more
	return o

static func _sign(it: Dictionary) -> String:
	var id := str(it.get("id", ""))
	return "quest" if for_quest(id) == 2 else str(makers(id)[0]) if makers(id) else ""

## Of no use to him: a material that nobody wants of him, common and uncommon gear of the other class, and his own common gear that is not better than what he wears. What will be better at a higher level, what he laid a scroll on, his own from uncommon up and everything rare is kept.
static func no_use(it: Dictionary) -> bool:
	if int(it.get("worth", 0)) <= 0 or for_quest(str(it.id)): return false
	if it.kind == "material": return makers(str(it.id)).is_empty()
	if it.get("slot", "") in ["", "trinket"] or not it.rarity in ["common", "uncommon"] or Items.plus(it) > 0 or Items.scrolls(it).get("lost", 0): return false
	if not it.cls in ["", Sheet.cls]: return true
	if it.rarity != "common": return false
	if it.slot == "offhand" and int(Sheet.gear.get("weapon", {}).get("hands", 1)) == 2: return false      # nothing to hold it against
	return not _beats(it)

static func all_no_use() -> Array: return range(Sheet.bag.size()).filter(func(i: int) -> bool: return not at(i).is_empty() and no_use(item(i)))

## What it is called on the bar, or "" when it has no use there.
static func bar_id(it: Dictionary) -> String:
	var id := str(it.get("id", ""))
	match str(it.get("kind", "")):
		"potion", "elixir", "food", "drink": return "potion:" + id
		"mount": return "mount:" + id
		"charm": return "home"
		"trinket": return "item:" + id
	return "item:" + id if id.begins_with("trk_") else ""

static func is_quest(it: Dictionary) -> bool: return it.get("kind", "") == "quest"

## The right click in the bag: sold at an open stall, else worn, else used.
static func act(i: int) -> void:
	var it := item(i)
	if it.is_empty(): return
	if "shop" in Ui.shown: return sell(i)
	if is_bag(it): return hang(i)
	if UiScrolls.is_scroll(it): return UiScrolls.pick(i)
	if it.get("slot", ""):
		wear(i)
		return
	var no := why_not(it)
	if no:
		Bus.it.refused.emit(no)
		return
	var b := bar_id(it)
	if b.begins_with("mount:"): Folk.mount(b.trim_prefix("mount:"))
	elif b == "home": Combat.use("home")
	elif b: Combat.use(b)

## slot: where he let go of it. None: where it belongs; a second great weapon goes as `after` says, with Shift held into the off hand.
static func wear(i: int, slot := "") -> void:
	var it := item(i)
	var no := why_not(it)
	if no:
		Bus.it.refused.emit(no)
		return
	var to := [slot]
	if slot == "" and great(it) and two():
		if Input.is_key_pressed(KEY_SHIFT): to = ["offhand"]
		else:
			var n := after(it)
			to = ["weapon"] if is_same(n[0], it) else ["offhand"]
			if great(n[1]) and is_same(n[1], Sheet.gear.get("weapon")): to.append("offhand")      # the one out of his main hand lies in that place of the bag now
	for s: String in to:
		no = Sheet.wear(i, s)
		if no:
			Bus.it.refused.emit(no)
			return

static func unwear(slot: String) -> void:
	var r: Variant = Sheet.unwear(slot)
	if r is String and r: Bus.it.refused.emit(r)
	else: Ui.sound("unequip")

static func sell(i: int, n := -1) -> void:
	var s: UiPanel = Ui.get_panel("shop")
	s.call("sell", i, n)

static func move(from: int, to: int) -> void:
	if from == to: return
	Sheet.move(from, to)
	Ui.fresh("bag")

## Pieces first by slot, then what is used, then the rest.
static func sort() -> void:
	Sheet.sort_bag()
	Ui.fresh("bag")
