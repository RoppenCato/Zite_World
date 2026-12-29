extends Bot
## Frame time in real time: at the start, at every zone or place, eight ways round, then running, then among eight foes. The slowest hundredth is what is felt as a hitch.
##     W=3440 H=1440 sh tools/play.sh frames C:/folder        kinds=meadow,snow  spots=start,far        Measure with the card free, and nothing else running

func play() -> void:
	Foes.peace = true
	Save.began = true
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var v := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(v, true)
	say("%s, %d by %d" % [RenderingServer.get_video_adapter_name(), get_window().size.x, get_window().size.y])
	for k: String in str(Main.args.get("kinds", World.kind)).split(","):
		if k != World.kind: World.go(k)
		var names: Array = Array(str(Main.args.spots).split(",")) if Main.args.has("spots") else ["start"] + World.spots("zone").map(func(q: Dictionary) -> String: return q.name).slice(0, 4)
		for n: String in names:
			var s := World.spot(n)
			await tp(s.x, s.z)
			await live(1.0)
			var all := []
			for i in 8:
				main.view.yaw = i * TAU / 8.0
				await live(0.15)
				all.append_array(await live(0.35))
			tell("%s, %s, standing" % [k, n], all)
		hold("forward")
		tell("%s, running" % k, await live(6.0))
		let("forward")
		Foes.peace = false
		for i in 8: Foes.add("swordsman", hero().at + Vector3(sin(i * 0.8), 0, cos(i * 0.8)) * 7.0)
		hero().stats.hp = 1.0
		tell("%s, eight swordsmen" % k, await live(5.0, true))
		Foes.clear()
		Foes.peace = true

## Real frames for so long: [whole, card, processor, ours] in ms.
func live(secs_: float, strikes := false) -> Array:
	var o := []
	var end := Time.get_ticks_usec() + int(secs_ * 1e6)
	var was := Time.get_ticks_usec()
	var v := get_viewport().get_viewport_rid()
	while Time.get_ticks_usec() < end:
		var now := Time.get_ticks_usec()
		var dt := minf((now - was) / 1e6, 0.1)
		was = now
		if strikes:
			hero().hp = hero().hp_max
			if randf() < 0.05: act("strike")
		Input.flush_buffered_events()
		main.hands.read(dt)
		main.step(dt)
		played += dt
		var ours := (Time.get_ticks_usec() - now) / 1000.0
		await get_tree().process_frame
		o.append([(Time.get_ticks_usec() - now) / 1000.0, RenderingServer.viewport_get_measured_render_time_gpu(v), RenderingServer.viewport_get_measured_render_time_cpu(v), ours])
	return o

func tell(what: String, all: Array) -> void:
	if all.is_empty(): return
	var m := [0.0, 0.0, 0.0, 0.0]
	for q: Array in all: for i in 4: m[i] += q[i] / all.size()
	var t := all.map(func(q: Array) -> float: return q[0])
	t.sort()
	say("%-34s %4.0f a second, slowest hundredth %5.1f ms; card %4.1f, its orders %4.1f, our own code %4.1f ms, drawn at %d%%" % [what, 1000.0 / m[0], t[int(t.size() * 0.99)], m[1], m[2], m[3], roundi(get_viewport().scaling_3d_scale * 100.0)])
