class_name Taken
## A model of library/models laid in world/shapes as it is (oak.glb, table.glb): its shapes (name.0 near, name.1 further off, name.far a speck) are taken out of it the first time it is asked for, the colour of its
## corners turned into what the shaders read. Nothing need be written about it: what it is made of, how far it is seen and what is solid are guessed from the shape; a line in world/shapes.json with the same name says otherwise.

static var _got := {}

## name -> {"0": mesh, "1": mesh, "far": mesh}
static func shapes(n: String) -> Dictionary:
	if _got.has(n): return _got[n]
	var o := {}
	var at: Node = (load("res://world/shapes/%s.glb" % n) as PackedScene).instantiate()
	for m: MeshInstance3D in at.find_children("*", "MeshInstance3D", true, false) + ([at] if at is MeshInstance3D else []):
		var end := str(m.name).get_slice("_", str(m.name).get_slice_count("_") - 1)
		if not end in ["0", "1", "far"]: end = "0"
		if not o.has(end): o[end] = _kept(m, n + "." + end)
	at.free()
	if not o.has("0") and o.size(): o["0"] = o.values()[0]
	_got[n] = o
	return o

static func mesh(n: String, lod: String) -> ArrayMesh:
	var o := shapes(n)
	return o.get(lod, o.get("1" if lod == "far" else "0", o.get("0")))

static func info(n: String, said: Dictionary) -> Dictionary:
	var o := shapes(n)
	if o.is_empty(): return {}
	var m: ArrayMesh = o["0"]
	var b := m.get_aabb()
	var top := b.end.y
	var sways: bool = m.get_meta("sways")
	var stone := false
	for w: String in ["rock", "stone", "boulder", "cliff", "stalag"]: if n.contains(w): stone = true
	var i := {"lods": 2 if o.has("1") else 1, "box": [b.position.x, b.position.y, b.position.z, b.end.x, b.end.y, b.end.z], "top": top, "full": 28.0, "end": clampf(b.size.length() * 60.0, 60.0, 500.0)}
	if o.has("far"): i.merge({"mat": "fir" if m.get_meta("cut") else "tree", "far": n, "end": 156, "melt_end": 16, "full": 30, "r": 0.03 * top, "shade": minf(b.size.x, b.size.z) * 0.4, "leaves": 0.8, "foot": 1.2}, true)
	elif sways: i.merge({"mat": "plant", "leafy": 1, "full": 22, "end": 95, "cast": top > 0.6}, true)
	elif stone: i.merge({"mat": "rock", "foot_z": 1, "dome": 1, "r": minf(b.size.x, b.size.z) * 0.45}, true)
	else:
		i.mat = "thing"
		if top > 0.45: i.solid = [[b.position.x, b.position.z, b.end.x, b.end.z]]
	if b.size.length() > 4.0 and not sways: i.big = 1
	i.merge(said, true)
	return i

## Turning an oak takes a fifth of a second, so it is done once on each computer and laid by; another model under the same name is another number.
static func _kept(m: MeshInstance3D, name_: String) -> ArrayMesh:
	var h := 0
	for s in m.mesh.get_surface_count():
		var a := m.mesh.surface_get_arrays(s)
		h = hash([h, hash(a[Mesh.ARRAY_VERTEX]), hash(a[Mesh.ARRAY_COLOR]), hash(a[Mesh.ARRAY_INDEX]), m.transform])
	var f := "user://shapes/%s.%x.res" % [name_, h]
	if ResourceLoader.exists(f):
		var got := load(f)
		if got is ArrayMesh and got.has_meta("sways"): return got
	var o := _turned(m)
	DirAccess.make_dir_recursive_absolute("user://shapes")
	ResourceSaver.save(o, f)
	return o

static func _turned(m: MeshInstance3D) -> ArrayMesh:
	var p := PackedVector3Array()
	var no := PackedVector3Array()
	var c := PackedByteArray()
	var needle := PackedFloat32Array()
	var ix := PackedInt32Array()
	var least := 255
	var cut := false
	var T := m.transform
	for s in m.mesh.get_surface_count():
		var a := m.mesh.surface_get_arrays(s)
		var from := p.size()
		var V: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var N: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var C: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] else PackedColorArray()
		var U: PackedVector2Array = a[Mesh.ARRAY_TEX_UV] if a[Mesh.ARRAY_TEX_UV] else PackedVector2Array()
		cut = cut or U.size() > 0
		for i in V.size():
			p.append(T * V[i])
			no.append((T.basis * N[i]).normalized())
			var q := (C[i] if C.size() else Color(0.5, 0.5, 0.5)).linear_to_srgb()
			var sway := clampi(roundi((U[i].x if U.size() else q.a) * 255.0), 0, 255)
			c.append_array([roundi(clampf(q.r, 0, 1) * 255), roundi(clampf(q.g, 0, 1) * 255), roundi(clampf(q.b, 0, 1) * 255), sway])
			least = mini(least, sway)
			needle.append_array([U[i].x, U[i].y, 0.0, 0.0] if U.size() else [0.0, 0.0, 0.0, 0.0])
		for i: int in a[Mesh.ARRAY_INDEX]: ix.append(from + i)
	if least == 255:      # nothing in it says that it moves: it does not
		for i in range(3, c.size(), 4): c[i] = 0
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = p
	a[Mesh.ARRAY_NORMAL] = no
	a[Mesh.ARRAY_CUSTOM0] = c
	var how := Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	if cut:
		a[Mesh.ARRAY_CUSTOM1] = needle
		how |= Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT
	a[Mesh.ARRAY_INDEX] = ix
	var o := ArrayMesh.new()
	o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, how)
	o.set_meta("sways", least < 255)
	o.set_meta("cut", cut)
	return o
