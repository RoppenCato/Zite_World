extends Bot
## What the woods cost the card, piece by piece: the world stands still, one thing is left out, put back, left out again ("old": all that was done for the woods is undone), in one run and five times over, for the card is shared; four ways round. The quietest of the five counts.
##     W=3440 H=1440 T=600 MOST=580 sh tools/play.sh woods C:/folder        spots=lanternroot,glimmerwood,sunwood,marsh,jungle  what=shadows,reach95  hour=12  picture=low
## "glimmerwood", "sunwood", "marsh", "jungle", "forest": the thickest place of that land's wood, found on the spot.      pics=both,wood: no numbers, but pictures of the same moment as it is and with each of these.      Owner: Keith

const WOODS := {"glimmerwood": "moonwhisper", "sunwood": "sunblossom", "marsh": "mistveil", "jungle": "goldsands", "forest": "crownlands"}

var _v: RID

func play() -> void:
	Save.began = true
	Mobs.peace = true
	Ui.it.hud.unseen = true
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	_v = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_v, true)
	World.set_weather("clear", true)
	if Main.args.has("eggs"):
		var f := FileAccess.open(Plants.EGGS, FileAccess.WRITE)
		f.store_string(JSON.stringify(Plants._eggs(true), "", true).replace("],", "],\n") + "\n")
		f.close()
		return
	if Main.args.has("walls"):
		await _tour(int(Main.args.walls))
		return
	if Main.args.has("walk"):
		await _walk(float(Main.args.walk))
		return
	if Main.args.has("worst"):
		await _worst(str(Main.args.worst))
		return
	if Main.args.has("cross"):
		await _cross()
		return
	for h: String in str(Main.args.get("hours", Main.args.get("hour", "12"))).split(","):
		for n: String in str(Main.args.get("spots", "lanternroot,glimmerwood")).split(","):
			World.at_hour(float(h))
			var p := place(n)
			await tp(p.x, p.z)
			await secs(1.5)
			if Main.args.has("pics"): await _pics("%s_%s" % [n, h])
			else: await _pieces("%s %s" % [n, h])

## Where he stands: a place by its name, or in the thickest of a land's wood (100 m about it counted), a step from any trunk.
func place(n: String) -> Vector3:
	if not WOODS.has(n): return World.spot(n)
	var best := Vector3.ZERO
	var most := -1.0
	for j in range(6, Plants.W - 6):
		for i in range(6, Plants.W - 6):
			var x := Land.x0 + (i + 0.5) * 16.0
			var z := Land.x0 + (j + 0.5) * 16.0
			if Land.zone_id(x, z) != WOODS[n] or World.water(x, z) > World.height(x, z): continue
			var s := 0.0
			for b in range(-3, 4): for a in range(-3, 4): s += minf(Plants._wood[(j + b) * Plants.W + i + a], 3.0)
			if s > most:
				most = s
				best = Vector3(x, 0.0, z)
	best = World.push(Vector3(best.x, World.height(best.x, best.z), best.z), 0.6)
	say("%s: %.0f, %.0f" % [n, best.x, best.z])
	return best

## How thick the wood about him is, on three rings; none for an eye above its crowns.
func shut(eye: Vector3) -> float:
	var s := 0.0
	for r: float in [20.0, 44.0, 72.0]:
		for i in 8:
			var a := (i + r) * TAU / 8.0
			s += Plants.thick(eye.x + cos(a) * r, eye.z + sin(a) * r)
	return s / 24.0 * (1.0 - smoothstep(14.0, 26.0, eye.y - Land.height(eye.x, eye.z)))

## The card's time for one picture, in ms: the median of so many frames after a change.
func card(frames := 14) -> float:
	for i in 4: await get_tree().process_frame
	var l := PackedFloat32Array()
	for i in frames:
		await get_tree().process_frame
		l.append(RenderingServer.viewport_get_measured_render_time_gpu(_v))
	l.sort()
	return l[l.size() / 2]

func _all(of: Node, l: Array[GeometryInstance3D] = []) -> Array[GeometryInstance3D]:
	if of is GeometryInstance3D: l.append(of)
	for c in of.get_children(): _all(c, l)
	return l

## Those that cast lose their shadow; what gives it back.
func _mute(l: Array) -> Callable:
	var was := []
	for o: GeometryInstance3D in l:
		if o.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			was.append([o, o.cast_shadow])
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return func() -> void: for q: Array in was: q[0].cast_shadow = q[1]

func _plants(which: Callable) -> Array:
	var l := []
	for id: Vector3i in Plants.it._have: if which.call(Plants.kinds[id.x], id): l.append(Plants.it._have[id])
	return l

## name -> what takes it out and gives back what puts it in again
func _what() -> Dictionary:
	var s := Sky3.it.sun
	var E := Sky3.it.env
	return {
		"shadows": func() -> Callable: s.shadow_enabled = false; return func() -> void: s.shadow_enabled = true,
		"soft": func() -> Callable: s.light_angular_distance = 0.0; return func() -> void: s.light_angular_distance = 0.9,
		"old": func() -> Callable: _thrift(false); return func() -> void: _thrift(true),
		"aside": func() -> Callable: _walls(false); return func() -> void: _walls(true),
		"lod2": func() -> Callable: get_viewport().mesh_lod_threshold = 2.0; return func() -> void: get_viewport().mesh_lod_threshold = 1.0,
		"lod4": func() -> Callable: get_viewport().mesh_lod_threshold = 4.0; return func() -> void: get_viewport().mesh_lod_threshold = 1.0,
		"casters_lod": func() -> Callable:
			var l := _plants(func(_k: Plants.Kind, _i: Vector3i) -> bool: return true)
			for o: GeometryInstance3D in l: o.lod_bias = 0.25
			return func() -> void: for o: GeometryInstance3D in l: o.lod_bias = 1.0,
		"atlas3072": func() -> Callable: RenderingServer.directional_shadow_atlas_set_size(3072, true); return func() -> void: RenderingServer.directional_shadow_atlas_set_size(4096, true),
		"reach95": func() -> Callable: s.directional_shadow_max_distance = 95.0; return func() -> void: s.directional_shadow_max_distance = 190.0,
		"splits2": func() -> Callable: s.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; return func() -> void: s.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS,
		"cast_none": func() -> Callable: return _mute(_all(get_tree().root)),
		"cast_plants": func() -> Callable: return _mute(_plants(func(_k: Plants.Kind, _i: Vector3i) -> bool: return true)),
		"cast_small": func() -> Callable: return _mute(_plants(func(k: Plants.Kind, _i: Vector3i) -> bool: return k.tall < 3.0)),
		"cast_big": func() -> Callable: return _mute(_plants(func(k: Plants.Kind, _i: Vector3i) -> bool: return k.tall >= 3.0)),
		"cast_ground": func() -> Callable: return _mute(_all(Terrain.it)),
		"cast_places": func() -> Callable: return _mute(_all(Places.it)),
		"lamp_shadows": func() -> Callable:
			var l := Lamps.it._real.filter(func(o: OmniLight3D) -> bool: return o.shadow_enabled)
			for o: OmniLight3D in l: o.shadow_enabled = false
			return func() -> void: for o: OmniLight3D in l: o.shadow_enabled = true,
		"plants": func() -> Callable: Plants.it.visible = false; return func() -> void: Plants.it.visible = true,
		"places": func() -> Callable: Places.it.visible = false; return func() -> void: Places.it.visible = true,
		"grass": func() -> Callable: World._parts["grass"].visible = false; return func() -> void: World._parts["grass"].visible = true,
		"ssao": func() -> Callable: E.ssao_enabled = false; return func() -> void: E.ssao_enabled = true,
		"air": func() -> Callable: E.volumetric_fog_enabled = false; return func() -> void: E.volumetric_fog_enabled = true,
		"glow": func() -> Callable: E.glow_enabled = false; return func() -> void: E.glow_enabled = true,
		"msaa": func() -> Callable:
			var was := get_viewport().msaa_3d
			get_viewport().msaa_3d = Viewport.MSAA_DISABLED
			return func() -> void: get_viewport().msaa_3d = was,
		"half": func() -> Callable: get_viewport().scaling_3d_scale = 0.5; return func() -> void: get_viewport().scaling_3d_scale = 1.0}

## What was done for the woods on 2026-12-30: the shadows' edges cheaper where the sun is weak.
func _thrift(on: bool) -> void:
	Sky3.thrifty = on
	Sky3.tick(0.0, false)

## Whole plants that stand as a wall before the eye: gone, or as before 2026-12-30 thinned point by point only.
func _walls(on: bool) -> void:
	Plants.Aside.on = on
	Plants.it.aside.tick(World.eye, 0.0, true)

## The eye close beside so many trees, chosen by dice near each of the places: how much of the picture stands nearer than half the way to him, before and after; a picture of each.
func _tour(many: int) -> void:
	World.at_hour(12.0)
	var A: Plants.Aside = Plants.it.aside
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	for n: String in str(Main.args.get("spots", "millbrook,lanternroot,marsh,jungle")).split(","):
		var p := place(n)
		await tp(p.x, p.z)
		await secs(1.0)
		var trees := []
		for i in 9:
			A._gather(p + Vector3((i % 3 - 1) * 22.0, 5.0, (i / 3 - 1) * 22.0))
			for q: Array in A._near: if not trees.has(q) and q[3] > 0.8: trees.append(q)
		say("%s: %d plants large enough about it" % [n, trees.size()])
		if trees.is_empty(): continue
		var worst := 0.0
		for i in 9:
			var t := Time.get_ticks_usec()
			A._gather(p + Vector3((i % 3 - 1) * 22.0, 5.0, (i / 3 - 1) * 22.0))
			worst = maxf(worst, Time.get_ticks_usec() - t)
		A._gather(World.eye)
		var t0 := Time.get_ticks_usec()
		for i in 200: A.tick(World.eye, 0.0, false)
		say("  our own code: %.3f ms a frame with %d plants near; %.2f ms at the most when the eye has gone a metre and a half" % [(Time.get_ticks_usec() - t0) / 200000.0, A._near.size(), worst / 1000.0])
		for i in many:
			var q: Array = trees[dice.randi() % trees.size()]
			var yaw := dice.randf() * TAU
			var on := Vector2(sin(yaw), cos(yaw))
			var far := dice.randf_range(6.0, 13.0)
			var side := (1.0 if dice.randf() < 0.5 else -1.0) * (float(q[2]) + dice.randf_range(-0.6, 1.6))
			var eye := Vector2(q[1].x, q[1].z) - on * 1.5 + Vector2(on.y, -on.x) * side
			await tp(eye.x + on.x * far, eye.y + on.y * far)
			main.view.yaw = yaw
			hero().yaw = yaw
			main.view.want = far
			main.view.far = far
			_walls(false)
			await secs(1.0)
			_walls(false)
			await get_tree().process_frame
			var was := _walled(A)
			await pic("%s_%d_before" % [n, i])
			if Main.args.has("cost"):
				var ms := [INF, INF, INF, INF]      # twice over: the quietest of eight rounds each way
				for j in 32:
					_walls(j % 2 == 1)
					ms[j / 16 * 2 + j % 2] = minf(ms[j / 16 * 2 + j % 2], await card(6))
				say("  %s %d: the card %.2f before, %.2f after; once more %.2f, %.2f" % ([n, i] + ms))
			_walls(true)
			await get_tree().process_frame
			say("  %s %d: %d of 55 rays before, %d after; %d plants gone" % [n, i, was, _walled(A), A.gone.size()])
			await pic("%s_%d" % [n, i])
			main.view.yaw += PI * 0.5
			await secs(1.0)
			var worst_ := 0
			for w: Array in A._near: if A.gone.get(Vector2(w[0].x, w[0].z), [0.0])[0] < 0.9: worst_ = maxi(worst_, A._covers(w, World.eye, A._rays(View.cam), A.near * World.eye.distance_to(World.walkers[0] + Vector3(0, 1.2, 0))))
			want(worst_ <= A.wall or A.gone.size() == A.MOST, "a second after a turn of the eye no plant stands before it (%d rays, %d gone)" % [worst_, A.gone.size()])
		await tp(-60.0, 1160.0)
		await secs(1.5)
		want(A.gone.size() <= 3, "what he has left stands again (%d gone)" % A.gone.size())

## walk=60: he runs so many seconds through each of the places, straight on; how many plants go in a minute, and how much of the picture each covers as it begins to go, for several limits.
func _walk(long: float) -> void:
	var A: Plants.Aside = Plants.it.aside
	for lim: Array in [[0.6, 2], [0.5, 3], [0.5, 5], [0.4, 3]]:
		A.near = lim[0]
		A.wall = lim[1]
		for n: String in str(Main.args.get("spots", "sunwood,lanternroot,marsh,jungle")).split(","):
			var p := place(n)
			var goes := []
			for way in 2:
				var on := Vector2.from_angle(way * 2.1 + 0.7)
				await tp(p.x, p.z)
				await secs(0.5)
				var had := A.gone.duplicate()
				for i in int(long / 2.0 / F):
					var at := Vector2(p.x, p.z) + on * i * F * 7.0
					hero().place(Vector3(at.x, World.height(at.x, at.y), at.y), atan2(on.x, on.y))
					main.view.yaw = hero().yaw
					await step()
					for k: Vector2 in A.gone: if not had.has(k):
						had[k] = true
						var rays := A._rays(View.cam)
						for q: Array in A._near: if q[0].x == k.x and q[0].z == k.y:
							var c := 0
							for j in rays.size(): if j % A.WIDE != 0 and j % A.WIDE != A.WIDE - 1: c += mini(1, A._covers(q, World.eye, PackedVector3Array([rays[j]]), 200.0))
							goes.append(c / 45.0 * 100.0)
			var sum: float = goes.reduce(func(x: float, y: float) -> float: return x + y, 0.0)
			say("limit %.1f of the way, %d rays; %s: %.1f plants a minute go; each covers %.0f %% of the picture as it begins, the largest %.0f %%" % [A.near, A.wall, n, goes.size() / long * 60.0, sum / maxi(1, goes.size()), goes.max() if goes.size() else 0.0])

## worst=-60:1160:180: near that place and looking about that way, where a crown darkens most of one side of the picture and leaves him free; that view before, a quarter, half and three quarters through the fading, and after; then ten pictures
## of a run past it, a tenth of a second apart.
func _worst(w: String) -> void:
	var A: Plants.Aside = Plants.it.aside
	var c := Vector2(float(w.get_slice(":", 0)), float(w.get_slice(":", 1)))
	World.at_hour(float(Main.args.get("hour", 9.1)))
	await tp(c.x, c.y)
	await secs(1.0)
	_walls(false)
	var best := []
	var most := -1.0
	for far: float in [9.0, 11.0]:
		for turn: float in [-15.0, 0.0, 15.0]:
			var yaw := deg_to_rad(float(w.get_slice(":", 2)) + turn)
			for j in range(-9, 10):
				for i in range(-9, 10):
					var at := c + Vector2(i, j) * 1.6
					var on := Vector2(sin(yaw), cos(yaw))
					var eye := Vector3(at.x - on.x * far * 0.95, World.height(at.x, at.y) + 1.4 + far * 0.30, at.y - on.y * far * 0.95)
					if eye.y < World.height(eye.x, eye.z) + 1.0: continue
					A._gather(eye)
					var b := Basis(Vector3.UP, yaw + PI) * Basis(Vector3.RIGHT, -0.3)
					var up := tan(deg_to_rad(View.cam.fov) * 0.5)
					var got := 0.0
					var one := 0.0      # a single plant has to be the wall
					for q: Array in A._near:
						if q[3] < 1.5: continue
						var side := 0.0
						for x: float in [-0.95, -0.8, -0.65, -0.5, -0.12, 0.0, 0.12]:
							for y: float in [-0.6, 0.0, 0.6]:
								var hit := A._covers(q, eye, PackedVector3Array([(b * Vector3(x * 2.39 * up, y * up, -1.0)).normalized()]), far * A.near)
								if x < -0.3: side += hit
								else: got -= hit
						one = maxf(one, side)
					got += one
					if got > most:
						most = got
						best = [at, yaw, far]
	say("the worst view near %s: he at %.1f, %.1f, looking %.0f degrees, the eye %.0f m off; the left covered by %.0f of 12" % [w, best[0].x, best[0].y, rad_to_deg(best[1]), best[2], most])
	await tp(best[0].x, best[0].y)
	main.view.yaw = best[1]
	hero().yaw = best[1]
	main.view.pitch = 0.3
	main.view.want = best[2]
	main.view.far = best[2]
	await secs(1.5)
	await pic("a_before")
	Plants.Aside.on = true
	var n := 0
	for q: float in [0.25, 0.5, 0.75, 1.0]:
		while n < 90 and (A.gone.is_empty() or A.gone.values().map(func(g: Array) -> float: return g[0]).min() < q - 0.02):
			await step()
			n += 1
		await pic("b_%d" % roundi(q * 100.0))
	say("gone %s after %d steps" % [A.gone, n])
	hold("forward")
	for i in 10:
		await step(6)
		await pic("c_run_%d" % i)
	let("forward")

func _walled(A: Plants.Aside) -> int:
	var most := 0
	for q: Array in A._near:
		if A.gone.get(Vector2(q[0].x, q[0].z), [0.0])[0] > 0.9: continue
		most += A._covers(q, World.eye, A._rays(View.cam), A.near * World.eye.distance_to(World.walkers[0] + Vector3(0, 1.2, 0)))
	return most

## Round after round: as it is, then with each thing left out. Of every state the quietest round counts: the others on the card only ever add to it.
func _pieces(n: String) -> void:
	var W := _what()
	var names: Array = Array(str(Main.args.what).split(",")) if Main.args.has("what") else W.keys()
	var rounds := int(Main.args.get("rounds", 5))
	var least := {}      # of each state, for each way
	for turn in 4:
		main.view.yaw = turn * TAU / 4.0 + 0.4
		await secs(0.4)
		var way := {}
		for r in rounds:
			way[""] = minf(way.get("", INF), await card())
			for w: String in names:
				var back: Callable = W[w].call()
				way[w] = minf(way.get(w, INF), await card())
				back.call()
		for w: String in way:
			if not least.has(w): least[w] = []
			least[w].append(way[w])
		var I := func(t: int, i: int) -> int: return get_viewport().get_render_info(t, i)
		say("  %s, way %d, shut in by wood %.2f: %.2f M corners drawn in %d calls; for shadows %.2f M in %d" % [n, turn, shut(World.eye), I.call(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1e6, I.call(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
			I.call(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1e6, I.call(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)])
	var mean := func(w: String) -> float: return least[w].reduce(func(x: float, y: float) -> float: return x + y, 0.0) / 4.0
	var each := func(w: String) -> String: return ", ".join(least[w].map(func(x: float) -> String: return "%.2f" % x))
	say("%s: %.2f ms for the card as it is   (%s)" % [n, mean.call(""), each.call("")])
	names = names.duplicate()
	names.sort_custom(func(x: String, y: String) -> bool: return mean.call(x) < mean.call(y))
	for w: String in names: say("    %-14s %.2f, %+.2f   (%s)" % [w, mean.call(w), mean.call(w) - mean.call(""), each.call(w)])

## Pictures of the same moment, as it is and with each of `pics` left out.
func _pics(n: String) -> void:
	var W := _what()
	for turn in 2:
		main.view.yaw = turn * 2.2 + 0.4
		await secs(0.6)
		await pic("%s_%d_as_is" % [n, turn])
		for w: String in str(Main.args.pics).split(","):
			var back: Callable = W[w].call()
			await pic("%s_%d_%s" % [n, turn, w])
			back.call()

## Over the border from the sun of Sunblossom into the shade of Moonwhisper and back, at the fastest mount's pace: what the frames about the switch of the shadows' edges take.
func _cross() -> void:
	const PIPES := [Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION]
	World.at_hour(12.0)
	var a := place("sunwood")
	var b := World.spot("elder_grove")
	var way := Vector2(b.x - a.x, b.z - a.z)
	await tp(a.x, a.z)
	await secs(3.0)
	real = true
	for trip in 2:
		var all: Array = []      # [ms, coarse, ways of drawing made so far]
		var gone := 0.0
		while gone < way.length():
			var t := Time.get_ticks_usec()
			var at := Vector2(a.x, a.z) + way.normalized() * (gone if trip == 0 else way.length() - gone)
			hero().place(Vector3(at.x, World.height(at.x, at.y), at.y), atan2(way.x, way.y) + trip * PI)
			main.view.yaw = hero().yaw
			await step()
			var ms := (Time.get_ticks_usec() - t) / 1000.0      # with the game's own step in it
			var made := 0
			for k: int in PIPES: made += int(Performance.get_monitor(k))
			all.append([ms, Sky3.it._coarse, made])
			gone += 17.5 * F
		var l: Array = all.map(func(q: Array) -> float: return q[0])
		l.sort()
		say("trip %d: %d frames over %.0f m, the middle one %.1f ms, one in a hundred over %.1f, the longest %.1f" % [trip, all.size(), way.length(), l[l.size() / 2], l[int(l.size() * 0.99)], l[-1]])
		for i in range(1, all.size()): if all[i][1] != all[i - 1][1]:
			var near := all.slice(maxi(0, i - 3), i + 30)
			say("    edges %s at frame %d: the longest of the 33 frames about it %.1f ms; ways of drawing made in them: %d" % ["simple" if all[i][1] else "fine", i, near.map(func(q: Array) -> float: return q[0]).max(), near[-1][2] - near[0][2]])
