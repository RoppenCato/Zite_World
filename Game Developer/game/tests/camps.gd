extends Bot
## Who lives where: every area filled (how many, on dry and level ground, off the roads, levels as the design says), every lair with its boss in it; nobody comes back before his eyes or beside him; and what forty awake cost.
## sh tools/play.sh camps C:/folder [quick=1] [area=dewdrop_glade]      Owner: Curt.

func play() -> void:
	Save.began = true
	Mobs.lawless = false
	magician(60)
	await secs(0.5)
	var sum := 0
	var few := []
	var ids: Array = Camps.all.keys()
	for id: String in ids:
		if Main.args.has("area") and id != Main.args.area: continue
		var A: Dictionary = Camps.all[id]
		var t0 := Time.get_ticks_msec()
		var L := Camps.places(id)
		var ms := Time.get_ticks_msec() - t0
		var levels := {}
		var kinds := {}
		var bad := []
		var near := 1e9
		for p: Dictionary in L:
			levels[p.level] = 1
			kinds[p.id] = int(kinds.get(p.id, 0)) + 1
			var wet := World.water(p.x, p.z) - World.height(p.x, p.z)
			var K := Mobs.kind(p.id)
			if wet > 0.2 and not K.swims and float(K.hover) <= 0.0: bad.append("%s stands %.1f m deep at %.0f,%.0f" % [p.id, wet, p.x, p.z])
			for q: Dictionary in Zones.hubs(): near = minf(near, Vector2(p.x - q.x, p.z - q.z).length() - float(q.r))
		sum += L.size()
		var want_ := int(Data.table("spawns").get(id, {}).get("n", 20))
		if L.size() < want_ * 0.8: few.append("%s %d of %d" % [id, L.size(), want_])
		say("%-22s %2d of %2d, %d ms, levels %s, %s%s" % [id, L.size(), want_, ms, levels.keys(), kinds, "" if near > 20.0 else ", %.0f m from a hub" % near])
		for b: String in bad.slice(0, 2): say("!! " + b)
		var known: Array = A.row.mobs.map(func(q: Dictionary) -> String: return q.id)
		for k: String in known: if not kinds.has(k): say("!! nowhere in %s: %s" % [id, k])
		if ms > 60: say("!! %s took %d ms to lay out" % [id, ms])
	say("%d mobs in %d areas" % [sum, ids.size()])
	if not few.is_empty(): say("!! too few places: %s" % ", ".join(few))
	if Main.args.has("quick") or Main.args.has("area"): return
	# the lairs: he comes there, and somebody waits
	for id: String in Camps.lairs:
		var L: Dictionary = Camps.lairs[id]
		await tp(L.at.x + 20.0, L.at.z + 50.0)
		await secs(1.0)
		var b := Mobs.boss(id) as Boss
		if b == null: say("!! %s is not in its lair at %.0f, %.0f" % [id, L.at.x, L.at.z])
		else:
			var up := 0.0
			var down := 0.0
			for i in 24:
				var p := b.on_floor(TAU * i / 24.0, float(b.lair.r) * 0.9)
				up = maxf(up, p.y - b.lair.at.y)
				down = minf(down, p.y - b.lair.at.y)
			say("%-18s lvl %d in its lair, r %.0f, the floor from %.1f to %.1f m, water %.1f" % [id, b.level, b.lair.r, down, up, World.water(b.at.x, b.at.z) - b.lair.at.y])
			if up - down > 3.0: say("!! the floor of %s is uneven: %.1f m" % [id, up - down])
	# he comes back, but not before his eyes nor beside him
	var a: Dictionary = Camps.all["dewdrop_glade"]
	await tp(a.at.x, a.at.z)
	await secs(1.5)
	var fell_ := 0
	for u in Mobs.list.duplicate():
		if u is Mob and not u.dead and u.d < 90.0:
			Combat.fell(u, Combat.hero, {"id": "swing"})
			fell_ += 1
	var known := {}
	for u in Mobs.list: known[u] = true
	var back := 0
	for i in roundi(130.0 / F):
		await step()
		hero().at = Vector3(a.at.x, hero().at.y, a.at.z)
		main.view.yaw += F * 0.5
		for u in Mobs.list:
			if known.has(u) or not u is Mob: continue
			known[u] = true
			back += 1
			if u.far(Combat.hero) < 24.0: say("!! one came back %.0f m from him" % u.far(Combat.hero))
			if Camps.seen(u.at) and u.far(Combat.hero) < 85.0: say("!! one came back before his eyes, %.0f m off" % u.far(Combat.hero))
	say("%d fell, %d are back within 130 s" % [fell_, back])
	if back < fell_ / 2: say("!! too few are back")
	# what they cost
	var most := 0
	for id: String in ["duskhowl_wood", "dewdrop_glade", "gravewood"]:
		if not Camps.all.has(id): continue
		await tp(Camps.all[id].at.x, Camps.all[id].at.z)
		await secs(2.0)
		var us := 0.0
		for i in 120:
			await step()
			var t1 := Time.get_ticks_usec()
			Mobs.tick(0.0001)
			us += Time.get_ticks_usec() - t1
		var n := Mobs.list.filter(func(u: Unit) -> bool: return u is Mob and u.d < Mobs.FAR).size()
		most = maxi(most, n)
		say("%s: %d stand about him, a frame of theirs costs %.2f ms" % [id, n, us / 120.0 / 1000.0])
	Mobs.lawless = true
	Camps.on = false
	Mobs.clear()
	for i in 40: Mobs.spawn(["meadow_wolf", "wild_boar", "green_slime", "forest_sprite", "kobold_miner"][i % 5], Trial.before(8.0 + i % 8 * 2.0, (i / 8 - 2) * 4.0), 5)
	Combat.lay(Combat.hero, {"id": "straw", "undying": true, "hidden": true})
	var us2 := 0.0
	var worst := 0.0
	for i in 240:
		await step()
		Combat.hero.hp = Combat.hero.hp_max
		var t2 := Time.get_ticks_usec()
		Mobs.tick(F)
		var c := float(Time.get_ticks_usec() - t2)
		us2 += c
		worst = maxf(worst, c)
	want(us2 / 240.0 < 4000.0, "forty awake and at him at once: %.2f ms a frame, the worst %.2f" % [us2 / 240.0 / 1000.0, worst / 1000.0])
