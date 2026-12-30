class_name Landmarks
extends Node3D
## What is seen from everywhere: the Zite over Aurenhal, its rings and shards turning slowly, and the Isles of Evernight in the north. Real models by name (land/zite, land/isle_a ...), else StandIn's.
## In the haze they keep more of themselves than the hills do, so that one can go by them.

const ZITE := [0.0, 0.0, 62.0, 1.35]         ## x, z, how high its lower tip hangs over the ground, how large
const ISLES := [       # name, x, z, how high over the ground, how large, turned
	["isle_castle", 60, -1230, 215, 1.55, 0.4], ["isle_a", -270, -1110, 150, 1.0, 1.0], ["isle_b", 330, -1090, 185, 0.95, 2.2], ["isle_c", -430, -1330, 245, 1.25, 3.4], ["isle_d", 480, -1320, 230, 1.15, 5.0],
	["isle_e", 150, -930, 270, 0.6, 0.2], ["isle_b", -110, -1450, 320, 0.9, 4.1], ["isle_e", -330, -900, 300, 0.45, 2.6], ["isle_a", 250, -1480, 350, 0.8, 5.6]]
const TURN := {"ring_a": 0.045, "ring_b": -0.032, "shards": 0.018}

var _turns := []
var _isles := []
var _zite: Node3D
var _lamp: OmniLight3D
var _crystal: ShaderMaterial

func start() -> void:
	_crystal = Shade.file("res://shaders/crystal.gdshader")
	_crystal.set_shader_parameter("hazy", 0.42)
	_crystal.set_shader_parameter("deep", 26.0)
	_crystal.set_shader_parameter("glow", 1.15)
	_crystal.set_shader_parameter("most", 9.0)      # the Zite may shine as bright as it likes: it is far off
	_zite = _put("land/zite", _crystal)
	_zite.position = Vector3(ZITE[0], Land.height(ZITE[0], ZITE[1]) + ZITE[2], ZITE[1])
	_zite.scale = Vector3.ONE * ZITE[3]
	for o: Node in _zite.find_children("*", "Node3D", true, false):
		for k: String in TURN: if String(o.name).begins_with(k): _turns.append([o, TURN[k] * 1.0])
	_lamp = OmniLight3D.new()
	_lamp.position = Vector3(0, 60, 0)
	_lamp.omni_range = 260.0
	_lamp.omni_attenuation = 0.8
	_lamp.light_color = Color("#8cd0ff")
	_lamp.shadow_enabled = false
	_zite.add_child(_lamp)
	var m := Shade.file("res://shaders/isle.gdshader")
	for q: Array in ISLES:
		var o := _put("land/" + q[0], m)
		o.position = Vector3(q[1], maxf(Land.height(q[1], q[2]), 0.0) + q[3], q[2])
		o.scale = Vector3.ONE * q[4]
		o.rotation.y = q[5]
		_isles.append([o, o.position.y, q[5]])

func _put(id: String, m: Material) -> Node3D:
	var o: Node3D = Models.make(id) if Models.has(id) else null
	if o == null:
		o = Node3D.new()
		var q := MeshInstance3D.new()
		q.mesh = StandIn.mesh(id)
		o.add_child(q)
	for q: MeshInstance3D in o.find_children("*", "MeshInstance3D", true, false):
		q.material_override = m
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(o)
	return o

func tick(dt: float) -> void:
	for q: Array in _turns: q[0].rotate_y(q[1] * dt)
	var t := Sky3.time
	_zite.position.y = Land.height(ZITE[0], ZITE[1]) + ZITE[2] + sin(t * 0.21) * 1.6
	for i in _isles.size(): _isles[i][0].position.y = _isles[i][1] + sin(t * 0.13 + i * 1.7) * 2.2
	var n: float = Sky3.now.night
	_lamp.light_energy = 2.2 * n
	_lamp.visible = n > 0.02
	_crystal.set_shader_parameter("glow", 1.0 + 0.7 * n)
