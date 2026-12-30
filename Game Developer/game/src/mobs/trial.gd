class_name Trial
extends RefCounted
## For tests and pictures only: a mob, a boss or an area where he stands (the words `mob`, `boss`, `area` of src/shot.gd), and a man of straw who fights with plain blows. Owner: Curt.

static func before(metres: float, left := 0.0) -> Vector3:
	var a := Hero.it.yaw
	return Hero.it.at + Vector3(sin(a), 0, cos(a)) * metres + Vector3(cos(a), 0, -sin(a)) * left

## One of a kind before him. level 0: the middle of what the world has it at.
static func mob(id: String, metres := 8.0, level := 0, rank := "") -> Unit:
	if Mobs.is_boss(id): return boss(id, metres)
	var m := Mobs.spawn(id, before(metres), level if level > 0 else level_of(id), rank)
	m.yaw = m.yaw_to(Hero.it.at)
	m.face = m.yaw
	return m

static func level_of(id: String) -> int:
	for a: Dictionary in Zones.areas():
		if a.has("boss"):
			if a.boss == id: return int(a.level)
			continue
		for q: Dictionary in a.mobs: if q.id == id: return int(round((float(q.levels[0]) + float(q.levels[1])) * 0.5))
		if a.has("rare") and a.rare.id == id: return int(a.rare.level)
	return 10

## A boss: in its own lair, he at the lair's edge; or, with metres, just before him wherever he is.
static func boss(id: String, metres := 0.0) -> Unit:
	if metres > 0.0: return Camps.stand_boss(id, before(metres))
	var L := Camps.lair(id)
	if L.is_empty(): return null
	var b := Camps.stand_boss(id, L.at) as Boss
	var p := b.on_floor(b.lair.yaw, float(b.lair.r) + 4.0)
	Hero.it.place(p, atan2(b.at.x - p.x, b.at.z - p.z))
	return b

## He stands in the middle of an area (in: metres to its middle), and whoever lives there stands about him.
static func area(id: String, off := 0.0) -> void:
	for a: Dictionary in Zones.areas():
		if a.id != id: continue
		var p := Vector3(float(a.x), 0, float(a.z) + off)
		p.y = World.floor_at(p.x, p.z, World.height(p.x, p.z) + 1.0)
		Hero.it.place(p, PI)
		Camps._fresh = 1.0
