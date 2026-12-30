class_name Deep
extends Node3D
## How it is under the water, for whoever dives (the diving, his breath and its bubbles: Neil, hero.gd and combat/dive.gd): teal light that falls off with the depth, rays from above, bubbles in strings, weed that sways, shoals of small fish that scatter before him, the
## water's face from below (water_below.gdshader). Each land's own water gives the colours (data/moods.json, "water"). Weed and fish are there for who looks in from above too.
## Asked by nobody but the world itself; whoever wants to know: Deep.under (0 the eye is in the air, 1 it is under), Deep.depth (how far under the face, in metres).

static var it: Deep
static var under := 0.0
static var face := 0.0             ## how high the water stands where the eye is
static var depth := 0.0
static var wet := false              ## the eye is under it now (under comes after it, softly)
const SEES := 0.021                ## how thick the water is to look through: a foe at 25 m keeps two thirds of his colours
## what kind of fish: back, belly, fins, how much they shine by themselves, how long one is
const FISH := {
	"sunblossom": ["#e8792c", "#ffe0a0", "#ffb84c", 0.0, 0.30], "moonwhisper": ["#3c7cf0", "#9cfff4", "#c88cff", 0.9, 0.24], "dragonspine": ["#5c7c9c", "#f0f4ff", "#f07c8c", 0.0, 0.34], "crownlands": ["#f0b83c", "#fff4d0", "#ff8c5c", 0.0, 0.32],
	"goldsands": ["#1cb8b0", "#fff0a0", "#ff9c3c", 0.0, 0.26], "mistveil": ["#5c7c3c", "#d8e08c", "#a0c04c", 0.0, 0.34], "frostfang": ["#8cb4e0", "#ffffff", "#a0e8ff", 0.0, 0.28], "stormcoast": ["#3c6ca4", "#e8f4ff", "#8cc4f0", 0.0, 0.36],
	"evernight": ["#7c3cf0", "#f0a0ff", "#6ce0ff", 1.1, 0.26]}
## weed: its tips, and those of every fifth clump
const WEED := {"sunblossom": ["#6cc878", "#ff9c7c"], "moonwhisper": ["#3cf0d0", "#a878ff"], "dragonspine": ["#58b49c", "#c87ca0"], "crownlands": ["#5cc48c", "#f0b060"], "goldsands": ["#4cd0a0", "#ff8c64"], "mistveil": ["#8ca43c", "#b47c3c"], "frostfang": ["#8cc8e0", "#c0a0e0"], "stormcoast": ["#4c9c78", "#b4a050"], "evernight": ["#a070ff", "#50d8ff"]}
const SHOALS := 8
const REACH := 34.0                ## so far weed stands
const NET := 2.4                   ## a clump in every square so wide, where the bed is right for it

var _lens: MeshInstance3D          ## the water's edge going over the picture (lens.gdshader)
static var _over := {}             ## what it lays over what is under the edge
var _air := {}                     ## the forms of deep.gdshader: rays, bubbles, what floats
var _weed: MultiMeshInstance3D
var _reeds: ShaderMaterial
var _fish := {}                    ## the shoals that are out: their square of the land -> the node
var _idle: Array[MeshInstance3D] = []
var _paint := {}
var _school: Mesh
var _at := Vector3.INF
var _shoals_at := Vector3.INF
var _row := 999
var _buf := PackedFloat32Array()
var _chests := PackedVector2Array()
var _hue := Vector3(0.3, 0.8, 0.8)

func start() -> void:
	it = self
	var share: float = [0.45, 0.75, 1.0][World.level()]
	for q: Array in [["rays", 0, 150, Vector3(46, 14, 46), 6], ["bubbles", 1, 420, Vector3(40, 14, 40), 8], ["floats", 2, 900, Vector3(26, 12, 26), 7]]:
		var o := MeshInstance3D.new()
		o.mesh = Motes._mesh(int(q[2] * share), hash(q[0]))
		var m := Shade.file("res://shaders/deep.gdshader")
		m.set_shader_parameter("kind", float(q[1]))
		m.set_shader_parameter("box", q[3])
		m.render_priority = q[4]
		o.material_override = m
		_hang(o)
		_air[q[0]] = o
	_reeds = Shade.file("res://shaders/weed.gdshader")
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = _band(5 if World.level() else 3)
	mm.instance_count = int(pow(ceilf(2.0 * REACH / NET), 2.0))
	mm.visible_instance_count = 0
	_weed = MultiMeshInstance3D.new()
	_weed.multimesh = mm
	_weed.material_override = _reeds
	_hang(_weed)
	_school = _one_fish()
	_lens = MeshInstance3D.new()
	var q2 := QuadMesh.new()
	q2.size = Vector2(2, 2)
	_lens.mesh = q2
	var tint := Shade.file("res://shaders/lens.gdshader")
	tint.render_priority = 110
	_lens.material_override = tint
	tint.next_pass = Shade.file("res://shaders/lens_murk.gdshader")
	tint.next_pass.render_priority = 111
	_hang(_lens)

func _hang(o: GeometryInstance3D) -> void:
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	o.visible = false
	add_child(o)

## How far the sea's swell lifts its face there (the same sum as in water_face.gdshaderinc)
static func swell(x: float, z: float, w: float) -> float:
	var sea := 1.0 - smoothstep(0.02, 0.5, absf(w))
	if sea <= 0.01: return 0.0
	var t: float = Sky3.time
	var a := sin(x * 0.071 + z * 0.043 + t * 0.72) * 0.5 + sin(z * 0.092 - x * 0.038 + t * 0.93 + 1.7) * 0.32 + sin(x * 0.15 - z * 0.11 + t * 1.5) * 0.18
	return a * 0.28 * sqrt(float(Sky3.now.M.get("wind", 1.0))) * sea * smoothstep(0.1, 3.5, w - Land.height(x, z))

## The light under the water, laid over the hour's (from Sky3, after the weather): the deeper the darker and the bluer.
static func light(dt: float, M: Dictionary, jump: bool) -> void:
	var e := World.eye
	var w := Land.water(e.x, e.z)
	var up_ := swell(e.x, e.z, w) if w > -INF and absf(e.y - w) < 1.0 else 0.0
	wet = w > -INF and e.y < w + up_
	under = float(wet) if jump else move_toward(under, float(wet), dt / 0.22)
	if wet: face = w
	depth = maxf(0.0, face - e.y) if under > 0.0 else 0.0
	Shade.put("w_deep", Vector4(under, face, 0, 0))
	var edge := w > -INF and (absf(e.y - w - up_) < 0.3 or wet and under < 0.996)      # it goes over the picture just now
	_over = {}
	if under < 0.004 and not edge: return
	var a := Vector3.ZERO
	var b := Vector3.ZERO
	var murk := 0.0
	for z: String in Sky3.now.share:
		var q: Array = Data.table("moods").zones[z].water
		var k: float = Sky3.now.share[z]
		a += Moods.lin(q[0]) * k
		b += Moods.lin(q[1]) * k
		murk += float(q[2]) * k
	var L := Vector3(0.27, 0.62, 0.11)
	a *= maxf(1.0, 0.13 / maxf(a.dot(L), 0.001))      # black water, seen from within, is only dark: the marsh has its chests too
	b = b.lerp(a, 0.22)
	b *= maxf(1.0, 0.055 / maxf(b.dot(L), 0.001))
	if is_instance_valid(it): it._hue = a
	var fall := exp(-depth * 0.085)
	var sky: float = (M.up as Vector3).dot(L)
	var sun: float = (M.sun as Vector3).dot(L)
	var lit := (sky + 0.40 * sun) * (0.26 + 0.74 * fall)
	var bright := a.dot(L)
	a = a.lerp(a * (M.up as Vector3) / maxf(sky, 0.001), 0.40)
	a *= bright / maxf(a.dot(L), 0.001)      # and a little of the hour's own colour comes down with it: by night it is bluer
	var to := {"up": a * lit * 1.5, "side": a.lerp(b, 0.45) * lit * 1.35, "down": b.lerp(a, 0.25) * lit * 1.1, "fog": a.lerp(b, 0.60 + 0.32 * (1.0 - fall)) * lit * 1.05, "far": b * lit * 0.9, "glow": a * lit * 1.5}
	var sunk: Vector3 = M.sun * Vector3(0.50, 0.92, 0.95) * (0.30 + 0.70 * fall)
	var thick := SEES * (1.0 + 0.13 * clampf(murk - 0.4, 0.0, 1.4))
	if edge:
		var was: Vector3 = M.up + M.sun * 0.4 + Vector3.ONE * 0.001
		_over = {"tint": ((to.up + sunk * 0.4) / was).clamp(Vector3.ZERO, Vector3.ONE * 1.3), "murk": Sky3._full(to.fog, 1.35) * 0.92, "thick": thick, "under": under, "face": w + up_ + 0.012}      # a finger over it: the net of the sea is coarser than this sum
	if under < 0.004: return
	for k: String in to: M[k] = (M[k] as Vector3).lerp(to[k], under)
	M.sun = (M.sun as Vector3).lerp(sunk, under)
	M.fog_ = lerpf(M.fog_, thick, under)
	M.glow_ = lerpf(M.glow_, 0.9, under)
	M.mist.x *= 1.0 - under
	M.rays *= 1.0 - under
	if under > 0.5: M.air = {}

func tick(eye: Vector3) -> void:
	var near := wet_near(eye)
	_lens.visible = not _over.is_empty()
	for k: String in _over:
		_lens.material_override.set_shader_parameter(k, _over[k])
		_lens.material_override.next_pass.set_shader_parameter(k, _over[k])
	for k: String in _air:
		var o: MeshInstance3D = _air[k]
		o.visible = under > 0.02
		if o.visible:
			var m: ShaderMaterial = o.material_override
			m.set_shader_parameter("hue", _hue)
			m.set_shader_parameter("much", under)
	_weed.visible = near
	if near:
		if _row > 900 and eye.distance_squared_to(_at) > 30.0: _begin(eye)
		if _row < 900: _lay()
	if eye.distance_squared_to(_shoals_at) > 140.0:
		_shoals_at = eye
		_swim(eye if near else Vector3.INF)

static func wet_near(p: Vector3) -> bool:
	for i in range(int((p.x - REACH - Land.x0) / 64.0), int((p.x + REACH - Land.x0) / 64.0) + 1):
		for j in range(int((p.z - REACH - Land.x0) / 64.0), int((p.z + REACH - Land.x0) / 64.0) + 1):
			if Land.wet.has(i * 4096 + j): return true
	return false

# ---- weed: on a net of places that is always the same; two rows of it a frame, so that no frame has all of it

func _begin(eye: Vector3) -> void:
	_at = eye
	_chests.clear()
	for s: Dictionary in Finds.spots():
		if s.kind == "sunken" and Vector2(float(s.x) - eye.x, float(s.z) - eye.z).length() < REACH * 1.5 + 6.0: _chests.append(Vector2(s.x, s.z))
	_row = 0
	_buf.clear()
	var id := Land.zone_id(eye.x, eye.z)
	var g: Array = Data.table("moods").zones.get(id, Data.table("moods").zones.sunblossom).water
	_reeds.set_shader_parameter("foot", Moods.lin(g[1]) * 0.35 + Vector3(0.0, 0.025, 0.008))
	var tips: Array = WEED.get(id, WEED.sunblossom)
	_reeds.set_shader_parameter("tip", Moods.lin(tips[0]))
	_reeds.set_shader_parameter("tip2", Moods.lin(tips[1]))

func _lay() -> void:
	var rows := ceili(2.0 * REACH / NET)
	var ci := floori((_at.x - REACH) / NET)
	var cj := floori((_at.z - REACH) / NET)
	for go in 2:
		if _row >= rows: break
		for i in rows:
			var h := hash(Vector2i(ci + i, cj + _row))
			var x := (ci + i + ((h & 1023) / 1023.0)) * NET
			var z := (cj + _row + (((h >> 10) & 1023) / 1023.0)) * NET
			var bed := sin(x * 0.13 + 1.9 * sin(z * 0.071)) * sin(z * 0.117 + 1.7 * sin(x * 0.053)) * 1.6 + 0.12      # it stands in beds, with open sand between them
			if (h >> 20) % 100 > 85.0 * bed: continue
			var w := Land.water(x, z)
			if w == -INF: continue
			var y := Land.height(x, z)
			var deep := w - y
			if deep < 1.1 or Land.zone_id(x, z) == "frostfang": continue
			var steep := Vector2(Land.height(x + 0.8, z) - Land.height(x - 0.8, z), Land.height(x, z + 0.8) - Land.height(x, z - 0.8)).length() / 1.6
			if steep > 0.95: continue      # none on a wall: its foot would hang in the water
			var own := ((h >> 5) & 511) / 511.0
			var high := minf(deep * lerpf(0.35, 0.80, own), 6.5) * clampf(0.35 + bed, 0.4, 1.0)
			var other := (h >> 14) % 5 == 0
			if other: high = minf(high, 1.0 + 0.9 * own)
			var room := INF      # about a sunken chest the bed is open: it is there to be found
			for c: Vector2 in _chests: room = minf(room, c.distance_to(Vector2(x, z)))
			if room < 3.4: continue
			high = minf(high, 0.5 * room)
			_buf.append_array([1.0, 0.0, 0.0, x, 0.0, 1.0, 0.0, y, 0.0, 0.0, 1.0, z, high, own, 1.0 if Land.zone_id(x, z) in ["moonwhisper", "evernight"] else 0.0, float(other)])
		_row += 1
	if _row < rows: return
	_row = 999
	var mm := _weed.multimesh
	var n := _buf.size() / 16
	_buf.resize(mm.instance_count * 16)
	mm.buffer = _buf
	mm.visible_instance_count = n

func _band(many: int) -> ArrayMesh:
	var R := RandomNumberGenerator.new()
	R.seed = 7
	var at := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var col := PackedColorArray()
	var ix := PackedInt32Array()
	const LONG := 12
	for b in many:
		var foot := Vector2(R.randf(), R.randf())
		var own := R.randf()
		for i in LONG + 1:
			for j in 3:
				if i < LONG and j < 2:
					var n := at.size()
					ix.append_array([n, n + 3, n + 1, n + 3, n + 4, n + 1])
				at.append(Vector3(j - 1, i, b))
				uv.append(Vector2(j - 1, float(i) / LONG))
				uv2.append(foot)
				col.append(Color(own, 0, 0))
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = at
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_TEX_UV2] = uv2
	a[Mesh.ARRAY_COLOR] = col
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m

# ---- fish

## A shoal lives in a square of the land where the water is deep enough; the nearest of them are out. Which, and what kind, is always the same.
func _swim(eye: Vector3) -> void:
	const G := 25.0
	var l := []
	if eye != Vector3.INF:
		for j in range(floori(eye.z / G) - 2, floori(eye.z / G) + 3):
			for i in range(floori(eye.x / G) - 2, floori(eye.x / G) + 3):
				var h := hash(Vector2i(i * 3 + 1, j))
				var x := (i + 0.2 + 0.6 * ((h & 1023) / 1023.0)) * G
				var z := (j + 0.2 + 0.6 * (((h >> 10) & 1023) / 1023.0)) * G
				var w := Land.water(x, z)
				if w == -INF: continue
				var y := Land.height(x, z)
				if w - y < 1.9: continue
				l.append([Vector2(x - eye.x, z - eye.z).length(), Vector2i(i, j), Vector3(x, lerpf(y, w, 0.30 + 0.35 * ((h >> 20) % 100) / 100.0), z), h])
	l.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	l.resize(mini(l.size(), [2, 4, SHOALS][World.level()]))
	var keep := {}
	for q: Array in l: keep[q[1]] = q
	for k: Vector2i in _fish.keys():
		if keep.has(k): continue
		_fish[k].visible = false
		_idle.append(_fish[k])
		_fish.erase(k)
	for k: Vector2i in keep:
		if _fish.has(k): continue
		var q: Array = keep[k]
		var at: Vector3 = q[2]
		var h: int = q[3]
		var id := Land.zone_id(at.x, at.z)
		var kind: Array = FISH.get(id, FISH.sunblossom)
		if not _paint.has(id):
			var m := Shade.file("res://shaders/fish.gdshader")
			for i in 3: m.set_shader_parameter(["back", "belly", "fins"][i], Moods.lin(kind[i]))
			m.set_shader_parameter("shines", kind[3])
			_paint[id] = m
		var o: MeshInstance3D
		if _idle.size(): o = _idle.pop_back()
		else:
			o = MeshInstance3D.new()
			o.mesh = _school
			_hang(o)
		o.material_override = _paint[id]
		o.set_instance_shader_parameter("home", Vector4(at.x, at.y, at.z, 2.6 + 3.2 * ((h >> 4) % 100) / 100.0))
		o.set_instance_shader_parameter("way", Vector4((h >> 6) % 628 / 100.0, (0.10 + 0.08 * ((h >> 9) % 100) / 100.0) * (1.0 if h & 1 else -1.0), 3.0, float(kind[4]) * 1.55))
		o.visible = true
		_fish[k] = o

## A shoal in one mesh: thirty fish, each corner knows whose it is (CUSTOM0).
func _one_fish() -> ArrayMesh:
	var R := RandomNumberGenerator.new()
	R.seed = 3
	var rings := [[0.50, 0.012, 0.010], [0.36, 0.085, 0.040], [0.14, 0.145, 0.062], [-0.10, 0.115, 0.045], [-0.30, 0.040, 0.014]]      # along him: how high, how wide
	var at := PackedVector3Array()
	var no := PackedVector3Array()
	var uv := PackedVector2Array()
	var col := PackedColorArray()
	var cu := PackedFloat32Array()
	var ix := PackedInt32Array()
	for f in 30:
		var own := [R.randf(), R.randf(), R.randf(), R.randf()]
		var put := func(p: Vector3, n: Vector3, c: Color) -> void:
			at.append(p)
			no.append(n)
			uv.append(Vector2(0.5 - p.z, 0))
			col.append(c)
			cu.append_array(own)
		for i in rings.size():
			var z: float = rings[i][0]
			var u: float = rings[i][1]
			var w: float = rings[i][2]
			var n := at.size()
			put.call(Vector3(0, u, z), Vector3.UP, Color(0, 0, 0))
			put.call(Vector3(w, 0, z), Vector3.RIGHT, Color(0.55, 0, 0))
			put.call(Vector3(0, -u * 0.85, z), Vector3.DOWN, Color(1, 0, 0))
			put.call(Vector3(-w, 0, z), Vector3.LEFT, Color(0.55, 0, 0))
			if i < rings.size() - 1: for s in 4: ix.append_array([n + s, n + (s + 1) % 4, n + 4 + s, n + (s + 1) % 4, n + 4 + (s + 1) % 4, n + 4 + s])
		for t: Array in [[Vector3(0, 0, -0.27), Vector3(0, 0.15, -0.52), Vector3(0, -0.13, -0.50)], [Vector3(0, 0.12, 0.18), Vector3(0, 0.23, -0.06), Vector3(0, 0.08, -0.16)], [Vector3(0, -0.09, 0.06), Vector3(0, -0.18, -0.08), Vector3(0, -0.06, -0.16)]]:
			var n := at.size()
			for p: Vector3 in t: put.call(p, Vector3.RIGHT, Color(0.3, 1, 0))
			ix.append_array([n, n + 1, n + 2])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = at
	a[Mesh.ARRAY_NORMAL] = no
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_COLOR] = col
	a[Mesh.ARRAY_CUSTOM0] = cu
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return m
