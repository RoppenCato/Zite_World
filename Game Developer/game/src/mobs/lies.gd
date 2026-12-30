class_name Lies
extends RefCounted
## What mobs leave lying, let roll or let fly: pools, falling arrows, a whirl that wanders, orbs that follow him, rain that heals their own, a bolt in the air. Owner: Curt.
##   Lies.put({"at", "r", "for", "src": mob, "id": "wax_fire", ...}) -> One      it is there for so many seconds; what it does stands at `One`
##   Lies.fly(from, to, secs, fx, more, func(): ...)                             flies there (a place or a Unit) and does that as it lands

class One:
	var at := Vector3.ZERO
	var r := 2.0
	var left := 5.0
	var of := 5.0
	var wait := 0.0              ## it does nothing before this is over (it is told)
	var every := 0.6             ## how often it bites whoever stands in it
	var next := 0.0
	var src: Mob
	var id := "pool"
	var school := "nature"
	var much := 0.3              ## each time, in plain swings
	var aura := {}               ## laid on him each time
	var once := false            ## it is gone when it has bitten
	var heals := 0.0             ## it heals its own instead: a share of their health each time
	var way := Vector2.ZERO      ## it goes so, metres a second
	var follows := 0.0           ## and turns to him so quickly (radians a second); under nought it is drawn to him without a way of its own
	var wanders := 0.0           ## or turns by itself, now here now there
	var grows := 0.0             ## metres a second, up to `most`
	var most := 99.0
	var pulls := 0.0             ## it draws him in, metres a second
	var shove := 0.0
	var stays := false           ## it outlives whoever made it
	var walls := false           ## walls end it
	var test := Callable()       ## func(one) -> bool: whether he is in it (left out: a circle)
	var each := Callable()       ## func(one, dt)
	var bites := Callable()      ## func(one): in place of the harm
	var ends := Callable()       ## func(one): as it goes
	var fx: Fx.Handle
	var turn := 0.0
	var over := false
	func stop() -> void:
		if over: return
		over = true
		if fx: fx.stop()
		if ends.is_valid(): ends.call(self)

static var list: Array[One] = []

static func clear() -> void:
	for q in list: if q.fx: q.fx.stop()
	list.clear()

static func put(o: Dictionary) -> One:
	var q := One.new()
	for k: String in o: if k != "for" and k != "fx" and k in q: q.set(k, o[k])
	q.left = o.get("for", 5.0)
	q.of = q.left
	q.next = q.wait
	q.at.y = World.floor_at(q.at.x, q.at.z, q.at.y + 1.0)
	var name: String = o.get("fx", "%s_%s_lie" % [q.src.id if q.src else "mob", q.id])
	if name != "": q.fx = Fx.play(name, {"at": q.at, "r": q.r, "t": q.left, "school": q.school, "level": q.src.level if q.src else 1})
	list.append(q)
	return q

static func fly(from: Vector3, to: Variant, secs: float, fx: String, more: Dictionary, lands: Callable) -> void:
	if fx != "": Fx.play(fx, {"from": from, "to": to, "t": secs}.merged(more, true))
	Mobs.later(secs, lands)

## Those of one mob end with it, but for what stays.
static func end_of(m: Mob) -> void:
	for q in list: if q.src == m and not q.stays: q.stop()

static func tick(dt: float) -> void:
	var h := Mobs.him()
	for i in range(list.size() - 1, -1, -1):
		if i >= list.size(): continue
		var q := list[i]
		q.left -= dt
		if q.left <= 0.0 or q.src and q.src.dead and not q.stays: q.stop()
		if q.over:
			list.remove_at(i)
			continue
		if q.wait > 0.0:
			q.wait -= dt
			continue
		if q.grows != 0.0: q.r = minf(q.most, q.r + q.grows * dt)
		_goes(q, h, dt)
		if q.each.is_valid(): q.each.call(q, dt)
		if q.pulls > 0.0 and not h.dead:
			var u := q.at - h.at
			u.y = 0.0
			var l := u.length()
			if l < q.r and l > 0.6: Mobs.drag_him(u / l * q.pulls * dt)
		q.next -= dt
		if q.next > 0.0: continue
		if q.heals > 0.0:
			q.next = q.every
			for u in Mobs.list:
				if u is Mob and not u.dead and u.hp < u.hp_max and u.flat(q.at) < q.r + u.r: Combat.heal(q.src, u, u.hp_max * q.heals, {"id": "%s_%s" % [q.src.id, q.id], "school": q.school})
			continue
		if h.dead: continue
		var inside: bool = q.test.call(q) if q.test.is_valid() else MobMove.in_circle(h, q.at, q.r)
		if not inside: continue
		q.next = q.every
		if q.bites.is_valid(): q.bites.call(q)
		elif q.src:
			q.src.hurt_him(q.much, q.id, q.school)
			if not q.aura.is_empty(): Mobs.lay(q.src, q.aura, "%s_%s" % [q.src.id, q.id])
			if q.shove > 0.0: Mobs.throw_him(q.at, q.shove, 0.3)
		if q.once: q.stop()

static func _goes(q: One, h: Unit, dt: float) -> void:
	if q.follows != 0.0 and not h.dead:
		var u := Vector2(h.at.x - q.at.x, h.at.z - q.at.z)
		var want := atan2(u.x, u.y)
		var v := q.way.length()
		var now := atan2(q.way.x, q.way.y)
		now += clampf(angle_difference(now, want), -q.follows * dt, q.follows * dt)
		q.way = Vector2(sin(now), cos(now)) * v
	elif q.wanders > 0.0:
		q.turn = clampf(q.turn + randf_range(-6.0, 6.0) * dt, -q.wanders, q.wanders)
		q.way = q.way.rotated(q.turn * dt)
	if q.way == Vector2.ZERO: return
	var p := q.at + Vector3(q.way.x, 0, q.way.y) * dt
	if q.walls:
		var s := World.push(p, 0.4)
		if Vector2(s.x - p.x, s.z - p.z).length() > 0.2:
			q.stop()
			return
	p.y = maxf(World.floor_at(p.x, p.z, q.at.y + 1.0), World.water(p.x, p.z))
	q.at = p
	if q.fx: q.fx.move(p)
