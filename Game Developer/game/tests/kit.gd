extends Bot
## Pictures of the places' models (the stand-ins, or Percy, AD's where they are there), one each under the game's own light.      sh tools/play.sh kit C:/folder        ids=aurenhal,millbrook  hour=10  w=480        then: python tools/places/sheet.py C:/folder C:/sheet.png
func play() -> void:
	Save.began = true
	Ui.it.hud.unseen = true
	World.at_hour(float(Main.args.get("hour", "10")))
	var kit: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/places/kit.json"))
	var words := str(Main.args.get("ids", "")).split(",")
	var o := hero().at + Vector3(0, 150, 0)
	var plate := MeshInstance3D.new()
	plate.mesh = BoxMesh.new()
	plate.mesh.size = Vector3(1, 0.1, 1)
	var pm := StandardMaterial3D.new()
	pm.albedo_color = Color("8fb06a")
	plate.material_override = pm
	main.add_child(plate)
	var cam := Camera3D.new()
	cam.fov = 38
	cam.far = 3000
	main.add_child(cam)
	real = true
	for id: String in kit:
		var on := false
		for w in words: if w == "" or w in id: on = true
		if not on: continue
		var n := model(id)
		main.add_child(n)
		n.position = o
		var b: Array = kit[id].box
		var lo := Vector3(b[0][0], maxf(b[0][1], -1.5 if not "floating" in id else -99.0), b[0][2])
		var hi := Vector3(b[1][0], b[1][1], b[1][2])
		var mid := o + (lo + hi) * 0.5
		var r := (hi - lo).length() * 0.5
		plate.position = o - Vector3(0, 0.06, 0)
		plate.scale = Vector3(maxf(hi.x - lo.x, 1.0) * 1.6, 1, maxf(hi.z - lo.z, 1.0) * 1.6)
		plate.visible = not ("floating" in id or "ring" in id or "orrery" in id)
		cam.position = mid + Vector3(0.55, 0.33, 1.0).normalized() * r / sin(deg_to_rad(19)) * 0.98
		cam.look_at(mid)
		cam.make_current()
		for i in 2: await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.save_png("%s/%s.png" % [out, id.replace("/", "~")])
		n.free()
	want(true, "they are drawn")

static func model(id: String) -> Node3D:
	if Models.has(id): return Models.make(id)
	var n: Node3D = load("res://world/places/standin/%s.glb" % id).instantiate()
	Look.lay(n, "thing")
	return n
