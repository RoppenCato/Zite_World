extends Bot
## Under the water: every land's deepest place, by day and by night: the light turns when the eye goes under and back when it comes up, a foe at 25 m is still seen, weed and shoals are there, and pictures: before one, upwards, and from above.
##     T=300 MOST=280 sh tools/play.sh deep C:/folder        zones=crownlands,stormcoast  pics=0      cost=1: the card's time under the water beside above it (W=3440 H=1440)

var cam: Camera3D

func play() -> void:
	Save.began = true
	Ui.it.hud.unseen = true
	World.set_weather("clear", true)
	cam = Camera3D.new()
	cam.fov = 62.0
	cam.far = View.cam.far
	cam.near = View.cam.near
	cam.environment = View.cam.environment
	cam.attributes = View.cam.attributes
	add_child(cam)
	var best := deepest()
	var only := str(Main.args.get("zones", ""))
	for z: String in best:
		if only != "" and not z in only.split(","): continue
		var q: Array = best[z]
		say("%s: deepest at %.0f, %.0f: %.1f m" % [z, q[1], q[2], q[0]])
		if q[0] > 2.6: await see(z, q[1], q[2], q[0])

func deepest() -> Dictionary:
	var o := {}
	for k: int in Land.wet:
		for i in 8:
			for j in 8:
				var x := Land.x0 + (k / 4096) * 64.0 + 4.0 + i * 8.0
				var z := Land.x0 + (k % 4096) * 64.0 + 4.0 + j * 8.0
				var w := Land.water(x, z)
				if w == -INF or maxf(absf(x), absf(z)) > 1505.0: continue
				var d := w - Land.height(x, z)
				var id := Land.zone_id(x, z)
				if not o.has(id) or d > o[id][0]: o[id] = [d, x, z]
	return o

func put(at: Vector3, to: Vector3) -> void:
	cam.look_at_from_position(at, to)

func see(z: String, x: float, zz: float, deep: float) -> void:
	await tp(x, zz)
	var w := World.water(x, zz)
	var way := Vector3(1, 0, 0)      # towards the shallows, where the bed is seen
	var least := 99.0
	for i in 12:
		var d := Vector3(sin(i * TAU / 12), 0, cos(i * TAU / 12))
		var q := World.water(x + d.x * 24.0, zz + d.z * 24.0) - World.height(x + d.x * 24.0, zz + d.z * 24.0)
		if q > 1.5 and q < least:
			least = q
			way = d
	var at := Vector3(x, w - minf(deep * 0.55, 5.0), zz)
	for h: float in [12.0, 23.0]:
		var n := "%s_%s" % [z, "day" if h < 20.0 else "night"]
		World.at_hour(h)
		cam.current = false
		View.cam.make_current()
		await secs(0.6)
		want(Deep.under < 0.01, "%s: above the water there is nothing of it" % n)
		var up: Vector3 = Sky3.now.M.up
		put(Vector3(x, w + 5.0, zz) - way * 4.0, Vector3(x, w - 1.0, zz) + way * 10.0)
		cam.make_current()
		await secs(0.4)
		await shot(n + "_above")
		put(at, at + way * 10.0 + Vector3(0, -1.2, 0))
		var long := 0.0
		for i in 20:
			var t := Time.get_ticks_usec()
			await step(1)
			await get_tree().process_frame
			long = maxf(long, (Time.get_ticks_usec() - t) / 1000.0)
		say("%s: the longest frame while he goes under: %.1f ms" % [n, long])
		await secs(1.2)
		want(Deep.under > 0.99, "%s: the eye is under it" % n)
		var fish := 0
		for c in Deep.it.get_children(): if c is MeshInstance3D and c.visible and c.mesh == Deep.it._school: fish += 1
		var veil := 1.0 - exp(-pow(25.0 * float(Sky3.now.M.fog_), 1.35))
		say("%s: the water takes %.0f%% of a foe at 25 m; %d shoals, %d clumps of weed; the world's own code %.2f ms" % [n, veil * 93.0, fish, Deep.it._weed.multimesh.visible_instance_count, World.cost])
		want(veil * 0.93 < 0.42, "%s hides nobody at 25 m" % n)
		await shot(n + "_a")
		put(at, at + way * 6.0 + Vector3(0, 5.0, 0))
		await secs(0.4)
		await shot(n + "_up")
		if Main.args.has("cost") and h < 20.0: await dear(at, way, w)
		View.cam.make_current()
		await secs(0.8)
		want(Deep.under < 0.01 and up.distance_to(Sky3.now.M.up) < 0.05, "%s: the hour's own light is back above" % n)

func shot(n: String) -> void:
	if out == "" or str(Main.args.get("pics", "1")) == "0": return
	for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(n + ".png"))

func dear(at: Vector3, way: Vector3, w: float) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var v := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(v, true)
	var got := {"above": [], "below": []}
	for turn in 6:
		for k: String in got:
			var from := Vector3(at.x, w + 2.0, at.z) if k == "above" else at
			put(from, from + way * 10.0 + Vector3(0, -1.2, 0))
			for i in 90:
				await step(1)
				await get_tree().process_frame
				if i > 30: got[k].append(RenderingServer.viewport_get_measured_render_time_gpu(v))
	for k: String in got: got[k].sort()
	var a: float = got.above[got.above.size() / 2]
	var b: float = got.below[got.below.size() / 2]
	say("  the card: %.2f ms above, %.2f ms below" % [a, b])
	want(b < a + 1.5, "below costs no more than above")
