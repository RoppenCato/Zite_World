class_name Bits
extends Node3D
## Small things that fly: chips, blood, sparks, dust, drops; clouds of earth or snow; rings on the water; what he has won on its way to him.
##   Bits.burst("spark", place, 12, 0.3, 1.0, push)      kind (KINDS), how many, how wide apart they start, how hard they fly, a throw all share (m/s)
##   Bits.cloud(place, 1.0)                              dust, or snow or a splash, as the ground there is; 1: a beast's foot, 2: a great blow
##   Bits.wound(place, way)                              where a point has gone in
##   Bits.ring(place, 0.8, 0.6, 1.0)                     a ring opening on the water: how wide, how strong, seconds;  Bits.splash(x, z, 1.0)
##   Bits.to_him(node, place, func(): ...)               a thing hops up and flies to his chest; then the function is called
## A new kind: a line in KINDS. All of one kind are one draw (a MultiMesh), so hundreds cost next to nothing.

## c: its colours; s: size; v: how fast it flies out, up: and up; g: how it falls; life: seconds; flat: how thin; sway: it floats down like a leaf.
const KINDS := {
	"chip": {"c": ["f0d6a4", "e2c08c", "e2c08c", "c99b63", "8a6545"], "s": 0.042, "v": 3.2, "up": 2.4, "g": 11.0, "life": 0.95, "flat": 0.35},
	"leaf": {"c": ["6f8f35", "8aa844", "557a30"], "s": 0.055, "v": 1.6, "up": 0.9, "g": 1.5, "life": 2.6, "flat": 0.12, "sway": true},
	"blood": {"c": ["8a1f1a", "a52c22", "6b1512"], "s": 0.022, "v": 2.6, "up": 1.8, "g": 11.0, "life": 0.7, "flat": 0.9},
	"mist": {"c": ["b8342a", "c8463a", "96241c"], "s": 0.055, "v": 0.7, "up": 0.5, "g": 2.0, "life": 0.22, "flat": 0.8},      # the red in the air for a moment where he is struck
	"spark": {"c": ["ffd98a", "ffb04a", "fff0c4"], "s": 0.018, "v": 5.0, "up": 2.5, "g": 9.0, "life": 0.35, "flat": 0.5},
	"clod": {"c": ["5d4a33", "6f5a3e", "4a3a28"], "s": 0.062, "v": 1.3, "up": 2.0, "g": 8.0, "life": 0.9, "flat": 0.7},      # earth and turf thrown up by a hoof
	"stone": {"c": ["a9a597", "8b877b", "6e6a60"], "s": 0.032, "v": 2.8, "up": 2.2, "g": 12.0, "life": 0.9, "flat": 0.7},
	"dust": {"c": ["b79f78", "a08a66", "c9b38c"], "s": 0.05, "v": 1.5, "up": 0.8, "g": 1.6, "life": 0.7, "flat": 0.6},
	"drop": {"c": ["cfe6e6", "a9d0d6"], "s": 0.03, "v": 2.2, "up": 2.6, "g": 11.0, "life": 0.6, "flat": 0.9},
	"star": {"c": ["ffe08a", "fff3c8", "ffc85a"], "s": 0.045, "v": 2.4, "up": 3.0, "g": 4.0, "life": 0.9, "flat": 0.4}}      # joy: something won, a level gained
const N := 760             ## so many at once; then the oldest goes
const RINGS := 56
const CLOUDS := 10
const CARDS := 9           ## soft cards in one cloud

class Bit:
	var at: Vector3
	var v: Vector3
	var t := 0.0
	var life := 0.0
	var K: Dictionary
	var s := 0.0
	var r := 0.0
	var w := 0.0
	var c: Color

static var it: Bits
var live: Array[Bit] = []
var mm := MultiMesh.new()
var rings := MultiMesh.new()
var _rings := []
var _fly := []
var _clouds: Array[MeshInstance3D] = []
var _next := 0

func start() -> void:
	it = self
	name = "Bits"
	# four corners and four faces: the least a chip can be
	var p := PackedVector3Array()
	var n := PackedVector3Array()
	var k := 0.577
	var v := [Vector3(k, k, k), Vector3(-k, -k, k), Vector3(-k, k, -k), Vector3(k, -k, -k)]
	for f: Array in [[2, 1, 0], [0, 3, 2], [1, 3, 0], [2, 3, 1]]:
		var c := Vector3.ZERO
		for i: int in f: c += v[i]
		for i: int in f:
			p.append(v[i])
			n.append(c.normalized())
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = p
	a[Mesh.ARRAY_NORMAL] = n
	var white := PackedByteArray()
	white.resize(48)
	white.fill(255)
	for i in 12: white[i * 4 + 3] = 0      # so held.gdshader takes the colour of each one instead of a corner's
	a[Mesh.ARRAY_CUSTOM0] = white
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Data.COLOUR)
	_add(mm, m, N, Data.held())
	var plane := PlaneMesh.new()
	plane.size = Vector2(2, 2)
	plane.subdivide_width = 6
	plane.subdivide_depth = 6
	_add(rings, plane, RINGS, Shade.file("res://shaders/ring.gdshader"))
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 3
	var own: Array[Color] = []
	for i in CARDS: own.append(Color((i + rnd.randf() * 0.6) / CARDS, rnd.randf(), rnd.randf(), rnd.randf()))
	var mat := Shade.file("res://shaders/dust.gdshader")
	mat.render_priority = 5
	var card := _cards(own)
	for i in CLOUDS:
		var q := MeshInstance3D.new()
		q.mesh = card
		q.material_override = mat
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		q.custom_aabb = AABB(Vector3(-2.5, -0.5, -2.5), Vector3(5, 3, 5))
		q.visible = false
		add_child(q)
		_clouds.append(q)

func _add(m: MultiMesh, mesh: Mesh, n: int, mat: Material) -> void:
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = mesh
	m.instance_count = n
	m.visible_instance_count = 0
	m.custom_aabb = AABB(Vector3.ONE * -1e4, Vector3.ONE * 2e4)
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = m
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)

static func _cards(own: Array[Color]) -> ArrayMesh:
	var at := PackedVector3Array()
	var custom := PackedFloat32Array()
	var ix := PackedInt32Array()
	for c in own:
		var n := at.size()
		at.append_array([Vector3(-1, -1, 0), Vector3(1, -1, 0), Vector3(1, 1, 0), Vector3(-1, 1, 0)])
		for i in 4: custom.append_array([c.r, c.g, c.b, c.a])
		ix.append_array([n, n + 1, n + 2, n, n + 2, n + 3])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = at
	a[Mesh.ARRAY_CUSTOM0] = custom
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return m

# ---------------------------------------------------------------- what others ask for

static func burst(kind: String, at: Vector3, n := 10, wide := 0.0, k := 1.0, push := Vector3.ZERO) -> void:
	if it == null or not KINDS.has(kind): return
	if kind == "dust" or kind == "clod":      # what flies up is what lies there
		match under(at):
			"water":
				at.y = World.water(at.x, at.z) + 0.04
				ring(at, 0.4 + 0.05 * n, 0.8, 1.0)
				kind = "drop"
			"snow":
				_puff(at, push * 0.4, clampf(0.35 + 0.05 * n, 0.4, 2.0) * maxf(1.0, wide), 1.0)
				return
	it._burst(kind, at, n, wide, k, push)

## A spray back out of the wound against the way it came, some drops through, and a little red in the air. From far off the drops are drawn larger, or he who shot saw nothing of it.
static func wound(at: Vector3, u: Vector3, k := 1.0) -> void:
	if it == null: return
	var far := clampf(View.cam.global_position.distance_to(at) / 9.0, 1.0, 3.4)
	var from := it.live.size()
	it._burst("blood", at - u * 0.06, int(20 * k), 0.05, 0.85 * k, -u * 2.3 * k + Vector3(0, 0.5, 0))
	it._burst("blood", at + u * 0.10, int(7 * k), 0.04, 0.7 * k, u * 2.6 * k)
	for i in range(mini(from, it.live.size()), it.live.size()): it.live[i].s *= far
	it._burst("mist", at - u * 0.10, int(10 * k), 0.12, 0.6 + 0.4 * k, -u * 0.8)

## A cloud struck out of the ground, whatever the ground is: earth, water or snow. way: how it is thrown, m/s.
static func cloud(at: Vector3, size := 1.0, way := Vector3.ZERO) -> void:
	if it == null: return
	match under(at):
		"water": splash(at.x, at.z, size * 0.5)
		"snow": _puff(at, way, size, 1.0)
		_: _puff(at, way, size, 0.0)

static func _puff(at: Vector3, way: Vector3, size: float, snow: float) -> void:
	var m := it._clouds[it._next]
	it._next = (it._next + 1) % CLOUDS
	m.position = at
	m.visible = true
	m.set_instance_shader_parameter("born", Sky3.time)      # it needs nobody to look after it: its shader reckons its age from this
	m.set_instance_shader_parameter("way", way)
	m.set_instance_shader_parameter("size", size)
	m.set_instance_shader_parameter("snow", snow)

## What a foot or a body strikes up at a place: "water", "snow", or "" for the bare ground.
static func under(at: Vector3) -> String:
	var g := World.height(at.x, at.z)
	if World.water(at.x, at.z) - g > 0.05 and at.y < g + 1.2: return "water"
	return "snow" if at.y < g + 0.6 and World.ground(at.x, at.z) == "snow" else ""

static func ring(at: Vector3, r := 1.0, k := 1.0, secs := 1.3) -> void:
	if it == null or World.water(at.x, at.z) == -INF: return
	if it._rings.size() >= RINGS: it._rings.pop_front()
	it._rings.append([at.x, at.z, r, k, 0.0, secs])

static func splash(x: float, z: float, k := 1.0) -> void:
	var y := World.water(x, z)
	if it == null or y == -INF: return
	burst("drop", Vector3(x, y + 0.05, z), int(8 + 14 * k), 0.35 * k, 0.6 + 0.5 * k)
	ring(Vector3(x, y, z), 0.7 + 0.9 * k, 1.0, 1.2)
	ring(Vector3(x, y, z), 0.4 + 0.5 * k, 0.8, 0.8)

static func to_him(node: Node3D, at: Vector3, then := Callable(), wait := 0.0) -> void:
	it.add_child(node)
	node.position = at
	node.visible = wait <= 0.0
	it._fly.append({"m": node, "t": -wait, "then": then, "v": Vector3((randf() - 0.5) * 1.6, 2.5 + randf() * 0.7, (randf() - 0.5) * 1.6), "k": 0.0, "r": (randf() - 0.5) * 12.0})

func clear() -> void:
	live.clear()
	_rings.clear()
	for f: Dictionary in _fly: f.m.queue_free()
	_fly.clear()
	for m in _clouds: m.visible = false

# ---------------------------------------------------------------- one frame

func _burst(kind: String, at: Vector3, n: int, wide: float, k: float, push: Vector3) -> void:
	var K: Dictionary = KINDS[kind]
	for i in n:
		if live.size() >= N: live.pop_front()
		var b := Bit.new()
		var a := randf() * TAU
		var v: float = K.v * (0.35 + randf() * 0.75) * k
		b.at = at + Vector3((randf() - 0.5) * wide, (randf() - 0.5) * wide * 0.7, (randf() - 0.5) * wide)
		b.v = Vector3(cos(a) * v, K.up * (0.3 + randf()) * k, sin(a) * v) + push
		b.life = K.life * (0.7 + randf() * 0.6)
		b.K = K
		b.s = K.s * (0.6 + randf() * 0.9)
		b.r = randf() * 6.0
		b.w = (randf() - 0.5) * 16.0
		b.c = Color(K.c[randi() % K.c.size()]).srgb_to_linear()
		live.append(b)

func tick(dt: float) -> void:
	var i := 0
	while i < live.size():
		var b := live[i]
		b.t += dt
		if b.t >= b.life:
			live[i] = live[-1]
			live.pop_back()
			continue
		var sway: bool = b.K.has("sway")
		b.v.y -= b.K.g * dt
		var sw := sin(b.t * 5.0 + b.r) * 0.9 if sway else 0.0
		b.at += Vector3(b.v.x + sw, b.v.y, b.v.z + sw) * dt
		if sway:
			b.v.x *= 1.0 - 1.6 * dt
			b.v.z *= 1.0 - 1.6 * dt
			b.v.y = maxf(b.v.y, -1.5)
		var g := World.height(b.at.x, b.at.z) + 0.01
		if b.at.y < g + 1.5 and b.v.y < 0.0 and World.water(b.at.x, b.at.z) > maxf(g, b.at.y): b.t = b.life
		if b.at.y < g:
			b.at.y = g
			if b.v.y < -0.9 and not sway:
				b.v = Vector3(b.v.x * 0.62, b.v.y * -0.34, b.v.z * 0.62)
				b.w *= 0.7
			else:
				var e := exp(-9.0 * dt)
				b.v = Vector3(b.v.x * e, 0.0, b.v.z * e)
				b.w *= e
		b.r += b.w * dt
		var k := b.s * clampf((b.life - b.t) * 5.0, 0.0, 1.0)
		mm.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(b.r, b.r * 0.7, b.r * 1.3)) * Basis.from_scale(Vector3(k, k * b.K.flat, k) + Vector3.ONE * 1e-5), b.at))
		mm.set_instance_custom_data(i, b.c)
		i += 1
	mm.visible_instance_count = live.size()
	_flying(dt)
	var n := 0
	for r: Array in _rings.duplicate():
		r[4] += dt
		var u: float = r[4] / r[5]
		if u >= 1.0:
			_rings.erase(r)
			continue
		var k: float = r[2] * (0.18 + 0.82 * sqrt(u))
		rings.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(k, 1, k)), Vector3(r[0], 0, r[1])))
		rings.set_instance_custom_data(n, Color((1.0 - u) * (1.0 - u) * r[3], -World.height(r[0], r[1]), -Land.coast(r[0], r[1]), 0))
		n += 1
	rings.visible_instance_count = n

func _flying(dt: float) -> void:
	for j in range(_fly.size() - 1, -1, -1):
		var f: Dictionary = _fly[j]
		f.t += dt
		if f.t < 0.0: continue
		f.m.visible = true
		f.v.y -= 10.0 * dt
		var d: Vector3 = Hero.it.at + Vector3(0, 1.05, 0) - f.m.position
		var D := maxf(0.01, d.length())
		var s := 0.0
		if f.t > 0.20:
			f.k = minf(30.0, f.k + 62.0 * dt)
			s = minf(D, f.k * dt)
			f.v *= exp(-7.0 * dt)
			f.m.scale = Vector3.ONE * minf(1.0, 0.35 + D * 0.5)
		f.m.position += d / D * s + f.v * dt
		f.m.rotate_y(f.r * dt)
		if f.t > 0.2 and D - s < 0.28 or f.t > 1.1:
			f.m.queue_free()
			_fly.remove_at(j)
			if f.then.is_valid(): f.then.call()
