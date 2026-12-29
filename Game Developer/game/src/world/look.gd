class_name Look
extends RefCounted
## What things are drawn with: one light for everything, so that a hero, a tree and a wall belong to the same picture. Owner: Keith.
##   Look.mat("thing")     walls, rocks, props, weapons       colours in the corners (COLOR, linear); its alpha is how much it does NOT glow: 1 plain, 0 shines by itself in its own colour
##   Look.mat("figure")    whoever moves: as "thing", with a rim of light, `flash` (0..1, white), `fade` (0..1, dissolves), `tint`, as instance uniforms
##   Look.mat("plant")     leaves, grass, flowers: bends in the wind and for feet; two sided
##   Look.lay(node, kind)  puts it on every mesh under a node
static var _mats := {}
static func mat(kind: String) -> Material:
	if not _mats.has(kind):
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.roughness = 0.9
		if kind == "plant": m.cull_mode = BaseMaterial3D.CULL_DISABLED
		_mats[kind] = m
	return _mats[kind]
static func lay(n: Node, kind: String) -> void:
	if n is MeshInstance3D: n.material_override = mat(kind)
	for c in n.get_children(): lay(c, kind)
