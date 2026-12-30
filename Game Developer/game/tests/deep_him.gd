extends Bot
## He himself under the water, in pictures: down along a wall, to a sunken chest with its bubbles, up through the water's face; by day and by night. What is asked: that he comes to the chest, that the light goes over with the eye and
## is the hour's again above, that a chest is not swallowed by the water at 12 m.      W=3440 H=1440 T=600 MOST=580 sh tools/play.sh deep_him C:/folder        of=sunken_crownlands_2,...  hours=12,23
## Without a card (the way and the reckoning, no pictures): LIGHT=1 FLAGS=--headless.      Owner: Keith

const OF := "sunken_crownlands_2,sunken_stormcoast_3,sunken_evernight_1,sunken_goldsands_1"

func play() -> void:
	Save.began = true
	Mobs.peace = true
	World.set_weather("clear", true)
	warrior(40)
	await secs(7.0)      # the word of his level goes by
	Ui.it.hud.unseen = true
	for h: String in str(Main.args.get("hours", "12,23")).split(","):
		for id: String in str(Main.args.get("of", OF)).split(","):
			World.at_hour(float(h))
			var l: Array = Finds.spots().filter(func(q: Dictionary) -> bool: return q.id == id)
			if want(l.size() == 1, "there is %s" % id): await _dives(l[0], "%s_%s" % [id.trim_prefix("sunken_"), "day" if float(h) < 20.0 else "night"])

func _deep(x: float, z: float) -> float: return World.water(x, z) - World.height(x, z)

## Beside the chest's water, the place where the ground goes up most steeply next to water that is deep: [where he goes down, which way the wall is, how high it rises within 7 m]
func _wall(s: Dictionary) -> Array:
	var best := [Vector2(s.x, s.z), 0.0, 0.0]
	for i in range(-60, 61, 4): for j in range(-60, 61, 4):
		var p := Vector2(float(s.x) + i, float(s.z) + j)
		if absf(p.x) > 1500.0 or absf(p.y) > 1500.0 or _deep(p.x, p.y) < 5.5: continue
		for k in 12:
			var d := Vector2.from_angle(k * TAU / 12.0) * 7.0
			var up := World.height(p.x + d.x, p.y + d.y) - World.height(p.x, p.y)
			if up > best[2] and _deep(p.x + d.x * 0.35, p.y + d.y * 0.35) > 4.5: best = [p, atan2(d.x, d.y), up]
	return best

func _float(x: float, z: float) -> void:
	for n: String in ["dive", "jump", "forward"]: let(n)
	await tp(x, z)
	hero().place(Vector3(x, World.water(x, z) - 1.2, z))
	Sheet.give(Items.make("elixir_gillwater"))
	Combat.use("potion:elixir_gillwater")
	await secs(1.5)

func _dives(s: Dictionary, n: String) -> void:
	# ---- down along a wall, which stands at his left hand
	var w := _wall(s)
	say("%s: the wall at %.0f, %.0f rises %.1f m, the water there is %.1f m deep" % [n, w[0].x, w[0].y, w[2], _deep(w[0].x, w[0].y)])
	await _float(w[0].x, w[0].y)
	var up: Vector3 = Sky3.now.M.up
	main.view.yaw = float(w[1]) - 0.95
	hero().yaw = main.view.yaw
	main.view.pitch = 0.24
	await secs(0.5)
	want(Deep.under < 0.01 and hero().swim, "%s: he swims at the top, the eye in the air" % n)
	await pic(n + "_1_top")
	real = true
	hold("dive")
	var went := false      # the water's edge going over the picture: three frames of it
	for i in 90:
		await step(1)
		if absf(main.view.cam.global_position.y - Deep.face) < 0.05 or Deep.wet:
			went = true
			break
	want(went, "%s: the eye goes under" % n)
	for i in 3:
		await pic("%s_2_edge%d" % [n, i])
		await step(1)
	await secs(0.6)
	main.view.pitch = 0.55
	hold("forward")
	await secs(0.5)
	want(Deep.under > 0.99, "%s: the eye is under with him" % n)
	await pic(n + "_3_wall")
	await secs(0.8)
	await pic(n + "_4_wall")
	for q: String in ["dive", "forward"]: let(q)
	real = false
	# ---- to the chest: over it and five metres aside, then the way he looks
	var a := Vector2.ZERO
	var most := -1.0
	for k in 12:
		var p := Vector2(s.x, s.z) + Vector2.from_angle(k * TAU / 12.0) * 6.0
		var least := minf(_deep(p.x, p.y), _deep((p.x + float(s.x)) * 0.5, (p.y + float(s.z)) * 0.5))
		if least > most:
			most = least
			a = p
	await _float(a.x, a.y)
	up = Sky3.now.M.up
	main.view.yaw = atan2(float(s.x) - a.x, float(s.z) - a.y)
	hero().yaw = main.view.yaw
	main.view.pitch = 0.35
	hold("dive")
	await until(func() -> bool: return hero().at.y < float(s.y) + 1.6, 12.0)
	let("dive")
	await secs(0.6)
	hold("forward")
	await until(func() -> bool: return Vector2(hero().at.x - float(s.x), hero().at.z - float(s.z)).length() < 2.6, 5.0)
	let("forward")
	await secs(0.4)
	main.view.yaw += 0.75      # the eye stands beside him, that one sees the chest too
	await secs(0.5)
	want(Finds._nodes.has(s.id) and Vector2(hero().at.x - float(s.x), hero().at.z - float(s.z)).length() < 3.4, "%s: he hangs by the chest (%.1f m off, %.1f m deep)" % [n, Vector2(hero().at.x - float(s.x), hero().at.z - float(s.z)).length(), float(s.depth)])
	want(await until(func() -> bool: return Dive.it._l.filter(func(b: Dive.Bubble) -> bool: return Vector2(b.at.x - float(s.x), b.at.z - float(s.z)).length() < 0.8).size() > 0, 6.0), "%s: bubbles come up from it" % n)
	real = true
	await secs(0.4)
	await pic(n + "_5_chest")
	Ui.it.hud.unseen = false
	await secs(0.3)
	await pic(n + "_6_chest_glass")
	Ui.it.hud.unseen = true
	real = false
	var veil := (1.0 - exp(-pow(12.0 * float(Sky3.now.M.fog_), 1.35))) * 0.93
	want(veil < 0.30, "%s: at 12 m the water takes %.0f%% of the chest" % [n, veil * 100.0])
	# ---- up through the face
	main.view.pitch = -0.55
	hold("jump")
	await until(func() -> bool: return World.water(hero().at.x, hero().at.z) - hero().at.y < 3.2, 14.0)
	real = true
	await pic(n + "_7_up")
	await until(func() -> bool: return not hero().under, 4.0)
	main.view.pitch = 0.1
	await pic(n + "_8_face")
	let("jump")
	for i in 90:
		await step(1)
		if not Deep.wet: break
	for i in 2:
		await pic("%s_8_edge%d" % [n, i])
		await step(1)
	await secs(1.2)
	await pic(n + "_9_out")
	real = false
	main.view.pitch = 0.24
	await secs(1.0)
	want(not hero().under and Deep.under < 0.01 and up.distance_to(Sky3.now.M.up) < 0.08, "%s: he is up, and the hour's own light is back" % n)
