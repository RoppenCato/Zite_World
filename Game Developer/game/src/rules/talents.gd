class_name Talents
extends RefCounted
## The six trees, data/talents.json: {"warlord": {"name", "cls", "icon", "colour", "text", "talents": [{"id", "name", "icon", "row", "col", "max", "needs": "", "text", "each": [...], "gives": "w_mortal_wound"}]}}. Owner: Norm.
static func trees(cls: String) -> Array: return Data.table("talents").values().filter(func(t: Variant) -> bool: return t is Dictionary and t.get("cls") == cls)
## What a talent is worth at the points in it, 0.0 when none: Talents.of("deep_cuts")
static func of(id: String) -> float:
	var p := Sheet.talent(id)
	var t: Dictionary = rows().get(id, {})
	if p <= 0 or t.is_empty(): return 0.0
	return float(t.each[mini(p, t.each.size()) - 1])

static var _rows := {}
## Every talent by its id, with "tree" (the tree's id).
static func rows() -> Dictionary:
	if _rows.is_empty():
		var T := Data.table("talents")
		for k: String in T:
			if not T[k] is Dictionary: continue
			for t: Dictionary in T[k].talents:
				t.tree = k
				_rows[t.id] = t
	return _rows

static var _whiles := {}
## The auras on which some talent waits ("while"): when one of them comes or goes his numbers change.
static func whiles() -> Dictionary:
	if _whiles.is_empty():
		for t: Dictionary in rows().values(): for q: Dictionary in [t] + t.get("mods", []): for a: String in q.get("while", []): _whiles[a] = true
	return _whiles

## The ids of the trees of a class, in their order.
static func ids(cls: String) -> Array: return Data.table("classes").get(cls, {}).get("trees", [])

## How many points stand in a tree; only in the rows above one, if a row is said.
static func spent(tree: String, above_row := 99) -> int:
	var s := 0
	for t: Dictionary in Data.table("talents").get(tree, {}).get("talents", []): if int(t.row) < above_row: s += Sheet.talent(t.id)
	return s

## Points a row asks for in the rows above it.
static func asks(row: int) -> int: return row * 5

## Why no point can be put there now; "" when it can.
static func why_not(id: String) -> String:
	var t: Dictionary = rows().get(id, {})
	if t.is_empty(): return "There is no such talent"
	if Data.table("talents")[t.tree].cls != Sheet.cls: return "Not a talent of your class"
	if Sheet.talent(id) >= int(t.max): return "It is full"
	if Sheet.points_free() <= 0: return "No points left"
	if spent(t.tree, int(t.row)) < asks(int(t.row)): return "Needs %d points in the rows above" % asks(int(t.row))
	return _lacks(t)

## What it needs and he has not full: words, or "".
static func _lacks(t: Dictionary) -> String:
	var needs: String = t.get("needs", "")
	if needs == "" or Sheet.talent(needs) >= int(rows()[needs].max): return ""
	return "Needs %s" % rows()[needs].name if int(rows()[needs].max) == 1 else "Needs all %d points in %s" % [rows()[needs].max, rows()[needs].name]

## Does it stand by the rules: enough points above it, and what it needs full? For a save made before the trees were changed.
static func holds(id: String) -> bool:
	var t: Dictionary = rows()[id]
	return spent(t.tree, int(t.row)) >= asks(int(t.row)) and _lacks(t) == ""

## Why a point cannot be taken back; "" when it can. What stands below it must keep what it stands on.
static func why_stays(id: String) -> String:
	var t: Dictionary = rows().get(id, {})
	if t.is_empty() or Sheet.talent(id) <= 0: return "No point stands there"
	for o: Dictionary in Data.table("talents")[t.tree].talents:
		if Sheet.talent(o.id) <= 0 or o.id == id: continue
		if int(o.row) > int(t.row) and spent(t.tree, int(o.row)) - 1 < asks(int(o.row)): return "%s stands on it" % o.name
		if o.get("needs", "") == id: return "%s needs it" % o.name
	return ""

## Its text at so many points (at none: as it would be with one).
static func words(id: String, points := -1) -> String:
	var t: Dictionary = rows().get(id, {})
	if t.is_empty(): return ""
	var p := clampi(points if points >= 0 else Sheet.talent(id), 1, int(t.max))
	var v := float(t.each[p - 1])
	var w := float(t.also[p - 1]) if t.has("also") else 0.0
	var f := {"v": Rules._short(v), "w": Rules._short(w)}
	if t.has("per"):
		var x: float = (v if t.per == "v" else w) * float(Sheet.stats().power)
		f.dmg = Rules.num(x)
		f["is"] = Rules.is_weapon(x)
	return str(t.text).format(f)
