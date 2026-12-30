class_name Look
extends RefCounted
## What things are drawn with: one light for everything, so that a hero, a tree and a wall belong to the same picture. Owner: Keith. The light itself: shaders/light.gdshaderinc.
##   Look.mat("thing")     walls, rocks, props, weapons       colours in the corners (COLOR, linear); its alpha is how much it does NOT glow: 1 plain, 0 shines by itself in its own colour
##   Look.mat("built")     as "thing", for houses, walls and what stands for good: drawn from both sides, pale stone keeps its drawing in the noon sun
##   Look.mat("figure")    whoever moves: as "thing", with a rim of light, `flash` (0..1, pale), `fade` (0..1, dissolves into light), `tint`, `rim` (colour, its alpha how strong), as instance uniforms:
##                         mesh.set_instance_shader_parameter("fade", 0.4)
##   Look.mat("plant")     leaves, grass, flowers: bends in the wind and for feet; two sided. UV.x how much the wind takes a corner, UV.y a number of its own for each clump of leaves
##   Look.mat("crystal")   what glows from within: as "thing", with light running in its depth
##   Look.lay(node, kind)  puts it on every mesh under a node
const FILES := {"thing": "thing", "built": "built", "figure": "being", "plant": "plant", "crystal": "crystal"}
static var _mats := {}
static func mat(kind: String) -> Material:
	if not _mats.has(kind):
		if not FILES.has(kind): push_warning("Look.mat: there is no '%s'; it is drawn as a thing" % kind)
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/%s.gdshader" % FILES.get(kind, "thing"))
		_mats[kind] = m
	return _mats[kind]
static func lay(n: Node, kind: String) -> void:
	if n is MeshInstance3D: n.material_override = mat(kind)
	for c in n.get_children(): lay(c, kind)
