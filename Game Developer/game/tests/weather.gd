extends Bot
## The weather: what each land is dealt in an hour, how long it stays, how it comes and goes, the rainbow after rain; then every kind in its own land by day and by night: how much of a foe the air takes at 25 m, that it costs no health,
## and a row of four pictures of each.      T=600 MOST=580 sh tools/play.sh weather C:/folder        kinds=heat,starfall  pics=0  places=0 (only the reckoning)
##     dawn=1 only the sky of the Dawn Stair (828, -384): dark, then the sun comes up in the east, by day and by night
##     cost=1: what each takes of the card's time beside clear weather in the same place, turn by turn (W=3440 H=1440; the card must be free); strict=1: over 1 ms is a fault

const WHERE := {
	"clouds": "millbrook", "rain": "millbrook", "storm": "gullsrest", "snow": "emberhall", "sand": "scarab_dunes", "mist": "witchlight_fen", "rainbow": "windmill_fields", "petalwind": "humming_meadow", "sporelight": "elder_grove",
	"cloudsea": "wyvern_roost", "crownlight": "crownlands_view_2", "heat": "whispering_waste", "witchlight": "witchlight_fen", "diamonds": "yeti_terraces", "starfall": "knights_field"}

func play() -> void:
	Save.began = true
	Ui.it.hud.unseen = true
	if Main.args.has("dawn"):
		await dawn()
		return
	lots()
	if str(Main.args.get("places", "1")) == "0": return
	await comes()
	await dawn()
	await everywhere()
	for k: String in str(Main.args.get("kinds", ",".join(WHERE.keys()))).split(","): await see(k)

func lots() -> void:
	World.set_weather("")
	var least := 9
	var most := 0
	var long := range(400).map(func(i: int) -> float: return Weather._end(i) - Weather._end(i - 1))
	want(long.min() >= 200.0 and long.max() <= 400.0, "a piece of time lasts 200 to 400 s (%.0f to %.0f)" % [long.min(), long.max()])
	var bad := []
	for q in World.zones:
		var z: String = q.id
		var n := {}
		var hours := []
		for d in range(1, 41):
			var had := {}
			for i in 12:
				var k := Weather.card(z, d * 12 + i)
				if not Weather.KINDS.has(k): bad.append("%s: there is no weather '%s'" % [z, k])
				n[k] = n.get(k, 0) + 1
				had[k] = true
				if k != "clear" and i < 11 and k == Weather.card(z, d * 12 + i + 1): bad.append("%s has %s twice running" % [z, k])
			hours.append(had.size())
			least = mini(least, had.size())
			most = maxi(most, had.size())
		for k: String in n: if k != "clear" and n[k] > n.clear: bad.append("in %s %s is more common than clear weather" % [z, k])
		say("%s: of forty hours %s" % [z, ", ".join(n.keys().map(func(k: String) -> String: return "%s %d%%" % [k, roundi(n[k] / 4.8)]))])
	say("kinds in an hour, clear among them, without the rainbow: %d to %d" % [least, most])
	want(bad.is_empty(), "every kind is known, none but clear comes twice running, clear is the most common%s" % (": " + "; ".join(bad.slice(0, 6)) if bad.size() else ""))
	want(least >= 3 and most <= 5, "in an hour one meets three or four kinds")
	var clock := World.clock
	var day := World.day
	var first := []
	for i in 36:      # the first hour of a new game, asked every hundred seconds
		World.day = 1 + (3 + i) / 24
		World.clock = 9.0 + i
		if first.is_empty() or first[-1] != Weather.of("sunblossom"): first.append(Weather.of("sunblossom"))
	World.day = day
	World.clock = clock
	say("a new game: %s" % ", ".join(first))
	want(first.slice(0, 5) == ["clear", "petalwind", "clear", "rain", "rainbow"], "a new game begins under a clear sky, then the petal wind, a shower and its rainbow")

## It comes and goes over half a minute; where it has rained there stands a rainbow.
func comes() -> void:
	var s := World.spot("millbrook")
	await tp(s.x, s.z)
	World.set_weather("clear", true)
	await secs(0.5)
	World.set_weather("rain")
	var t := 0.0
	while t < 60.0 and Weather.strong.get("rain", 0.0) < 0.95:
		await secs(1.0)
		t += 1.0
	say("rain is there after %.0f s" % t)
	want(t > 15.0 and t < 40.0, "it comes over half a minute")
	if Snd.here() and not Snd.muted: want(float(Snd.it.beds.get("weather_rain", {}).get("want", 0.0)) > 0.9, "and is heard")
	World.set_weather("")
	var clock := World.clock
	var day := World.day
	var seen := false
	for n in range(20, 80):      # find a shower in the days to come and look a minute after it
		if not (Weather.card("sunblossom", n - 1) == "rain" and Weather.card("sunblossom", n) != "rain"): continue
		var at := (Weather._end(n - 1) + 60.0) / 100.0
		World.day = floori(at / 24.0)
		World.clock = fposmod(at + 6.0, 24.0)
		seen = Weather.of("sunblossom") == "rainbow"
		World.clock = fposmod(World.clock + 1.2, 24.0)
		seen = seen and Weather.of("sunblossom") != "rainbow"
		break
	want(seen, "a rainbow stands where it has rained, and not for long")
	World.day = day
	World.clock = clock

## Stan's scene (Fx.gold, Fx.hush): whatever the hour, a sunrise; the light changes its place only while it is out.
func dawn() -> void:
	await tp(828, -384)
	main.view.yaw = PI / 2.0
	World.set_weather("sand", true)
	for h: float in [13.0, 23.0]:
		World.at_hour(h)
		await secs(0.5)
		var n := "dawn_%s" % ("day" if h < 20.0 else "night")
		var was: Vector3 = Sky3.now.d
		var bright := grey(Sky3.now.M.up)
		var jumps := 0
		for i in 61:
			Sky3._gold = i / 60.0
			await step(2)
			if (Sky3.now.d as Vector3).distance_to(was) > 0.02:
				jumps += 1
				want(grey(Sky3.now.sun) < 0.12, "%s: where the light changes its place there is almost none (%.2f)" % [n, grey(Sky3.now.sun)])
			was = Sky3.now.d
			if i in [0, 20, 35, 60] and str(Main.args.get("pics", "1")) != "0": await pic("%s_%02d" % [n, i])
		want(jumps <= 1 and was.x > 0.8, "%s: the sun stands in the east at the end, and went there in one step" % n)
		want(Sky3.now.M.stars_seen < 0.01 and Sky3.now.M.aurora < 0.01, "%s: no star and no aurora are left" % n)
		want(Weather.strong.get("sand", 0.0) < 0.05 or Sky3.now.get("sand", 0.0) < 0.05, "%s: the weather is calm" % n)
		Sky3._hush = 1.0
		await step(4)
		if str(Main.args.get("pics", "1")) != "0": await pic(n + "_hush")
		Sky3._hush = 0.0
		Sky3._gold = 0.0
		await step(4)
		want(absf(grey(Sky3.now.M.up) - bright) < 0.1, "%s: afterwards the hour's own sky is back" % n)
	World.set_weather("")

func grey(c: Vector3) -> float: return c.dot(Vector3(0.27, 0.62, 0.11))

## Every kind that a land is dealt, at two places of that land, by day and by night: it hides nobody at 25 m.
func everywhere() -> void:
	var bad := []
	for q in World.zones:
		var kinds := {}
		for i in 48: kinds[Weather.card(q.id, i)] = true
		var most := 0.0
		var by := ""
		var at := World.spots().filter(func(p: Dictionary) -> bool: return World.zone_id(p.at.x, p.at.z) == q.id)
		for p: Dictionary in [at[at.size() / 4], at[at.size() * 3 / 4]]:
			await tp(p.at.x, p.at.z)
			for h: float in [6.0, 13.0, 23.0]:
				World.at_hour(h)
				for k: String in kinds:
					World.set_weather(k, true)
					await step(2)
					Mobs.clear()
					var veil := air(25.0)
					if veil > most:
						most = veil
						by = "%s at %s, %d o'clock" % [k, p.name, h]
					if veil >= 0.4: bad.append("%s at %s, %d o'clock: %.0f%% (mist %s, clear %.0f, fog %.4f)" % [k, p.name, h, veil * 100.0, Sky3.now.M.mist, Sky3.now.M.clear, Sky3.now.M.fog_])
		say("%s: the thickest is %s: %.0f%% of a foe at 25 m" % [q.id, by, most * 100.0])
	want(bad.is_empty(), "no land's weather hides a foe at 25 m%s" % (": " + "; ".join(bad.slice(0, 8)) if bad.size() else ""))

func see(k: String) -> void:
	var s := World.spot(WHERE[k])
	await tp(s.x, s.z)
	Mobs.clear()
	main.view.pitch = 0.24
	var hp: float = hero().hp
	for h: float in [13.0, 23.0]:
		World.set_weather(k, true)
		World.at_hour(h)
		await secs(1.0)
		Mobs.clear()      # what costs him health is to be the weather, not a wolf
		var veil := air(25.0)
		if k != "heat": want(Weather.strong.get(k, 0.0) > 0.9, "%s is there" % k)
		say("%s at %s, %d o'clock: the air takes %.0f%% of a foe at 25 m, the world's own code %.2f ms" % [k, WHERE[k], h, veil * 100.0, World.cost])
		if veil > 0.3: say("   (mist %s, clear %.1f, fog %.4f, floor %.1f, eye %.1f, he %.1f)" % [Sky3.now.M.mist, Sky3.now.M.clear, Sky3.now.M.fog_, World.low, World.eye.y, hero().at.y])
		want(veil < 0.4, "%s hides nobody at 25 m (%.0f%%)" % [k, veil * 100.0])
		if k == "storm":      # so that one sees a lightning, and looks at it
			Weather._next = 0.0
			await step(1)
			main.view.yaw = atan2(Weather.flash_at.x - hero().at.x, Weather.flash_at.z - hero().at.z)
			main.view.pitch = -0.12
			await step(5)
		if str(Main.args.get("pics", "1")) != "0": await row("%s_%s" % [k, "day" if h < 20.0 else "night"])
		if Main.args.has("cost"): await dear(k)
	want(hero().hp >= hp, "%s costs him no health" % k)

## As the shaders reckon it (air_from in light.gdshaderinc), from the eye to a foe so far before him.
## how much the air takes of one who stands so far from him: the worst of sixteen ways he may look
func air(far: float) -> float:
	var most := 0.0
	for i in 16: most = maxf(most, _air(far, i * TAU / 16.0))
	return most

func _air(far: float, way: float) -> float:
	var M: Dictionary = Sky3.now.M
	var h := hero().at
	var d := Vector3(sin(way), 0, cos(way))
	var back := Vector2(World.eye.x - h.x, World.eye.z - h.z).length()
	var a := Vector3(h.x - d.x * back, World.eye.y, h.z - d.z * back)
	d *= far
	var b := Vector3(h.x + d.x, 0, h.z + d.z)
	b.y = maxf(World.height(b.x, b.z), World.water(b.x, b.z) - 0.6) + 1.0      # in the water he swims
	var long := a.distance_to(b)
	var f := (1.0 - exp(-pow(long * M.fog_, 1.35))) * 0.93
	var low := World.low + float(M.mist.y)
	var u := maxf(a.y - low, 0.0)
	var v := maxf(b.y - low, 0.0)
	var H: float = M.mist.z
	var m := exp(-u / H) if absf(v - u) < 0.05 else (exp(-u / H) - exp(-v / H)) * H / (v - u)
	return 1.0 - (1.0 - f) * (1.0 - 0.92 * (1.0 - exp(-M.mist.x * 0.03 * maxf(long - M.clear, 0.0) * m * 1.4)))

func row(n: String) -> void:
	real = true
	var all: Array[Image] = []
	for i in 4:
		await RenderingServer.frame_post_draw
		all.append(get_viewport().get_texture().get_image())
		await step(6)
	real = false
	var s := all[0].get_size()
	var im := Image.create_empty(s.x * 4, s.y, false, all[0].get_format())
	for i in 4: im.blit_rect(all[i], Rect2i(Vector2i.ZERO, s), Vector2i(i * s.x, 0))
	im.save_png(out.path_join(n + ".png"))

## The card's time with it and without it, turn by turn in the same place and hour.
func dear(k: String) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var v := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(v, true)
	var got := {k: [], "clear": []}
	var drawn := {}
	for turn in 6:
		for w: String in ["clear", k]:
			World.set_weather(w, true)
			for i in 90:
				Mobs.clear()
				await step(1)      # the world must go on, or both turns draw the same
				await get_tree().process_frame
				drawn[w] = Vector2(Weather.strong.get(k, 0.0), Weather.strong.get("clear", 0.0))
				if i > 25: got[w].append(RenderingServer.viewport_get_measured_render_time_gpu(v))
	var mid := func(l: Array) -> float:
		l.sort()
		return l[l.size() / 2]
	want(drawn.clear.distance_to(drawn[k]) > 0.0, "the two turns are not the same picture")
	var a: float = mid.call(got.clear)
	var b: float = mid.call(got[k])
	say("  the card: %.2f ms clear, %.2f ms with %s: %+.2f" % [a, b, k, b - a])
	want(not Main.args.has("strict") or b - a < 1.0, "%s costs %.2f ms" % [k, b - a])
