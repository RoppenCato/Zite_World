extends Bot
## Into each of the ten towns on a mount, along its road, in real time: does a frame of our own code stand out, in which part, and what was made in it?
##     T=520 MOST=500 sh tools/play.sh towns C:/folder        towns=saffra,gullsrest  order=1 (the other way round: what is read for the first time lies in another town)  most_ms=8  far=420
## The first of a kind is read only once in a run, so a second ride in the same run is an easier one: judge by several runs with another order.
## stand=180: he only stands at the first town's road for so many seconds: what comes then comes with the clock and not with the way; and a plain loop tells how often the machine holds us up.
## A frame over most_ms of our own code is a fault only with strict=1. Owner: Keith.

const PACE := 14.0      # pace=17.5: the fastest mount there is
const PIPES := [Performance.PIPELINE_COMPILATIONS_CANVAS, Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION]
var _t := 0
var _p := {}

func play() -> void:
	magician(60)
	Combat.lay(Combat.hero, {"id": "straw", "undying": true, "hidden": true})
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = int(Main.args.get("fps", "0"))      # fps=30: as on a weak computer
	await _figures()
	Mounts.owned["mount_emberlion"] = true
	Mounts._get_on("mount_emberlion")
	var names: Array = Array(str(Main.args.towns).split(",")) if Main.args.has("towns") else Zones.hubs().map(func(h: Dictionary) -> String: return h.id)
	match int(Main.args.get("order", "0")):
		1: names.reverse()
		2: names = names.slice(5) + names.slice(0, 5)
	var most := float(Main.args.get("most_ms", "8"))
	var table: Array[String] = []
	for n: String in names:
		var way := road(n, float(Main.args.get("far", "420")) + (180.0 if n == "aurenhal" else 0.0))
		if way.size() < 2:
			say("!! no road goes into %s" % n)
			continue
		await tp(way[0].x, way[0].y, way[1].x, way[1].y)
		await secs(1.0)
		for i in 90: await get_tree().process_frame
		var all := await ride(way)
		if not is_inside_tree(): return
		var ours: Array = all.map(func(q: Array) -> float: return q[1])
		ours.sort()
		var over := all.filter(func(q: Array) -> bool: return q[1] > most)
		var line := "%-12s %4d frames; our own code: the middle one %4.1f ms, one in a hundred over %4.1f, the longest %4.1f; over %.0f ms: %d; the longest whole frame %.0f" % [n, all.size(), ours[ours.size() / 2], ours[int(ours.size() * 0.99)], ours[-1], most, over.size(), all.map(func(q: Array) -> float: return q[0]).max()]
		say(("!! " if over.size() and Main.args.has("strict") else "") + line)
		all.sort_custom(func(a: Array, b: Array) -> bool: return a[1] > b[1])
		for q: Array in all.slice(0, 4):
			var P: Dictionary = q[2]
			var k := P.keys()
			k.sort_custom(func(a: String, b: String) -> bool: return P[a] > P[b])
			say("      %5.1f ms, %3.0f m before it: %s | %s" % [q[1], q[4], ", ".join(k.slice(0, 4).map(func(a: String) -> String: return "%s %.1f" % [a, P[a]])), ", ".join(q[3].slice(0, 14)) if q[3].size() else "nothing made"])
		var worst := {}
		for q: Array in all: for k: String in q[2]: worst[k] = maxf(worst.get(k, 0.0), q[2][k])
		var w := worst.keys()
		w.sort_custom(func(x: String, y: String) -> bool: return worst[x] > worst[y])
		say("      the dearest frame of each part: %s" % ", ".join(w.slice(0, 9).map(func(k: String) -> String: return "%s %.1f" % [k, worst[k]])))
		for q: Array in all.filter(func(q: Array) -> bool: return q[0] > 35.0): say("      a whole frame of %.0f ms (%.1f ours), %.0f m before it, %.0f s into the run; ways of drawing made in it: %d; the card's memory %s; weather %s | %s" % [q[0], q[1], q[4], q[6], q[5], q[7], Weather.kind if Weather.kind else "as the zone has it", ", ".join(q[3].slice(0, 6))])
		var late := []
		for q: Array in all: for m: String in q[3]: if m.begins_with("LATE"): late.append(m.trim_prefix("LATE "))
		say("      made when it could already be seen: %s" % (", ".join(late.slice(0, 12)) if late else "nothing"))
		say("      the land: plants that were late in %d frames, by %.0f m at most (%s); grass in %d, by %.1f m" % _late)
		table.append("| %s | %.1f | %d |" % [n, ours[-1], over.size()])
	for l in table: say(l)
	if _loops:
		var mid := _loops.duplicate()
		mid.sort()
		say("a plain loop: the middle one %.1f ms, the longest %.1f; %d of %d were held up for more than 6 ms" % [mid[mid.size() / 2], mid[-1], _loops.filter(func(q: float) -> bool: return q > mid[mid.size() / 2] + 6.0).size(), _loops.size()])

## Folk reads all figures while the title stands: he waits for that before he rides, as a player does, and says how long it took and what the longest frame of it was.
func _figures() -> void:
	var many := Folk._figures.size()
	var most := 0.0
	var from := Time.get_ticks_msec()
	while (Folk._figure != "" or Folk._figures.size()) and Time.get_ticks_msec() - from < 60000:
		var t := Time.get_ticks_usec()
		_step(0.016)
		await get_tree().process_frame
		most = maxf(most, (Time.get_ticks_usec() - t) / 1000.0)
	say("%d figures read in %.1f s, the longest whole frame of it %.0f ms" % [many, (Time.get_ticks_msec() - from) / 1000.0, most])

## The way into a town, from so far out to its middle: the longest road that ends there.
func road(hub: String, far: float) -> PackedVector2Array:
	var h := Zones.one(hub)
	var mid := Vector2(float(h.x), float(h.z))
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/land/roads.json"))
	var best := PackedVector2Array()
	var least := 0.0
	for r: Dictionary in d.roads:
		if r.kind != "road": continue
		var l := PackedVector2Array()
		for p: Array in r.pts: l.append(Vector2(float(p[0]), float(p[2])))
		for back: bool in [false, true]:
			var q := l.duplicate()
			if back: q.reverse()
			if q[0].distance_to(mid) > float(h.r) + 20.0: continue
			var long := 0.0
			for i in range(1, q.size()): long += q[i].distance_to(q[i - 1])
			if long <= least: continue
			least = long
			best = q
	if best.is_empty(): return best
	var o := PackedVector2Array([mid])
	var gone := 0.0
	for p in best:
		gone += p.distance_to(o[-1])
		if p.distance_to(o[-1]) > 0.1: o.append(p)
		if gone > far: break
	o.reverse()
	return o

## Always the same small work, 1 to 2 ms: when it takes 6 ms longer the machine had something else to do. So often as that happens here it happens to the game too.
var _loops: Array[float] = []
func _loop() -> void:
	var t := Time.get_ticks_usec()
	var x := 0.0
	for i in 30000: x += sin(i)
	_loops.append((Time.get_ticks_usec() - t) / 1000.0)

## What lies on the card, in MB: all of it, buffers.
func _card() -> String: return "%.0f, %.0f" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576.0]

func _took(what: String) -> void:
	var now := Time.get_ticks_usec()
	_p[what] = _p.get(what, 0.0) + (now - _t) / 1000.0
	_t = now

## Main.step, part by part.
func _step(dt: float) -> void:
	_p = {}
	_t = Time.get_ticks_usec()
	main.clock += dt
	main.view.look(main.hands.turn)
	Combat.tick(dt)
	main.hero.tick(dt)
	_took("hero")
	Mobs.tick(dt)
	_took("mobs")
	Folk.tick(dt)
	_took("folk")
	Bits.it.tick(dt)
	main.fx.tick(dt)
	Feel.it.after(dt)
	_took("effects")
	World.walkers = main._walkers()
	World.dear.clear()
	World.step(dt, main.view.cam.global_position)
	for k: String in World.dear: _p["world " + k] = World.dear[k]
	_t = Time.get_ticks_usec()
	Places.tick(dt, main.view.cam.global_position)
	_took("places")
	main.view.tick(dt, main.hero)
	_took("view")
	Score.tick(dt)
	Snd.step(dt)
	_took("sound")
	Ui.step(dt)
	main.hands.done()
	_took("boards")

## Whether the land keeps up: blocks of plants that he could see and that do not stand yet, and squares of grass within its reach that are not laid. [frames with such a block, how many metres too near the worst was, which, frames with such a square, how many metres]
var _late := [0, 0.0, "", 0, 0.0]
func _land() -> void:
	var eye := World.eye
	var n := false
	for q: Array in Plants.it._todo:
		var id: Vector3i = q[1]
		var k := Plants.kinds[id.x]
		var x := Land.x0 + id.y * Plants.B
		var z := Land.x0 + id.z * Plants.B
		var d := Vector2(maxf(maxf(x - eye.x, eye.x - x - Plants.B), 0.0), maxf(maxf(z - eye.z, eye.z - z - Plants.B), 0.0)).length()
		var seen := (k.near * 1.16 + 4.0 if k.pic >= 0 else k.near * 0.97) - d
		if seen > 0.0 and not Plants.it._have.has(id):
			n = true
			if seen > _late[1]:
				_late[1] = seen
				_late[2] = k.id
	if n: _late[0] += 1
	n = false
	for r: Grass.Ring in World._parts["grass"]._rings:
		var side: float = r.o.side
		var far: float = (r.mat.get_shader_parameter("ring") as Vector4).w * 0.97      # past that nothing stands of it
		var m := ceili(far / side)
		for j in range(floori(eye.z / side) - m, floori(eye.z / side) + m + 1):
			for i in range(floori(eye.x / side) - m, floori(eye.x / side) + m + 1):
				var x := i * side
				var z := j * side
				var d := Vector2(maxf(maxf(x - eye.x, eye.x - x - side), 0.0), maxf(maxf(z - eye.z, eye.z - z - side), 0.0)).length()
				if d >= far or r.have.has(Vector2i(i, j)) or (Vector2(x + side * 0.5, z + side * 0.5) - Vector2(eye.x, eye.z)).dot(Vector2(sin(hero().yaw), cos(hero().yaw))) < 0.0: continue
				if Vector2(maxf(absf(x - eye.x), absf(x + side - eye.x)), maxf(absf(z - eye.z), absf(z + side - eye.z))).length() < r.o.from * r.reach: continue
				if World._parts["grass"]._soil(x, z, side).x <= (0.0 if r.o.what == "pebble" else 0.6): continue
				n = true
				_late[4] = maxf(_late[4], far - d)
	if n: _late[3] += 1

## [whole, ours, parts, made, metres still to go], a frame each.
func ride(way: PackedVector2Array) -> Array:
	var all: Array = []
	_late = [0, 0.0, "", 0, 0.0]
	Plants.ahead = not Main.args.has("no_ahead")
	var left := 0.0
	for i in range(1, way.size()): left += way[i].distance_to(way[i - 1])
	var i := 1
	var at := way[0]
	var was := Time.get_ticks_usec()
	var known := {}
	for u in Mobs.list: known[u.get_instance_id()] = true
	var there := {}
	for p: Person in Folk.people.values(): if p.node: there[p.id] = true
	var towns := Streets.towns.size()
	var files := {}
	for q: String in Snd.it.streams: files[q] = true
	Places.told = []
	Places.tells = true
	var built := 0
	for k in PIPES: built += int(Performance.get_monitor(k))
	while i < way.size():
		var now := Time.get_ticks_usec()
		var dt := minf((now - was) / 1e6, 0.1)
		was = now
		var go := 0.0 if Main.args.has("stand") else float(Main.args.get("pace", PACE)) * dt
		if Main.args.has("stand") and played > float(Main.args.stand): break
		while i < way.size() and go > 0.0:
			var d := at.distance_to(way[i])
			var s := minf(d, go)
			at = at.move_toward(way[i], s)
			go -= s
			left -= s
			if d <= s + 0.001: i += 1
		var to := way[mini(i, way.size() - 1)] - at
		var yaw := atan2(to.x, to.y) if to.length() > 0.2 else hero().yaw
		hero().place(Vector3(at.x, World.floor_at(at.x, at.y, World.height(at.x, at.y) + 1.2), at.y), lerp_angle(hero().yaw, yaw, 1.0 - exp(-4.0 * dt)))
		main.view.yaw = hero().yaw
		Input.flush_buffered_events()
		main.hands.read(dt)
		var t0 := Time.get_ticks_usec()
		_step(dt)
		var ours := (Time.get_ticks_usec() - t0) / 1000.0
		_land()
		if Main.args.has("stand"): _loop()
		var made: Array = Places.told.duplicate()
		Places.told.clear()
		for u in Mobs.list: if not known.has(u.get_instance_id()):
			known[u.get_instance_id()] = true
			made.append("mob " + str(u.id))
		for p: Person in Folk.people.values(): if (p.node != null) != there.has(p.id):
			if p.node:
				there[p.id] = true      # late is not who steps out at his own door
				made.append("%sperson %s (%s) at %.0f m" % ["LATE " if p.d < Person.FAR - 6.0 and not (p is Passer and p._in != 0.0) else "", p.id, p.row.model, p.d])
			else: there.erase(p.id)
		if Snd.it.streams.size() != files.size():
			for q: String in Snd.it.streams: if not files.has(q):
				files[q] = true
				made.append("sound " + q)
		if Streets.towns.size() != towns:
			towns = Streets.towns.size()
			made.append("the ways of a town begun")
		await get_tree().process_frame
		if not is_inside_tree(): return all
		var pipes := 0
		for k in PIPES: pipes += int(Performance.get_monitor(k))
		all.append([(Time.get_ticks_usec() - now) / 1000.0, ours, _p, made, left, pipes - built, played, _card()])
		built = pipes
		if all[-1][0] > 35.0: print("LONG %.0f ms, %.0f m before it" % [all[-1][0], left])      # at once, so that with FLAGS=--verbose it stands among what the engine tells
		played += dt
	Places.tells = false
	return all
