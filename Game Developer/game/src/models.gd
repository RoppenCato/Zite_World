class_name Models
extends RefCounted
## Every model by its name, and a stand-in for one that is not made yet: `Models.make("mobs/green_slime")` is game/models/mobs/green_slime.glb with the world's light on it. Owner: Roland, GD.
## Whoever wants a mesh alone (thousands of trees): Models.mesh("nature/sunblossom/oak_a").

static var _scenes := {}
static var _meshes := {}
static var missing := {}             ## asked for and not there: for the list of what the Art Director still owes

static func has(id: String) -> bool: return ResourceLoader.exists("res://models/%s.glb" % id)

static func make(id: String, kind := "thing") -> Node3D:
	if not has(id): return _stand_in(id)
	if not _scenes.has(id): _scenes[id] = load("res://models/%s.glb" % id)
	var n: Node3D = _scenes[id].instantiate()
	Look.lay(n, kind)
	return n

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
