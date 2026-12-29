class_name World
## The world he walks in: land, water, sky, weather, everything that grows and is built. All of it is made by rule from one row of data/worlds.json (a KIND of world) and a seed; ../../../WORLD.md says how to write a row.
##
## Made and left:   build(root, args)            the first world. args.world: {"kind", "seed", "hour", "day_minutes", "weather"} or only the kind's name; args.look: colours laid over it
##                  go(kind, spot) -> Vector3    the old world is taken down, another built; gives where he stands then. What is held: the clock, the day. `built` counts them; Callables in `on_built` are called after each
##                  on_leave                     Callables called before the old land goes: whoever reads the land in a thread of his own waits for it there
##                  step(dt, eye)                each frame; `walkers` first: the feet of those who walk, the hero's first (grass and bushes bend for them)
## Asked:           height(x, z)  normal(x, z)  water(x, z) (its face, or -INF)  ground(x, z) ("grass", "sand", ...)  floor_at(x, z, y) (ground or what he can stand on, at the height y)
##                  push(at, r) (out of what stands there)  clear(a, b, trunks) (how much of the way is free, 0 to 1)
## Places:          spot(name) -> Vector3        "start", "far", a zone, a gate, a house by its name ("smith") ...;  turn(name) the way one looks there
##                  spots(kind)                  [{"name", "kind", "at", "turn"}]: "house", "stall", "board", "way in", "beside", "piece", "zone", "gate"; "" all of them
##                  zone(x, z) -> Dictionary     {"name", "say", "kind", "level": [from, to], "x", "z", "r", "look"} or {};  zones, gates (each {"name", "say", "at", "a", "to", "spot"});  gate_at(at) the gate he stands in, or {}
##                  room(near, r, reach)         a round of level, empty ground near a point, for a camp of beasts; Vector3.INF if there is none
##                  open(x, z, r) -> bool         whether a round is level, dry, off the roads and empty;  some_place(zone, dice, r)  such a place somewhere in a zone
## Put in it:       wall(at, r, high) / box(...) and gone(it)  something solid;  Lamps.add(...) a fire or a lamp;  Things.one(shape) a shape by itself
## The hour:        clock (0 to 24), day, now (night 0 to 1, rain, snow, mist, wind, wet ...);  set_weather("rain"), set_season("autumn"), at_hour(20.5)

static var it: Node3D
static var row := {}
static var kind := ""
static var args := {}
static var look := {}
static var mood := {}
static var walkers: Array[Vector3] = []
static var moves := false
static var eye := Vector3.ZERO
static var built := 0
static var built_ms := 0
static var on_built: Array[Callable] = []
static var on_leave: Array[Callable] = []
static var zones: Array[Dictionary]:
	get: return Land.zones
static var gates: Array[Dictionary]:
	get: return Town.gates
static var clock: float:
	get: return Sky3.hour
	set(v): Sky3.hour = fposmod(v, 24.0)
static var day: int:
	get: return Sky3.day
	set(v): Sky3.day = v
static var now: Dictionary:
	get: return Sky3.now

static var _root: Node3D
static var _all := {}
static var _own := {}              ## the kind's own mood, before a zone's
static var _parts := {}
static var _ink: Ink
static var took := {}              ## milliseconds after which the land lay, all was sown, the ground was drawn
static var _seen := {}
static var _was := Vector3.ZERO
static var _kept := false
static var _first := true

# ---------------------------------------------------------------- made and left

static func kinds() -> Array: return _rows().keys().filter(func(k: String) -> bool: return not k.begins_with("_"))

static func _rows() -> Dictionary:
	if _all.is_empty():
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/worlds.json"))
		if d is Dictionary: _all = d
		else: push_error("data/worlds.json cannot be read: a comma too many or too few?")
	return _all

## A kind's row with everything it takes from the one it is "like".
static func row_of(k: String) -> Dictionary:
	var all := _rows()
	if not all.has(k):
		var like: Array = kinds().filter(func(q: String) -> bool: return k != "" and (q.contains(k) or k.contains(q)))      # "forest" is meant for "dark_forest"
		push_warning("no kind of world called '%s' in data/worlds.json; '%s' comes. There are: %s" % [k, (like + kinds())[0], ", ".join(kinds())])
		k = (like + kinds())[0]
	var r: Dictionary = all[k].duplicate(true)
	if r.has("like"): r = _over(row_of(r.like), r)
	r.kind = k
	return r

static func _over(a: Dictionary, b: Dictionary) -> Dictionary:
	for k: String in b: a[k] = _over(a[k], b[k]) if a.get(k) is Dictionary and b[k] is Dictionary and not k in ["what", "far", "of", "names"] else b[k]
	return a

static func build(root: Node3D, args_: Dictionary) -> void:
	var w: Variant = args_.get("world", {})
	if w is String: w = {"kind": w}
	args = args_
	look = args_.get("look", {}) if args_.get("look") is Dictionary else {}
	_root = root
	Sky3.hour = float(args_.get("clock", w.get("hour", 10.0)))
	Sky3.day = int(args_.get("day", 1))
	var m := float(w.get("day_minutes", 25.0))
	Sky3.pace = 24.0 / maxf(0.2, m) / 60.0 * 1.14      # the night goes twice as fast (Sky3.tick), so that the whole round is what was asked
	_make(str(w.get("kind", "")) if w.get("kind") else "meadow", w)
	if not _kept:
		_kept = true
		Save.keep("world", _give, _take)

static func go(kind_: String, spot_ := "start") -> Vector3:
	_make(kind_, {})
	return spot(spot_)

static func _give() -> Dictionary: return {"kind": kind, "clock": clock, "day": day, "season": Sky3.season}
static func _take(d: Dictionary) -> void:
	if d.kind != kind: _make(d.kind, {})
	clock = d.clock
	day = d.day
	Sky3.season = d.season
	Sky3.tick(0.0, true)

static func _make(kind_: String, more: Dictionary) -> void:
	var t0 := Time.get_ticks_msec()
	on_leave = on_leave.filter(func(c: Callable) -> bool: return c.is_valid())
	on_built = on_built.filter(func(c: Callable) -> bool: return c.is_valid())
	for c in on_leave: c.call()
	if is_instance_valid(it): it.free()
	Lamps.fresh()
	Fire.fresh()
	Clouds.mats.clear()
	_parts = {}
	_seen = {}
	took = {}
	kind = kind_
	row = row_of(kind_)
	kind = row.kind
	if more.get("seed") != null: row.seed = int(more.seed)
	if _first: Shade.globals()
	_first = false
	Shade.low = args.has("low") or str(Save.settings.get("picture", "")) == "low" or RenderingServer.get_current_rendering_method() == "gl_compatibility"
	_colours()
	Weather.kind = str(more.get("weather", row.get("weather_held", "")))
	if Weather.kind and not Weather.KINDS.has(Weather.kind):
		push_warning("no weather called '%s'; there are: %s" % [Weather.kind, ", ".join(Weather.KINDS.keys())])
		Weather.kind = ""
	Sky3.season = row.get("season", "summer")
	Shade.put("uN", Shade.noise())
	Shade.put("uSh", Shade.sheets())
	it = Node3D.new()
	it.name = "World"
	Land.plan(row, 2.0 if Shade.low else 1.0)
	Town.plan()
	Land.make(kind + ("-low" if Shade.low else ""))
	took.land = Time.get_ticks_msec() - t0
	Solid.start(Land.x1 - 2.0)
	Things.clear_all()
	var lamps := Lamps.new()
	Town.dress(lamps)
	Things.sow(row.get("sow", []), int(row.get("seed", 1)), _keep_out())
	took.sown = Time.get_ticks_msec() - t0
	_shade_map()
	Land.lay(it)
	took.laid = Time.get_ticks_msec() - t0
	_root.add_child(it)
	mood = _own.duplicate()
	_eye_air()
	for q: Array in [["sky", Sky3.new()], ["things", Things.new()], ["small", Small.new()], ["sea", Sea.new()], ["lamps", lamps]]:
		_parts[q[0]] = q[1]
		it.add_child(q[1])
		q[1].start()
	eye = spot("start") + Vector3(0, 2, 0)
	Sky3.tick(0.0, true)
	Pace.start()
	built += 1
	built_ms = Time.get_ticks_msec() - t0
	for c in on_built: if c.is_valid(): c.call()

static func _keep_out() -> Array:
	var L := Town.keep_out()
	var s := _place(row.get("start", [0, 0]))
	L.append([s.x, s.y, 8.0])
	return L

static func _shade_map() -> void:
	var n := Land.W
	_parts.leaf = ImageTexture.create_from_image(Image.create_from_data(n, n, false, Image.FORMAT_RGBA8, Things.shade))
	Shade.put("uLeaf", _parts.leaf)
	Shade.put("uLeafB", Vector4(Land.x0 - Land.step / 2.0, Land.x0 - Land.step / 2.0, n * Land.step, n * Land.step))

## The light behind it all is the shaders' own; the engine gives only a black ground and the finished picture (Ink).
static func _eye_air() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	if not Shade.low and RenderingServer.get_rendering_device():
		if _ink == null: _ink = Ink.new()      # one for every world: its programs are made once
		var ink := _ink
		ink.noise = Shade.noise()
		ink.ink = row.get("ink", 1.0)
		var comp := Compositor.new()
		comp.compositor_effects = [ink]
		we.compositor = comp
		_parts.ink = ink
	it.add_child(we)

# ---------------------------------------------------------------- light and colour

const PLAIN := {"sun": Vector3.ONE, "top": Vector3.ONE, "hor": Vector3.ONE, "fog": Vector3.ONE, "glow": Vector3.ONE, "sky": Vector3.ONE, "ground": Vector3.ONE, "air": 1.0, "shafts": 1.0, "back": 1.0, "night": 1.0, "wind": 1.0, "clouds": 1.0, "mist": 0.0, "lie": 0.0,
	"dust": Vector3(0.62, 0.42, 0.24), "leaves": 0.0}

static func _mood_of(d: Dictionary, from: Dictionary) -> Dictionary:
	var m := from.duplicate()
	for k: String in d:
		if not PLAIN.has(k): push_warning("worlds.json, light: nothing called '%s'" % k)
		elif PLAIN[k] is Vector3: m[k] = Vector3(d[k][0], d[k][1], d[k][2]) if d[k] is Array else Shade.lin(d[k]) if d[k] is String else Vector3.ONE * float(d[k])
		else: m[k] = float(d[k])
	return m

static func _colours() -> void:
	_own = _mood_of(row.get("light", {}), PLAIN)
	# the idea's own colours (concepts/examples/README.md, "look") laid over the kind's: how it differs from what the hour has by itself
	var tint := func(k: String, from: String, much: float) -> Vector3:
		if not look.get(k): return Vector3.ONE
		var a := Shade.lin(look[k])
		var b := Shade.lin(from)
		return Vector3.ONE.lerp(Vector3(a.x / b.x, a.y / b.y, a.z / b.z), much)
	_own.sun *= tint.call("light", "#fff3d8", 0.75)
	_own.top *= tint.call("sky", "#3f8fc8", 0.55)
	_own.sky *= tint.call("sky", "#a4c6ee", 0.35)
	_own.fog *= tint.call("mist", "#c3dde3", 0.75)
	_own.hor *= tint.call("mist", "#cfe6ea", 0.55)
	if look.get("ground"):
		for k: String in ["grass", "earth", "sand", "heath"]:
			var a := Color(str(row.colours[k][0]))
			var L := []
			for c: String in row.colours[k]:
				var q := Color(c)
				var n := Color(str(look.ground))
				L.append("#" + Color(n.r * q.r / a.r, n.g * q.g / a.g, n.b * q.b / a.b).lerp(q, 0.35 if k in ["grass", "sand"] else 0.7).clamp().to_html(false))
			row.colours[k] = L
	Shade.palette(row)
	var lf: Dictionary = row.get("leaf", {})
	if look.get("leaf"): lf = {"colour": look.leaf, "much": 0.8}
	var c := Shade.lin(lf.get("colour", "#000000"))
	Shade.leaf = Vector4(c.x, c.y, c.z, lf.get("much", 0.0))

## The mood of the zone he stands in comes over the kind's own while he walks into it.
static func _moods(dt: float, jump: bool) -> void:
	var to := _own.duplicate()
	for z in Land.zones:
		var L: Dictionary = z.look.get("light", {})
		if L.is_empty(): continue
		var k := 1.0 - Sky3.ss(z.r * 0.75, z.r * 1.2, Vector2(eye.x - z.x, eye.z - z.z).length())
		if k <= 0.0: continue
		if not z.has("mood"): z.mood = _mood_of(L, _own)
		for q: String in to: to[q] = lerp(to[q], z.mood[q], k)
	var e := 1.0 if jump else 1.0 - exp(-dt * 0.8)
	for q: String in mood: mood[q] = lerp(mood[q], to[q], e)

# ---------------------------------------------------------------- each frame

static func step(dt: float, eye_: Vector3) -> void:
	if not is_instance_valid(it): return
	var jump := eye_.distance_to(eye) > 60.0
	eye = eye_
	Shade.put("uEye", eye)
	if walkers.size():
		Shade.put("uHero", walkers[0])
		moves = dt > 0.0 and walkers[0].distance_to(_was) > dt * 0.5
		_was = walkers[0]
	_moods(dt, jump)
	Sky3.tick(dt)
	_parts.things.tick(eye, jump)
	Brush.tick(dt, walkers)
	Small.tick(walkers)
	_parts.lamps.tick(dt, eye)
	if dt > 0.0: Pace.tick(dt)
	if _parts.has("ink"): _finish()

static func _finish() -> void:
	var cam := it.get_viewport().get_camera_3d()
	if cam == null: return
	var ink: Ink = _parts.ink
	var sz := it.get_viewport().get_visible_rect().size
	var f := 1.0 / tan(deg_to_rad(cam.fov) / 2.0)
	var d: Vector3 = cam.global_basis.inverse() * now.d
	ink.sun = Vector3(d.x / -d.z * f / (sz.x / sz.y) * 0.5 + 0.5, 0.5 - d.y / -d.z * f * 0.5, now.rays * minf(1.0, (-d.z - 0.05) * 2.2)) if d.z < -0.05 else Vector3.ZERO
	ink.sun_col = now.sunCol
	ink.night = now.night
	ink.fog = 0.050 * now.mist_.x + 3.2 * maxf(0.0, now.fogD - 0.0024)
	ink.foc = f
	ink.near = cam.near
	ink.far = cam.far

# ---------------------------------------------------------------- asked

static func height(x: float, z: float) -> float: return Land.height(x, z)
static func normal(x: float, z: float) -> Vector3: return Land.normal(x, z)
static func floor_at(x: float, z: float, y: float) -> float: return Solid.floor_at(x, z, y, Land.height(x, z))
static func push(at: Vector3, r: float) -> Vector3: return Solid.push(at, r)

## The water's face at a place, or -INF where it is dry.
static func water(x: float, z: float) -> float:
	if Land.sea or Land.lakes.size():
		if Land.coast(x, z) < 4.0:
			var y := Sea.level(x, z)
			if y > Land.height(x, z): return y
	return -INF

## What he treads on, as Snd.foot names it: grass sand wetsand gravel rock wood water snow mud cobble.
static func ground(x: float, z: float) -> String:
	var c := Land.coast(x, z)
	if c < 4.0 and water(x, z) > Land.height(x, z) + 0.06: return "water"
	var g := Land.ground(x, z)
	if g[6] > 120 or g[7] > 120: return "cobble"
	if g[1] > 120: return "gravel"
	if g[0] > 125: return "mud" if now.get("wet", 0.0) > 0.55 else "gravel" if g[0] > 215 else "grass"
	if g[4] > 110 or now.get("lie", 0.0) > 0.5: return "snow"
	if c < 5.5 and row.get("beach", true): return "wetsand" if c < 1.0 else "sand"
	if g[2] > 110: return "sand"
	return "rock" if Land.normal(x, z).y < 0.72 else "grass"

## How much of the way from a to b is free, 0 to 1: the ground, stones, houses; tree trunks too if `trunks` (an arrow; the eye sees past them, for they thin out before it).
static func clear(a: Vector3, b: Vector3, trunks := false) -> float:
	var k := Solid.way(a, b, not trunks)
	var d := b - a
	var n := maxi(1, ceili(Vector2(d.x, d.z).length() * k / 0.8))
	var over := a.y - Land.height(a.x, a.z)
	for i in range(1, n + 1):
		var t := k * i / n
		var o := a.y + d.y * t - Land.height(a.x + d.x * t, a.z + d.z * t)
		if o < 0.0: return maxf(0.0, t - k / n * clampf(-o / maxf(1e-4, over - o), 0.0, 1.0))
		over = o
	return k

# ---------------------------------------------------------------- places

static func _place(q: Variant) -> Vector2:
	if q is Array: return Vector2(q[0], q[1])
	for s in Town.spots: if s.name == q: return Vector2(s.x, s.z)
	for z in Land.zones: if z.name == q: return Vector2(z.x, z.z)
	for g in Town.gates: if g.name == q: return Vector2(g.x, g.z) - Vector2(sin(g.a), cos(g.a)) * 4.0      # before the arch, on this side
	return Vector2.INF

static func _named(n: String) -> Vector2:
	if n == "start": return _place(row.get("start", [0, 0]))
	var own: Dictionary = row.get("spots", {})
	if own.has(n): return _place(own[n])
	var v := _place(n)
	if v != Vector2.INF: return v
	for z in Land.zones: if z.kind == n: return Vector2(z.x, z.z)
	return Vector2.INF

static func spot(name: String) -> Vector3:
	if _seen.has(name): return _seen[name]
	var v := _named(name)
	if v == Vector2.INF:
		if name != "far": push_warning("World.spot: no place called '%s'" % name)
		var from := _named("start")
		var R := RandomNumberGenerator.new()
		R.seed = int(row.get("seed", 1)) * 7 + 3
		var best := -1.0
		v = from
		for i in 60:
			var a := R.randf() * TAU
			var p := Vector2(cos(a), sin(a)) * Land.x1 * R.randf_range(0.35, 0.75)
			if p.distance_to(from) > best and open(p.x, p.y, 4.0):
				best = p.distance_to(from)
				v = p
	var at := push(Vector3(v.x, height(v.x, v.y), v.y), 0.5)
	at.y = floor_at(at.x, at.z, height(at.x, at.z) + 0.3)
	_seen[name] = at
	return at

static func turn(name: String) -> float:
	for s in Town.spots: if s.name == name: return s.a
	for g in Town.gates: if g.name == name: return g.a + PI
	if name == "start" and row.has("start_turn"): return deg_to_rad(row.start_turn)
	return 0.0

static func spots(kind_ := "") -> Array:
	var L := []
	for s in Town.spots: L.append([s.name, s.kind])
	for z in Land.zones: L.append([z.name, "zone"])
	for g in Town.gates: L.append([g.name, "gate"])
	return L.filter(func(q: Array) -> bool: return kind_ == "" or q[1] == kind_).map(func(q: Array) -> Dictionary: return {"name": q[0], "kind": q[1], "at": spot(q[0]), "turn": turn(q[0])})

## The zone a place lies in (the smallest, if there are two), or {}.
static func zone(x: float, z: float) -> Dictionary:
	var best := {}
	for q in Land.zones:
		var dx: float = x - q.x
		var dz: float = z - q.z
		if dx * dx + dz * dz < q.r * q.r and (best.is_empty() or q.r < best.r): best = q
	return best

static func gate_at(at: Vector3) -> Dictionary:
	for g in Town.gates:
		var d: Vector3 = at - g.at
		if absf(d.x * cos(g.a) - d.z * sin(g.a)) < 1.7 and absf(d.x * sin(g.a) + d.z * cos(g.a)) < 0.8 and absf(d.y) < 3.0: return g
	return {}

## Level enough, dry, off the roads and empty, r metres round.
static func open(x: float, z: float, r: float) -> bool:
	if maxf(absf(x), absf(z)) > Land.x1 - r - 6.0 or Land.coast(x, z) < r + 1.5 or Land.road(x, z) < minf(r, 4.0): return false
	if Land._edge != "" and Land._over(x, z) > -r: return false
	var y := Land.height(x, z)
	for i in 8:
		var a := i * TAU / 8.0
		if absf(Land.height(x + cos(a) * r, z + sin(a) * r) - y) > r * 0.22: return false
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
	for q in Land.zones: if q.name == zone_: c = Vector2(q.x, q.z); far = q.r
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
static func set_season(s: String, at_once := false) -> void:
	Sky3.season = s
	if at_once: Sky3.tick(0.0, true)
static func at_hour(h: float) -> void:
	clock = h
	Sky3.tick(0.0, true)
