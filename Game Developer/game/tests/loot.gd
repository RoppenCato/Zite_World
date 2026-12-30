extends Bot
## The light of what falls, from the player's own eye: each of the five rarities as it springs out, as it lies there, as it is taken; at noon on grass, sand and snow, and at night. Owner: Stan.
##   sh tools/play.sh loot C:/folder [at=grass,sand,snow,night] [far=1: from 15, 60 and 200 metres as well] [many=1: what twelve on the ground cost] [fly=1: only the flight, of real pieces]; python tools/fx/loot.py C:/folder [sheet.jpg]        how much of it stands out against what is behind it
## ARGS W=1600 H=900 hud=0 most=900

const AT := {"grass": [20, 1080, 180, 12.0], "sand": [700, 110, 90, 12.0], "snow": [-812, -1090, 200, 12.0], "night": [60, 1030, 180, 0.0]}
const NAMES := ["common", "uncommon", "rare", "epic", "legendary"]
const ARC := [[1.2, 0.62], [1.7, 0.74], [2.5, 0.94], [3.4, 1.18], [4.8, 1.60]]      # as src/combat/drops.gd throws them
const LYING := [0.12, 0.45, 0.9, 1.5, 3.0]

func play() -> void:
	Save.began = true
	Camps.on = false
	Ui.it.hud.unseen = true
	warrior(20)
	for id: String in str(Main.args.get("at", "grass,sand,snow,night")).split(","):
		var q: Array = AT[id]
		World.at_hour(q[3])
		await tp(q[0], q[1])
		Mobs.clear()
		main.view.yaw = deg_to_rad(q[2])
		hero().yaw = main.view.yaw
		await step(40)
		if Main.args.has("many"): await _many(id)
		elif Main.args.has("fly"): for best in 5: await _flies(id, best)
		else: for best in 5: await _one(id, best)

func _before(m: float, side := 0.0) -> Vector3:
	var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
	var p := hero().at + f * m + Vector3(-f.z, 0, f.x) * side
	return Vector3(p.x, World.floor_at(p.x, p.z, hero().at.y + 3.0), p.z)

func _one(id: String, best: int) -> void:
	seed(7)
	var n := "%s_%d" % [id, best]
	var a := _before(3.2, 0.6) + Vector3.UP * 0.7
	var b := _before(4.4, 1.9)
	var secs: float = ARC[best][1]
	var o := {"rarity": best, "colour": Items.COLOURS[NAMES[best]]}
	Fx.play("drop_fly", {"from": a, "to": b, "t": secs, "high": ARC[best][0]}.merged(o))
	var t := 0.0
	var shots := [0.10, secs * 0.35, secs * 0.53, secs * 0.62, secs * 0.85]
	while t < secs:
		await step()
		t += F
		if shots.size() and t >= shots[0]:
			shots.pop_front()
			await pic("%s_fly%d" % [n, 5 - shots.size()])
	var g := Fx.play("loot_glow", {"at": b + Vector3.UP * 0.04, "r": 0.5, "scale": 1.0 + best * 0.2}.merged(o))
	t = 0.0
	for s: float in LYING:
		while t < s:
			await step()
			t += F
		await _still("%s_lies%.2f" % [n, s])
	if Main.args.has("far"):
		var was := hero().at
		for m: float in [15.0, 60.0, 110.0]:
			var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
			var p := b - f * m
			await tp(p.x, p.z)
			main.view.yaw = deg_to_rad(AT[id][2])
			await step(20)
			await _still("%s_from%d" % [n, m])
		await tp(was.x, was.z)
		main.view.yaw = deg_to_rad(AT[id][2])
		await step(10)
	g.stop()
	Fx.play("drop_taken", {"at": b + Vector3.UP * 0.6}.merged(o))
	for i in 24:
		await step()
		if i in [3, 8, 19]: await pic("%s_taken%d" % [n, i])
	await step(50)

## A real piece out of a body that fell five metres before him: at these parts of its flight.
func _flies(id: String, best: int) -> void:
	seed(7)
	Drops.lay(_before(5.0, 1.0), Drops.some(NAMES[best], 1), false)
	var e: FxOne = null
	for i in 240:
		for q in Fx.it.ones: if q.id == "drop_fly": e = q
		if e: break
		await step()
	want(e != null, "a piece flies")
	if e == null: return
	for u: float in [0.05, 0.25, 0.42, 0.54, 0.66, 0.85, 0.99, 1.15]:
		while e.t < u * ARC[best][1] and not e.gone: await step()
		if u > 1.0: await step(4)
		await _still("%s_%d_fly%.2f" % [id, best, u], "drop_fly")
	await step(75)
	for q in Drops.list.duplicate(): Drops._gone(q)
	await step(40)

## Twice at the same moment, with it and without it: what differs is what is seen of it.
func _still(n: String, what := "loot_glow") -> void:
	Engine.time_scale = 0.0
	await pic(n)
	for k in 2:
		for e in Fx.it.ones: if e.id == what:
			for q in e.parts: RenderingServer.instance_set_visible(q.r, k == 1)
			for q in e.trails: RenderingServer.instance_set_visible(q.slot.r, k == 1)
		if k == 0: await pic(n + "_no", true)
	Engine.time_scale = 1.0

## Twelve at once: as they fall in a long fight, and twelve legendary ones.
func _many(id: String) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var view := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	for kind: String in ["mixed", "legendary"]:
		var l := []
		for i in 12:
			var best: int = 4 if kind == "legendary" else [0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 3, 4][i]
			l.append(Fx.play("loot_glow", {"at": _before(3.0 + 1.8 * (i % 4), (i / 4 - 1) * 2.6) + Vector3.UP * 0.04, "r": 0.5, "rarity": best, "old": true}))
		await secs(2.0)
		var all := {"none": [], "twelve": []}      # in short turns, and of each the quiet tenth: other programs use the card too
		var cpu := {"none": [], "twelve": []}
		for turn_ in 30:
			var k: String = all.keys()[turn_ % 2]
			for e in Fx.it.ones: if e.id == "loot_glow": for q in e.parts: RenderingServer.instance_set_visible(q.r, k == "twelve")
			for f in 48:
				var t0 := Time.get_ticks_usec()
				if k == "twelve": Fx.it.tick(F)
				cpu[k].append(Time.get_ticks_usec() - t0)
				await get_tree().process_frame
				if f > 7: all[k].append(RenderingServer.viewport_get_measured_render_time_gpu(view))
		for k: String in all: all[k].sort()
		cpu.twelve.sort()
		await pic("%s_many_%s" % [id, kind])
		say("%s, twelve %s: the card %.2f ms a picture, %.2f without them; the program %.2f ms; %s" % [id, kind, all.twelve[all.twelve.size() / 10], all.none[all.none.size() / 10], cpu.twelve[cpu.twelve.size() / 2] / 1000.0, Fx.it.tell()])
		for h in l: h.stop()
		await secs(1.5)
