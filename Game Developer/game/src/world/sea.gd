class_name Sea
extends Node3D
## The water: the sea, where the land ends in one (rings about the eye, close together near it), and the lakes. Its height is one sum for everything: the sea's shader draws it (shaders/waves.gdshaderinc, the same numbers), and whoever
## swims or floats asks `level`. A swell that dies in the shallows, in sets, higher in hard weather; and waves that come in along the shore, rise, break and run up the sand and back. Lakes lie still, each at its own height.

const SW := [[0.34742, 0.12566, 1.90404, 0.150, 0.0], [0.46076, -0.38297, 2.42280, 0.085, 1.3], [0.29920, 0.94746, 3.12784, 0.040, 4.1], [1.59496, -0.16111, 3.97538, 0.020, 2.2]]
const SH := 0.24             ## a crest is sharper than a hollow

func start() -> void:
	if Land.sea: _sea()
	for l in Land.lakes: _lake(l)

func _sea() -> void:
	var rn := 220 if not Shade.low else 110
	var sn := 256 if not Shade.low else 128
	var p := PackedVector3Array([Vector3.ZERO])
	var ix := PackedInt32Array()
	for i in rn:
		var r := 0.45 * pow(5400.0, i / (rn - 1.0))
		for j in sn:
			var a := (j + (i & 1) * 0.5) / sn * TAU
			p.append(Vector3(cos(a) * r, 0, sin(a) * r))
	for j in sn: ix.append_array([0, 1 + j, 1 + (j + 1) % sn])
	for i in rn - 1:
		for j in sn:
			var a := 1 + i * sn + j
			var b := 1 + i * sn + (j + 1) % sn
			if i & 1: ix.append_array([a, b + sn, b, a, a + sn, b + sn])
			else: ix.append_array([a, a + sn, b, b, a + sn, b + sn])
	var m := Shade.file("res://shaders/sea.gdshader")
	m.set_shader_parameter("uF", Land.far_tex)
	var a := -(Land.FAR_N - 1) * Land.FAR_STEP / 2.0
	m.set_shader_parameter("FA", Vector4(a, a, Land.FAR_N, Land.FAR_N))
	m.set_shader_parameter("FS", Land.FAR_STEP)
	_water(p, PackedVector2Array(), ix, m).custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)

func _lake(l: Dictionary) -> void:
	var p := PackedVector3Array([Vector3.ZERO])
	var u := PackedVector2Array([Vector2(l.deep, 0)])
	var ix := PackedInt32Array()
	const N := 72
	for i in N:
		var a := TAU * i / N
		var d := Vector2(cos(a), sin(a))
		var b: float = a + l.turn
		var r: float = l.r * (1.0 + 0.20 * sin(2.0 * b) + 0.11 * sin(3.0 * b + 1.3) + 0.06 * sin(5.0 * b + 0.4)) + 3.0      # the same outline as Land._shore, a little over it
		p.append(Vector3(d.x * r, 0, d.y * r))
		u.append(Vector2.ZERO)
		ix.append_array([0, 1 + i, 1 + (i + 1) % N])
	var mi := _water(p, u, ix, Shade.file("res://shaders/fresh.gdshader"))
	mi.position = Vector3(l.x, l.y, l.z)

func _water(p: PackedVector3Array, u: PackedVector2Array, ix: PackedInt32Array, m: ShaderMaterial) -> MeshInstance3D:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = p
	if u.size():
		a[Mesh.ARRAY_TEX_UV2] = u
		var f := PackedVector2Array()
		f.resize(u.size())
		a[Mesh.ARRAY_TEX_UV] = f
	a[Mesh.ARRAY_INDEX] = ix
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	m.render_priority = -50
	var c: Dictionary = World.row.get("water", {})
	if c.has("colour"):
		var q := Shade.lin(c.colour)
		m.set_shader_parameter("uOwn", Vector4(q.x, q.y, q.z, c.get("much", 0.7)))
	Clouds.mats.append(m)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return mi

static func _surf_w(x: float, z: float, q: float, t: float) -> float: return (maxf(q, 0.0) * 0.8976 + t * 1.3659 + 1.3 * sin(0.061 * x + 0.047 * z) + 0.9 * sin(-0.083 * x + 0.071 * z + 1.7)) / 6.28318

## The water's face at a place, whether or not there is any: a lake's, else the sea's.
static func level(x: float, z: float) -> float:
	var l: Variant = Land.lake_at(x, z)
	if l != null: return l.y
	var t := Sky3.time
	var d := -Land.height(x, z)
	var q := -Land.coast(x, z)
	var h := 0.0
	var k: float = Sky3.now.get("sea", 1.0) * Sky3.ss(0.15, 3.2, d) * (1.0 + 0.9 * Sky3.ss(25.0, 110.0, q))
	if k > 0.001:
		k *= 1.0 + 0.32 * sin(x * 0.0171 + z * 0.0093 - t * 0.118) + 0.18 * sin(x * -0.0067 + z * 0.0231 - t * 0.071 + 2.1)
		for w: Array in SW:
			var s := sin(x * w[0] + z * w[1] - t * w[2] + w[4])
			h += k * w[3] * (s + SH * (2.0 * s * s - 1.0))
	if q < 17.0:
		var w := _surf_w(x, z, q, t)
		var n := floorf(w)
		var u := w - n
		var s := Sky3.ss(0.0, 0.28, u) if u < 0.28 else 1.0 - Sky3.ss(0.28, 1.0, u)
		var a := 0.32 - 0.12 * Sky3.ss(0.0, 4.0, q) if q < 4.0 else 0.20 * (1.0 - Sky3.ss(4.0, 17.0, q))
		var e := 0.74 + 0.17 * sin(x * 0.05 - z * 0.04 + n * 2.4) + 0.10 * sin(x * -0.31 + z * 0.37 + n * 4.1) + 0.055 * sin(x * 0.83 + z * 0.71 + n * 1.3) + 0.035 * sin(x * 1.9 - z * 1.6 + n * 3.3)
		h += a * (e * s * sqrt(s) - 0.27) - maxf(0.0, -q - 3.0) * 0.2
	return h
