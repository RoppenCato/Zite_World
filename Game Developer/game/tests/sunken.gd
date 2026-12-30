extends "res://tests/bot.gd"
## The sunken chests: seen from above by their bubbles, not to be opened from there, opened down there with E; what is in them, nothing lost with full bags, gone when read in again, full again on the third day. Whether each of the
## sixteen can be reached at all, and in how long: Neil's test `dive`. Owner: Dale.      sh tools/play.sh sunken C:/folder [pics=1] [of=sunken_goldsands_1,...]

func play() -> void:
	Save.began = true
	if DisplayServer.get_name() == "headless": get_window().size = Vector2i(1600, 900)
	Mobs.peace = true
	magician(40)
	var all: Array = Finds.spots().filter(func(q: Dictionary) -> bool: return q.kind == "sunken")
	want(all.size() == 16, "there are sixteen (%d)" % all.size())
	var these: PackedStringArray = str(Main.args.get("of", "sunken_moonwhisper_1,sunken_goldsands_2,sunken_stormcoast_2")).split(",")
	for i in these.size():
		var s: Dictionary = all.filter(func(q: Dictionary) -> bool: return q.id == these[i])[0]
		if i == 1: warrior(40)
		await _one(s, i == 0)
	for d: Array in [[3.0, 0.26], [10.0, 0.40], [25.8, 0.70]]: want(absf(Finds.rare(d[0]) - d[1]) < 0.02, "%.0f m deep: a rare piece in %.0f of a hundred" % [d[0], Finds.rare(d[0]) * 100.0])

func _one(s: Dictionary, full: bool) -> void:
	for n: String in ["dive", "jump", "forward"]: let(n)
	var face: float = World.water(float(s.x), float(s.z))
	hero().place(Vector3(float(s.x) + 1.2, face, float(s.z) + 0.6))
	hero().at.y = face - 1.2
	look_at_(float(s.x), float(s.z))
	await secs(2.0)
	if not want(Finds._nodes.has(s.id), "%s lies there, %.1f m deep" % [s.id, float(s.depth)]): return
	var q: Dictionary = Finds._nodes[s.id]
	want(absf(q.node.position.y - World.height(float(s.x), float(s.z))) < 0.6, "%s: on the bottom (%.2f, the ground %.2f)" % [s.id, q.node.position.y, World.height(float(s.x), float(s.z))])
	want(hero().swim and not hero().under, "he swims over it")
	want(Folk.near().is_empty(), "%s: not to be opened from above" % s.id)
	want(await until(func() -> bool: return not Dive.it._l.is_empty(), 6.0), "%s: bubbles come up from it" % s.id)
	if Main.args.has("pics"): await pic(s.id + "_above")
	# ---- down
	hold("dive")
	var t := 0.0
	while Folk.near().get("id", "") != s.id and t < 18.0:
		await secs(0.1)
		t += 0.1
	if not want(Folk.near().get("id", "") == s.id, "%s: reached in %.1f s, %.1f s of breath left" % [s.id, t, hero().breath]):
		let("dive")
		return
	if Main.args.has("pics"): await pic(s.id + "_closed")
	if full:      # no room: it stays shut and says why
		var had: Array = Sheet.bag.duplicate(true)
		for b in Sheet.bag.size(): if Sheet.bag[b].is_empty(): Sheet.bag[b] = {"item": Items.make("junk_slime_1"), "n": 1}
		act("use")
		await secs(0.4)
		want(Finds._nodes.has(s.id) and not Finds._taken.has(s.id), "%s: with full bags it stays shut" % s.id)
		for b in Sheet.bag.size(): Sheet.bag[b] = had[b]
	var coins: int = Sheet.coins
	var got := []
	var hears := func(i: Dictionary, n: int) -> void: got.append([i, n])
	Bus.it.got.connect(hears)
	act("use")      # a rusty lock: he swims off, and it is as it was; he stays, and it gives way
	await secs(1.0)
	want(Combat.hero.cast.get("id", "") == "lock" and Finds._nodes.has(s.id), "%s: he is at the lock" % s.id)
	if Main.args.has("pics"): await pic(s.id + "_lock")
	hold("back")
	await secs(0.3)
	let("back")
	await secs(0.3)
	want(Combat.hero.cast.is_empty() and Finds._nodes.has(s.id) and Sheet.coins == coins, "%s: he swam off, it is shut" % s.id)
	await until(func() -> bool: return Folk.near().get("id", "") == s.id, 4.0)
	act("use")
	var from: float = Combat.clock
	await until(func() -> bool: return not Finds._nodes.has(s.id), 5.0)
	want(absf(Combat.clock - from - Finds.LOCK) < 0.4, "%s: the lock takes %.1f s" % [s.id, Combat.clock - from])
	await secs(0.8)
	want(Sheet.coins > coins, "%s: %d coins" % [s.id, Sheet.coins - coins])
	var m: Array = got.filter(func(g: Array) -> bool: return g[0].kind == "material")
	want(m.size() == 2 and m[0][1] == 3 and m[1][1] == 2, "%s: %s" % [s.id, ", ".join(m.map(func(g: Array) -> String: return "%d %s" % [g[1], g[0].name]))])
	for g: Array in m: want(not Craft.users(g[0].id).is_empty(), "%s is of use to %s" % [g[0].name, str(Craft.users(g[0].id))])
	want(not Finds._nodes.has(s.id) and Folk.near().get("id", "") != s.id, "%s is his" % s.id)
	var o: Dictionary = Finds._open_.back() if Finds._open_ else {}
	want(not o.is_empty() and o.lid != null and absf(o.lid.rotation.x - Finds.LID) < 0.02, "its lid stands open")
	if Main.args.has("pics"): await pic(s.id + "_open")
	let("dive")
	hold("jump")
	want(await until(func() -> bool: return not hero().under, 14.0), "%s: he is up again, %.1f s of breath left" % [s.id, hero().breath])
	let("jump")
	await secs(3.0)      # what sprang out has reached him
	Bus.it.got.disconnect(hears)
	for g: Array in got: if g[0].slot != "": want(Items.RARITY.find(g[0].rarity) >= Items.RARITY.find("rare"), "and a piece: %s (%s)" % [g[0].name, g[0].rarity])
	want(Drops.list.is_empty(), "nothing is left down there")
	# ---- kept, and full again
	want(Save.write(1) and Save.read(1), "saved and read in")
	await secs(1.5)
	want(not Finds._nodes.has(s.id) and Finds._gone(s.id), "%s stays empty" % s.id)
	var day: int = World.day
	World.day = day + 3
	await secs(1.0)
	want(not Finds._gone(s.id), "%s: full again on the third day after" % s.id)
	World.day = day
