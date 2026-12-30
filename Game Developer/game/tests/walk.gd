extends Bot
## ALL he runs, sidesteps, goes back slower, jumps, dodges and must wait for the next one, swims if there is water, walks to every place of the world, and never falls through it

func play() -> void:
	var s := World.spot("start")
	await tp(s.x, s.z)
	var was := hero().at
	hold("forward")
	await secs(3.0)
	var run := hero().at.distance_to(was)
	want(run > 9.0, "he runs %.1f m in 3 s" % run)
	want(absf(run / 3.0 - 5.4) < 0.4, "at %.2f m/s" % (run / 3.0))
	let("forward")
	await secs(0.6)
	was = hero().at
	await secs(0.5)
	want(hero().at.distance_to(was) < 0.05, "he stands still when the key is let go")
	act("jump")
	var top := hero().at.y
	for i in 20:
		await step()
		top = maxf(top, hero().at.y)
	want(top - was.y > 0.5, "he jumps %.2f m" % (top - was.y))
	await secs(1.0)
	want(absf(hero().at.y - World.floor_at(hero().at.x, hero().at.z, hero().at.y + 0.5)) < 0.12, "and comes down on the ground")
	was = hero().at
	hold("left")
	act("dodge")
	await secs(0.7)
	let("left")
	want(hero().at.distance_to(was) > 1.5, "he dodges %.1f m" % hero().at.distance_to(was))
	want(hero().dash_wait > 2.0 and Hero.dodge_left() <= 3.0, "and must wait for the next (%.1f s)" % hero().dash_wait)
	was = hero().at
	button(MOUSE_BUTTON_RIGHT)
	hold("back")
	await secs(2.0)
	let("back")
	button(MOUSE_BUTTON_RIGHT, false)
	want(hero().at.distance_to(was) < 5.4 * 1.7, "he goes back slower: %.1f m in 2 s" % hero().at.distance_to(was))
	# round the world by the keys
	var n := 0
	var got := 0
	for i in 10:
		var a := randf() * TAU
		var r := randf_range(20.0, 60.0)
		var x := clampf(hero().at.x + sin(a) * r, Land.x0 + 40.0, Land.x1 - 40.0)
		var z := clampf(hero().at.z + cos(a) * r, Land.x0 + 40.0, Land.x1 - 40.0)
		if World.water(x, z) > World.height(x, z) or World.push(Vector3(x, World.height(x, z), z), 0.8).distance_to(Vector3(x, World.height(x, z), z)) > 0.05: continue
		n += 1
		if await go(x, z, 1.5, 45.0): got += 1
		_stands()
	want(got >= n - 1, "he comes to %d of %d places" % [got, n])
	var w: Variant = _deep()
	if w != null:
		await tp(w.x, w.z)
		hold("forward")
		await secs(2.0)
		let("forward")
		want(hero().at.y > World.water(hero().at.x, hero().at.z) - 1.9, "he swims")
		await pic("swims")

func _stands() -> void:
	var p := hero().at
	var h := World.height(p.x, p.z)
	if p.y < h - 0.3 and World.water(p.x, p.z) < h: say("!! he is under the ground at %.1f, %.1f (%.2f under)" % [p.x, p.z, h - p.y])
	if not is_finite(p.x + p.y + p.z): say("!! he is nowhere: %s" % p)

func _deep() -> Variant:
	for i in 4000:
		var x := randf_range(Land.x0 + 20.0, Land.x1 - 20.0)
		var z := randf_range(Land.x0 + 20.0, Land.x1 - 20.0)
		if World.water(x, z) - World.height(x, z) > 2.0: return Vector3(x, 0, z)
	return null
