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

## Whoever has a figure of his own must wear it, in his own colours (the eight rare ones went about in their cousins' skins): "" or what is wrong.
static func wears(id: String) -> String:
	var own := "%s/%s" % ["bosses" if Mobs.is_boss(id) else "mobs", id]
	var m := Mobs.kind(id)
	if not Models.has(own): return ""
	if m.model != id: return "wears the figure of %s, and there is %s.glb" % [m.model, own]
	return "is dyed over its own colours" if m.tint != "" else ""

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
static func area(id: String, off := 0.0) -> bool:
	for a: Dictionary in Zones.areas():
		if a.id != id: continue
		if a.has("boss"): return boss(a.boss) != null
		var p := Vector3(float(a.x), 0, float(a.z) + off)
		p.y = World.floor_at(p.x, p.z, World.height(p.x, p.z) + 1.0)
		Hero.it.place(p, PI)
		Camps._fresh = 1.0
		return true
	return false

# ---------------------------------------------------------------- what he is told, for a man of straw who can walk

static var watches := false
static var hand := 1.0                ## how many of a hundred he sees in time: 0.9 a good hand, 0.7 a sensible one, 0.4 a careless one
const EYES := 0.3                    ## seconds until he understands what he sees
static var reds: Array = []          ## {shape, q, h, until}

## Something that turns or rolls or stays: it is red too, for a while, and he sees which way it goes. shape "but": everywhere except within r of the places `at`.
static func sweep(shape: String, q: Dictionary, rate: float, wait: float, secs: float) -> void:
	if watches: reds.append({"shape": shape, "q": q, "h": null, "from": Mobs.clock + wait, "rate": rate, "until": Mobs.clock + wait + secs, "born": Mobs.clock, "misses": randf() > hand})

static func gone(h: Fx.Handle) -> void: if not reds.is_empty(): reds = reds.filter(func(r: Dictionary) -> bool: return r.h != h)

## How dangerous a place is in the next moments: 0 nothing, more the sooner.
static func danger(p: Vector3) -> float:
	var h := Unit.new()
	h.at = p
	h.r = 0.9      # he keeps a step away from the edge
	var n := 0.0
	reds = reds.filter(func(r: Dictionary) -> bool: return r.until > Mobs.clock)
	for r in reds:
		if r.misses or Mobs.clock < r.born + EYES: continue
		var q: Dictionary = r.q
		var inside := false
		var soon: float = 1.0 + 2.0 / (0.4 + r.until - Mobs.clock)
		if r.has("rate"):
			soon = 0.0
			for ahead: float in [0.0, 0.25, 0.5, 0.75, 1.0]:
				var yaw_: float = float(q.get("yaw", 0.0)) + r.rate * maxf(0.0, Mobs.clock + ahead - r.from)
				if r.shape == "line" and MobMove.in_line(h, q.at, yaw_, q.long, q.wide) or r.shape == "cone" and MobMove.in_cone(h, q.at, yaw_, q.wide, q.r): soon = maxf(soon, 4.0 - 2.5 * ahead)
			if r.shape == "but": soon = 0.0 if (q.at as Array).any(func(s: Vector3) -> bool: return Vector2(s.x - p.x, s.z - p.z).length() < float(q.r) - 0.6) else 3.0 + 0.05 * (q.at as Array).map(func(s: Vector3) -> float: return Vector2(s.x - p.x, s.z - p.z).length()).min()
			n += soon
			continue
		match r.shape:
			"circle": inside = MobMove.in_circle(h, q.at, q.r)
			"ring": inside = MobMove.in_ring(h, q.at, q.r0, q.r)
			"cone": inside = MobMove.in_cone(h, q.at, q.yaw, q.wide, q.r)
			"line": inside = MobMove.in_line(h, q.at, q.yaw, q.long, q.wide)
		if inside: n += soon
	for z in Lies.list:
		if z.heals > 0.0 or z.way != Vector2.ZERO or z.much <= 0.0 and z.aura.is_empty(): continue
		if z.test.is_valid():
			if z.pulls > 0.0 and MobMove.in_circle(h, z.at, 5.0): n += 2.0
		elif MobMove.in_circle(h, z.at, z.r): n += 1.5
	return n

## A step of a careful man: where he goes now, a direction (or nought); want: where he would like to be.
static func step(want: Vector3) -> Vector3:
	var at := Combat.hero.at
	var here_ := danger(at)
	if here_ <= 0.0:      # straight there, unless that leads into something
		var u := want - at
		u.y = 0.0
		if u.length() < 0.5: return Vector3.ZERO
		u = u.normalized()
		if danger(at + u * 1.2) <= 0.0 and danger(at + u * 2.5) <= 0.0: return u
		return Vector3.ZERO
	var best := Vector3.ZERO
	var least := here_ * 10.0 + at.distance_to(want) * 0.12
	for ring: float in [1.2, 2.5, 4.0, 6.0, 9.0]:
		for i in 16:
			var u := Vector3(sin(TAU * i / 16.0), 0, cos(TAU * i / 16.0))
			var p := at + u * ring
			if Vector2(World.push(p, 0.4).x - p.x, World.push(p, 0.4).z - p.z).length() > 0.1: continue
			var s := danger(p) * 10.0 + p.distance_to(want) * 0.12 + ring * 0.3
			if s < least - 0.05:
				least = s
				best = u
	return best
