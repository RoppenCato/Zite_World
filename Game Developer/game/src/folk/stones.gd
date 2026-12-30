class_name Stones
extends RefCounted
## Waystones, the Homeward Charm, and what becomes of him when he falls. Owner: Dale; called through Folk.
## One waystone in every hub. He touches it once; from then on he may go from any to any he knows (to rise there when he falls, it is enough that he has been in the hub): TRAVEL seconds of light. The charm brings him to the hub he bound himself to. Fallen, he rises at the nearest stone he knows, whole.

const TRAVEL := 1.5
const CHARM := 600.0                 ## seconds between two uses
const CAST := 5.0
const LIES := 8.0                    ## he rises by himself after so long
const HUE := Color("5ff0e0")
const MAKE := 150.0

static var known := {}
static var been := {}                ## the hubs he has set foot in: he rises there
static var bound := "hearthglade"
static var placed := {}              ## hub: {"x", "z", "y" over the sea, where it stands on a deck} from world/places
static var _wait := 0.0
static var _root: Node3D
static var _nodes := {}              ## hub: {"node", "core", "shaft", "motes", "t"}
static var _go := {}                 ## under way: {"to", "t", "light", "set"}
static var _lies := -1.0
static var _was_down := false
static var _calm: Array[Vector3] = []      ## the last quiet places he passed on his own feet, the newest last
static var _at := {}
static var _stood := {}

static func start(root: Node3D) -> void:
	_root = root
	_nodes = {}
	_go = {}
	_at = {}
	_stood = {}
	_lies = -1.0
	_fresh()
	_was_down = false
	Save.keep("folk", _give, _take, 1)

static func _fresh() -> void:
	known = {"hearthglade": true}
	been = {}
	bound = "hearthglade"
	_wait = 0.0
	_calm.clear()

static func _give() -> Dictionary: return {"known": known.duplicate(), "been": been.duplicate(), "bound": bound, "wait": _wait, "mounts": Mounts.owned.duplicate(), "ride": Mounts.pick, "letters": Waits.sent.duplicate(), "finds": Finds.give()}
static func _take(d: Dictionary) -> void:
	_fresh()
	known.merge(d.get("known", {}), true)
	been.merge(d.get("been", {}), true)
	bound = str(d.get("bound", "hearthglade"))
	_wait = float(d.get("wait", 0.0))
	Mounts.owned = (d.get("mounts", {}) as Dictionary).duplicate()
	Mounts.pick = str(d.get("ride", ""))
	Waits.sent = (d.get("letters", {}) as Dictionary).duplicate()
	Waits._goes()
	Mounts.off()
	Finds.take(d.get("finds", {}))
	_lies = -1.0
	if _go: _arrive()

# ---- where they stand ----

static func spot(hub: String) -> Vector3:
	if not _at.has(hub):
		var q: Dictionary = placed.get(hub, Data.table("npcs").waystones.get(hub, {}))
		if q.is_empty():
			var h := Zones.one(hub)
			q = {"x": float(h.get("x", 0)) + 10.0, "z": float(h.get("z", 0)) + 14.0}
		if not placed.has(hub): for s: Dictionary in Finds.spots(): if s.kind == "waystone" and s.id == hub: q = s
		_at[hub] = Vector3(q.x, float(q.y) if placed.has(hub) and q.has("y") else World.height(q.x, q.z), q.z)
	var p: Vector3 = _at[hub]
	return Vector3(p.x, World.floor_at(p.x, p.z, p.y + 0.5), p.z)

static var beside := {}                                      ## a hub: what Chuck set down round its stone that would stand before the eye (Folk._spots)
static func before(hub: String) -> Vector3: return stand(hub).at

## Where he stands when he comes to a stone, and which way he looks: a little beside it, the hub's middle before him, and behind him, where the eye is, neither the stone nor a lantern.
static func stand(hub: String) -> Dictionary:
	if _stood.has(hub): return _stood[hub]
	var s := spot(hub)
	var h := Zones.one(hub)
	var way := Vector3(float(h.x) - s.x, 0, float(h.z) - s.z).normalized()
	var right := Vector3(-way.z, 0, way.x)
	var by: Array = beside.get(hub, []).filter(func(t: Dictionary) -> bool: return Vector2(float(t.x) - s.x, float(t.z) - s.z).length() < 22.0 and _in_the_way(t.m))
	var best := {"at": s + way * 2.6, "yaw": atan2(way.x, way.z)}
	var most := -INF
	for aside: float in [3.2, -3.2, 2.4, -2.4]:
		for fore: float in [1.0, 2.6, 4.0]:
			var p := s + way * fore + right * aside
			p.y = World.floor_at(p.x, p.z, s.y + 0.6)
			if absf(p.y - s.y) > 0.7 or World.water(p.x, p.z) > p.y: continue
			if World.push(p, 0.45).distance_to(p) > 0.05: continue
			for turn: float in [0.0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2, 1.8, -1.8]:
				var face := way.rotated(Vector3.UP, turn)
				var eye := p + Vector3(0, 1.5, 0)
				var back := eye + (-face * cos(0.3) + Vector3(0, sin(0.3), 0)) * 9.0
				var much := World.clear(eye, back) * 4.0 + World.clear(eye, eye + face * 14.0) - absf(turn) * 0.5
				if _off(s, p, back) < 2.3: much -= 3.0
				for t: Dictionary in by: if _off(Vector3(t.x, 0, t.z), p, back) < (3.0 if "string" in t.m else 1.5): much -= 1.0
				if much > most + 0.01:
					most = much
					best = {"at": p, "yaw": atan2(face.x, face.z)}
	_stood[hub] = best
	return best

static func _in_the_way(m: String) -> bool: return ["lamp", "lantern", "sign", "awning", "stall", "banner", "tree", "brazier"].any(func(w: String) -> bool: return w in m)
static func _off(o: Vector3, a: Vector3, b: Vector3) -> float: return Geometry2D.get_closest_point_to_segment(Vector2(o.x, o.z), Vector2(a.x, a.z), Vector2(b.x, b.z)).distance_to(Vector2(o.x, o.z))

static func all() -> Array:
	return Zones.hubs().map(func(h: Dictionary) -> Dictionary: return {"id": h.id, "name": h.name, "at": spot(h.id), "known": known.has(h.id), "levels": Zones.one(h.zone).get("levels", [1, 60]), "bound": bound == h.id})

static func near(at: Vector3) -> Array:
	var o := []
	for id: String in _nodes:
		var n: Node3D = _nodes[id].node
		if Vector2(n.position.x - at.x, n.position.z - at.z).length() < 5.0:
			var name_: String = "Waystone of %s" % Zones.one(id).name
			o.append({"id": "stone " + id, "kind": "waystone", "name": name_, "do": "Travel" if known.has(id) and known.size() > 1 else "Touch the waystone", "at": n.position})
	return o

static func touch(hub: String) -> void:
	if not known.has(hub):
		known[hub] = true
		if _nodes.has(hub): _nodes[hub].t = 1.0
		Fx.play("waystone_touch", {"at": spot(hub)})
		Bus.it.waystone.emit(hub)
		Ui.say("The waystone of %s knows you now" % Zones.one(hub).name)
		return
	if known.size() < 2:
		Ui.say("It knows no other place yet. Touch the waystones you find")
		return
	if Ui.it.boards.has("map") and Ui.get_panel("map").has_method("travels"): Ui.open("map", {"travel": true, "from": hub})
	else: _ask(hub)

## Until the map can be asked: a list.
static func _ask(hub: String) -> void:
	var c := []
	for s: Dictionary in all(): if s.known and s.id != hub: c.append(["%s  (%d to %d)" % [s.name, int(s.levels[0]), int(s.levels[1])], travel.bind(s.id), "travel"])
	c.append(["Stay here", Ui.shut, "bye"])
	Ui.talk({"who": "Waystone", "words": Zones.one(hub).name, "text": "It hums, and somewhere far off another one answers.", "choices": c})

# ---- travelling ----

static func travel(id: String) -> void:
	if not known.has(id) or _go or Hero.it.down: return
	if Combat.hero and Combat.hero.in_fight:
		Bus.it.refused.emit("Not while you are fighting")
		return
	Mounts.off()
	Folk.expect(id)
	if Ui.panel != "": Ui.shut()
	var h := Hero.it
	var light := Node3D.new()
	_root.add_child(light)
	light.position = h.at
	light.add_child(Glow.shaft(HUE, 7.0, 0.9))
	light.add_child(Glow.motes(HUE, 0.9, 3.0, 26))
	light.add_child(Glow.ring(HUE, 1.7))
	light.get_child(2).position.y = 0.06
	Fx.play("waystone_go", {"at": h.at, "unit": Combat.hero})
	Snd.play("waystone_go")
	h.fixed = {"x": h.at.x, "y": h.at.y, "z": h.at.z, "yaw": h.yaw, "clip": "idle"}
	_go = {"to": id, "t": 0.0, "light": light, "set": false}

static func under_way() -> bool: return not _go.is_empty()

static func _travels(dt: float) -> void:
	if _go.is_empty(): return
	_go.t += dt
	var u: float = _go.t / TRAVEL
	var k := smoothstep(0.0, 0.42, u) * (1.0 - smoothstep(0.62, 1.0, u))
	if is_instance_valid(_go.light):
		for n: Node3D in _go.light.get_children(): Glow.much(n, k * 1.4)
	Ui.it.curtain.color.a = smoothstep(0.34, 0.48, u) * (1.0 - smoothstep(0.55, 0.72, u))
	if u >= 0.5 and not _go.set: _arrive()
	if u >= 1.0:
		_go.light.queue_free()
		_go = {}
		Ui.it.curtain.color.a = 0.0

static func _arrive() -> void:
	_go.set = true
	var h := Hero.it
	h.fixed = null
	var to := stand(_go.to)
	h.place(to.at, to.yaw)
	Main.it.view.yaw = h.yaw
	if is_instance_valid(_go.light): _go.light.position = h.at
	Fx.play("waystone_come", {"at": h.at, "unit": Combat.hero})

# ---- the charm ----

static func charm() -> Dictionary: return {"left": _wait, "of": CHARM, "hub": bound, "name": Zones.one(bound).get("name", "")}

static func bind(hub: String) -> void:
	bound = hub
	Ui.say("The Homeward Charm now leads to %s" % Zones.one(hub).name)

static func home() -> void:
	if _wait > 0.0:
		Bus.it.refused.emit("The charm sleeps for %d more minutes" % ceili(_wait / 60.0) if _wait > 60.0 else "The charm sleeps for %d more seconds" % ceili(_wait))
		return
	if Combat.hero and Combat.hero.in_fight:
		Bus.it.refused.emit("Not while you are fighting")
		return
	Mounts.off()
	if Hero.it.moves() or not Hero.it.ground: Bus.it.refused.emit("Stand still for it")
	else:
		Folk.expect(bound)
		Combat.cast_free("homeward", CAST, _homeward, {"name": "Homeward Charm", "icon": "homeward_charm"})

static func _homeward() -> void:
	_wait = CHARM
	known[bound] = true
	travel(bound)

# ---- falling ----

static func _fall() -> void:
	if _lies >= 0.0: return
	Mounts.off()
	_lies = LIES

## Where he would rise: the nearest stone of a hub he has been in.
static func nearest(at: Vector3) -> String:
	var best := "hearthglade"
	var least := INF
	for id: String in known.merged(been):
		var s := spot(id)
		var d := Vector2(s.x - at.x, s.z - at.z).length()
		if d < least:
			least = d
			best = id
	return best

## The lair he lies in or just outside of: its boss's id, or "".
static func _lair(at: Vector3, more := 40.0) -> String:
	for id: String in Camps.lairs:
		var L: Dictionary = Camps.lairs[id]
		if Vector2(L.at.x - at.x, L.at.z - at.z).length() < float(L.r) + more: return id
	return ""

## A quiet place outside the lair he fell at, the nearest he has walked over himself (so there is a way) with nobody near it now; INF: none.
static func _outside() -> Vector3:
	var id := _lair(Hero.it.at)
	var best := Vector3.INF
	if id == "": return best
	var c: Vector3 = Camps.lairs[id].at
	var least := float(Camps.lairs[id].r) + 90.0
	for p in _calm:
		var d := Vector2(p.x - c.x, p.z - c.z).length()
		if d < least and _quiet(p):
			least = d
			best = p
	return best

static func _quiet(p: Vector3) -> bool:
	for m in Mobs.list: if not m.dead and Vector2(m.at.x - p.x, m.at.z - p.z).length() < 20.0: return false
	return true

## A step every 7 m is kept, the last 24: on firm dry ground, out of a fight, outside every lair, nobody near.
static func _walks() -> void:
	var h := Hero.it
	if h.down or not h.ground or h.fixed != null or Combat.hero == null or Combat.hero.in_fight: return
	if _calm.size() and _calm[-1].distance_to(h.at) < 7.0: return
	if World.water(h.at.x, h.at.z) > h.at.y or World.normal(h.at.x, h.at.z).y < 0.85 or _lair(h.at, 12.0) != "" or not _quiet(h.at): return
	_calm.append(h.at)
	if _calm.size() > 24: _calm.pop_front()

## {"id", "name": the town, "in": seconds, "near": the lair he may rise outside of, or ""}
static func rises() -> Dictionary:
	if _lies < 0.0: return {}
	var id := nearest(Hero.it.at)
	var near := "" if _outside() == Vector3.INF else str(Zones.one(str(Camps.lairs[_lair(Hero.it.at)].row.id)).name)
	return {"id": id, "name": Zones.one(id).name, "in": _lies, "near": near}

## At a lair he rises outside it and need not walk the whole way again (mine, 2026-12-30: up to three minutes each time); else, or if he will, at the town's stone.
static func rise(town := false) -> void:
	if _lies < 0.0: return
	_lies = -1.0
	var at := Vector3.INF if town else _outside()
	Mobs.let_go()
	if at != Vector3.INF:
		var c: Vector3 = Camps.lairs[_lair(Hero.it.at)].at
		Combat.rise(at)      # it tells Bus.rose
		Hero.it.place(Hero.it.at, atan2(c.x - at.x, c.z - at.z))
	else:
		var id := nearest(Hero.it.at)
		Folk.expect(id)
		Combat.rise(before(id))
		Hero.it.place(Hero.it.at, stand(id).yaw)
	Main.it.view.yaw = Hero.it.yaw
	Fx.play("waystone_come", {"at": Hero.it.at, "unit": Combat.hero})

# ---- once a frame ----

static func tick(dt: float) -> void:
	_wait = maxf(0.0, _wait - dt)
	_travels(dt)
	_walks()
	if _lies < 0.0:
		if Hero.it.down and not _was_down: _fall()
	else:
		if not Hero.it.down: _lies = -1.0      # somebody has raised him (a phoenix)
		else:
			_lies = maxf(0.0, _lies - dt)
			if _lies == 0.0: rise()
	_was_down = Hero.it.down
	var e := Hero.it.at
	var least := INF
	var hums := ""
	for h: Dictionary in Zones.hubs():
		var d := Vector2(float(h.x) - e.x, float(h.z) - e.z).length()
		if d < float(h.r) and not been.has(h.id): been[h.id] = true
		if _nodes.has(h.id):
			if d > MAKE + 260.0:
				World.gone(_nodes[h.id].wall)
				_nodes[h.id].node.queue_free()
				_nodes.erase(h.id)
			else:
				_shine(_nodes[h.id], h.id, dt, e)
				if d < least:
					least = d
					hums = h.id
		elif d < MAKE + 210.0 and Models.ready("props/waystone"): _make(h.id)
	var far := e.distance_to(_nodes[hums].node.position) if hums else INF
	Snd.bed("waystone_loop", (1.0 - smoothstep(3.0, 26.0, far)) * (0.7 if known.has(hums) else 0.35), _nodes[hums].node.position if hums else null)

static func _make(hub: String) -> void:
	var n := Node3D.new()
	_root.add_child(n)
	n.position = spot(hub)
	var core: Node3D
	if Models.has("props/waystone"):
		var m := Models.make("props/waystone")
		n.add_child(m)
		core = m.find_child("core", true, false)
	else:
		n.add_child(Glow.turned([[2.3, -0.6, "8a86a8"], [2.3, 0.10, "a9a6c4"], [2.0, 0.24, "c9c6de"], [1.5, 0.26, "bdb9d6"], [1.45, 0.42, "a9a6c4"], [1.2, 0.5, "d6d3e6"], [0.0, 0.5, "d6d3e6"]], 10))
		core = Node3D.new()
		core.add_child(Glow.turned([[0.0, 0.75, "3a62e0", 0.9], [0.34, 1.35, "4a8cf0", 0.8], [0.50, 2.35, "58d8ec", 0.75], [0.30, 3.05, "8ff6ec", 0.85], [0.0, 3.75, "e8fffa", 1.0]], 6, true, "crystal"))
		n.add_child(core)
		for i in 5:
			var a := TAU * i / 5.0
			var s := Glow.turned([[0.24, 0.0, "8a86a8"], [0.20, 0.75, "b4b0cc"], [0.0, 1.0, "d6d3e6"]], 5)
			n.add_child(s)
			s.position = Vector3(sin(a), 0.0, cos(a)) * 1.85
			s.rotation = Vector3(-cos(a) * 0.12, a, sin(a) * 0.12)
			var r := Glow.turned([[0.0, 0.32, "8ff6ec", 1.0], [0.05, 0.45, "8ff6ec", 1.0], [0.0, 0.6, "8ff6ec", 1.0]], 4, true, "crystal")
			s.add_child(r)
			r.position = Vector3(0, 0, -0.19)
	var shaft := Glow.shaft(HUE, 9.0, 0.7)
	n.add_child(shaft)
	shaft.position.y = 0.5
	var motes := Glow.motes(HUE, 1.6, 2.6, 18)
	n.add_child(motes)
	var ring := Glow.ring(HUE, 2.6)
	n.add_child(ring)
	ring.position.y = 0.30
	var lamp := OmniLight3D.new()
	lamp.light_color = HUE
	lamp.omni_range = 9.0
	lamp.position.y = 2.4
	n.add_child(lamp)
	_nodes[hub] = {"node": n, "core": core, "shaft": shaft, "motes": motes, "ring": ring, "lamp": lamp, "t": 0.0, "wall": World.wall(n.position, 0.9, 3.0), "k": 1.0 if known.has(hub) else 0.0}

static func _shine(q: Dictionary, hub: String, dt: float, e: Vector3) -> void:
	q.t = maxf(0.0, q.t - dt * 0.7)
	q.k = move_toward(q.k, 1.0 if known.has(hub) else 0.0, dt * 0.8)
	var near_: float = 1.0 - smoothstep(4.0, 16.0, Vector2(q.node.position.x - e.x, q.node.position.z - e.z).length())
	if q.core:
		q.core.rotation.y += dt * (0.35 + 1.2 * q.t)
		q.core.position.y = 0.12 * sin(Main.it.clock * 1.1) + 0.1
	Glow.much(q.shaft, 0.16 + 0.26 * q.k + 0.25 * near_ * q.k + 1.6 * q.t)
	Glow.much(q.motes, 0.25 + 0.75 * q.k + q.t)
	Glow.much(q.ring, 0.15 + 0.5 * q.k + 0.4 * near_ + 2.0 * q.t)
	q.lamp.light_energy = 0.5 + 0.9 * q.k + 2.0 * q.t
