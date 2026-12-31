extends Bot
## The effects, each by itself on a plain stage, in the evening and by day, six moments of its life in a row: sheets of pictures to look at.
##   sh tools/play.sh fx C:/folder only=m_fireball_hit,m_meteor_       names, or how they begin        rows=3 (effects a sheet)  shots=6  day=0 (evening alone)  far=9 (metres from the hero)  lv=60  secs=0.5 (only so much of its life)  crit=1  near=0 (from where he sees it in the game; else closer)
##   sh tools/play.sh fx C:/folder cost=1                              what sixty at once cost: W=3440 H=1440 before it (cost=near: all of them close to the eye)
##   sh tools/play.sh fx C:/folder only=loot_glow@rarity=4&scale=2     with more said to it
## ARGS W=640 H=360 most=600
const Y := 400.0

class Dummy extends Unit:
	func spot(w: String) -> Vector3:
		var b := Basis(Vector3.UP, yaw)
		match w:
			"hand_r": return at + b * Vector3(-0.32, 1.22, 0.42)
			"hand_l": return at + b * Vector3(0.32, 1.22, 0.42)
			"weapon": return at + b * (Vector3(-0.32, 1.22, 0.42) + Vector3(-0.15, 0.95, 0.35).normalized() * 1.15)
			"mouth": return at + b * Vector3(0, tall * 0.9, 0.25)
		return chest()

var cam: Camera3D
var with_ := ""      # what else this one is told
var stage: Node3D
var a := Dummy.new()
var b := Dummy.new()

func play() -> void:
	_stage()
	if Main.args.has("cost"):
		await _cost()
		return
	var want_: Array = str(Main.args.get("only", "")).split(",", false)
	var ids: Array = Fx.ids().filter(func(i: String) -> bool: return want_.is_empty() or want_.any(func(q: String) -> bool: return i == q or q.ends_with("_") and i.begins_with(q)))
	for q: String in want_: if not q.ends_with("_") and not q in ids: ids.append(q)
	var rows := int(Main.args.get("rows", "3"))
	var hours := [20.7] if Main.args.get("day") == "0" else [20.7, 12.0]
	for i in range(0, ids.size(), rows):
		var some: Array = ids.slice(i, i + rows)
		var strips: Array[Image] = []
		for id: String in some:
			for h: float in hours: strips.append(await _strip(id, h))
		var w := strips[0].get_width()
		var hh := strips[0].get_height()
		var sheet := Image.create_empty(w, hh * strips.size(), false, strips[0].get_format())
		for j in strips.size(): sheet.blit_rect(strips[j], Rect2i(0, 0, w, hh), Vector2i(0, j * hh))
		sheet.save_jpg(out.path_join("fx_%s.jpg" % (some[0] as String).validate_filename().replace("&", "_")), 0.90)
		say("fx_%s.jpg: %s" % [some[0], ", ".join(some)])

func _stage() -> void:
	Fx.stage(Y)
	Ui.it.hud.unseen = true
	stage = Node3D.new()
	main.add_child(stage)
	var p := PlaneMesh.new()
	p.size = Vector2(160, 160)
	p.subdivide_width = 8
	p.subdivide_depth = 8
	var floor_ := _thing(p, Color(str(Main.args.get("floor", "5f7f48"))))
	floor_.position.y = Y
	stage.add_child(floor_)
	for q: Array in [[a, "7a80a0"], [b, "a08078"]]:
		var n := Node3D.new()
		var s := CapsuleMesh.new()
		s.radius = 0.27
		s.height = 1.5
		var c := _thing(s, Color(q[1]))
		c.position = Vector3(0, 0.75, 0)
		n.add_child(c)
		var h := SphereMesh.new()
		h.radius = 0.17
		h.height = 0.36
		c = _thing(h, Color("d8b090"))
		c.position = Vector3(0, 1.64, 0)
		n.add_child(c)
		stage.add_child(n)
		q[0].node = n
		q[0].tall = 1.8
		q[0].r = 0.45
	cam = Camera3D.new()
	cam.near = 0.1
	cam.far = 3000.0
	stage.add_child(cam)

## A plain shape in the game's own light (its colour stands in the corners).
func _thing(m: PrimitiveMesh, c: Color) -> MeshInstance3D:
	var arr := m.get_mesh_arrays()
	var col := PackedColorArray()
	col.resize((arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).size())
	col.fill(c.srgb_to_linear())
	arr[Mesh.ARRAY_COLOR] = col
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var q := MeshInstance3D.new()
	q.mesh = am
	q.material_override = Look.mat("thing")
	return q

func _place(far: float, near := true) -> void:
	a.at = Vector3(0, Y, 0)
	a.yaw = PI
	b.at = Vector3(0.6, Y, -far)
	b.yaw = 0.0
	a.node.position = a.at
	b.node.position = b.at
	if near:
		cam.fov = float(Main.args.get("lens", "40"))
		cam.position = Vector3(2.4, Y + 2.9, 3.4)
		cam.look_at(Vector3(0.3, Y + 0.7, -far * 0.5))
	else:      # as he sees it in the game
		cam.fov = float(Main.args.get("lens", "54"))
		cam.position = Vector3(0.9, Y + 3.3, 7.4)
		cam.look_at(Vector3(0.2, Y + 1.1, -far * (0.55 if cam.fov > 45.0 else 0.95)))
	cam.make_current()

## What each kind of name is given.
func _begin(id: String) -> Array:
	var lv := {"level": float(Main.args.get("lv", "30"))}
	var kind := id.get_slice("_", id.get_slice_count("_") - 1)
	var secs := 1.4
	var o := {}
	var stops := 0.0
	var who: Unit = b
	if id.begins_with("m_") or id.begins_with("w_") or id.begins_with("static_") or id.begins_with("elem_") or id.begins_with("level") or id == "swing": who = a
	match kind:
		"cast", "loop":
			o = {"unit": who, "t": 1.5}
			stops = 1.6
			secs = 2.0
		"fly":
			o = {"from": who.spot("weapon") if who == a else who.chest(), "to": b if who == a else a, "t": 0.7}
			secs = 1.1
		"beam", "jump":
			o = {"from": who.spot("weapon") if who == a else who.chest(), "to": b if who == a else a}
			stops = 1.2
			secs = 1.4
		"aura", "coat":
			o = {"unit": b if id in ["m_fireball_aura", "m_cinderbrand_aura", "m_frostbolt_aura", "m_frost_ring_aura", "m_hush_aura"] or Data.table("fx").rows.get(id, {}).get("on_foe", false) else who}
			if id == "m_static_aura": o.charges = 5
			stops = 2.0
			secs = 2.6
		"area", "lie":
			o = {"at": Vector3(0, Y, -6), "t": 3.5}
			secs = 4.4
		_:
			o = {"at": b.chest(), "unit": null}
			o.erase("unit")
	var at := _show(id)      # how it wants to be shown, when that differs
	for k: String in at:
		match k:
			"secs": secs = at.secs
			"stops": stops = at.stops
			"at": o.at = {"foe": b.at, "chest": b.chest(), "me": a.at, "mid": Vector3(0, Y, -6)}.get(at.at, b.at)
			"unit":
				o.unit = a if at.unit == "me" else b
				o.erase("at")
			"to": o.to = b if at.to == "foe" else a
			"from": o.from = a.spot("weapon") if at.from == "me" else b.spot("mouth")
			"near", "far", "runs", "sweeps": pass
			"from_up": o.from = b.at + Vector3(3.0, float(at.from_up), 2.0)
			"across":      # from one side of the picture to the other
				o.from = Vector3(-float(at.across) * 0.5, Y + 1.4, b.at.z)
				o.to = Vector3(float(at.across) * 0.5, Y + 1.4, b.at.z)
			"tint", "colour": o[k] = Color(str(at[k]))
			_: o[k] = at[k]
	if Main.args.has("secs"): secs = float(Main.args.secs)
	if Main.args.has("crit"): o.crit = true
	for q: String in with_.split("&", false): o[q.get_slice("=", 0)] = float(q.get_slice("=", 1)) if q.get_slice("=", 1).is_valid_float() else q.get_slice("=", 1)
	return [o.merged(lv), secs, stops]

func _strip(id: String, hour: float) -> Image:
	with_ = id.get_slice("@", 1) if id.contains("@") else ""
	id = id.get_slice("@", 0)
	World.at_hour(hour)
	Fx.it.clear()
	var show_ := _show(id)
	_place(float(Main.args.get("far", show_.get("far", 7.0))), int(float(str(Main.args.get("near", show_.get("near", 1))))) == 1)
	var g := _begin(id)
	var o: Dictionary = g[0]
	var shots := int(Main.args.get("shots", "6"))
	var frames := roundi(float(g[1]) / F)
	var at: Array[int] = []
	for i in shots: at.append(roundi(lerpf(2.0, frames - 1.0, pow(i / maxf(1.0, shots - 1.0), 1.35))))
	real = true
	await _go(2)
	var h: Fx.Handle
	if id.begins_with("mark_"): h = Fx.mark(id.trim_prefix("mark_"), o)
	else: h = Fx.play(id, o)
	var pics: Array[Image] = []
	for f in frames + 1:
		if show_.has("runs"):      # it runs by, from the left to the right
			var w2 := (f * F - secs_of(g) * 0.45) * float(show_.runs)
			var p := Vector3(w2, Y, b.at.z)
			if o.has("unit"):
				b.at = p
				b.yaw = PI / 2.0
				b.node.position = p
			else: h.move(p)
		if show_.has("sweeps"): h.reach(b.spot("mouth"), Vector3(lerpf(-7.0, 7.0, f / float(frames)), Y + 0.6, 2.0))
		if g[2] > 0.0 and f == roundi(g[2] / F): h.stop()
		var see := f in at
		var blind := DisplayServer.get_name() == "headless"      # without a screen nothing is ever drawn: it only plays them, and says what is wrong
		if see and not blind:
			await RenderingServer.frame_post_draw
		await _go(1)
		if see and not blind:
			await RenderingServer.frame_post_draw
		if see: pics.append(Image.create_empty(16, 9, false, Image.FORMAT_RGB8) if blind else get_viewport().get_texture().get_image())
	h.stop()
	real = false
	var w := int(Main.args.get("cell", "400"))
	var s := Image.create_empty(w * pics.size(), w * 9 / 16, false, pics[0].get_format())
	for i in pics.size():
		pics[i].resize(w, w * 9 / 16, Image.INTERPOLATE_LANCZOS)
		s.blit_rect(pics[i], Rect2i(0, 0, w, w * 9 / 16), Vector2i(i * w, 0))
	return s

func secs_of(g: Array) -> float: return g[1]
## How a name is shown: as the shape it is drawn as ("@slam"), with what it says itself.
func _show(id: String) -> Dictionary:
	var S: Dictionary = Data.table("fx").get("show", {})
	var row: Dictionary = Data.table("fx").rows.get(id, {})
	var d: Dictionary = S.get("@" + str(row.get("do", id)), {}).merged(S.get(row.get("like", ""), {}), true)
	return d.merged(S.get(id, {}), true)

func _go(n: int) -> void:
	for i in n:
		await step(1)
		if cam: cam.make_current()

## Sixty at once, all kinds, drawn without waiting: how long a picture takes with them and without.
func _cost() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	World.at_hour(20.7)
	real = true
	_place(16.0, false)
	var close: bool = str(Main.args.cost) == "near"      # all of them 5 to 11 m before the eye, those on a foe 3 m before the hero
	if close: _place(3.0, false)
	cam.make_current()      # without it nothing of them stands in the picture, and they cost nothing
	for f in 30: await get_tree().process_frame
	var ids: Array = Fx.ids().filter(func(i: String) -> bool: return i.ends_with("_hit") or i.ends_with("_aura") or i.ends_with("_fly"))
	for pass_ in 5:
		var many: int = [0, 60, 0, 60, 0][pass_]
		var calls := 0
		var most := 0.0
		Fx.it.clear()
		var card := 0.0
		var own := 0.0
		var n := 0
		var parts := 0
		for f in 240:
			var i := f
			while Fx.it.ones.size() < many:
				var id: String = ids[(i * 7) % ids.size()]
				i += 1
				var p := Vector3(sin(i * 2.4) * 4.0, Y, 2.0 - fposmod(i * 3.7, 6.0)) if close else Vector3(sin(i * 2.4) * 9.0, Y, -4.0 - fposmod(i * 3.7, 18.0))
				Fx.play(id, {"at": p + Vector3(0, 1, 0), "from": a.chest(), "to": p + Vector3(0, 1, 0), "unit": b} if not id.ends_with("_hit") else {"at": p + Vector3(0, 1, 0), "from": a.chest(), "to": p})
			var t := Time.get_ticks_usec()
			Fx.it.tick(F)
			own += (Time.get_ticks_usec() - t) / 1000.0
			await get_tree().process_frame
			if f > 40:
				var one := RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
				card += one
				most = maxf(most, one)
				calls += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
				n += 1
				parts += Fx.it.tell().parts
		get_viewport().get_texture().get_image().save_jpg(out.path_join("cost_%d.jpg" % pass_), 0.9)      # the proof that they were in sight
		say("%d effects, %d parts: the card %.2f ms a picture, %.2f at most, our own code %.2f ms, %d calls" % [many, parts / n, card / n, most, own / 240.0, calls / n])
