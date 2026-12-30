class_name Terrain
extends Node3D
## The ground as it is drawn: one square of 32 by 32 cells, laid down many times, small ones near the eye and larger ones far off, to the horizon and past the edge of the map. Each slides into the next size before it changes
## (shaders/ground.gdshader), so there is no crack and no pop. `reach`: how far the finest (cells of 2 m) go.

const CELLS := 32
const TOP := 1024.0
static var it: Terrain
static var mat: ShaderMaterial
var reach := 260.0
var _mesh: ArrayMesh
var _have := {}
var _free: Array[MeshInstance3D] = []
var _at := Vector3.INF
var changed := false      ## the squares are others than before: for water.gd
var fresh := false        ## and that in this very frame
var _low := {}            ## lowest and highest point of each square of 64 m

static func material() -> ShaderMaterial:
	if mat == null:
		mat = ShaderMaterial.new()
		mat.shader = load("res://shaders/ground.gdshader")
		mat.set_shader_parameter("detail", load("res://world/tex/ground.png"))
		mat.set_shader_parameter("pal", Moods.palette())
	return mat

func start() -> void:
	it = self
	reach = [170.0, 230.0, 300.0][World.level()]
	material().set_shader_parameter("reach", reach)
	mat.set_shader_parameter("shadows", Sky3.REACH[World.level()])
	_mesh = _square()

func _square() -> ArrayMesh:
	var at := PackedVector3Array()
	var ix := PackedInt32Array()
	for j in CELLS + 1: for i in CELLS + 1: at.append(Vector3(i, 0, j))
	for j in CELLS:
		for i in CELLS:
			var a := j * (CELLS + 1) + i
			ix.append_array([a, a + 1, a + CELLS + 1, a + 1, a + CELLS + 2, a + CELLS + 1])
	var o := []
	o.resize(Mesh.ARRAY_MAX)
	o[Mesh.ARRAY_VERTEX] = at
	var nn := PackedVector3Array()
	nn.resize(at.size())
	nn.fill(Vector3.UP)
	o[Mesh.ARRAY_NORMAL] = nn
	o[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o)
	return m

## Lowest and highest of a square, from every fourth point of the finest squares, kept.
func _span(x: float, z: float, size: float) -> Vector2:
	var k := Vector3(x, z, size)
	if _low.has(k): return _low[k]
	var o := Vector2(INF, -INF)
	if x >= Land.x1 or z >= Land.x1 or x + size <= Land.x0 or z + size <= Land.x0:
		o = Vector2(-40.0, 760.0)
	elif size <= 64.0:
		for j in 9: for i in 9:
			var y := Land.height(x + i * 8.0, z + j * 8.0)
			o = Vector2(minf(o.x, y), maxf(o.y, y))
		o += Vector2(-5.0, 5.0)
	else:
		var s := size / 2.0
		for j in 2: for i in 2:
			var q := _span(x + i * s, z + j * s, s)
			o = Vector2(minf(o.x, q.x), maxf(o.y, q.y))
	_low[k] = o
	return o

func tick(eye: Vector3, jump := false) -> void:
	if not jump and eye.distance_squared_to(_at) < 16.0: return
	_at = eye
	var want := {}
	var m := int(Land.BEYOND / TOP)
	for j in range(-m - 1, m + 1):
		for i in range(-m - 1, m + 1):
			var x := Land.x0 + (i + 2) * TOP
			var z := Land.x0 + (j + 2) * TOP
			if absf(x + TOP / 2.0) > Land.BEYOND or absf(z + TOP / 2.0) > Land.BEYOND: continue
			_split(x, z, TOP, eye, want)
	for k: Vector3 in _have.keys():
		if want.has(k): continue
		var o: MeshInstance3D = _have[k]
		o.visible = false
		_free.append(o)
		_have.erase(k)
	for k: Vector3 in want:
		if _have.has(k): continue
		changed = true
		fresh = true
		_have[k] = _lay(k)

func _split(x: float, z: float, size: float, eye: Vector3, want: Dictionary) -> void:
	var y := _span(x, z, size)
	var d := Vector3(maxf(maxf(x - eye.x, eye.x - x - size), 0.0), maxf(maxf(y.x - eye.y, eye.y - y.y), 0.0), maxf(maxf(z - eye.z, eye.z - z - size), 0.0)).length()
	var cell := size / CELLS
	if cell > 2.01 and d < reach * cell / 4.0 + 6.0:
		var s := size / 2.0
		for j in 2: for i in 2: _split(x + i * s, z + j * s, s, eye, want)
	else: want[Vector3(x, z, size)] = true

func _lay(k: Vector3) -> MeshInstance3D:
	var o: MeshInstance3D
	if _free.size(): o = _free.pop_back()
	else:
		o = MeshInstance3D.new()
		o.mesh = _mesh
		o.material_override = material()
		add_child(o)
	put(o, k)
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if k.z <= 128.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.visible = true
	return o

func square() -> ArrayMesh: return _mesh
func squares() -> Array: return _have.keys()
func has_square(k: Vector3) -> bool: return _have.has(k)

func put(o: MeshInstance3D, k: Vector3) -> void:
	var s := k.z / CELLS
	var y := _span(k.x, k.y, k.z)
	o.transform = Transform3D(Basis.from_scale(Vector3(s, 1.0, s)), Vector3(k.x, 0.0, k.y))
	o.custom_aabb = AABB(Vector3(0, y.x, 0), Vector3(CELLS, y.y - y.x, CELLS))
