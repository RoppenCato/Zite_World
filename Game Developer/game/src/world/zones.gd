class_name Zones
extends RefCounted
## Where everything lies: data/zones.json as places one can ask for. Owner: Roland, GD.

static var _of := {}
static func _all() -> Dictionary:
	if _of.is_empty():
		var t := Data.table("zones")
		for k: String in ["zones", "hubs", "areas"]:
			_of[k] = {}
			for q: Dictionary in t[k]: _of[k][q.id] = q
	return _of

static func start() -> Dictionary: return Data.table("zones").get("start", {"x": 0.0, "z": 0.0})      ## where a new hero wakes: x, z, yaw
static func zones() -> Array: return _all().zones.values()
static func hubs() -> Array: return _all().hubs.values()
static func areas() -> Array: return _all().areas.values()
static func one(id: String) -> Dictionary:
	for k: String in ["zones", "hubs", "areas"]: if _all()[k].has(id): return _of[k][id]
	return {}

## The zone at a place. A hunting ground, a lair and a town lie whole in their own zone, wherever the border runs (the marsh began inside Bristleback's Den); else the nearest centre by the zone's own size.
static func at(x: float, z: float) -> String:
	for l: Dictionary in [area_at(x, z), hub_at(x, z)]: if l.get("zone", ""): return l.zone
	var best := ""
	var least := INF
	for q: Dictionary in zones():
		var d := Vector2((x - q.x) / q.w, (z - q.z) / q.h).length()
		if d < least:
			least = d
			best = q.id
	return best

## Where a kind lives, for the Book of Beasts: [{"area": "Dewdrop Glade", "id", "zone": "sunblossom", "at": Vector2, "r": 85.0, "levels": [1, 2]}], its own grounds only and not the roads; a boss has its lair, a rare one the ground it walks.
static func homes(mob: String) -> Array:
	var o := []
	var lair := str(Data.table("bosses").get(mob, {}).get("lair", "")) if Data.table("bosses").get(mob) is Dictionary else ""
	for q: Dictionary in areas():
		var levels: Array = []
		if q.id == lair or q.get("boss", "") is String and q.get("boss", "") == mob:
			var l := int(Data.table("bosses").get(mob, {}).get("level", 1))
			levels = [l, l]
		elif q.get("rare") is Dictionary and q.rare.id == mob: levels = [int(q.rare.level), int(q.rare.level)]
		else: for m: Dictionary in q.get("mobs", []): if m.id == mob: levels = m.levels
		if levels: o.append({"area": q.name, "id": q.id, "zone": q.zone, "at": Vector2(q.x, q.z), "r": float(q.r), "levels": levels})
	return o

static func hub_at(x: float, z: float) -> Dictionary: return _in(hubs(), x, z)
static func area_at(x: float, z: float) -> Dictionary: return _in(areas(), x, z)
static func _in(l: Array, x: float, z: float) -> Dictionary:
	for q: Dictionary in l: if Vector2(x - q.x, z - q.z).length() < q.r: return q
	return {}
