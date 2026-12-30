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

static func hub_at(x: float, z: float) -> Dictionary: return _in(hubs(), x, z)
static func area_at(x: float, z: float) -> Dictionary: return _in(areas(), x, z)
static func _in(l: Array, x: float, z: float) -> Dictionary:
	for q: Dictionary in l: if Vector2(x - q.x, z - q.z).length() < q.r: return q
	return {}
