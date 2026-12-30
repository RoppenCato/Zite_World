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

static func hang(i: int, k := -1) -> void: _say(Sheet.hang(i, k), "bag_open")
static func unhang(k: int) -> void: _say(Sheet.unhang(k), "bag_close")

static func _say(no: String, snd: String) -> void:
	if no: Bus.it.refused.emit(no)
	else: Ui.sound(snd)
	for n: String in ["bag", "character"]: Ui.fresh(n)

static func cell(i: int) -> Dictionary:
	var p := at(i)
	if p.is_empty(): return {}
	var o := cell_of(p.item, int(p.get("n", 1)))
	o["up"] = better(p.item)
	return UiScrolls.shown(o, p.item)

static func cell_of(it: Dictionary, n := 1) -> Dictionary:
	if it.is_empty(): return {}
	var why := why_not(it)
	return {"icon": icon(it), "n": n, "plus": Items.plus(it) if Items.takes_scrolls(it) else 0, "rarity": it.get("rarity", "common"), "tint": Color(1.0, 0.42, 0.38) if why else Color.WHITE}

static func icon(it: Dictionary) -> String: return str(it.get("icon", "")) if it.get("icon", "") else str(it.get("id", ""))

## Why he may not wear or use it; "" when he may.
static func why_not(it: Dictionary) -> String:
	return Sheet.why_not(it) if it.has("cls") else ""

## It is better than what he wears in its place: a small green arrow.
static func better(it: Dictionary) -> bool:
	var slot := str(it.get("slot", ""))
	if slot == "" or why_not(it): return false
	return slot != "trinket" and Items.score(it) > Items.score(Sheet.gear.get(slot, {})) * 1.005 + 0.01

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

static func wear(i: int, slot := "") -> void:
	var no := why_not(item(i))
	if no:
		Bus.it.refused.emit(no)
		return
	var r: Variant = Sheet.wear(i, slot)
	if r is String and r: Bus.it.refused.emit(r)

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
