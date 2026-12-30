extends Bot
## Whoever falls at a lair rises outside it: he walks the last of the way to each of the nineteen, among whoever lives there, falls in the middle, and stands again near it,
## on a place he has walked over, with nobody after him; or in the town, if he chooses that.
##     for p in 1 2 3; do T=600 sh tools/play.sh rises C:/folder/$p part=$p/3 & done; wait      only=isolde,skarn      Owner: Roland, GD.

func play() -> void:
	Save.began = true
	warrior(60)
	var R: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Land.folder + "/roads.json"))
	var part := str(Main.args.get("part", "1/1")).split("/")
	var only: Array = Array(str(Main.args.only).split(",")) if Main.args.has("only") else []
	var n := 0
	for id: String in Camps.lairs:
		n += 1
		if n % int(part[1]) != int(part[0]) - 1 or only.size() and not id in only: continue
		await _one(id, R.roads)
	want(n == 19, "%d lairs" % n)
	# where no lair is, the town's stone as ever
	if int(part[0]) == 1 and only.is_empty():
		var field := Zones.one("dewdrop_glade")
		await tp(field.x, field.z)
		Combat.fell(Combat.hero, null)
		await secs(0.5)
		want(Folk.rises().get("near", "?") == "", "in the open field only the town calls him")
		Folk.rise()

func _one(id: String, roads: Array) -> void:
	var L: Dictionary = Camps.lairs[id]
	var way: Array = []
	var least := INF
	for w: Dictionary in roads:
		for q: Array in w.pts:
			var d := Vector2(q[0] - L.at.x, q[2] - L.at.z).length()
			if d < least:
				least = d
				way = w.pts
	var i := way.size() - 1
	while i > 0 and Vector2(way[i][0] - L.at.x, way[i][2] - L.at.z).length() < float(L.r) + 75.0: i -= 1
	Mobs.clear()
	await tp(way[i][0], way[i][2])
	Combat.lay(Combat.hero, {"id": "walker", "undying": true, "hidden": true})
	await secs(1.0)
	for k in range(i + 1, way.size()):
		await go(way[k][0], way[k][2], 2.5, 12.0)
		if dist(L.at.x, L.at.z) < float(L.r) * 0.6: break
	Combat.lift(Combat.hero, "walker")
	Combat.fell(Combat.hero, null)
	await secs(0.6)
	var r := Folk.rises()
	if not want(r.get("near", "") != "", "%s: he may rise outside %s (%d quiet places behind him, %.0f m from the middle)" % [id, r.get("near", "?"), Stones._calm.size(), dist(L.at.x, L.at.z)]):
		await pic("none_" + id)
		Folk.rise()
		await secs(0.5)
		return
	if id == "king_gloop" or Main.args.has("only"):
		await until(func() -> bool: return Ui.panel == "over", 4.0)
		await secs(0.4)
		await pic("fallen_" + id)
	Folk.rise()
	await secs(0.3)
	var d := dist(L.at.x, L.at.z)
	want(d > float(L.r) + 10.0 and d < float(L.r) + 90.0, "%s: he stands %.0f m from the middle, %.0f m from its edge" % [id, d, d - float(L.r)])
	want(Combat.hero.hp >= Combat.hero.hp_max * 0.99 and not hero().down, "%s: whole" % id)
	await secs(4.0)
	var who: Array = Mobs.list.filter(func(m: Unit) -> bool: return not m.dead and (m.in_fight or m.target == Combat.hero)).map(func(m: Unit) -> String: return "%s, %.0f m off" % [m.id, m.at.distance_to(hero().at)])
	want(who.is_empty() and not Combat.hero.in_fight, "%s: nobody is after him %s" % [id, who if who else ""])
	await pic("risen_" + id, true)
