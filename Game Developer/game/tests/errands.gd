extends Bot
## ALL he runs the errands of every hub on his own feet, by the real keys: from the road to each place where somebody stands, up the stairs and over the bridges       (hubs=hearthglade,millbrook   routes=C:/folder: where tools/places/lay.py left its ways, else tools/places/out)

func play() -> void:
	var folder := str(Main.args.get("routes", ProjectSettings.globalize_path("res://").path_join("../tools/places/out")))
	for h: String in str(Main.args.get("hubs", "hearthglade,millbrook,aurenhal,lanternroot,anvilrest,saffra,stiltmere,emberhall,gullsrest,lastlight")).split(","):
		var f := folder.path_join("routes_%s.json" % h)
		if not FileAccess.file_exists(f):
			want(false, "no ways written for %s, so nothing was tried there: python tools/places/... first, or routes=<folder>" % h)
			continue
		var ways: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
		var came: Array[String] = []
		for to: String in ways:
			if ways[to] == null: continue
			if await errand(h, to, ways[to]): came.append(to)
		say("%s: %d of %d reached" % [h, came.size(), ways.size()])

func errand(h: String, to: String, way: Array) -> bool:
	if way.size() < 2: return true
	await tp(way[0][0], way[0][1])
	var secs_ := 0.0
	if to == "waystone": way = way.filter(func(p: Array) -> bool: return Vector2(p[0] - way[-1][0], p[1] - way[-1][1]).length() > 2.6)      # the stone itself stands there
	if way.size() < 2: return true
	for p: Array in way:
		var most := 6.0
		if not await go(p[0], p[1], 0.8, most):
			want(false, "%s, to %s: he is stopped at %.0f, %.0f (%.1f high), wants to %.0f, %.0f (%.1f high)" % [h, to, hero().at.x, hero().at.z, hero().at.y, p[0], p[1], p[2]])
			await pic("stop_%s_%s" % [h, to])
			return false
		secs_ += 0.3
	var end: Array = way[-1]
	return want(absf(hero().at.y - float(end[2])) < 1.3, "%s: %s stands at %.1f, he came at %.1f" % [h, to, end[2], hero().at.y])
