extends Bot
## ALL on ground steeper than about fifty degrees he finds no foothold: at eight walls of the land he runs and jumps for eight seconds and gets nowhere, set down upon one he slides to its foot; up a hill of forty degrees he still goes

func play() -> void:
	Save.began = true
	Combat.lay(Combat.hero, {"id": "walker", "undying": true, "hidden": true})
	Camps.on = false
	Mobs.clear()
	var dice := RandomNumberGenerator.new()
	dice.seed = 11
	var walls := 0
	var hills := 0
	for i in 60000:
		if walls >= 8 and hills >= 4: break
		var x := dice.randf_range(Land.x0 + 60.0, Land.x1 - 60.0)
		var z := dice.randf_range(Land.x0 + 60.0, Land.x1 - 60.0)
		var q := World.normal(x, z)
		var t := rad_to_deg(acos(q.y))
		var up := -Vector3(q.x, 0, q.z).normalized()
		if walls < 8 and t > 62.0 and await _wall(x, z, up, t): walls += 1
		elif hills < 4 and t > 36.0 and t < 42.0 and await _hill(x, z, up, t): hills += 1
	want(walls >= 4, "%d walls tried" % walls)
	want(hills >= 2, "%d hills tried" % hills)

func _dry(x: float, z: float) -> bool: return World.water(x, z) == -INF and World.push(Vector3(x, World.height(x, z), z), 0.6).distance_to(Vector3(x, World.height(x, z), z)) < 0.05

func _wall(x: float, z: float, up: Vector3, t: float) -> bool:
	var foot := Vector3.INF
	for k in range(1, 16):
		var p := Vector3(x, 0, z) - up * k
		if World.normal(p.x, p.z).y > 0.9 and _dry(p.x, p.z):
			foot = p
			break
	if foot == Vector3.INF or World.height(x, z) - World.height(foot.x, foot.z) < 5.0: return false
	await tp(foot.x, foot.z, x, z)
	var from := hero().at.y
	var top := from
	hold("forward")
	var won := 0.0      # height won from one stand to the next, both on ground too steep to stand on
	var last := INF
	for i in 480:
		if i % 7 == 0: act("jump")
		await step()
		var p := hero().at
		top = maxf(top, p.y if hero().ground else from)
		if not hero().ground: continue
		var q := World.normal(p.x, p.z)
		var steep := q.y < 0.62 and hero().deck == -INF
		if steep and last != INF: won += maxf(0.0, p.y - last)
		last = p.y if steep else INF
	let("forward")
	want(won < 1.5, "a wall of %.0f degrees at %.0f, %.0f: jumping up it he wins %.1f m on the steep (%.1f m by the ways beside it)" % [t, x, z, won, top - from])
	await tp(x, z, foot.x, foot.z)
	var began := hero().at.y
	await secs(4.0)
	want(began - hero().at.y > 2.0 and hero().slid == 0.0, "   set down upon it he slides %.1f m down, and stands" % (began - hero().at.y))
	return true

func _hill(x: float, z: float, up: Vector3, t: float) -> bool:
	for k in range(-6, 7):
		var p := Vector3(x, 0, z) + up * k
		var g := rad_to_deg(acos(World.normal(p.x, p.z).y))
		if g > 44.0 or g < 25.0 or not _dry(p.x, p.z): return false
	await tp(x - up.x * 6.0, z - up.z * 6.0, x, z)
	var from := hero().at.y
	hold("forward")
	await secs(2.0)
	let("forward")
	want(hero().at.y - from > 3.0, "up a hill of %.0f degrees he goes %.1f m in 2 s" % [t, hero().at.y - from])
	return true
