class_name World
## The world he walks in: one land of nine zones, its sky, water, weather and everything that grows. Owner: Keith. The land's shape and places are Ross's files (world/land/), the zones' names Roland's (data/zones.json), the light data/moods.json.
##
## Made:            build(root, args)            once. args: clock=17.5, weather=rain, land=C:/folder (another bake), day_minutes=40, been=3600 (so many seconds it has gone on already)
##                  step(dt, eye)                each frame; `walkers` first: the feet of those who walk, the hero's first (grass bends for them)
## Asked:           height(x, z)  normal(x, z)  water(x, z) (its face, or -INF)  ground(x, z) ("grass", "sand", ...)  floor_at(x, z, y) (ground or what he can stand on, at the height y)
##                  push(at, r) (out of what stands there)  clear(a, b, trunks) (how much of the way is free, 0 to 1)
## Places:          spot(name) -> Vector3        "start", "far", a zone, a hub, an area, any id in world/land/spots.json;  turn(name) the way one looks there
##                  spots(kind)                  [{"name", "kind", "at", "turn"}]: "camp", "herb", "chest", "view", "lair", "hub", "waystone", "zone"; "" all of them
##                  zone(x, z) -> Dictionary     {"id", "name", "say", "level": [from, to], "x", "z", "r"};  zone_id(x, z);  zones
##                  open(x, z, r) -> bool        whether a round is level, dry, off the roads and empty;  some_place(zone, dice, r)  such a place somewhere in a zone;  room(near, r, reach) one near a point
## Put in it:       wall(at, r, high) / box(...) and gone(it)  something solid;  Lamps.add(...) a fire or a lamp
## The hour:        clock (0 to 24), day, now (night 0 to 1, rain, snow, sand, mist, wind, wet, storm, share ...);  set_weather("rain"), at_hour(20.5)

static var it: Node3D
static var kind := "zite"
static var args := {}
static var walkers: Array[Vector3] = []
static var moves := false
static var eye := Vector3.ZERO
static var low := 0.0              ## how high the land lies about him: the mist begins there
static var built := 0
static var built_ms := 0
static var on_built: Array[Callable] = []
static var on_leave: Array[Callable] = []
static var zones: Array[Dictionary] = []
static var gates: Array[Dictionary] = []      ## the starter's; none here
static var row := {}
static var clock: float:
	get: return Sky3.hour
	set(v): Sky3.hour = fposmod(v, 24.0)
static var day: int:
	get: return Sky3.day
	set(v): Sky3.day = v
static var now: Dictionary:
	get: return Sky3.now

static var _spots := {}
static var _seen := {}
static var _was := Vector3.ZERO
static var _parts := {}
static var cost := 0.0           ## milliseconds the last step needed (tests/frames.gd)
static var dear := {}            ## the dearest single step of each part since this was last emptied, in ms
static var _tick := 0
static var took := {}              ## milliseconds each part needed

# ---------------------------------------------------------------- made

## 0 low, 1 middle, 2 high: Save.settings.picture ("low", "middle", "" or "high"), or picture=low on the command line.
static func level() -> int:
	var p := str(args.get("picture", Save.settings.get("picture", "")))
	return 0 if p == "low" or args.has("low") else 1 if p == "middle" else 2

## "low", "middle" or "high", from the settings: takes hold at once (the land is laid out anew, a second or two); nothing else in the world is touched.
static func set_picture(p: String) -> void:
	Save.settings["picture"] = p
	args.erase("picture")
	args.erase("low")
	if not is_instance_valid(it): return
	for q: Array in [["sky", Sky3], ["terrain", Terrain], ["plants", Plants], ["grass", Grass], ["sea", Water], ["deep", Deep], ["motes", Motes]]:
		_parts[q[0]].free()
		_parts[q[0]] = q[1].new()
		it.add_child(_parts[q[0]])
		_parts[q[0]].start()
	Sky3.tick(0.0, true)
	var at := eye
	eye = at + Vector3(0, 1000, 0)
	step(0.0, at)

static func build(root: Node3D, args_: Dictionary) -> void:
	var t0 := Time.get_ticks_msec()
	args = args_
	on_leave = on_leave.filter(func(c: Callable) -> bool: return c.is_valid())
	on_built = on_built.filter(func(c: Callable) -> bool: return c.is_valid())
	for c in on_leave: c.call()
	if is_instance_valid(it): it.free()
	Lamps.fresh()
	Fire.fresh()
	_parts = {}
	Plants.stood = false
	_seen = {}
	took = {}
	Sky3.hour = float(args.get("clock", 9.0))
	Sky3.day = int(args.get("day", 1))
	Sky3.pace = 24.0 / maxf(0.2, float(args.get("day_minutes", 40.0))) / 60.0
	Sky3.time = float(args.get("been", Sky3.time))
	Sky3._gold = float(args.get("gold", 0.0))
	Sky3._hush = float(args.get("hush", 0.0))
	Weather.set_kind(str(args.get("weather", "")))
	it = Node3D.new()
	it.name = "World"
	Shade.put("w_noise", load("res://world/tex/mottle.png"))
	Land.read()
	Crown.plain()
	_places()
	took.land = Time.get_ticks_msec() - t0
	Solid.start(Land.x1 - 2.0)
	root.add_child(it)
	eye = spot("start") + Vector3(0, 2, 0)
	low = eye.y
	for q: Array in [["sky", Sky3.new()], ["heaven", Heaven.new()], ["terrain", Terrain.new()], ["plants", Plants.new()], ["grass", Grass.new()], ["sea", Water.new()], ["deep", Deep.new()], ["motes", Motes.new()], ["marks", Landmarks.new()], ["lamps", Lamps.new()]]:
		var t := Time.get_ticks_msec()
		_parts[q[0]] = q[1]
		it.add_child(q[1])
		q[1].start()
		took[q[0]] = Time.get_ticks_msec() - t
	Sky3.tick(0.0, true)
	step(0.0, eye)
	Pace.start()
	built += 1
	built_ms = Time.get_ticks_msec() - t0
	if args.has("quiet"): print("the world stands after %d ms %s" % [built_ms, took])
	for c in on_built: if c.is_valid(): c.call()
	if built == 1: Save.keep("world", _give, _take)

static func part(name: String) -> Node: return _parts.get(name)

static func _give() -> Dictionary: return {"clock": clock, "day": day}
static func _take(d: Dictionary) -> void:
	clock = float(d.get("clock", 9.0))
	day = int(d.get("day", 1))
	Sky3.tick(0.0, true)

# ---------------------------------------------------------------- each frame

static func step(dt: float, eye_: Vector3) -> void:
	if not is_instance_valid(it): return
	var t0 := Time.get_ticks_usec()
	var cam := it.get_viewport().get_camera_3d()
	if cam: eye_ = cam.global_position
	var jump := eye_.distance_to(eye) > 60.0
	eye = eye_
	if walkers.size():
		moves = dt > 0.0 and walkers[0].distance_to(_was) > dt * 0.5
		_was = walkers[0]
	var g := Land.height(eye.x, eye.z)
	low = g if jump else lerpf(low, g, 1.0 - exp(-dt * 0.35))
	_tick = Time.get_ticks_usec()
	Sky3.tick(dt, jump)
	if dt > 0.0: Crown.tick(it)
	_parts.heaven.tick()
	_took("sky")
	_parts.terrain.tick(eye, jump)
	_took("terrain")
	_parts.plants.tick(eye, jump, dt)
	_took("plants")
	_parts.grass.tick(eye, jump)
	_took("grass")
	_parts.sea.tick(eye, jump)
	_took("sea")
	_parts.deep.tick(eye)
	_took("deep")
	_parts.motes.tick(dt, eye)
	_took("motes")
	_parts.marks.tick(dt)
	_parts.lamps.tick(dt, eye)
	_took("lamps")
	if dt > 0.0: Pace.tick(dt)
	cost = (Time.get_ticks_usec() - t0) / 1000.0

static func _took(part_: String) -> void:
	var t := Time.get_ticks_usec()
	dear[part_] = maxf(dear.get(part_, 0.0), (t - _tick) / 1000.0)
	_tick = t

# ---------------------------------------------------------------- asked

static func height(x: float, z: float) -> float: return Land.height(x, z)
static func normal(x: float, z: float) -> Vector3: return Land.normal(x, z)
static func floor_at(x: float, z: float, y: float) -> float: return Solid.floor_at(x, z, y, Land.height(x, z))
static func push(at: Vector3, r: float) -> Vector3: return Solid.push(at, r)
## The water's face at a place, or -INF where it is dry.
static func water(x: float, z: float) -> float: return Land.water(x, z)
## What he treads on, as Snd.foot names it: grass sand wetsand gravel rock wood water snow mud cobble.
static func ground(x: float, z: float) -> String:
	var g := Land.ground(x, z)
	return "snow" if g == "grass" and now.get("lie", 0.0) > 0.5 else "mud" if g == "gravel" and now.get("wet", 0.0) > 0.7 else g

## How much of the way from a to b is free, 0 to 1: the ground, stones, houses; tree trunks too if `trunks` (an arrow, a bolt; the eye sees past them).
static func clear(a: Vector3, b: Vector3, trunks := false) -> float:
	var k := Solid.way(a, b, not trunks)
	var d := b - a
	var n := maxi(1, ceili(Vector2(d.x, d.z).length() * k / 1.0))
	var over := a.y - Land.height(a.x, a.z)
	for i in range(1, n + 1):
		var t := k * i / n
		var o := a.y + d.y * t - Land.height(a.x + d.x * t, a.z + d.z * t)
		if o < 0.0: return maxf(0.0, t - k / n * clampf(-o / maxf(1e-4, over - o), 0.0, 1.0))
		over = o
	return k

# ---------------------------------------------------------------- places

static func _places() -> void:
	zones = []
	_spots = {}
	for q: Dictionary in Zones.zones():
		zones.append({"id": q.id, "name": q.name, "say": q.name, "kind": q.id, "level": q.levels, "x": float(q.x), "z": float(q.z), "r": float(q.w) * 0.5})
		_spots[q.id] = {"id": q.id, "kind": "zone", "x": q.x, "z": q.z, "yaw": 0.0}
	for q: Dictionary in Zones.areas(): _spots[q.id] = {"id": q.id, "kind": "area", "x": q.x, "z": q.z, "yaw": 0.0}
	for q: Dictionary in Zones.hubs(): _spots[q.id] = {"id": q.id, "kind": "hub", "x": q.x, "z": q.z, "yaw": 0.0}
	var f := Land.folder + "/spots.json"
	if FileAccess.file_exists(f):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f))
		if d is Dictionary: for q: Dictionary in d.spots: _spots[str(q.id)] = q
	var st: Dictionary = Zones.start()      # where he wakes: data/zones.json
	_spots.start = {"id": "start", "kind": "start", "x": float(st.x), "z": float(st.z), "yaw": float(st.get("yaw", PI))}

static func spot(name: String) -> Vector3:
	if _seen.has(name): return _seen[name]
	var n := name
	if n == "far": n = "lastlight"
	if n.begins_with("nature/") or not _spots.has(n):
		for k: String in _spots: if str(_spots[k].get("name", "")) == name: n = k
	if not _spots.has(n):
		push_warning("World.spot: no place called '%s'" % name)
		n = "start"
	var q: Dictionary = _spots[n]
	var at := push(Vector3(float(q.x), height(float(q.x), float(q.z)), float(q.z)), 0.5)
	at.y = floor_at(at.x, at.z, height(at.x, at.z) + 0.3)
	_seen[name] = at
	return at

static func turn(name: String) -> float: return float(_spots.get(name, {}).get("yaw", 0.0))

static func spots(kind_ := "") -> Array:
	var l := []
	for k: String in _spots: if kind_ == "" or _spots[k].kind == kind_: l.append({"name": k, "kind": _spots[k].kind, "at": spot(k), "turn": turn(k)})
	return l

static func zone_id(x: float, z: float) -> String: return Land.zone_id(x, z)
static func zone(x: float, z: float) -> Dictionary:
	var id := Land.zone_id(x, z)
	for q in zones: if q.id == id: return q
	return {}

## Level enough, dry, off the roads and empty, r metres round.
static func open(x: float, z: float, r: float) -> bool:
	if maxf(absf(x), absf(z)) > Land.x1 - r - 6.0 or Land.water(x, z) > -INF or Land.ground(x, z) in ["gravel", "cobble"]: return false
	var y := Land.height(x, z)
	for i in 8:
		var a := i * TAU / 8.0
		var u := x + cos(a) * r
		var v := z + sin(a) * r
		if absf(Land.height(u, v) - y) > maxf(0.35, r * 0.22) or Land.water(u, v) > -INF: return false
	for i in range(floori((x - r) / Solid.CELL), floori((x + r) / Solid.CELL) + 1):
		for j in range(floori((z - r) / Solid.CELL), floori((z + r) / Solid.CELL) + 1):
			for o: Solid.One in Solid.cells.get(i * 65536 + j, []):
				if Vector2(o.x - x, o.z - z).length() < r * 0.85 + o.r: return false
	return true

static func room(near: Vector3, r := 8.0, reach := 45.0) -> Vector3:
	var a := near.x * 0.7 + near.z * 0.3      # the same place gives the same answer
	for i in 90:
		var d := reach * sqrt(i / 90.0)
		var x := near.x + cos(a + i * 2.39996) * d
		var z := near.z + sin(a + i * 2.39996) * d
		if open(x, z, r): return Vector3(x, height(x, z), z)
	return Vector3.INF

static func some_place(zone_ := "", dice: RandomNumberGenerator = null, r := 2.0) -> Vector3:
	if dice == null: dice = RandomNumberGenerator.new()
	var c := Vector2.ZERO
	var far := Land.x1 * 0.8
	for q in zones: if q.id == zone_ or q.name == zone_:
		c = Vector2(q.x, q.z)
		far = q.r
	for i in 60:
		var p := c + Vector2.from_angle(dice.randf() * TAU) * far * sqrt(dice.randf())
		if open(p.x, p.y, r): return Vector3(p.x, height(p.x, p.y), p.y)
	return Vector3.INF

# ---------------------------------------------------------------- put in it, and the hour

static func wall(at: Vector3, r: float, high: float) -> Solid.One: return Solid.round_(at.x, at.z, r, at.y - 0.5, at.y + high, false, high > 1.2)
static func box(at: Vector3, turn_: float, half: Vector2, high: float) -> Solid.One: return Solid.box(at.x, at.z, turn_, half.x, half.y, at.y - 0.5, at.y + high, high > 1.2)
static func gone(o: Solid.One) -> void: Solid.drop(o)

## "" lets the days bring their own weather again. Kinds: Weather.KINDS. It comes over some seconds, or is there at once.
static func set_weather(k := "", at_once := false) -> void: Weather.set_kind(k, at_once)
static func at_hour(h: float) -> void:
	clock = h
	Sky3.tick(0.0, true)

# ---- what the starter's tests and Idea still ask; it goes with them
static func kinds() -> Array: return ["zite"]
static func go(_kind: String, spot_ := "start") -> Vector3: return spot(spot_)
static func set_season(_s: String, _at_once := false) -> void: pass
static func gate_at(_at: Vector3) -> Dictionary: return {}
