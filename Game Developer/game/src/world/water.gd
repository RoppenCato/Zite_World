class_name Water
extends Node3D
## The water as it is drawn (shaders/water.gdshader): one square of water for every square of ground that has any (Terrain says which squares there are), so that both go over into coarser ones together.

static var mat: ShaderMaterial
static var below: ShaderMaterial      ## the same face from below, while the eye is under it
var _under := false
var _have := {}
var _free: Array[MeshInstance3D] = []

func start() -> void:
	mat = ShaderMaterial.new()
	mat.shader = load("res://shaders/water.gdshader")
	mat.render_priority = -20
	mat.set_shader_parameter("pal", Moods.water())
	mat.set_shader_parameter("reach", Terrain.it.reach)
	below = ShaderMaterial.new()
	below.shader = load("res://shaders/water_below.gdshader")
	below.set_shader_parameter("pal", Moods.water())
	below.set_shader_parameter("reach", Terrain.it.reach)
	var o := MeshInstance3D.new()      # never seen: with it the card has this face ready before the first dive
	o.mesh = Terrain.it.square()
	o.material_override = below
	o.visible = false
	add_child(o)

## Whether there is water anywhere in a square.
static func in_square(x: float, z: float, size: float) -> bool:
	if x >= Land.x1 or z >= Land.x1 or x + size <= Land.x0 or z + size <= Land.x0:
		var s := 2.0 * Land.BEYOND / 96.0
		for j in range(clampi(floori((z + Land.BEYOND) / s), 0, 96), clampi(ceili((z + size + Land.BEYOND) / s), 0, 96) + 1):
			for i in range(clampi(floori((x + Land.BEYOND) / s), 0, 96), clampi(ceili((x + size + Land.BEYOND) / s), 0, 96) + 1):
				if Land.beyond_h[(j * 97 + i) * 2] < 12.0: return true
		return false
	for i in range(int((x - Land.x0) / 64.0), int((x + size - 0.1 - Land.x0) / 64.0) + 1):
		for j in range(int((z - Land.x0) / 64.0), int((z + size - 0.1 - Land.x0) / 64.0) + 1):
			if Land.wet.has(i * 4096 + j): return true
	return false

func tick(_eye: Vector3, jump := false) -> void:
	var M: Dictionary = Sky3.now.M
	var to := below if _under else mat
	if _under != (Deep.under > 0.5):
		_under = not _under
		to = below if _under else mat
		for o: MeshInstance3D in _have.values() + _free: o.material_override = to
	for k: String in ["top", "mid", "hor", "cloud"]: to.set_shader_parameter(k, M[k])
	to.set_shader_parameter("glow", Vector4(M.glow.x, M.glow.y, M.glow.z, M.glow_))
	to.set_shader_parameter("clouds", M.clouds)
	var T := Terrain.it
	if not T.changed: return
	if T.fresh and not jump:      # in the frame after the ground, so that not both fall into one; until then the old squares lie there
		T.fresh = false
		return
	T.changed = false
	for k: Vector3 in _have.keys():
		if T.has_square(k): continue
		_have[k].visible = false
		_free.append(_have[k])
		_have.erase(k)
	for k: Vector3 in T.squares():
		if _have.has(k) or not in_square(k.x, k.y, k.z): continue
		var o: MeshInstance3D
		if _free.size(): o = _free.pop_back()
		else:
			o = MeshInstance3D.new()
			o.mesh = T.square()
			o.material_override = to
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(o)
		T.put(o, k)
		var b := o.custom_aabb
		b.end.y = maxf(b.end.y, _top(k))      # the ground's own box ends at the ground: seen from below the water over it was left out
		o.custom_aabb = b
		o.visible = true
		_have[k] = o

## How high the water stands in a square, with room for the swell.
static func _top(k: Vector3) -> float:
	var y := 1.0
	for j in 5: for i in 5: y = maxf(y, Land.water(k.x + k.z * i / 4.0, k.y + k.z * j / 4.0) + 1.0)
	return y
