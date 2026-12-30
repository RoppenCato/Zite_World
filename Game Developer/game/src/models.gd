class_name Models
extends RefCounted
## Every model by its name, and a stand-in for one that is not made yet: `Models.make("mobs/green_slime")` is game/models/mobs/green_slime.glb with the world's light on it. Owner: Roland, GD.
## Whoever wants a mesh alone (thousands of trees): Models.mesh("nature/sunblossom/oak_a").
## **So that nothing hitches** when the first of a kind steps into the picture: Models.ahead("mobs/yeti") some seconds before has it read beside the game; Models.ready("mobs/yeti") says when it is there
## (true too for one that is not made yet). Who can wait asks ready() and comes a little later; who cannot just calls make().

static var _scenes := {}
static var _meshes := {}
static var _coming := {}             ## being read beside the game
static var missing := {}             ## asked for and not there: for the list of what the Art Director still owes

static func has(id: String) -> bool: return ResourceLoader.exists("res://models/%s.glb" % id)

static func make(id: String, kind := "thing") -> Node3D:
	if not has(id): return _stand_in(id)
	if not _scenes.has(id): _scenes[id] = ResourceLoader.load_threaded_get(_path(id)) if _coming.erase(id) else load(_path(id))
	var n: Node3D = _scenes[id].instantiate()
	Look.lay(n, kind)
	return n

static func _path(id: String) -> String: return "res://models/%s.glb" % id

static func ahead(id: String) -> void:
	if _scenes.has(id) or _coming.has(id) or not has(id): return
	if ResourceLoader.load_threaded_request(_path(id)) == OK: _coming[id] = true

static func ready(id: String) -> bool:
	if _scenes.has(id) or not has(id): return true
	if not _coming.has(id):
		ahead(id)
		return false
	return ResourceLoader.load_threaded_get_status(_path(id)) != ResourceLoader.THREAD_LOAD_IN_PROGRESS

static func mesh(id: String) -> Mesh:
	if not _meshes.has(id):
		var n := make(id)
		var m: Mesh = null
		for q: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			m = q.mesh
			break
		n.free()
		_meshes[id] = m
	return _meshes[id]

static func _stand_in(id: String) -> Node3D:
	missing[id] = int(missing.get(id, 0)) + 1
	var n := Node3D.new()
	var m := MeshInstance3D.new()
	m.name = "StandIn"
	var b: PrimitiveMesh = CapsuleMesh.new() if id.begins_with("mobs/") or id.begins_with("bosses/") or id.begins_with("folk/") else BoxMesh.new()
	if b is CapsuleMesh:
		b.radius = 0.4
		b.height = 1.7
	m.mesh = b
	m.position.y = 0.85 if b is CapsuleMesh else 0.5
	var c := StandardMaterial3D.new()
	c.albedo_color = Color.from_hsv(absf(hash(id) % 1000) / 1000.0, 0.45, 0.85)
	b.material = c
	n.add_child(m)
	return n
