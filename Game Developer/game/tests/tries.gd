extends Bot
## The board of Try.bat: every town and every boss's gate by its button, both classes; he stands there dressed, taught, whole and unhurt, on firm ground.
##     sh tools/play.sh tries C:/folder      Owner: Roland, GD.

func play() -> void:
	Ui.close()
	var T: GDScript = load("res://src/ui/try_board.gd")
	Ui.open("try")
	await secs(0.4)
	await pic("board")
	want(Save.folder().contains("trial_saves"), "a test keeps its heroes in its own folder")
	var places: Array = Zones.hubs().map(func(h: Dictionary) -> Array: return [h.id, 0])
	for b: Array in T.bosses(): places.append([b[0], b[1]])
	want(places.size() == 29, "%d places to go to" % places.size())
	var n := 0
	for q: Array in places:
		n += 1
		T.cls = "warrior" if n % 2 else "magician"
		if q[1]: T.level = q[1]
		else: T.level = [1, 5, 10, 20, 60, 25, 35, 40, 50, 55][n - 1]
		T.where = q[0]
		Ui.open("try")
		await secs(0.2)
		if not want(await press_on("Go there"), "%s: the button" % q[0]): continue
		await secs(2.0)
		var h := Combat.hero
		var at := hero().at
		want(Sheet.level == T.level and Sheet.cls == T.cls and Sheet.gear.size() >= 7 and h.hp >= h.hp_max * 0.99, "%s: %s of %d, %d pieces, %d skills, whole" % [q[0], Sheet.cls, Sheet.level, Sheet.gear.size(), Sheet.known.size()])
		want(hero().ground and not hero().swim and World.push(at, 0.4).distance_to(at) < 0.3 and not h.in_fight, "%s: on firm ground, in peace (%.0f, %.0f)" % [q[0], at.x, at.z])
		await pic(q[0], true)
