extends Bot
## ALL he runs the errands of every hub on his own feet, by the real keys: from the road to each place where somebody stands, up the stairs and over the bridges       (hubs=hearthglade,millbrook   to=nest: one errand   see=1: a picture wherever he comes   trace=1   routes=C:/folder: where tools/places/lay.py left its ways, else tools/places/out)

func play() -> void:
	var folder := str(Main.args.get("routes", ProjectSettings.globalize_path("res://").path_join("../tools/places/out")))
	var just := str(Main.args.get("to", ""))      # to=nest: this one errand alone
	for h: String in str(Main.args.get("hubs", "hearthglade,millbrook,aurenhal,lanternroot,anvilrest,saffra,stiltmere,emberhall,gullsrest,lastlight")).split(","):
		var f := folder.path_join("routes_%s.json" % h)
		if not FileAccess.file_exists(f):
			say("   no ways written for %s: python tools/places/... first" % h)
			continue
		var ways: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
		var came: Array[String] = []
		for to: String in ways:
			if ways[to] == null or (just != "" and to != just): continue
			if await errand(h, to, ways[to]): came.append(to)
		say("%s: %d of %d reached" % [h, came.size(), ways.size()])

func errand(h: String, to: String, way: Array) -> bool:
	if way.size() < 2: return true
	await tp(way[0][0], way[0][1])
	if float(way[0][2]) > World.height(way[0][0], way[0][1]) + 0.5:      # the way begins on boards, not on the ground under them
		hero().place(Vector3(way[0][0], float(way[0][2]) + 0.05, way[0][1]), 0.0)
		await step(4)
	if to == "waystone": way = way.filter(func(p: Array) -> bool: return Vector2(p[0] - way[-1][0], p[1] - way[-1][1]).length() > 2.6)      # the stone itself stands there
	if way.size() < 2: return true
	var was: Array = way[0]
	for p: Array in way:
		var near := 0.35 if absf(float(p[2]) - float(was[2])) > 0.1 else 0.8      # on stairs he comes near every point, or he takes those over his head for reached
		was = p
		var there := await go(p[0], p[1], near, 6.0)
		if there and near < 0.5 and hero().at.y < float(p[2]) - 0.36: there = await go(p[0], p[1], 0.12, 4.0)      # a tread too low yet
		if not there:
			want(false, "%s, to %s: he is stopped at %.0f, %.0f (%.1f high), wants to %.0f, %.0f (%.1f high)" % [h, to, hero().at.x, hero().at.z, hero().at.y, p[0], p[1], p[2]])
			await pic("stop_%s_%s" % [h, to])
			return false
		if Main.args.has("trace"): say("   at %.1f, %.1f  %.2f high   the way %s" % [hero().at.x, hero().at.z, hero().at.y, p])
		if absf(hero().at.y - float(p[2])) > 1.3:      # he fell off, or went under it
			want(false, "%s, to %s: at %.1f, %.1f he is %.1f high, the way %.1f" % [h, to, hero().at.x, hero().at.z, hero().at.y, p[2]])
			await pic("stop_%s_%s" % [h, to])
			return false
	if Main.args.has("see"): await pic("%s_%s" % [h, to])      # see=1: a picture wherever he comes
	var end: Array = way[-1]
	return want(absf(hero().at.y - float(end[2])) < 1.3, "%s: %s stands at %.1f, he came at %.1f" % [h, to, end[2], hero().at.y])
