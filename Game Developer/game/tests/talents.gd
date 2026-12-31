extends Bot
## What the talents of round 3 look like, from the player's own eye: Bladestorm among ten beside Storm of Steel, the wild phoenix beside the great one, the little dragon of flame, and the quiet ones. Owner: Stan.
##   sh tools/play.sh talents C:/folder [only=storm,birds,dragon,quiet] [clock=12,23] [cost=1: what Bladestorm among ten costs the card, W=3440 H=1440 before it]
##   then: python tools/fx/talents.py C:/folder      a sheet of each
## It plays the effects by their ids, as src/combat does; what the skills do is not its business (tests/gifts, tests/fight).
## ARGS W=1600 H=900 hud=0 most=900

const AT := [20.0, 1080.0, 0.0]
var clock := "12"
var cam: Camera3D

func play() -> void:
	Save.began = true
	Camps.on = false
	Ui.it.hud.unseen = true
	warrior(60)
	Mobs.peace = true
	World.set_weather("clear", true)
	cam = Camera3D.new()
	cam.fov = 40.0
	for k: String in ["far", "near", "environment", "attributes"]: cam.set(k, View.cam.get(k))
	add_child(cam)
	if Main.args.has("cost"):
		await _cost()
		return
	var only := str(Main.args.get("only", "storm,birds,dragon,quiet")).split(",")
	for c: String in str(Main.args.get("clock", "12,23")).split(","):
		clock = c
		if "storm" in only: await _storm()
		if "birds" in only: await _birds()
		if "dragon" in only: await _dragon()
		if "quiet" in only: await _quiet()

func _stand() -> void:
	World.at_hour(float(clock))
	await tp(AT[0], AT[1])
	Mobs.clear()
	Fx.it.clear()
	main.view.yaw = deg_to_rad(AT[2])
	hero().yaw = main.view.yaw
	await step(30)

func _one(id: String) -> FxOne:
	for e in Fx.it.ones: if e.id == id and not e.gone and e.over == INF: return e
	return null

func _gone(id: String) -> void: want(not Fx.it.ones.any(func(e: FxOne) -> bool: return e.id.begins_with(id)), "%s: nothing is left of it" % id)

## Close, from before and beside.
func _close(n: String, at: Vector3, far: float, up: float, side := 0.8) -> void:
	var y := main.view.yaw
	cam.look_at_from_position(at + Vector3(sin(y + PI - side), 0, cos(y + PI - side)) * far + Vector3(0, up, 0), at)
	cam.make_current()
	await pic(n)
	View.cam.make_current()

func _ten() -> Array[Unit]:
	var l: Array[Unit] = []
	for i in 10:
		var a := i * 2.4
		var u := Mobs.spawn(["goblin_scavenger", "wild_boar", "goblin_scavenger", "goblin_slinger"][i % 4], hero().at + Vector3(sin(a), 0, cos(a)) * (2.4 + 0.42 * i), 30, "")
		if u == null: continue
		u.hp_max = 1e7
		u.hp = 1e7
		u.yaw = u.yaw_to(hero().at)
		l.append(u)
	return l

func _strikes(l: Array[Unit], r: float, id: String) -> void:
	for u in l: if u.far(Combat.hero) < r: Fx.play(id, {"at": u.chest(), "unit": u, "yaw": atan2(u.at.x - Combat.hero.at.x, u.at.z - Combat.hero.at.z), "level": 60})

func _storm() -> void:
	for q: Array in [["steel", "w_steelstorm", 5.5], ["blade", "w_bladestorm", 6.5]]:
		await _stand()
		var l := _ten()
		await step(20)
		if q[0] == "blade": Fx.play("w_bladestorm_cast", {"unit": Combat.hero, "level": 60})
		if q[0] == "blade": await step(5)
		if q[0] == "blade": await pic("storm_%s_%s_0cast" % [q[0], clock])
		hero().whirl(8.0)
		var h := Fx.play(q[1] + "_aura", {"unit": Combat.hero, "r": q[2], "t": 0.0, "level": 60})
		var shots := {8: "1begins", 40: "2stands", 52: "3stands", 100: "4runs", 118: "5runs"}
		for i in 130:
			if i % 15 == 0: _strikes(l, q[2], q[1] + "_hit")
			if i == 70: hold("forward")
			await step()
			if shots.has(i): await pic("storm_%s_%s_%s" % [q[0], clock, shots[i]])
		let("forward")
		if q[0] == "blade":
			Fx.mark("circle", {"at": hero().at + Vector3(4.5, 0, 6.0), "r": 4.0, "t": 2.0})
			await step(30)
			await pic("storm_blade_%s_6warned" % clock)
		h.stop()
		hero().whirls = 0.05
		await step(7)
		await pic("storm_%s_%s_7ends" % [q[0], clock])
		await step(75)
		_gone(q[1])

func _birds() -> void:
	magician(60)
	for q: Array in [["great", "m_phoenix"], ["wild", "wild_phoenix"]]:
		await _stand()
		var u := Trial.mob("mountain_troll", 9.0)
		u.hp_max = 1e7
		u.hp = 1e7
		Combat.aim_at(u)
		await step(20)
		var b := Called.Friend.new(q[1], u.at if q[0] == "great" else hero().at, 30.0, 0, true)
		b.every = 3.0
		b.reach = 4.0
		b.runs = 13.0
		b.t = 60.0
		Called.add(b)
		if q[0] == "wild":      # as Extras.wild plays it: the called one first, then this, at her feet and to the foe
			Fx.play("m_fireball_hit", {"at": u.chest(), "unit": u, "level": 60})
			Fx.play("wild_phoenix_cast", {"at": hero().at, "to": u, "level": 60})
			for t: int in [6, 8]:
				await step(t)
				await pic("birds_wild_%s_%dsprings" % [clock, t / 8])
		for i in 3:
			await step(14)
			await pic("birds_%s_%s_%d" % [q[0], clock, 2 + i])
		await _close("birds_%s_%s_5close" % [q[0], clock], b.chest(), 6.0, 0.8)
		if q[0] == "wild":
			var h := Fx.play("wild_phoenix_fly", {"from": b.chest(), "to": u, "t": 0.33, "level": 60})
			want(is_equal_approx(h.t, 0.33), "it is there after 0.33 s: %.2f" % h.t)
			await step(5)
			await pic("birds_wild_%s_6stoops" % clock)
			await step(5)
			Fx.play("wild_phoenix_hit", {"at": u.chest(), "unit": u, "level": 60})
			await step(3)
			await pic("birds_wild_%s_7strikes" % clock)
			await step(30)
			await pic("birds_wild_%s_8back" % clock)
		Called.end(b)
		await step(60)
		_gone(q[1])
	if clock == str(Main.args.get("clock", "12,23")).split(",")[0]:      # another way to play it: it hangs on the foe
		var u := Trial.mob("mountain_troll", 9.0)
		var h := Fx.play("wild_phoenix_aura", {"unit": u, "level": 60})
		await step(30)
		await pic("birds_wild_%s_9over_him" % clock)
		h.stop()
		await step(60)
		_gone("wild_phoenix")

func _dragon() -> void:
	magician(60, true, "uncommon")
	Sheet.gain_skill("m_dragon")
	await _stand()
	if Dawnling.it == null: Combat.use("m_dragon")
	await until(func() -> bool: return Dawnling.it != null, 5.0)
	if not want(Dawnling.it != null, "the little one is there"): return
	await step(70)
	await pic("dragon_%s_0before" % clock)
	await _close("dragon_%s_0close" % clock, Dawnling.it.chest(), 2.6, 0.35)
	var h := Fx.play("dawnling_sunfire_aura", {"unit": Dawnling.it, "level": 60})
	await step(30)
	await pic("dragon_%s_1beside" % clock)
	await _close("dragon_%s_2close" % clock, Dawnling.it.chest(), 2.6, 0.35)
	await _close("dragon_%s_3back" % clock, Dawnling.it.chest(), 2.6, 0.7, PI - 0.7)
	hold("forward")
	await step(45)
	await pic("dragon_%s_4flies" % clock)
	await _close("dragon_%s_5flies" % clock, Dawnling.it.chest(), 3.2, 0.4, 1.5)
	let("forward")
	await step(20)
	var u := Trial.mob("mountain_troll", 8.0)
	u.hp_max = 1e7
	u.hp = 1e7
	Combat.aim_at(u)
	Combat.harm(Combat.hero, u, 1.0)
	var b := Fx.play("sunfire_burn_aura", {"unit": u, "level": 60})
	await until(func() -> bool: return _one("dawnling_breath_fire") != null, 12.0)
	await step(4)
	await pic("dragon_%s_6burns" % clock)
	await _close("dragon_%s_7burns" % clock, u.chest(), 7.0, 1.0)
	b.stop()
	h.stop()
	Combat.harm(Combat.hero, u, 1e8)
	await step(60)
	_gone("dawnling_sunfire")
	_gone("sunfire")

func _quiet() -> void:
	warrior(60)
	await _stand()
	for q: Array in [["executioner_aura", 40, 0.0], ["w_second_wind_aura", 30, 6.0]]:
		var h := Fx.play(q[0], {"unit": Combat.hero, "t": q[2], "level": 60})
		await step(q[1])
		await pic("quiet_%s_%s_1" % [q[0], clock])
		await _close("quiet_%s_%s_2" % [q[0], clock], hero().at + Vector3(0, 1.2, 0), 3.6, 0.5)
		await step(24)
		await _close("quiet_%s_%s_3" % [q[0], clock], hero().at + Vector3(0, 1.2, 0), 3.6, 0.5)
		h.stop()
		await step(80)
		_gone(q[0])
	magician(60)
	await _stand()
	for q: String in ["cold_blood_aura", "grounded_aura"]:
		var h := Fx.play(q, {"unit": Combat.hero, "t": 10.0 if q == "cold_blood_aura" else 0.0, "level": 60})
		await step(60)
		await pic("quiet_%s_%s_1" % [q, clock])
		await _close("quiet_%s_%s_2" % [q, clock], hero().at + Vector3(0, 1.1, 0), 3.6, 0.5)
		h.stop()
		await step(110)
		_gone(q)
	var l := _ten()
	for u in l: Fx.play("static_overload_hit", {"at": u.chest(), "unit": u, "level": 60})
	await step(3)
	await pic("quiet_overload_%s_1ten" % clock)
	await step(20)
	Fx.play("m_stormcaller_hit", {"to": l[4].chest(), "level": 60})
	Fx.play("static_overload_hit", {"at": l[2].chest(), "unit": l[2], "level": 60})
	await step(3)
	await pic("quiet_overload_%s_2beside" % clock)
	await step(30)
	_gone("static_overload")

## Bladestorm among ten, struck every half second; each turn with it against the two beside it without.
func _cost() -> void:
	clock = "20.7"
	await _stand()
	var l := _ten()
	await step(20)
	hero().whirl(600.0)
	var view := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	for q: Array in [["w_steelstorm", 5.5], ["w_bladestorm", 6.5]]:
		Fx.play(q[0] + "_aura", {"unit": Combat.hero, "r": q[1], "t": 0.0, "level": 60})
		await step(30)
		real = true
		var turns: Array[float] = []
		var m: Array[float] = []
		var own := 0.0
		for i in 1010:
			var on := i / 10 % 2 == 1
			if i % 15 == 0: _strikes(l, q[1], q[0] + "_hit")
			var t := Time.get_ticks_usec()
			if on: Fx.it.tick(0.0)
			own += (Time.get_ticks_usec() - t) / 1000.0
			for e in Fx.it.ones: for p in e.parts: RenderingServer.instance_set_visible(p.r, on)
			for s in Fx.it._trails: if s.one: RenderingServer.instance_set_visible(s.r, on)
			await step()
			var g := RenderingServer.viewport_get_measured_render_time_gpu(view)
			if i % 10 > 3 and g > 0.0: m.append(g)
			if i % 10 == 9:
				m.sort()
				turns.append(m[m.size() / 2] if not m.is_empty() else 0.0)
				m.clear()
		real = false
		var more: Array[float] = []
		var less: Array[float] = []
		for i in range(1, turns.size() - 1, 2):
			more.append(turns[i] - (turns[i - 1] + turns[i + 1]) * 0.5)
			less.append((turns[i - 1] + turns[i + 1]) * 0.5)
		more.sort()
		less.sort()
		var k := more.size()
		say("%s among ten costs: %.2f ms more than %.2f without it; half of the %d turns lie between %.2f and %.2f; our own code %.2f ms; %s" % [q[0], more[k / 2], less[k / 2], k, more[k / 4], more[k * 3 / 4], own / 505.0, Fx.it.tell()])
		await pic("cost_" + q[0])
		Fx.it.clear()
		await step(30)
