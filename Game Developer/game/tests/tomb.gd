extends Bot
## Isolde's tomb of ice stands round him, holds him, and breaks under his own blows; the other things to strike (crystal, egg, sapling) stand with their face to him.
## sh tools/play.sh tomb C:/folder      Owner: Roland, GD.

func play() -> void:
	Save.began = true
	Camps.on = false
	for cls in ["warrior", "magician"]:
		Mobs.clear()
		var at: Vector3 = Camps.lair("isolde").at
		await tp(at.x, at.z + 12.0)
		if cls == "warrior": warrior(47)
		else: magician(47)
		var h := Combat.hero
		var b := Camps.stand_boss("isolde", at) as Boss
		b.specials = []      # she fights, and has only her plain blows: what frees him is asked in the fight
		await until(func() -> bool: return b.began, 15.0)
		want(b.began, "%s: the fight is on" % cls)
		var from := h.at
		b.call("_tomb")
		var q: Mob = Combat.target
		if not want(q != null and q.id == "ice_tomb", "%s: the tomb is what he aims at" % cls): continue
		var most := 0.0
		for i in 60:
			await step()
			most = maxf(most, Vector2(q.at.x - h.at.x, q.at.z - h.at.z).length())
		want(most < 0.15, "%s: it stands round him (%.2f m off at the most)" % [cls, most])
		want(h.has("entombed"), "%s: it holds him" % cls)
		await pic("tomb_" + cls)
		hold("forward")
		await secs(0.5)
		let("forward")
		want(Vector2(h.at.x - from.x, h.at.z - from.z).length() < 0.2, "%s: he cannot walk out of it" % cls)
		var t := 0.0
		while t < 9.5 and is_instance_valid(q) and not q.dead:
			var r := await fight(0.5)
			t += 0.5
		Combat.aim_at(b)
		say("%s: it broke after %.1f s" % [cls, t])
		want(t < 8.0, "%s: his own blows break it before it melts" % cls)
		await secs(0.3)
		await pic("broken_" + cls)
		want(not h.has("entombed"), "%s: he is free" % cls)
	for id: String in ["vexweave:egg", "elderbark:sapling", "skarn:crystal"]:
		Mobs.clear()
		var boss := id.get_slice(":", 0)
		var at: Vector3 = Camps.lair(boss).at
		await tp(at.x, at.z + 9.0)
		var b := Camps.stand_boss(boss, at) as Boss
		b.quiet = true
		await secs(0.4)
		var q := b.helper(id.get_slice(":", 1), at + Vector3(2.5, 0, 5.0), b.level, {"hp": 0.02})
		await secs(1.0)
		want(absf(wrapf(q.yaw - q.yaw_to(hero().at), -PI, PI)) < 0.1, "%s looks at him" % id)
		look_at_(q.at.x, q.at.z)
		await pic(id.get_slice(":", 1))
