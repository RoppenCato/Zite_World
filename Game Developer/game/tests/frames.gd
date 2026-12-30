extends Bot
## Frame time in real time: in every zone, eight ways round, then running, then riding fast across the land (does it stutter when new land comes in?). The slowest hundredth is what is felt as a hitch.
##     W=3440 H=1440 T=300 sh tools/play.sh frames C:/folder        picture=low  spots=hearthglade,aurenhal  clock=18  run=0
## Measure with the card free and nothing else running. The budget (docs/contracts.md, 7): 12 ms for the card at 3440 by 1440 on high; strict=1 makes a fault of what goes over it.

const PLACES := ["start", "windmill_fields", "elder_grove", "moonpool", "dragonspine_view_4", "anvilrest", "aurenhal", "crownlands_view_2", "saffra", "goldsands_view_0", "stiltmere", "mistveil_view_5", "mirror_lake", "emberhall", "gullsrest", "stormcoast_view_1", "lastlight", "evernight_view_5"]
const BUDGET := 12.0
var _worst := {}

func play() -> void:
	Save.began = true
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var v := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(v, true)
	say("%s, %d by %d, picture %s; the world stood after %d ms" % [RenderingServer.get_video_adapter_name(), get_window().size.x, get_window().size.y, ["low", "middle", "high"][World.level()], World.built_ms])
	await live(4.0)
	var names: Array = Array(str(Main.args.spots).split(",")) if Main.args.has("spots") else PLACES
	for n: String in names:
		var s := World.spot(n)
		await tp(s.x, s.z)
		await live(0.8)
		var all := []
		for i in 8:
			main.view.yaw = i * TAU / 8.0
			await live(0.12)
			all.append_array(await live(0.3))
		tell(n, all)
	if str(Main.args.get("run", "1")) != "0":
		for w: Array in [["hearthglade", "millbrook"], ["anvilrest", "copperdig"], ["lastlight", "fallen_abbey"]]:
			var a := World.spot(w[0])
			var b := World.spot(w[1])
			await tp(a.x, a.z, b.x, b.z)
			await live(1.0)
			World.dear.clear()
			var all := []
			var d := (b - a) * Vector3(1, 0, 1)
			var t := 0.0
			while t < 1.0:      # at a horse's gallop, over hill and dale
				t = minf(1.0, t + 14.0 * 0.25 / d.length())
				var p := a + d * t
				hero().place(Vector3(p.x, maxf(World.height(p.x, p.z), World.water(p.x, p.z)), p.z), atan2(d.x, d.z))
				all.append_array(await live(0.25))
			tell("%s to %s" % w, all)
			say("  the world's dearest single steps there: %s" % ", ".join(World.dear.keys().map(func(k: String) -> String: return "%s %.1f" % [k, World.dear[k]])))
	if Main.args.has("levels"):      # the same place in the three finenesses, one after another
		var s := World.spot("start")
		await tp(s.x, s.z)
		for p: String in ["low", "middle", "high"]:
			World.set_picture(p)
			await live(4.0)
			tell("start, picture %s" % p, await live(2.0))
	var l := _worst.keys()
	l.sort_custom(func(a: String, b: String) -> bool: return _worst[a] > _worst[b])
	say("dearest for the card: %s" % ", ".join(l.slice(0, 5).map(func(k: String) -> String: return "%s %.1f" % [k, _worst[k]])))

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
			if randf() < 0.05: hold("attack", not Input.is_action_pressed("attack"))
		Input.flush_buffered_events()
		main.hands.read(dt)
		main.step(dt)
		played += dt
		var ours := (Time.get_ticks_usec() - now) / 1000.0
		await get_tree().process_frame
		o.append([(Time.get_ticks_usec() - now) / 1000.0, RenderingServer.viewport_get_measured_render_time_gpu(v), RenderingServer.viewport_get_measured_render_time_cpu(v), ours, World.cost])
	return o

func tell(what: String, all: Array) -> void:
	if all.is_empty(): return
	var m := [0.0, 0.0, 0.0, 0.0, 0.0]
	for q: Array in all: for i in 5: m[i] += q[i] / all.size()
	var t := all.map(func(q: Array) -> float: return q[0])
	t.sort()
	_worst[what] = m[1]
	var over: bool = m[1] > BUDGET and Main.args.has("strict")
	say("%s%-28s %4.0f a second, slowest hundredth %5.1f ms; card %4.1f, its orders %4.1f, our own code %4.1f ms (the world %3.1f, at most %4.1f); %4d draws, %.2f M triangles, %d%%" % ["!! " if over else "", what, 1000.0 / m[0], t[int(t.size() * 0.99)], m[1], m[2], m[3], m[4], all.map(func(q: Array) -> float: return q[4]).max(),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, roundi(get_viewport().scaling_3d_scale * 100.0)])
