extends Bot
## ALL he runs the errands of every hub on his own feet, by the real keys: from the road to each place where somebody stands, up the stairs and over the bridges       (hubs=hearthglade,millbrook   to=nest,river: these alone   plain=1: W held and a little steering, as a person goes   see=1: a picture wherever he comes   trace=1   routes=C:/folder: other ways than those of tools/places/ways, which the layouts write)
## A hub without ways, ways of an older layout, a place no way leads to and a round on which he reaches nobody are faults: nothing passes without a step.

func play() -> void:
	var folder := str(Main.args.get("routes", ProjectSettings.globalize_path("res://").path_join("../tools/places/ways")))
	var just := str(Main.args.get("to", ""))      # to=nest: this one errand alone
	var all := 0
	var reached := 0
	var told: Array[String] = []
	for h: String in str(Main.args.get("hubs", "hearthglade,millbrook,aurenhal,lanternroot,anvilrest,saffra,stiltmere,emberhall,gullsrest,lastlight")).split(","):
		var f := folder.path_join("%s.json" % h)
		if not FileAccess.file_exists(f):
			want(false, "no ways written for %s, so nothing was tried there: run its layout in tools/places first" % h)
			told.append("%s 0" % h)
			continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
		var ways: Dictionary = d.ways
		var place: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/places/%s.json" % h))
		var things: Array = place.get("things", [])
		var sum := 0.0
		for t: Dictionary in things: sum += float(t.x) + float(t.z)
		want(int(d.of[0]) == things.size() and absf(float(d.of[1]) - sum) < 2.0, "%s: its ways belong to its layout (%d things there, %d here)" % [h, int(d.of[0]), things.size()])
		var spots: Dictionary = place.get("spots", {})
		var n := 0
		var came := 0
		walked = 0.0
		for to: String in spots:
			if just != "" and to not in just.split(","): continue
			n += 1
			if ways.get(to) == null:
				want(false, "%s: no way leads to %s" % [h, to])
				continue
			var end: Array = ways[to][-1]
			if not want(Vector2(end[0] - float(spots[to].x), end[1] - float(spots[to].z)).length() < 2.0, "%s: the way to %s ends where it lies" % [h, to]): continue
			if await errand(h, to, ways[to]): came += 1
		all += n
		reached += came
		told.append("%s %d of %d" % [h, came, n])
		say("%s: %d of %d reached, %d m on foot" % [h, came, n, roundi(walked)])
		want(came > 0 and walked > 5.0, "%s: he reached somebody, on foot" % h)
	say("ALL: %d of %d places reached   (%s)" % [reached, all, ", ".join(told)])
	want(reached > 0, "he reached somebody")

var walked := 0.0      ## metres he has gone on his own feet in this hub

func errand(h: String, to: String, way: Array) -> bool:
	if way.size() < 2: return true
	await tp(way[0][0], way[0][1])
	if float(way[0][2]) > World.height(way[0][0], way[0][1]) + 0.5:      # the way begins on boards, not on the ground under them
		hero().place(Vector3(way[0][0], float(way[0][2]) + 0.05, way[0][1]), 0.0)
		await step(4)
	if Main.args.has("plain"): return await plain(h, to, way)
	if to == "waystone": way = way.filter(func(p: Array) -> bool: return Vector2(p[0] - way[-1][0], p[1] - way[-1][1]).length() > 2.6)      # the stone itself stands there
	if way.size() < 2: return true
	var was: Array = way[0]
	for i in way.size():
		var p: Array = way[i]
		var stair := absf(float(p[2]) - float(was[2])) > 0.1 or absf(float(p[2]) - float(way[mini(i + 1, way.size() - 1)][2])) > 0.1
		was = p
		var from := hero().at
		var there := await climb(p) if stair else await go(p[0], p[1], 0.8, 6.0)
		walked += Vector2(hero().at.x - from.x, hero().at.z - from.z).length()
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

## plain=1: as a person goes. W is held from the start to the end and never let go, no leap, no turning on the spot: the look drifts, not faster than a hand on the mouse, towards a point a little ahead on the way. Three times over: on the line, to its left and to its right (0.35 m).
## Where he makes no metre in two seconds, or falls off, a person would stick or fall too: then the stair is wrong, not the bot.
func plain(h: String, to: String, way: Array) -> bool:
	var good := 0
	for side_: float in [0.0, 0.35, -0.35]:
		await tp(way[0][0], way[0][1])
		if float(way[0][2]) > World.height(way[0][0], way[0][1]) + 0.5: hero().place(Vector3(way[0][0], float(way[0][2]) + 0.05, way[0][1]), 0.0)
		look_at_(way[1][0], way[1][1])
		await step(4)
		var i := 0
		var slow := 0.0
		var mark := hero().at
		var why := ""
		hold("forward")
		while true:
			while i < way.size() - 1 and dist(way[i][0], way[i][1]) < 1.3 and absf(hero().at.y - float(way[i][2])) < 1.0: i += 1
			if i == way.size() - 1 and dist(way[i][0], way[i][1]) < (2.8 if to == "waystone" else 0.9): break
			var a: Array = way[maxi(i - 1, 0)]
			var b: Array = way[i]
			var along := Vector2(b[0] - a[0], b[1] - a[1]).normalized() if i > 0 else Vector2.ZERO
			var off := Vector2(-along.y, along.x) * (side_ if i < way.size() - 3 else 0.0)
			var want_ := atan2(b[0] + off.x - hero().at.x, b[1] + off.y - hero().at.z)
			main.view.yaw += clampf(angle_difference(main.view.yaw, want_), -deg_to_rad(200) * F, deg_to_rad(200) * F)
			await step()
			slow += F
			if slow >= 2.0:
				if hero().at.distance_to(mark) < 1.0:
					why = "sticks"
					break
				mark = hero().at
				slow = 0.0
			if hero().at.y < float(b[2]) - 1.6 and dist(b[0], b[1]) < 2.5:
				why = "fell off"
				break
		let("forward")
		for k in range(1, i + 1): walked += Vector2(way[k][0] - way[k - 1][0], way[k][1] - way[k - 1][1]).length()
		if why == "": good += 1
		else:
			want(false, "%s, to %s, W held, %.2f m beside the line: he %s at %.1f, %.1f (%.2f high), the way goes on to %.1f, %.1f (%.2f high)" % [h, to, side_, why, hero().at.x, hero().at.z, hero().at.y, way[i][0], way[i][1], way[i][2]])
			await pic("plain_%s_%s_%d" % [h, to, roundi(side_ * 100)])
	say("%s, to %s with W held: %d of 3" % [h, to, good])
	return good == 3

## A step on a stair: straight at the point, without the turns and leaps `go` makes when it is slow (they carry him over the rail).
func climb(p: Array) -> bool:
	var t := 0.0
	hold("forward")
	while t < 1.5 and (dist(p[0], p[1]) > 0.22 or t < 0.6 and hero().at.y < float(p[2]) - 0.1):
		look_at_(p[0], p[1])
		await step()
		t += F
	let("forward")
	return dist(p[0], p[1]) < 0.8
