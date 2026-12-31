extends Bot
## What is seen of the three mounts and of the step aside: called, running (from his own eye, from the side, from 60 and 120 metres), leaving; by day and by night. Owner: Stan.
##   sh tools/play.sh ride C:/folder [ground=grass,night,sand,snow,town,shallow] [only=moonstag,emberlion,starwyrm,dodge,red] [boss=gorrok: out of whose blow] [cost=1: what they cost the card, W=3440 H=1440 before it]
## ARGS W=1600 H=900 hud=0 most=900

const AT := {"grass": [20, 1080, 0, 10.0], "night": [20, 1080, 0, 23.0], "sand": [700, 110, 60, 12.0], "snow": [-812, -1090, 200, 12.0], "town": ["aurenhal"], "shallow": ["wet"]}      # shallow: the nearest water to the first camp in which he rides ten metres at 0.3 to 0.9 m deep
const ALL := ["moonstag", "emberlion", "starwyrm"]
var cam: Camera3D

func play() -> void:
	Save.began = true
	Camps.on = false
	Ui.it.hud.unseen = true
	warrior(60)
	Mobs.peace = true
	World.set_weather("clear", true)
	cam = Camera3D.new()
	cam.fov = 50.0
	for k: String in ["far", "near", "environment", "attributes"]: cam.set(k, View.cam.get(k))
	add_child(cam)
	var only := str(Main.args.get("only", "moonstag,emberlion,starwyrm,dodge,red")).split(",")
	for id: String in str(Main.args.get("ground", "grass,night")).split(","):
		for m: String in ALL: if m in only: await _rides(id, m)
		if "dodge" in only: await _dodges(id)
	if "red" in only: for c: String in ["warrior", "magician"]: await _red(c)

func _stand(id: String) -> void:
	var q: Array = AT[id]
	if q.size() == 1: q = _found(q[0])
	World.at_hour(q[3])
	await tp(q[0], q[1])
	Mobs.clear()
	main.view.yaw = deg_to_rad(q[2])
	hero().yaw = main.view.yaw
	await step(30)

## A town's middle, looking the way he comes in; or shallow water with room to ride.
func _found(w: String) -> Array:
	if w != "wet":
		var s := World.spot(w)
		return [s.x, s.z, rad_to_deg(World.turn(w)), 12.0]
	var from := World.spot("start")
	for far in range(20, 900, 6):
		for k in 48:
			var a := TAU * k / 48.0
			var p := from + Vector3(sin(a), 0, cos(a)) * far
			for t in 8:
				var u := Vector3(sin(TAU * t / 8.0), 0, cos(TAU * t / 8.0))
				var ok := true
				for i in 9:
					var z := p + u * i * 2.0
					var deep := World.water(z.x, z.z) - World.height(z.x, z.z)
					if deep < 0.3 or deep > 0.9: ok = false
					if not ok: break
				if ok:
					say("shallow water at %.0f, %.0f" % [p.x, p.z])
					return [p.x, p.z, 45.0 * t, 12.0]
	return AT.grass

func _way() -> Vector3: return Vector3(sin(hero().yaw), 0, cos(hero().yaw))

## From the side, so many metres off, a little before him.
func _side(n: String, far: float, up: float) -> void:
	var f := _way()
	var p := hero().at + f.cross(Vector3.UP) * far - f * far * 0.35
	cam.look_at_from_position(Vector3(p.x, maxf(World.height(p.x, p.z), hero().at.y) + up, p.z), hero().at + Vector3(0, 1.2, 0) - f * minf(4.0, far * 0.3))
	cam.make_current()
	await pic(n)
	View.cam.make_current()

func _rides(id: String, m: String) -> void:
	await _stand(id)
	var full := "mount_" + m
	var n := "%s_%s" % [m, id]
	Mounts.owned[full] = true
	Folk.mount(full)
	await secs(0.5)
	await pic(n + "_0calls")
	await secs(0.35)
	await pic(n + "_1soon")
	await secs(0.2)
	await pic(n + "_1sooner")
	for i in 40:
		if Mounts.on == full: break
		await step()
	if not want(Mounts.on == full, "%s: he sits on it" % n): return
	await step(5)
	await pic(n + "_2here")
	await secs(0.5)
	await pic(n + "_3here")
	await secs(1.5)
	hold("forward")
	await secs(1.0)
	if Main.args.has("cost"): await _cost(n)
	await secs(1.0)
	await pic(n + "_4runs")
	await _side(n + "_5side", 8.5, 2.4)
	await secs(0.35)
	await _side(n + "_6side", 11.0, 4.0)
	await _side(n + "_7far", 60.0, 14.0)
	await _side(n + "_8farther", 110.0, 34.0)
	act("jump")
	await secs(0.35)
	await _side(n + "_9leaps", 9.5, 2.4)
	let("forward")
	say("%s: %d parts made so far, %d alive, %d effects" % [n, Fx.it.made, Fx.it.ones.reduce(func(a: int, e: FxOne) -> int: return a + e.parts.size(), 0), Fx.it.ones.size()])
	await secs(1.0)
	Folk.mount("")
	await step(6)
	await pic(n + "_9gone")
	await secs(3.0)
	want(Fx.it.ones.filter(func(e: FxOne) -> bool: return "_mount_" in e.id).is_empty(), "%s: nothing is left of it" % n)

## Neil's own dodge, by the key: out of a run, forward and to the side, seen from his own eye and from the side.
func _dodges(id: String) -> void:
	for c: String in ["warrior", "magician"]:
		if c == "warrior": warrior(60)
		else: magician(60)
		for way: String in ["forward", "right", "back"]:
			await _stand(id)
			hero().dash_wait = 0.0
			hold(way)
			await secs(0.6)
			await _dodge("dodge_%s_%s_%s" % [c, id, way], way != "right")
			let(way)
			await secs(1.0)
			want(_seen() == 0, "%s %s: nothing is left of it" % [c, way])

func _seen() -> int: return Fx.it.ones.filter(func(e: FxOne) -> bool: return e.id == "dodge").size()

func _dodge(n: String, aside := false) -> void:
	var from := hero().at
	act("dodge")
	await step()
	want(not hero().dash.is_empty(), n + ": he dodges")
	want(_seen() == 1, n + ": and it is seen once")
	for i in 14:
		await step()
		if not i in [2, 6, 11]: continue
		if aside: await _side("%s_%02d" % [n, i], 6.0, 1.6)
		else: await pic("%s_%02d" % [n, i])
	say("%s: he came %.1f m" % [n, hero().at.distance_to(from)])

## Out of the red of a boss's blow: he waits in it until it is about to fall.
func _red(c: String) -> void:
	if c == "warrior": warrior(60)
	else: magician(60)
	World.at_hour(12.0)
	Mobs.peace = false
	Trial.watches = true
	Trial.hand = 1.0
	var b := Trial.boss(str(Main.args.get("boss", "gorrok")))
	if not want(b != null, "there is a boss"): return
	var h := hero()
	h.place(b.at + (h.at - b.at).normalized() * (b.r + 5.0), h.yaw)
	main.view.yaw = h.yaw
	Combat.aim_at(b)
	Combat.harm(Combat.hero, b, 1.0)
	var done := false
	for i in 1800:
		await step()
		Combat.hero.hp = Combat.hero.hp_max
		h.dash_wait = 0.0
		if Trial.danger(h.at) <= 0.0 or not Trial.reds.any(func(r: Dictionary) -> bool: return r.h != null and r.until - Mobs.clock < 0.25): continue
		await pic("red_%s_0" % c)
		hold("right")
		await _dodge("red_" + c)
		let("right")
		say("red_%s: he has %.0f of %.0f" % [c, Combat.hero.hp, Combat.hero.hp_max])
		done = true
		break
	want(done, "red_%s: a blow was told on the ground" % c)
	Trial.watches = false
	Trial.reds.clear()
	Mobs.peace = true
	Mobs.clear()

## With it and without, in a hundred short turns, riding round in a circle; each turn against the two beside it, for others use the card too.
func _cost(n: String) -> void:
	var view := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	real = true
	var turns: Array[float] = []
	var l: Array[float] = []
	for i in 1010:
		var on := i / 10 % 2 == 1
		main.view.yaw += 0.02
		for e in Fx.it.ones: for p in e.parts: RenderingServer.instance_set_visible(p.r, on)
		RenderingServer.instance_set_visible(Fx.it._mi, on)
		for q in Fx.it._trails: if q.one: RenderingServer.instance_set_visible(q.r, on)
		await step()
		var m := RenderingServer.viewport_get_measured_render_time_gpu(view)
		if i % 10 > 3 and m > 0.0: l.append(m)
		if i % 10 == 9:
			l.sort()
			turns.append(l[l.size() / 2] if not l.is_empty() else 0.0)
			l.clear()
	RenderingServer.instance_set_visible(Fx.it._mi, true)
	real = false
	var more: Array[float] = []
	var less: Array[float] = []
	for i in range(1, turns.size() - 1, 2):
		more.append(turns[i] - (turns[i - 1] + turns[i + 1]) * 0.5)
		less.append((turns[i - 1] + turns[i + 1]) * 0.5)
	more.sort()
	less.sort()
	var k := more.size()
	say("%s costs: %.2f ms more than %.2f without it; half of the %d turns lie between %.2f and %.2f" % [n, more[k / 2], less[k / 2], k, more[k / 4], more[k * 3 / 4]])
	want(more[k / 2] < 1.0, "%s costs less than 1 ms: %.2f" % [n, more[k / 2]])
