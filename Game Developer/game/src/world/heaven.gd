class_name Heaven
extends Node3D
## What stands over the land: the sky's colours, sun, moon, stars, the galaxy (heaven.gdshader), some forty great painted clouds on cards far out (cloud.gdshader), the ribbons of the aurora (aurora.gdshader), the rainbow (bow.gdshader). All of it goes with the eye.

var dome: ShaderMaterial
var clouds: ShaderMaterial
var aurora: ShaderMaterial
var bow: ShaderMaterial
var _ribbons: MeshInstance3D
var _arch: MeshInstance3D

func _mat(name_: String, order: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % name_)
	m.render_priority = order
	return m

func _put(mesh: Mesh, mat: Material) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	add_child(m)
	return m

func start() -> void:
	dome = _mat("heaven", -128)
	dome.set_shader_parameter("band", load("res://world/tex/galaxy.png"))
	dome.set_shader_parameter("face", load("res://world/tex/moon.png"))
	var s := SphereMesh.new()
	s.radius = 1.0
	s.height = 2.0
	s.radial_segments = 24
	s.rings = 12
	_put(s, dome)
	aurora = _mat("aurora", -127)
	_ribbons = _put(_strips(5, 72), aurora)
	clouds = _mat("cloud", -126)
	clouds.set_shader_parameter("shapes", load("res://world/tex/clouds.png"))
	var q := QuadMesh.new()
	q.size = Vector2(2, 1)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = q
	var L := []
	var r := RandomNumberGenerator.new()
	r.seed = 21
	for i in 26: L.append([i * TAU / 26.0 + r.randf() * 0.16, r.randf_range(0.0, 0.035), r.randf_range(0.17, 0.30), 0.9, r.randf_range(0.0, 0.85)])      # the bank along the horizon
	for i in 13: L.append([i * TAU / 13.0 + r.randf() * 0.35, r.randf_range(0.06, 0.20), r.randf_range(0.30, 0.46), 0.42, r.randf_range(0.1, 0.95)])
	for i in 6: L.append([i * TAU / 6.0 + r.randf() * 0.6, r.randf_range(0.30, 0.62), r.randf_range(0.42, 0.66), 0.08, r.randf_range(0.35, 1.0)])
	mm.instance_count = L.size()
	for i in L.size():
		var a: float = L[i][0]
		var e: float = L[i][1] + L[i][2] * 0.42
		var f := Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e))
		var right := Vector3(-cos(a), 0, sin(a))
		var up := f.cross(-right).normalized()
		if up.y < 0.0: up = -up
		var w: float = L[i][2]
		mm.set_instance_transform(i, Transform3D(Basis(right * w * (1.0 if r.randf() < 0.5 else -1.0), up * w, -f), f))
		mm.set_instance_custom_data(i, Color(float(r.randi() % 8), L[i][4], L[i][3], r.randf()))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = clouds
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	add_child(mi)
	bow = _mat("bow", 12)      # after the water, so that its foot stands on the sea too
	_arch = _put(band(120), bow)
	_arch.visible = false

## A band all round, two corners high: u along it, v across. Its shader lays it out.
static func band(long: int) -> ArrayMesh:
	var at := PackedVector3Array()
	var uv := PackedVector2Array()
	var ix := PackedInt32Array()
	for i in long + 1:
		for j in 2:
			at.append(Vector3(i, j, 0))
			uv.append(Vector2(float(i) / long, j))
		if i < long: ix.append_array([i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = at
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m

func _strips(many: int, long: int) -> ArrayMesh:
	var at := PackedVector3Array()
	var uv := PackedVector2Array()
	var col := PackedColorArray()
	var ix := PackedInt32Array()
	for r in many:
		for i in long + 1:
			for j in 5:
				if i < long and j < 4:
					var n := at.size()
					ix.append_array([n, n + 5, n + 1, n + 5, n + 6, n + 1])
				at.append(Vector3(i, j, r))
				uv.append(Vector2(float(i) / long, j / 4.0))
				col.append(Color(r / 8.0, 0, 0))
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = at
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_COLOR] = col
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m

func tick() -> void:
	visible = Deep.under < 0.5
	if not visible: return
	var M: Dictionary = Sky3.now.M
	var glow := Vector4(M.glow.x, M.glow.y, M.glow.z, M.glow_)
	var f := Weather.flash_at - World.eye
	var flash := Vector4(f.x, f.y, f.z, Weather.flash) if Weather.flash > 0.0 else Vector4(0, 1, 0, 0)
	for k: String in ["top", "mid", "hor", "far", "cloud"]: dome.set_shader_parameter(k, M[k])
	dome.set_shader_parameter("glow", glow)
	dome.set_shader_parameter("disc", Sky3.now.disc)
	dome.set_shader_parameter("dim", Sky3.now.get("dim", 1.0))
	dome.set_shader_parameter("luna", Sky3.now.luna)
	dome.set_shader_parameter("moon", M.moon)
	dome.set_shader_parameter("stars", M.stars_seen)
	dome.set_shader_parameter("galaxy", M.galaxy)
	dome.set_shader_parameter("high", M.high)
	dome.set_shader_parameter("turn", Sky3.hour / 24.0 * TAU)
	dome.set_shader_parameter("flash", flash)
	for k: String in ["cloud", "under", "hor"]: clouds.set_shader_parameter(k, M[k])
	clouds.set_shader_parameter("glow", glow)
	clouds.set_shader_parameter("disc", Sky3.now.disc if Sky3.now.disc.y > -0.1 else Sky3.now.luna)
	clouds.set_shader_parameter("much", M.clouds)
	clouds.set_shader_parameter("flash", flash)
	aurora.set_shader_parameter("much", M.aurora)
	_ribbons.visible = M.aurora > 0.005
	var arch: float = Sky3.now.get("rainbow", 0.0)
	_arch.visible = arch > 0.01
	bow.set_shader_parameter("much", arch)
	var ring: Vector3 = Sky3.now.d
	dome.set_shader_parameter("iced", Vector4(ring.x, ring.y, ring.z, Sky3.now.get("diamonds", 0.0) * clampf((Sky3.now.sun as Vector3).dot(Vector3(0.27, 0.62, 0.11)) * 1.2, 0.0, 1.0)))
