class_name Crown
## The map of shade, for every shader (w_crown in shaders/land.gdshaderinc): how much of the sky's light is left under trees and bushes, at the foot of rocks and along the walls of houses; and where blossom trees stand, for the petals under them.
## Painted once by the card from straight above, a metre a point, when all of it stands (the first step of the world after the places are laid out).

static var _of := -1            ## World.built it was made for

static func plain() -> void:
	var im := Image.create(4, 4, false, Image.FORMAT_RGBA8)
	im.fill(Color.WHITE)
	Shade.put("w_crown", ImageTexture.create_from_image(im))

static func tick(home: Node3D) -> void:
	if _of == World.built: return
	_of = World.built
	if DisplayServer.get_name() != "headless": _bake(home)

static func _bake(home: Node3D) -> void:
	var t0 := Time.get_ticks_msec()
	var v := SubViewport.new()
	v.own_world_3d = true
	v.size = Vector2i.ONE * [1536, 3072, 3072][World.level()]
	v.positional_shadow_atlas_size = 0
	v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = Land.x1 - Land.x0
	cam.far = 4000.0
	cam.transform = Transform3D(Basis(Vector3.RIGHT, Vector3.FORWARD, Vector3.UP), Vector3((Land.x0 + Land.x1) * 0.5, 2000.0, (Land.x0 + Land.x1) * 0.5))
	cam.environment = Environment.new()
	cam.environment.background_mode = Environment.BG_COLOR
	cam.environment.background_color = Color.WHITE
	cam.environment.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	v.add_child(cam)
	var m := Shade.file("res://shaders/crown_bake.gdshader")
	for k in Plants.kinds:
		if k.tall < 0.5: continue
		var tree := k.tall > 4.0 and k.solid < 2.0
		var buf := PackedFloat32Array()
		for b: String in k.first: buf.append_array(k.first[b])
		if buf.is_empty(): continue
		_lay(v, m, buf, k.wide, Vector4(0.55 if tree else 0.45, 0.0, 1.05 if tree else 1.45, 0.0))
		if k.id.contains("blossom_"): _lay(v, m, buf, k.wide, Vector4(0.0, 0.95, 1.9, 0.0))
	var seen := {}
	var boxes := PackedFloat32Array()
	for key: Variant in Solid.cells:
		for o: Solid.One in Solid.cells[key]:
			if not o.box or seen.has(o) or o.y1 - o.y0 < 0.7: continue
			seen[o] = true
			if o.y0 > Land.height(o.x, o.z) + 2.0: continue
			var hx := o.hx + 1.8
			var hz := o.hz + 1.8
			boxes.append_array([o.c * hx, 0, o.s * hz, o.x, 0, 1, 0, 0, -o.s * hx, 0, o.c * hz, o.z, 0, 0, 0, 0])
	if boxes.size(): _lay(v, m, boxes, 1.0, Vector4(0.62, 0.0, 1.0, 1.0))
	home.add_child(v)
	cam.current = true
	v.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	if not is_instance_valid(v) or not v.is_inside_tree(): return
	var im := v.get_texture().get_image()
	v.queue_free()
	im.convert(Image.FORMAT_RGBA8)
	im.srgb_to_linear()
	im.generate_mipmaps()
	if Main.args.has("pictures"): im.save_png(str(Main.args.pictures) + "/crown.png")
	Shade.put("w_crown", ImageTexture.create_from_image(im))
	if World.args.has("quiet"): print("the map of shade after %d ms, %d boxes" % [Time.get_ticks_msec() - t0, boxes.size() / 16])

static func _lay(v: SubViewport, m: Material, buf: PackedFloat32Array, wide: float, what: Vector4) -> void:
	var q := PlaneMesh.new()
	q.size = Vector2.ONE * 2.0 * wide
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = q
	mm.instance_count = buf.size() / 16
	mm.buffer = buf
	var o := MultiMeshInstance3D.new()
	o.multimesh = mm
	o.material_override = m
	o.custom_aabb = AABB(Vector3.ONE * -3000.0, Vector3.ONE * 6000.0)
	o.set_instance_shader_parameter("what", what)
	v.add_child(o)
