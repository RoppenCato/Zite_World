extends Bot
## Pictures for the bag out of the shapes themselves (game/shapes/*.res), clear behind, 512 a side. tools/ui/shape_icons.py runs this and lays the line round them.
##     sh tools/play.sh icons C:/folder shapes=shield,sword clock=12

const LAYER := 1 << 18

func play() -> void:
	var v := SubViewport.new()
	v.size = Vector2i(512, 512)
	v.transparent_bg = true
	v.msaa_3d = Viewport.MSAA_8X
	v.world_3d = get_viewport().find_world_3d()
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(v)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.cull_mask = LAYER
	cam.compositor = Compositor.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	cam.environment = e
	v.add_child(cam)
	var all := str(Main.args.get("shapes", ",".join(DirAccess.get_files_at("res://shapes")))).split(",")
	hero().visible = false
	for n in all:
		n = n.trim_suffix(".remap").trim_suffix(".res")
		var m := MeshInstance3D.new()
		m.mesh = Data.mesh(n)
		if m.mesh == null: continue
		m.material_override = Data.held()
		m.layers = LAYER
		main.add_child(m)
		var box := m.mesh.get_aabb()
		# its thinnest side towards the eye, its longest across the picture
		var s := box.size
		var thin := s.min_axis_index()
		var long := s.max_axis_index()
		var axes := [Vector3.RIGHT, Vector3.UP, Vector3.BACK]
		var z: Vector3 = axes[thin]
		var y: Vector3 = axes[long]
		var x := y.cross(z)
		var B := Basis(x, y, z).inverse()      # its longest up, its thinnest at the eye
		if str(Main.args.get("flip", "")).split(",").has(n): B = Basis(Vector3.UP, PI) * B
		if s[long] > s[3 - thin - long] * 1.5: B = Basis(Vector3.BACK, deg_to_rad(-45.0)) * B
		var sunward := Sky3.it.sun.global_basis.z if Sky3.it.sun else Vector3(0, 0, 1)
		var yaw := atan2(sunward.x, sunward.z) + 0.75
		var at := Vector3(hero().at.x, hero().at.y + 30.0, hero().at.z)
		var turn := Basis(Vector3.UP, yaw)
		m.global_transform = Transform3D(turn * B, at - turn * B * box.get_center())
		var r := (Transform3D(B, Vector3.ZERO) * box).size
		cam.size = maxf(r.x, r.y) * 1.12
		cam.global_transform = Transform3D(turn, at + turn * Vector3(0, 0, 5.0))
		cam.near = 0.1
		cam.far = 12.0
		for i in 4: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		v.get_texture().get_image().save_png(out.path_join(n + ".png"))
		say("%s: %.2f by %.2f by %.2f m" % [n, s.x, s.y, s.z])
		m.queue_free()
