class_name UiBagTools
extends RefCounted
## What the boards know of his things: a place of the bag as cells draw it, what a right click does, where a thing goes on the bar. Owner: Glenn. The rules are Sheet's (Norm), the stall's Trade's (Dale).

static func at(i: int) -> Dictionary:
	var p: Variant = Sheet.bag[i] if i >= 0 and i < Sheet.bag.size() else {}
	return p if p is Dictionary else {}
static func item(i: int) -> Dictionary: return at(i).get("item", {})
static func room() -> int:
	var c := 0
	for i in Sheet.BAG: if at(i).is_empty(): c += 1
	return c

static func cell(i: int) -> Dictionary:
	var p := at(i)
	if p.is_empty(): return {}
	var o := cell_of(p.item, int(p.get("n", 1)))
	o["up"] = better(p.item)
	return o

static func cell_of(it: Dictionary, n := 1) -> Dictionary:
	if it.is_empty(): return {}
	var why := why_not(it)
	return {"icon": icon(it), "n": n, "rarity": it.get("rarity", "common"), "tint": Color(1.0, 0.42, 0.38) if why else Color.WHITE}

static func icon(it: Dictionary) -> String: return str(it.get("icon", "")) if it.get("icon", "") else str(it.get("id", ""))

## Why he may not wear or use it; "" when he may.
static func why_not(it: Dictionary) -> String:
	var w: Variant = Ui.maybe(Sheet, "why_not", [it])
	if w is String: return w
	if it.get("cls", "") and it.cls != Sheet.cls: return "Not for your class"
	return "Needs level %d" % int(it.level) if int(it.get("level", 0)) > Sheet.level else ""

## It is better than what he wears in its place: a small green arrow.
static func better(it: Dictionary) -> bool:
	var slot := str(it.get("slot", ""))
	if slot == "" or why_not(it): return false
	var mine: float = Ui.maybe(Items, "score", [it], 0.0)
	if slot == "trinket": return false
	return mine > float(Ui.maybe(Items, "score", [Sheet.gear.get(slot, {})], 0.0)) * 1.005 + 0.01 if mine > 0.0 else false

## What it is called on the bar, or "" when it has no use there.
static func bar_id(it: Dictionary) -> String:
	var id := str(it.get("id", ""))
	match str(it.get("kind", "")):
		"potion", "food", "drink": return "potion:" + id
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
	if it.get("slot", ""):
		wear(i)
		return
	var b := bar_id(it)
	if b.begins_with("mount:"): Folk.mount(b.trim_prefix("mount:"))
	elif b == "home": Folk.home()
	elif b: Combat.use(b)

static func wear(i: int, slot := "") -> void:
	var no := why_not(item(i))
	if no: return Bus.it.refused.emit(no)
	var had := item(i)
	var r: Variant = Sheet.wear(i, slot)
	if r is String and r: Bus.it.refused.emit(r)
	elif item(i) != had: Ui.sound("wear", 0.5)

static func unwear(slot: String) -> void:
	var r: Variant = Sheet.unwear(slot)
	if r is String and r: Bus.it.refused.emit(r)
	else: Ui.sound("wear", 0.4)

static func sell(i: int, n := -1) -> void:
	var s: UiPanel = Ui.get_panel("shop")
	s.call("sell", i, n)

static func move(from: int, to: int) -> void:
	if from == to: return
	if Ui.can(Sheet, "move"): Ui.maybe(Sheet, "move", [from, to])
	else:
		var a: Variant = Sheet.bag[from]
		Sheet.bag[from] = Sheet.bag[to]
		Sheet.bag[to] = a
	Ui.fresh("bag")

## Pieces first by slot, then what is used, then the rest.
static func sort() -> void:
	if Ui.can(Sheet, "sort_bag"): Ui.maybe(Sheet, "sort_bag")
	else:
		var L := range(Sheet.BAG).map(func(i: int) -> Dictionary: return at(i)).filter(func(p: Dictionary) -> bool: return not p.is_empty())
		L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a.item.get("slot", "zz")) + a.item.id < str(b.item.get("slot", "zz")) + b.item.id)
		for i in Sheet.BAG: Sheet.bag[i] = L[i] if i < L.size() else {}
	Ui.fresh("bag")
