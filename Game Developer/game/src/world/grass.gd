class_name Grass
extends Node3D
## Grass and flowers round the eye (shaders/grass.gdshader, flower.gdshader). Squares of ready blades are laid on the land where the map says something grows; the card itself finds each blade's place, height and colour in the land's maps,
## so nothing is worked out here but which squares there are. RINGS: from the eye outward, each with its own fineness; blades come and go one by one, so no edge is seen.

## name, metres a square, seen from .. to, how many a square metre, [low, middle, high] times
const RINGS := [
	{"what": "blade", "side": 8.0, "from": 0.0, "to": 16.0, "many": 190.0, "ring": Vector4(-2, -1, 9, 16), "even": 7.0, "thin": 1.25, "seed": 5, "sward": 1.0, "fine": 0.62},      # the turf itself: short, fine, everywhere
	{"what": "clover", "side": 8.0, "from": 0.0, "to": 17.0, "many": 34.0, "ring": Vector4(-2, -1, 10, 17), "even": 8.0, "thin": 1.2},
	{"what": "flower", "side": 8.0, "from": 0.0, "to": 24.0, "many": 14.0, "ring": Vector4(-2, -1, 16, 24), "even": 10.0, "thin": 1.0, "seed": 9, "turf_too": 1.0},
	{"what": "blade", "side": 8.0, "from": 0.0, "to": 34.0, "many": 72.0, "fine": 0.86, "ring": Vector4(-2, -1, 24, 34), "even": 9.0, "thin": 1.25},
	{"what": "tuft", "side": 16.0, "from": 14.0, "to": 96.0, "many": 4.4, "ring": Vector4(14, 26, 78, 96), "even": 26.0, "thin": 1.25},
	{"what": "broad", "side": 32.0, "from": 66.0, "to": 240.0, "many": 0.36, "ring": Vector4(66, 92, 170, 240), "even": 80.0, "thin": 1.0},
	{"what": "flower", "side": 16.0, "from": 0.0, "to": 46.0, "many": 3.0, "ring": Vector4(-2, -1, 36, 46), "even": 16.0, "thin": 1.0},
	{"what": "spot", "side": 32.0, "from": 34.0, "to": 190.0, "many": 0.9, "ring": Vector4(34, 46, 140, 190), "even": 50.0, "thin": 1.2},
	{"what": "pebble", "side": 16.0, "from": 0.0, "to": 60.0, "many": 3.2, "ring": Vector4(-2, -1, 44, 60), "even": 14.0, "thin": 1.3}]
class Ring:
	var o := {}
	var mesh: ArrayMesh
	var mat: ShaderMaterial
	var have := {}
	var free: Array[MeshInstance3D] = []
	var at := Vector3.INF
	var reach := 1.0

var _rings: Array[Ring] = []
var _grown := {}
var _turn := 0
var _was := Vector3.INF

func start() -> void:
	var L := World.level()
	var g := Moods.grass()
	for d: Dictionary in RINGS:
		var r := Ring.new()
		r.o = d
		var many: float = d.many * [0.42, 0.72, 1.0][L]
		r.reach = [0.7, 0.85, 1.0][L]
		var bloom: bool = d.what in ["flower", "spot"]
		r.mat = Shade.file("res://shaders/%s.gdshader" % (d.what if d.what in ["pebble", "clover"] else "flower" if bloom else "grass"))
		var v: Vector4 = d.ring
		r.mat.set_shader_parameter("ring", Vector4(v.x, v.y, v.z * r.reach, v.w * r.reach) if v.x < 0.0 else v * r.reach)
		r.mat.set_shader_parameter("even", d.even * r.reach)
		r.mat.set_shader_parameter("thin", d.thin)
		r.mat.set_shader_parameter("tips", g[0])
		r.mat.set_shader_parameter("forms", g[1])
		for k: String in ["sward", "fine", "turf_too"]: if d.has(k): r.mat.set_shader_parameter(k, d[k])
		if not bloom and d.what in ["blade", "tuft", "broad"]: r.mat.set_shader_parameter("shadows", Sky3.REACH[L])
		if d.what == "pebble": r.mat.set_shader_parameter("pal", Moods.palette())
		if d.what == "spot": r.mat.set_shader_parameter("simple", 1.0)
		r.mesh = _mesh(d.what, d.side, many, int(d.get("seed", 0)))
		_rings.append(r)

func _mesh(what: String, side: float, many: float, other: int) -> ArrayMesh:
	var R := RandomNumberGenerator.new()
	R.seed = hash(what) + other
	var at := PackedVector3Array()
	var no := PackedVector3Array()
	var uv := PackedVector2Array()
	var u2 := PackedVector2Array()
	var co := PackedColorArray()
	var cu := PackedFloat32Array()
	var ix := PackedInt32Array()
	var n := int(64.0 * many)
	var tiles := int(side / 8.0)
	# [across, along, which way aside] of each corner, and the triangles between them
	var form := []
	var tri := []
	match what:
		"blade":
			form = [[-1.0, 0.0], [1.0, 0.0], [-1.0, 0.35], [1.0, 0.35], [-1.0, 0.7], [1.0, 0.7], [0.0, 1.0]]
			tri = [0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4, 4, 5, 6]
		"tuft":
			for i in 3:
				var a := (i - 1) * 1.0
				form.append_array([[-1.0, 0.0, a * 0.5], [1.0, 0.0, a * 0.5], [-1.0, 0.5, a], [1.0, 0.5, a], [0.0, [0.85, 1.0, 0.75][i], a * 1.5]])
				tri.append_array([i * 5, i * 5 + 1, i * 5 + 2, i * 5 + 1, i * 5 + 3, i * 5 + 2, i * 5 + 2, i * 5 + 3, i * 5 + 4])
		"broad":
			for i in 5:
				var a := (i - 2) * 1.1
				form.append_array([[-1.0, 0.0, a * 0.8], [1.0, 0.0, a * 0.8], [0.0, [0.7, 0.95, 0.8, 1.0, 0.72][i], a * 1.2]])
				tri.append_array([i * 3, i * 3 + 1, i * 3 + 2])
		"flower":
			form = [[-1.0, 0.0], [1.0, 0.0], [-1.0, 1.0], [1.0, 1.0]]
			tri = [0, 1, 2, 1, 3, 2]
			for i in 6:
				var s := form.size()
				for q: Array in [[0.0, 0.0], [0.6, 1.0], [0.6, -1.0], [1.0, 0.0]]: form.append([0.0, 1.0, 0.0, i / 6.0, q[0], q[1] * 0.9, 1.0])
				tri.append_array([s, s + 1, s + 2, s + 1, s + 3, s + 2])
			var h := form.size()
			for i in 5: form.append([0.0, 1.0, 0.0, i / 5.0, 1.0, 0.0, 0.5])
			tri.append_array([h, h + 1, h + 2, h, h + 2, h + 3, h, h + 3, h + 4])
		"clover":
			for i in 3:
				var s := form.size()
				for q: Array in [[0.0, 0.0], [0.62, 1.0], [0.62, -1.0], [1.0, 0.0]]: form.append([0.0, 1.0, 0.0, i / 3.0, q[0], q[1] * 0.62, 1.0])
				tri.append_array([s, s + 1, s + 2, s + 1, s + 3, s + 2])
		"pebble":
			var b: Array = StandIn.ball(1)
			for q: Vector3 in b[0]: form.append([0.0, 1.0, 0.0, q.x, q.y, q.z, 1.0])
			for i in range(0, b[1].size(), 3): tri.append_array([b[1][i], b[1][i + 2], b[1][i + 1]])
		"spot":
			for i in 4: form.append([0.0, 1.0, 0.0, i / 4.0, 1.0, 0.0, 1.0])
			tri = [0, 1, 2, 0, 2, 3]
	for i in n:
		var own := [(i + 0.5) / n, R.randf(), R.randf(), R.randf()]
		var root := Vector2(fposmod(i * 0.7548776662, 1.0), fposmod(i * 0.5698402909, 1.0)) + Vector2(other * 0.137, other * 0.071) + Vector2(R.randf(), R.randf()) * 0.02
		for tj in tiles:
			for ti in tiles:
				var s := at.size()
				for f: Array in form:
					at.append(Vector3(ti * 8.0, 0, tj * 8.0))
					if f.size() > 3:
						no.append(Vector3(f[3], f[4], f[5]))
						co.append(Color(f[6], f[3], f[4], f[5] * 0.5 + 0.5))      # in the colour, for the engine makes every normal one long
					else:
						no.append(Vector3(f[2] if f.size() > 2 else 0.0, 0, 0))
						co.append(Color(0, 0, 0))
					uv.append(Vector2(f[0], f[1]))
					u2.append(root)
					cu.append_array(own)
				for t: int in tri: ix.append(s + t)
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = at
	a[Mesh.ARRAY_NORMAL] = no
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_TEX_UV2] = u2
	a[Mesh.ARRAY_COLOR] = co
	a[Mesh.ARRAY_CUSTOM0] = cu
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return m

## Whether anything grows in a square, and between which heights it lies.
func _soil(x: float, z: float, side: float) -> Vector3:
	var k := Vector3(x, z, side)
	if _grown.has(k): return _grown[k]
	var o := Vector3(0, INF, -INF)
	var m := int(side / 4.0)
	for j in m + 1:
		for i in m + 1:
			var u := x + i * 4.0
			var v := z + j * 4.0
			if absf(u) > Land.x1 or absf(v) > Land.x1: continue
			var y := Land.height(u, v)
			o.y = minf(o.y, y)
			o.z = maxf(o.z, y)
			if Land.tint[Land._at(Land.tint, u, v) + 3] > 5: o.x = 1.0
			o.x = maxf(o.x, 0.5)
	_grown[k] = o
	return o

func tick(eye: Vector3, jump := false) -> void:
	_turn = (_turn + 1) % _rings.size()
	var on := (eye - _was) * _rings.size() if not jump and _was.is_finite() and Plants.ahead else Vector3.ZERO      # each ring is laid for where he will be when its turn comes again: on a mount that is 3 m on
	_was = eye
	eye += on.limit_length(6.0)
	for n in _rings.size():
		var r := _rings[n]
		Plants._feet(r.mat)
		if not jump and n != _turn: continue      # one ring a frame, so that no frame has them all to lay
		var side: float = r.o.side
		if not jump and eye.distance_squared_to(r.at) < side * side * 0.04: continue
		r.at = eye
		_lay(r, eye, side)

func _lay(r: Ring, eye: Vector3, side: float) -> void:
	var want := {}
	var far: float = r.o.to * r.reach + side * 0.25
	var from: float = r.o.from * r.reach - side * 0.25
	var m := ceili(far / side) + 1
	var ci := floori(eye.x / side)
	var cj := floori(eye.z / side)
	for j in range(cj - m, cj + m + 1):
		for i in range(ci - m, ci + m + 1):
			var x := i * side
			var z := j * side
			var d := Vector2(maxf(maxf(x - eye.x, eye.x - x - side), 0.0), maxf(maxf(z - eye.z, eye.z - z - side), 0.0)).length()
			if d > far: continue
			if Vector2(maxf(absf(x - eye.x), absf(x + side - eye.x)), maxf(absf(z - eye.z), absf(z + side - eye.z))).length() < from: continue
			var y := _soil(x, z, side)
			if y.x > (0.0 if r.o.what == "pebble" else 0.6): want[Vector2i(i, j)] = y
	for k: Vector2i in r.have.keys():
		if want.has(k): continue
		r.have[k].visible = false
		r.free.append(r.have[k])
		r.have.erase(k)
	for k: Vector2i in want:
		if r.have.has(k): continue
		var o: MeshInstance3D
		if r.free.size(): o = r.free.pop_back()
		else:
			o = MeshInstance3D.new()
			o.mesh = r.mesh
			o.material_override = r.mat
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(o)
		o.position = Vector3(k.x * side, 0, k.y * side)
		o.custom_aabb = AABB(Vector3(-1, want[k].y - 0.5, -1), Vector3(side + 2.0, want[k].z - want[k].y + 2.5, side + 2.0))
		o.visible = true
		r.have[k] = o
