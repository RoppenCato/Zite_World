extends Bot
## What is seen of the three mounts and of the step aside: called, running (from his own eye, from the side, from 60 and 120 metres), leaving; by day and by night. Owner: Stan.
##   sh tools/play.sh ride C:/folder [ground=grass,night,sand,snow] [only=moonstag,emberlion,starwyrm,dodge] [cost=1: what they cost the card, W=3440 H=1440 before it]
## ARGS W=1600 H=900 hud=0 most=900

const AT := {"grass": [20, 1080, 0, 10.0], "night": [20, 1080, 0, 23.0], "sand": [700, 110, 60, 12.0], "snow": [-812, -1090, 200, 12.0]}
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
	var only := str(Main.args.get("only", "moonstag,emberlion,starwyrm,dodge")).split(",")
	for id: String in str(Main.args.get("ground", "grass,night")).split(","):
		for m: String in ALL: if m in only: await _rides(id, m)
		if "dodge" in only: await _dodges(id)

func _stand(id: String) -> void:
	var q: Array = AT[id]
	World.at_hour(q[3])
	await tp(q[0], q[1])
	Mobs.clear()
	main.view.yaw = deg_to_rad(q[2])
	hero().yaw = main.view.yaw
	await step(30)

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

func _dodges(id: String) -> void:
	for c: String in ["warrior", "magician"]:
		if c == "warrior": warrior(60)
		else: magician(60)
		await _stand(id)
		var h := hero()
		var w := _way().cross(Vector3.UP)
		var from := h.at
		Fx.play("dodge", {"unit": h, "way": w, "far": 4.5, "t": 0.3})
		for i in 14:
			if i < 9: h.at = from + w * 4.5 * (i + 1) / 9.0
			await step()
			if i in [3, 8, 12]: await pic("dodge_%s_%s_%02d" % [c, id, i])

## With it and without, in short turns; of both the quiet tenth, for others use the card too.
func _cost(n: String) -> void:
	var view := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	real = true
	var l := {true: [], false: []}
	for i in 240:
		var on := i / 12 % 2 == 0
		for e in Fx.it.ones: for p in e.parts: RenderingServer.instance_set_visible(p.r, on)
		RenderingServer.instance_set_visible(Fx.it._mi, on)
		for q in Fx.it._trails: if q.one: RenderingServer.instance_set_visible(q.r, on)
		await step()
		var m := RenderingServer.viewport_get_measured_render_time_gpu(view)
		if i % 12 > 5 and m > 0.0: l[on].append(m)
	for k: bool in l: l[k].sort()
	RenderingServer.instance_set_visible(Fx.it._mi, true)
	var w: float = l[true][l[true].size() / 10]
	var o: float = l[false][l[false].size() / 10]
	say("%s costs: %.2f ms with it, %.2f without; the middle ones %.2f and %.2f, of %d pictures" % [n, w, o, l[true][l[true].size() / 2], l[false][l[false].size() / 2], l[true].size()])
	want(w - o < 1.0, "%s costs less than 1 ms: %.2f" % [n, w - o])
	real = false
