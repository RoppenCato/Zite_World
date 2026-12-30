extends Bot
## The board of Try.bat: every town, every boss's gate and each new thing by its button, both classes, in every weather and at every hour; he stands there dressed, taught, whole and unhurt, on firm ground.
##     sh tools/play.sh tries C:/folder [only=dawn,sunk]      Owner: Roland, GD.

func play() -> void:
	Ui.close()
	var T: GDScript = load("res://src/ui/try_board.gd")
	Ui.open("try")
	await secs(0.4)
	await pic("board")
	want(Save.folder().contains("trial_saves"), "a test keeps its heroes in its own folder")
	var places: Array = Zones.hubs().map(func(h: Dictionary) -> Array: return [h.id, 0])
	for b: Array in T.bosses(): places.append([b[0], b[1]])
	for q: Array in T.NEWS: places.append([q[0], 30 if q[0] == "dawn" else 22])
	want(places.size() == 32, "%d places to go to" % places.size())
	var n := 0
	for q: Array in places:
		if Main.args.has("only") and not q[0] in str(Main.args.only).split(","): continue
		n += 1
		T.cls = "warrior" if n % 2 else "magician"
		if q[1]: T.level = q[1]
		else: T.level = [1, 5, 10, 20, 60, 25, 35, 40, 50, 55][n - 1]
		if q[0] == "dawn": T.cls = "magician"
		T.where = q[0]
		T.sky = T.SKIES[n % T.SKIES.size()][0]
		T.hour = [-1.0, 12.0, 19.3, 23.0][n % 4]
		Ui.open("try")
		await secs(0.2)
		if not want(await press_on("Go there"), "%s: the button" % q[0]): continue
		await secs(2.0)
		var h := Combat.hero
		var at := hero().at
		want(Sheet.level == T.level and Sheet.cls == T.cls and Sheet.gear.size() >= 7 and h.hp >= h.hp_max * 0.99, "%s: %s of %d, %d pieces, %d skills, whole" % [q[0], Sheet.cls, Sheet.level, Sheet.gear.size(), Sheet.known.size()])
		want(hero().ground and not hero().swim and World.push(at, 0.4).distance_to(at) < 0.3 and not h.in_fight, "%s: on firm ground, in peace (%.0f, %.0f)" % [q[0], at.x, at.z])
		want(T.sky in ["", "own"] or Weather.kind == T.sky, "%s: the weather is %s" % [q[0], Weather.kind])
		if q[0] == "dawn": want(DawnScene.wanted() and DawnScene.up(at), "dawn: up there with the quest in his book (it is %s, %d in the book, up there: %s)" % [Quests.state("gs_dawn"), Quests.log.size(), DawnScene.up(at)])
		elif Sheet.cls == "magician" and Sheet.level >= 30: want(Sheet.known.has("m_dragon"), "%s: the little dragon is his" % q[0])
		if q[0] == "sunk": want(Sheet.count("elixir_gillwater") > 0 and at.distance_to(World.spot("sunken_crownlands_2")) < 90.0, "sunk: on the shore by it, the elixir with him")
		if Sheet.level >= 10: want(Sheet.felled.size() > 3, "%s: %d kinds in the Book" % [q[0], Sheet.felled.size()])
		var kinds := {}
		for b in Sheet.bag: if not b.is_empty(): kinds[b.item.kind] = int(kinds.get(b.item.kind, 0)) + 1
		var hung := Sheet.windows().size()
		want(hung == 3 and kinds.get("bag", 0) == 1 and kinds.get("scroll", 0) >= 10 and kinds.get("elixir", 0) >= 6 and Sheet.bag_free() >= 4, "%s: %d windows, in the bag %s, %d places free" % [q[0], hung, kinds, Sheet.bag_free()])
		var can := 0
		for id: String in T.made_for(Sheet.cls, Sheet.level): if Craft.why_not(id) == "": can += 1
		want(can == 2 or Sheet.level < 5, "%s: somebody can make him %d pieces out of what he has" % [q[0], can])
		await pic(q[0], true)
