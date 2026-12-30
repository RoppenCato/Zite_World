class_name Places
## Everything that was built: the hubs, the great city, lairs, ruins, bridges, signposts, down to barrels, lamps and laundry. Owner: Chuck.
## What stands where: world/places/<id>.json, written by tools/places/*.py. What each model is like (size, how far it is seen, what is solid, lights, smoke): world/places/kit.json.
## A model is Percy, AD's (models/<id>.glb) if he has made it, else its stand-in (world/places/standin/<id>.glb).
##     start(main)                 after World.build: reads all, and makes everything solid at once
##     tick(dt, eye)               each frame: brings what is near enough to be seen, takes away what is far, turns what turns
##     spot(hub, word) -> Vector3  a named place ("inn", "smith", "waystone"), INF if there is none;  turn(hub, word) the way one looks there;  words(hub) all of them
##     solid(m, at, yaw, s, sx)    makes a model of the kit solid at a place (for whoever sets one down himself);  gives what World.gone takes, each
##     ground(at) -> String        what he treads on where he stands on something built ("wood", "cobble"), "" on the land itself
##     near(at, r) -> Array        the ids of the places within r
## "his" in the kit: how Percy, AD's model of it is turned and what of it is solid (tools/places/his.py), taken where his model is there.

const BLOCK := 64.0
const MINE := ["ruin", "grave", "bones", "skull", "ribs", "standing", "hedge", "topiary", "giant", "floating"]      ## of nature/: what my own stand-ins do better
const STONE := ["rock", "boulder", "ruin", "column", "stone", "statue", "grave", "bones", "skull", "ribs", "drift"]
const GLASS := ["crystal", "shard", "ice"]

## So many of one mesh in one square: one draw.
class Lot:
	var m := ""
	var xf: Array[Transform3D] = []
	var mid := Vector3.ZERO
	var r := 0.0                  ## how far its things reach from its middle
	var far := 100.0
	var node: Node3D
	var lights: Array = []        ## [at, kind, colour, reach, strength, size]
	var smokes: Array = []
	var lit: Array[int] = []
	var puffs: Array[Node3D] = []
	var veiled := false           ## a scene shows its own in its place (veil)

class Mover:
	var m := ""
	var at := Vector3.ZERO
	var base := Basis.IDENTITY
	var axis := Vector3.UP
	var rate := 0.0
	var bob := 0.0
	var beat := 0.0
	var far := 100.0
	var beam := false      ## it sends the lighthouse's light round
	var node: Node3D

class Words:
	var say := ""
	var at := Vector3.ZERO
	var yaw := 0.0
	var size := 0.0
	var wide := 1.0
	var both := false
	var node: Node3D

static var it: Node3D
static var kit := {}
static var places := {}               ## id -> {"id", "x", "z", "r", "spots"}
static var lots: Array[Lot] = []
static var movers: Array[Mover] = []
static var words_: Array[Words] = []
static var _ticks := 0
static var awake := {}                ## what wake has set there: model -> the whole of it
static var _woken := {}               ## and its lamps
static var made := {}                 ## how much there is: things, lots, solids, ms
static var _meshes := {}              ## model -> [[mesh, its place in the model, its material]], null while it is being read
static var _on := -1                  ## World.built when this was laid out
static var _k := 0
static var _was := Vector3.INF
static var _cloth: ShaderMaterial
const OPEN: Array[String] = ["/tent", "rug", "stall", "bazaar", "cushions", "campfire", "goblin_hut", "/forge", "market_hall", "wagon", "anvil", "/barn"]
static var _paved: Array = []          ## [x, z, how far, null]: paved ground, so that no loose stone comes up through a slab
static var _worn: Array = []           ## [x, z, how far, whose earth or null]: where the grass is trodden
static var _treads := {}              ## solids one walks on -> wood or cobble
static var _time := 0.0
static var tells := false               ## a test listens (tests/towns.gd): what was made in this frame, with its milliseconds
static var told: Array = []
static var _keith: GDScript            ## his plants by rule, for what has no model yet

static func start(main: Node) -> void:
	if is_instance_valid(it): it.free()
	it = Node3D.new()
	it.name = "Places"
	main.add_child(it)
	lots = []
	movers = []
	words_ = []
	places = {}
	awake = {}
	_woken = {}
	_treads = {}
	_k = 0
	_was = Vector3.INF
	_on = World.built
	var t := Time.get_ticks_msec()
	if kit.is_empty():
		kit = _read("res://world/places/kit.json")
		for m: String in kit: if kit[m].has("his") and Models.has(m): kit[m].merge(kit[m].his, true)      # Percy, AD's own shape has its own walls and floors
	var by := {}
	var n := 0
	var solids := 0
	_worn = []
	_paved = []
	for f in DirAccess.get_files_at("res://world/places"):
		if f == "kit.json" or not f.ends_with(".json"): continue
		var d := _read("res://world/places/" + f)
		if not d.has("things"): continue
		places[str(d.id)] = {"id": str(d.id), "x": float(d.x), "z": float(d.z), "r": float(d.r), "spots": d.get("spots", {})}
		for o: Array in d.get("trod", []): _worn.append([float(o[0]), float(o[1]), float(o[2]), d.earth])
		for o: Array in d.get("paved", []): _paved.append([float(o[0]), float(o[1]), float(o[2]), null])
		for q: Dictionary in d.things:
			n += 1
			solids += _lay(q, by)
	for key: String in by: _close(by[key])
	_wear()
	_pave()
	made = {"things": n, "lots": lots.size(), "solids": solids, "ms": Time.get_ticks_msec() - t}
	it.visible = World.args.get("places", "1") != "0"      # places=0: what does all that is built cost?
	if World.args.has("quiet"): print("the places stand after %d ms: %s" % [made.ms, made])

## The two long arms of light a lighthouse sends round.
static func _beam(to: Node3D) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 20:
		var a := TAU * i / 20.0
		var b := TAU * (i + 1) / 20.0
		for q: Array in [[a, 0], [b, 0], [b, 1], [a, 0], [b, 1], [a, 1]]:
			var u := Vector3(cos(q[0]), sin(q[0]), 0)
			var end: float = q[1]
			st.set_normal(u)
			st.set_uv(Vector2(0, end))
			st.add_vertex(u * lerpf(0.5, 9.0, end) + Vector3(0, 0, end * 130.0))
	var mesh := st.commit()
	var mat := ShaderMaterial.new()
	mat.shader = load("res://world/places/beam.gdshader")
	for k in 2:
		var n := MeshInstance3D.new()
		n.mesh = mesh
		n.material_override = mat
		n.rotation.y = PI * k
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		to.add_child(n)

static func _read(f: String) -> Dictionary:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f))
	if d is Dictionary: return d
	push_warning("Places: %s cannot be read" % f)
	return {}

# ---------------------------------------------------------------- laid out

static func _lay(q: Dictionary, by: Dictionary) -> int:
	var m := str(q.m)
	var k: Dictionary = kit.get(m, {})
	if k.is_empty():
		push_warning("Places: the kit knows no '%s'" % m)
		return 0
	var x := float(q.x)
	var z := float(q.z)
	var y := float(q.Y) if q.has("Y") else World.height(x, z) + float(q.get("y", 0.0))
	var yaw := float(q.get("yaw", 0.0))
	var s := float(q.get("s", 1.0))
	var sx := float(q.get("sx", 1.0))
	var at := Vector3(x, y, z)
	var lean := float(q.get("lean", 0.0))
	var b := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, Vector3.UP, Vector3(0, lean, 1)) * Basis.from_scale(Vector3(s * sx, s, s))
	var far := float(k.far) * maxf(1.0, s)
	if q.has("say"): _say(q, m, at, yaw, s)
	if q.has("spin") or q.has("bob"):
		var v := Mover.new()
		v.m = m
		v.at = at
		v.base = b
		v.far = far
		v.beat = fposmod(x * 0.37 + z * 0.71, TAU)
		v.bob = float(q.get("bob", 0.0))
		v.beam = q.has("beam")
		if q.has("spin"):
			v.axis = {"x": Vector3.RIGHT, "y": Vector3.UP, "z": Vector3.BACK}[q.spin[0]]
			v.rate = float(q.spin[1])
		movers.append(v)
	else:
		var size := BLOCK if far < 700.0 else BLOCK * 2.0 if far < 3000.0 else BLOCK * 4.0
		var key := "%s|%d|%d" % [m, floori(x / size), floori(z / size)]
		var l: Lot = by.get(key)
		if l == null:
			l = Lot.new()
			l.m = m
			l.far = far
			by[key] = l
		l.far = maxf(l.far, far)
		l.xf.append(Transform3D(b, at))
		if not k.has("wakes"):
			for o: Array in k.get("lights", []): l.lights.append([at + b * Vector3(o[0], o[1], o[2]), str(o[3]), str(o[4]), float(o[5]), float(o[6]), float(o[7]) * s])
		for o: Array in k.get("smokes", []):
			if fposmod(x * 1.37 + z * 2.11, 1.0) < 0.55: l.smokes.append([at + b * Vector3(o[0], o[1], o[2]), float(o[3])])
	if not q.has("Y") and float(q.get("y", 0.0)) < 0.3 and OPEN.any(func(w: String) -> bool: return w in m):
		var wide := Vector2(k.box[1][0] - k.box[0][0], k.box[1][2] - k.box[0][2]) * 0.5 * s
		var r := maxf(1.1, minf(wide.x, wide.y))
		var more := maxi(0, ceili((maxf(wide.x, wide.y) - r) / r))      # a long floor takes more than one round
		for c in range(-more, more + 1):
			var off := (maxf(wide.x, wide.y) - r) * c / maxi(1, more)
			var to := Vector3(off if wide.x > wide.y else 0.0, 0, 0.0 if wide.x > wide.y else off).rotated(Vector3.UP, yaw)
			_worn.append([x + to.x, z + to.z, r, null])
	return 0 if str(q.get("solid", "")) == "no" else solid(m, at, yaw, s, sx, lean).size()

## Where one treads every day no grass stands: under what is open below (OPEN), and on the footpaths a place's "trod" tells of, which have the earth of its road ("earth"). The land's maps are changed in the memory alone.
static func _wear() -> void:
	if _worn.is_empty() or not World.built or Land.tint.is_empty() or not Land.tex.get("tint") is ImageTexture: return
	_rub(Land.tint, "tint", func(p: int, k: float, e: Variant) -> void:
		var t := Land.tint
		if e != null:
			var o := Land._at(t, e[0], e[1])
			for i in 3: t[p + i] = int(lerpf(t[p + i], t[o + i], k * 0.85))
		t[p + 3] = int(t[p + 3] * (1.0 - k)))
	_rub(Land.g1, "ground", func(p: int, k: float, e: Variant) -> void:
		if e == null: return
		var g := Land.g1
		for i in 4: g[p + i] = int(lerpf(g[p + i], 255.0 if i == 1 else 0.0, k)))

## Under a slab that lies on the ground the land is paving: no loose stones (pebble.gdshader) and no blade of grass come up through it.
static func _pave() -> void:
	if _paved.is_empty() or not World.built or Land.g2.is_empty() or Land.tint.is_empty() or not Land.tex.get("ground2") is ImageTexture or not Land.tex.get("tint") is ImageTexture: return
	var bare := func(p: int, k: float, _e: Variant) -> void:
		var g := Land.g1
		for i in 4: g[p + i] = int(g[p + i] * (1.0 - k))
	var stone := func(p: int, k: float, _e: Variant) -> void:
		var g := Land.g2
		for i in 4: g[p + i] = int(lerpf(g[p + i], 255.0 if i == 2 else 0.0, k))
	_rub(Land.g1, "ground", bare, _paved)
	var bald := func(p: int, k: float, _e: Variant) -> void:
		var t := Land.tint
		t[p + 3] = int(t[p + 3] * (1.0 - k))
	_rub(Land.g2, "ground2", stone, _paved)
	_rub(Land.tint, "tint", bald, _paved)

static func _rub(q: PackedByteArray, name_: String, how: Callable, where_ := _worn) -> void:
	var side := roundi(sqrt(q.size() / 4.0))
	var cell := (Land.x1 - Land.x0) / (side - 1)
	var most := {}      # a point of the map -> how much, and whose earth
	for o: Array in where_:
		var r: float = o[2]
		var reach := r + 1.6
		for j in range(ceili((o[1] - reach - Land.x0) / cell), floori((o[1] + reach - Land.x0) / cell) + 1):
			for i in range(ceili((o[0] - reach - Land.x0) / cell), floori((o[0] + reach - Land.x0) / cell) + 1):
				if i < 0 or j < 0 or i >= side or j >= side: continue
				var k := 1.0 - smoothstep(r * 0.6, reach, Vector2(Land.x0 + i * cell - o[0], Land.x0 + j * cell - o[1]).length())
				var p := (j * side + i) * 4
				if k > 0.02 and (not most.has(p) or most[p][0] < k): most[p] = [k, o[3]]
	for p: int in most: how.call(p, most[p][0], most[p][1])
	var im := Image.create_from_data(side, side, false, Image.FORMAT_RGBA8, q)
	im.generate_mipmaps()
	(Land.tex[name_] as ImageTexture).update(im)

static func _close(l: Lot) -> void:
	for t in l.xf: l.mid += t.origin
	l.mid /= l.xf.size()
	for t in l.xf: l.r = maxf(l.r, t.origin.distance_to(l.mid))
	lots.append(l)

## The kit's solids of a model: boxes and rounds; a slope is a row of low steps until Solid knows slopes (docs/state/places.md).
static func solid(m: String, at0: Vector3, yaw := 0.0, s := 1.0, sx := 1.0, lean := 0.0) -> Array[Solid.One]:
	var out: Array[Solid.One] = []
	var c := cos(yaw)
	var n := sin(yaw)
	var tread := "wood" if "bridge_wood" in m or "footbridge" in m or "rope" in m or "plank" in m or "treehouse" in m or "platform" in m or "spiral" in m or "walkway" in m or "jetty" in m or "stilt" in m or "galleon" in m or "ship" in m or "great_hall" in m else "cobble"
	for q: Array in kit.get(m, {}).get("solids", []):
		var px := float(q[1]) * s * sx
		var pz := float(q[2]) * s
		var at := at0 + Vector3(0, lean * pz, 0)
		var x := at.x + px * c + pz * n
		var z := at.z - px * n + pz * c
		if q[0] == "r":
			var r := float(q[3]) * s
			var o := Solid.round_(x, z, r, at.y + float(q[4]) * s, at.y + float(q[5]) * s, false, r > 0.45 and float(q[5]) > 1.2 and not _glass(m), m)      # a crystal thins out before the eye as a tree does
			_treads[o] = tread
			out.append(o)
			continue
		var a := float(q[3])
		var across := absf(sin(deg_to_rad(a))) > 0.7
		var hx := float(q[4]) * s * (1.0 if across else sx)
		var hz := float(q[5]) * s * (sx if across else 1.0)
		var y0 := at.y + float(q[6]) * s
		var y1 := at.y + float(q[7]) * s
		var w := yaw + deg_to_rad(a)
		if lean != 0.0 and not across:
			if q[0] == "b": y0 = y1
			y0 += lean * hz
			y1 -= lean * hz
		elif q[0] == "b":
			var o := Solid.box(x, z, w, hx, hz, y0, y1, minf(hx, hz) > 0.2 and y1 - at.y > 1.2, m)
			_treads[o] = tread
			out.append(o)
			continue
		var up := absf(y1 - y0)
		var to := -1.0 if y1 >= y0 else 1.0               # it rises towards its -z, or the other way: each step reaches to the slope's end
		var low := minf(y0, y1)
		var steps := maxi(1, ceili(up / 0.16))
		for i in steps:
			var h := hz * (1.0 - float(i) / steps)
			var back := (hz - h) * to
			var o := Solid.box(x + back * sin(w), z + back * cos(w), w, hx, h, low - 0.4, low + up * (i + 1.0) / steps, false, m)
			_treads[o] = tread
			out.append(o)
	return out

static func _say(q: Dictionary, m: String, at: Vector3, yaw: float, s: float) -> void:
	var w := Words.new()
	w.say = str(q.say)
	w.yaw = yaw
	var off := Vector3(0.64, 0.0, 0.0)
	w.both = true
	w.size = 0.17
	w.wide = 1.02
	if "sign_a" in m and not "arm" in m:
		off = Vector3(0, 1.65, 0.15)
		w.both = false
		w.wide = 1.2
	elif "gate" in m:
		off = Vector3(0, 4.47, 0.2)
		w.both = false
		w.size = 0.34
		w.wide = 1.75
	w.at = at + Basis(Vector3.UP, yaw) * off * s
	words_.append(w)

# ---------------------------------------------------------------- each frame

static func tick(dt: float, eye: Vector3) -> void:
	if not is_instance_valid(it): return
	if World.built != _on: start(it.get_parent())
	_time += dt
	var jump := eye.distance_to(_was) > 60.0
	if jump:      # he was set down somewhere: all of it at once
		var t := Time.get_ticks_msec()
		for l in lots: if l.node == null and eye.distance_to(l.mid) - l.r < l.far * 1.06 + 8.0: _mesh(l.m)      # asked for together, they are read side by side
		for l in lots: _see(l, eye, true)
		_reads(eye)
		if World.args.has("quiet"): print("set down at %.0f, %.0f: what is built is read after %d ms" % [eye.x, eye.z, Time.get_ticks_msec() - t])
	else:
		var n := ceili(lots.size() / 12.0)      # the whole land is looked through in twelve frames
		for i in n:
			if lots.is_empty(): break
			_k = (_k + 1) % lots.size()
			_see(lots[_k], eye, false)
		var t0 := Time.get_ticks_usec()
		_ticks += 1
		if _ticks % 20 == 0: _reads(eye)      # his own steps, not the drawn frames: a bot goes thirty steps a frame and rode past bare posts (Ross)
		if tells: _told("the words on signs", t0)
	_was = eye
	for v in movers:
		var far := eye.distance_to(v.at)
		var on := far < v.far
		if v.node == null and far < v.far * 1.06 + 8.0:      # like all else it is read beside the game, a little before it can be seen
			v.node = _one(v.m, jump)
			if v.beam and v.node: _beam(v.node)
		if v.node == null: continue
		v.node.visible = on
		if not on: continue
		var turn_ := Basis(v.axis, v.rate * _time + (v.beat if v.axis == Vector3.UP else 0.0)) if v.rate != 0.0 else Basis.IDENTITY
		v.node.transform = Transform3D(v.base * turn_, v.at + Vector3.UP * (sin(_time * 0.7 + v.beat) * v.bob))

static func _told(what: String, since: int) -> void:
	var ms := (Time.get_ticks_usec() - since) / 1000.0
	if ms > 0.3: told.append("%s %.1f" % [what, ms])

static func _see(l: Lot, eye: Vector3, now: bool) -> void:
	var t0 := Time.get_ticks_usec()
	var d := eye.distance_to(l.mid) - l.r
	if l.node == null:
		if d < l.far * 1.06 + 8.0:
			var got := _mesh(l.m, now)      # now: the far ones too, or the title shows a bare hill for a second (Ross, 18)
			if tells: _told("read " + l.m, t0)
			t0 = Time.get_ticks_usec()
			if got.size():
				l.node = _many(l, got)
				l.node.visible = not l.veiled
			if tells: _told("%d of %s" % [l.xf.size(), l.m], t0)
			if tells and l.node and d < l.far * 0.97: told.append("LATE %s at %.0f m of %.0f" % [l.m, d, l.far])
			t0 = Time.get_ticks_usec()
	elif d > l.far * 1.2 + 24.0:
		l.node.queue_free()
		l.node = null
	if l.lights.size():
		if l.lit.is_empty() and d < 110.0:
			for o: Array in l.lights: l.lit.append(Lamps.add(o[0], {"kind": "fire" if o[1] == "fire" else "lamp", "reach": o[3], "strength": o[4], "size": o[5], "always": o[1] == "glow", "color": Color(o[2]) if o[2] else Lamps.FIRE, "smoke": o[1] == "fire" and o[5] > 0.45}))
		elif l.lit.size() and d > 140.0:
			for n in l.lit: Lamps.drop(n)
			l.lit = []
		if tells: _told("%d lights of %s" % [l.lights.size(), l.m], t0)
		t0 = Time.get_ticks_usec()
	if l.smokes.size():
		if l.puffs.is_empty() and d < 120.0:
			for o: Array in l.smokes:
				var p := Fire.smoke(o[1])
				p.position = o[0]
				it.add_child(p)
				l.puffs.append(p)
		elif l.puffs.size() and d > 160.0:
			for p in l.puffs: p.queue_free()
			l.puffs = []
		if tells: _told("%d smokes of %s" % [l.smokes.size(), l.m], t0)

static func _many(l: Lot, got: Array) -> Node3D:
	var n := Node3D.new()
	for q: Array in got:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = q[0]
		mm.instance_count = l.xf.size()
		for i in l.xf.size():
			var t: Transform3D = l.xf[i] * (q[1] as Transform3D)
			t.origin -= l.mid
			mm.set_instance_transform(i, t)
		var o := MultiMeshInstance3D.new()
		o.multimesh = mm
		o.material_override = q[2]
		o.visibility_range_end = l.far + l.r
		if l.far < 80.0: o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(o)
	n.position = l.mid
	it.add_child(n)
	return n

static func _one(m: String, now: bool) -> Node3D:
	var got := _mesh(m, now)
	if got.is_empty(): return null
	var n := Node3D.new()
	for q: Array in got:
		var o := MeshInstance3D.new()
		o.mesh = q[0]
		o.transform = q[1]
		o.material_override = q[2]
		n.add_child(o)
	it.add_child(n)
	return n

# ---------------------------------------------------------------- the models

## Trees, bushes, flowers and rocks without a model are the same that grow in the land about (Keith's StandIn).
static func _grown(m: String) -> bool:
	if not m.begins_with("nature/") or Models.has(m): return false
	if _keith == null:
		if not ResourceLoader.exists("res://src/world/standin.gd"): return false
		_keith = load("res://src/world/standin.gd")
	for w: String in MINE: if w in m: return false
	return true

static func path(m: String) -> String: return "res://models/%s.glb" % m if Models.has(m) else "res://world/places/standin/%s.glb" % m

## A model's meshes, [] while it is still being read (now: wait for it).
static func _mesh(m: String, now := false) -> Array:
	var got: Variant = _meshes.get(m)
	if got != null: return got
	if _grown(m):
		var t := Transform3D.IDENTITY.scaled(Vector3.ONE * (1.8 if "flowerbed" in m else 1.0))
		_meshes[m] = [[_keith.call("mesh", m), t, _mat(m, "")]]
		return _meshes[m]
	var f := path(m)
	if not _meshes.has(m) and not now:
		_meshes[m] = null
		ResourceLoader.load_threaded_request(f)
		return []
	if not now and ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return []
	var p: PackedScene = ResourceLoader.load_threaded_get(f) if _meshes.has(m) else load(f)
	var L := []
	if p:
		var n := p.instantiate()
		for q: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			if str(q.name).begins_with("lit") and kit.get(m, {}).has("wakes"): continue      # it stands there dead until it is woken
			var t := Transform3D.IDENTITY
			var up: Node = q
			while up != n and up is Node3D:
				t = (up as Node3D).transform * t
				up = up.get_parent()
			L.append([_signed(q) if kit.get(m, {}).has("wakes") else q.mesh, t, _mat(m, str(q.name))])
		n.free()
	var fit: Array = kit.get(m, {}).get("fit", [])
	if fit.size() >= 5 and Models.has(m):      # his nought or his front is not the one the places were laid out with
		var to := Transform3D(Basis(Vector3.UP, deg_to_rad(float(fit[0]))) * Basis.from_scale(Vector3(1, 1, float(fit[5]) if fit.size() > 5 else 1.0) * float(fit[4])), Vector3(float(fit[1]), float(fit[2]), float(fit[3])))
		for q: Array in L: q[1] = to * (q[1] as Transform3D)
	_meshes[m] = L
	return L

static func _glass(m: String) -> bool:
	var name := m.get_slice("/", 2)
	return m.begins_with("nature/") and not name.begins_with("icetree") and GLASS.any(func(w: String) -> bool: return name.begins_with(w))

static func _mat(m: String, part: String) -> Material:
	if part.begins_with("cloth"):
		if _cloth == null:
			_cloth = ShaderMaterial.new()
			_cloth.shader = load("res://world/places/cloth.gdshader")
		return _cloth
	if not m.begins_with("nature/") or not (Models.has(m) or _grown(m)): return Look.mat("built")
	var name := m.get_slice("/", 2)
	for w: String in STONE: if w in name: return Look.mat("built")
	if _glass(m): return Look.mat("crystal")
	return Look.mat("plant")

# ---------------------------------------------------------------- words on signs

static func _reads(eye: Vector3) -> void:
	for w in words_:
		var on := eye.distance_to(w.at) < 70.0
		if on == (w.node != null): continue
		if not on:
			w.node.queue_free()
			w.node = null
			continue
		w.node = Node3D.new()
		w.node.position = w.at
		w.node.rotation.y = w.yaw
		for side in 2 if w.both else 1:
			var l := Label3D.new()
			l.text = w.say
			l.font_size = 64
			l.outline_size = 0
			l.pixel_size = minf(w.size / 64.0, w.wide / (l.font.get_string_size(w.say, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x if l.font else w.say.length() * 34.0))
			l.modulate = Color("1c0c06")      # a board in the shade is as brown as brown ink
			l.double_sided = false
			l.shaded = false
			l.position.z = 0.068 if side == 0 else -0.068      # his boards are 0.058 thick to either side
			l.rotation.y = 0.0 if side == 0 else PI
			w.node.add_child(l)
		it.add_child(w.node)

# ---------------------------------------------------------------- asked

static func spot(hub: String, word: String) -> Vector3:
	var s: Variant = places.get(hub, {}).get("spots", {}).get(word)
	if s == null: return Vector3.INF
	var x := float(s.x)
	var z := float(s.z)
	var y := float(s.y) if s.has("y") else World.height(x, z)
	return Vector3(x, World.floor_at(x, z, y + 0.3), z)

static func turn(hub: String, word: String) -> float: return float(places.get(hub, {}).get("spots", {}).get(word, {}).get("yaw", 0.0))
static func words(hub: String) -> Array: return places.get(hub, {}).get("spots", {}).keys()

## Where a model stands of which there is only one, or the first of them (the crystals of the Dawn Stair: "ruins/goldsands/dawn_fire"); INF if none does.
static func where(m: String) -> Vector3:
	for l in lots: if l.m == m: return l.xf[0].origin
	for v in movers: if v.m == m: return v.at
	return Vector3.INF

## Out of sight with it while a scene shows its own in its place, and back again. Its walls stay.
static func veil(m: String, on: bool) -> void:
	for l in lots:
		if l.m != m: continue
		l.veiled = on
		if l.node: l.node.visible = not on

## The crystals of the Dawn Stair ("ruins/goldsands/dawn_great", _fire, _frost, _thunder) hold two meshes, `dead` and `lit`. They stand there dead, like everything else. wake puts the whole model in its place, lit (or still dead, before it opens),
## with its lamp, its marks and its bones: an AnimationPlayer with closed, open, opened, `closed` running. Asked again it gives the same one. doze: dead and still again. Whether he has lit them is for the quest to know; nothing is saved here.
static func wake(m: String, lit := true) -> Node3D:
	var n: Node3D = awake.get(m)
	if n == null:
		var l: Lot
		for o in lots: if o.m == m: l = o
		if l == null or not kit[m].has("wakes"): return null
		n = (load(path(m)) as PackedScene).instantiate()
		n.transform = l.xf[0]
		for q: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			q.material_override = _mat(m, str(q.name))
			q.mesh = _signed(q)
		it.add_child(n)
		awake[m] = n
		for p: AnimationPlayer in n.find_children("*", "AnimationPlayer", true, false):
			for a: String in ["closed", "opened"]: if p.has_animation(a): p.get_animation(a).loop_mode = Animation.LOOP_LINEAR
			if p.has_animation("closed"): p.play("closed")
		veil(m, true)
	for q: Node3D in n.find_children("dead*", "", true, false): q.visible = not lit
	for q: Node3D in n.find_children("lit*", "", true, false): q.visible = lit
	if lit and not _woken.has(m):
		_woken[m] = []
		for o: Array in kit[m].get("lights", []): _woken[m].append(Lamps.add(n.transform * Vector3(o[0], o[1], o[2]), {"kind": "lamp", "reach": o[5], "strength": o[6], "size": o[7], "always": true, "color": Color(str(o[4]))}))
	elif not lit: _dark(m)
	return n

## What a small crystal wants stands on the round sign at its foot; dead, it is plum on brown and nobody reads it from the gate (Vera). Until it is lit the strokes are pale, a little thicker, with a little light of their own.
const PALE := Color(1.0, 0.86, 0.58, 0.42)
static func _signed(q: MeshInstance3D) -> Mesh:
	if not str(q.name).begins_with("dead") or q.skin != null or q.mesh.get_surface_count() != 1: return q.mesh
	var a := q.mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var c: PackedColorArray = a[Mesh.ARRAY_COLOR]
	var some := false
	for i in v.size():
		if absf(v[i].x) > 0.25 or v[i].y < 0.2 or v[i].y > 0.7 or v[i].z < 0.98 or c[i].r > 0.25 or c[i].g > 0.1: continue
		c[i] = PALE
		v[i] += n[i] * 0.012
		some = true
	if not some: return q.mesh
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_COLOR] = c
	var o := ArrayMesh.new()
	o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return o

static func doze(m: String) -> void:
	_dark(m)
	if awake.has(m): awake[m].queue_free()
	awake.erase(m)
	veil(m, false)

static func _dark(m: String) -> void:
	for n: int in _woken.get(m, []): Lamps.drop(n)
	_woken.erase(m)

static func near(at: Vector3, r: float) -> Array:
	return places.keys().filter(func(k: String) -> bool: return Vector2(at.x - places[k].x, at.z - places[k].z).length() < r + places[k].r)

static func ground(at: Vector3) -> String:
	for o: Solid.One in Solid.cells.get(floori(at.x / Solid.CELL) * 65536 + floori(at.z / Solid.CELL), []):
		if absf(o.y1 - at.y) < 0.12 and _treads.has(o) and Solid._top(o, at.x, at.z) > -INF: return _treads[o]
	return ""
