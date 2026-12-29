extends Bot
## ALL every kind of world built in one run, gone about in by the keys, and asked what the game asks of it; with out=C:/folder a picture of each   (kinds=meadow,snow for a few, hour=20, speed=1 for what each question costs)

func play() -> void:
	var L: Array = str(Main.args.get("kinds", ",".join(World.kinds()))).split(",")
	var nodes := {}
	for round_ in 2:
		for k: String in L:
			World.go(k)
			Foes.clear()
			Foes.peace = true
			await step(4)
			await get_tree().process_frame
			await get_tree().process_frame
			var n := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
			if round_ == 0:
				nodes[k] = n
				await one(k)
			else: want(n - nodes[k] < 12, "%s built again leaves nothing behind (%d nodes, then %d)" % [k, nodes[k], n])

func one(k: String) -> void:
	want(World.kind == k and World.built_ms < 3000, "%s stands after %d ms" % [k, World.built_ms])
	if Main.args.has("hour"): World.at_hour(float(Main.args.hour))
	var s := World.spot("start")
	want(absf(s.y - World.height(s.x, s.z)) < 0.05 and s.y > World.water(s.x, s.z), "its start is dry ground")
	want(World.push(s, 0.4).distance_to(s) < 0.05, "and nothing stands there")
	await tp(s.x, s.z)
	hero().yaw = World.turn("start")
	main.view.yaw = hero().yaw
	await secs(1.0)
	await pic(k)
	key(KEY_W)
	await secs(3.0)
	key(KEY_W, false)
	want(hero().at.distance_to(s) > 5.0, "he runs %.1f m from it" % hero().at.distance_to(s))
	want(hero().at.y > World.height(hero().at.x, hero().at.z) - 0.1 or World.water(hero().at.x, hero().at.z) > hero().at.y, "and stays on the ground")
	for q in World.spots("house"):
		var at: Vector3 = q.at
		want(World.push(at, 0.35).distance_to(at) < 0.3, "one can stand before the door of %s" % q.name)
		var behind := at + Vector3(sin(q.turn), 0, cos(q.turn)) * -4.0 + Vector3.UP
		want(World.clear(at + Vector3.UP, behind) < 1.0, "with the house at one's back")
	for g in World.gates:
		want(World.gate_at(World.spot(g.name)).get("name", g.name) == g.name, "the gate %s leads to %s" % [g.name, g.to])
		want(g.to in World.kinds(), "which there is")
	if Main.args.has("speed"): speed(s)

## What a question costs, in thousandths of a millisecond.
func speed(s: Vector3) -> void:
	var R := RandomNumberGenerator.new()
	R.seed = 3
	var P: Array[Vector3] = []
	for i in 2000:
		var p := s + Vector3(R.randf_range(-60, 60), 0, R.randf_range(-60, 60))
		p.y = World.height(p.x, p.z)
		P.append(p)
	var ask := {"height": func(p: Vector3) -> void: World.height(p.x, p.z), "normal": func(p: Vector3) -> void: World.normal(p.x, p.z), "water": func(p: Vector3) -> void: World.water(p.x, p.z),
		"ground": func(p: Vector3) -> void: World.ground(p.x, p.z), "floor_at": func(p: Vector3) -> void: World.floor_at(p.x, p.z, p.y), "push": func(p: Vector3) -> void: World.push(p, 0.4),
		"clear, 6 m": func(p: Vector3) -> void: World.clear(p + Vector3.UP, p + Vector3(5, 2, 3)), "clear, 30 m": func(p: Vector3) -> void: World.clear(p + Vector3.UP, p + Vector3(25, 2, 16)), "zone": func(p: Vector3) -> void: World.zone(p.x, p.z)}
	var t: Array[String] = []
	for k: String in ask:
		var u := Time.get_ticks_usec()
		for p in P: ask[k].call(p)
		t.append("%s %.1f" % [k, (Time.get_ticks_usec() - u) / 2000.0])
	say("   millionths of a second: " + ", ".join(t))
