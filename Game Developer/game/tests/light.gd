extends Bot
## The world's light on every kind of material, side by side: a ball and a box of each, the hero, a lamp in two colours. First: a lamp that is taken away goes out.      sh tools/play.sh light C:/folder        at=x,z  hours=9,17,22
func play() -> void:
	Save.began = true
	Ui.it.hud.unseen = true
	var a: PackedStringArray = str(Main.args.get("at", "0,0")).split(",")
	var o := Vector3(float(a[0]), 0, float(a[1]))
	if Main.args.has("at"): await tp(o.x, o.z)
	else: o = hero().at
	await _goes_out(o)
	var L: Array[Node3D] = []
	var i := 0
	for k: String in ["thing", "figure", "plant", "crystal"]:
		for j in 2:
			var m := MeshInstance3D.new()
			m.mesh = _painted(SphereMesh.new() if j == 0 else BoxMesh.new(), [Color("c9a27a"), Color("7a9a3a"), Color("5fae3a"), Color("9a5ff0")][i], k == "crystal")
			m.material_override = Look.mat(k)
			var x := (i - 1.5) * 1.5
			m.position = Vector3(o.x + x, World.height(o.x + x, o.z + 3.0 + j * 1.6) + 0.6, o.z + 3.0 + j * 1.6)
			main.add_child(m)
			L.append(m)
		i += 1
	for k in 2:
		var l := OmniLight3D.new()
		l.light_color = [Color("ff8a3a"), Color("5aa0ff")][k]
		l.light_energy = 2.0
		l.omni_range = 5.0
		l.position = Vector3(o.x + (k * 2 - 1) * 4.0, World.height(o.x, o.z) + 1.3, o.z + 3.5)
		main.add_child(l)
	main.view.yaw = 0.0
	hero().yaw = 0.6
	real = true
	for h: String in str(Main.args.get("hours", "10,18.5,23")).split(","):
		World.at_hour(float(h))
		await secs(0.5)
		await pic("light_" + h)
	want(true, "it is drawn")

func _goes_out(o: Vector3) -> void:
	World.at_hour(23.0)
	var at := Vector3(o.x + 1.5, World.height(o.x, o.z) + 2.0, o.z)
	var burns := func() -> bool: return Lamps.it._real.any(func(l: OmniLight3D) -> bool: return l.visible and l.position.distance_to(at) < 0.1)
	var n := Lamps.add(at, {"kind": "lamp", "always": true})
	want(await until(burns, 3.0), "a lamp beside him has a real light")
	Lamps.drop(n)
	want(await until(func() -> bool: return not burns.call(), 1.0), "and is out within a second when it is taken away")

func _painted(p: PrimitiveMesh, c: Color, shines: bool) -> ArrayMesh:
	var arr := p.get_mesh_arrays()
	var q := c.srgb_to_linear()
	var C := PackedColorArray()
	var UV := PackedVector2Array()
	for v: Vector3 in arr[Mesh.ARRAY_VERTEX]:
		C.append(Color(q.r, q.g, q.b, 0.5 if shines else 1.0))
		UV.append(Vector2(clampf(v.y, 0.0, 1.0), 0.5))
	arr[Mesh.ARRAY_COLOR] = C
	arr[Mesh.ARRAY_TEX_UV] = UV
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m
