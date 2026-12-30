extends Bot
## The ring under whoever is chosen, pointed at or to be spoken to, from the player's own eye: on every ground, by night, in the water, from a slime to a dragon, in a crowd beside a boss's warning, and people. Owner: Stan.
##   sh tools/play.sh ring C:/folder [only=grass,high,sand,snow,night,water,sizes,crowd,folk,real] [cost=1: what it costs the card, W=3440 H=1440 before it]
## ARGS W=1600 H=900 hud=0 most=900

const AT := {"grass": [20, 1080, 180, 12.0, "wild_boar"], "sand": [700, 110, 90, 12.0, "giant_scorpion"], "snow": [-812, -1090, 200, 12.0, "yeti"], "night": [60, 1030, 180, 0.0, "goblin_scavenger"], "high": [586, 880, 180, 12.0, "lizardman_warrior"]}

func play() -> void:
	Save.began = true
	Camps.on = false
	Ui.it.hud.unseen = true
	warrior(30)
	Mobs.peace = true
	var only := str(Main.args.get("only", "grass,high,sand,snow,night,water,sizes,crowd,folk,real")).split(",")
	for id: String in AT: if id in only: await _ground(id)
	if "water" in only: await _water()
	if "sizes" in only: await _sizes()
	if "crowd" in only: await _crowd()
	if "folk" in only: await _folk()
	if "real" in only: await _real()
	if Main.args.has("cost"): await _cost()

func _stand(q: Array) -> void:
	World.at_hour(q[3])
	await tp(q[0], q[1])
	Mobs.clear()
	Combat.aim_at(null)
	Fx.it.ring.glass = Vector2.INF
	main.view.yaw = deg_to_rad(q[2])
	hero().yaw = main.view.yaw
	await step(40)

func _mob(id: String, m: float, left := 0.0) -> Unit:
	var u := Trial.mob(id, m)
	if u: u.at = Trial.before(m, left)
	return u

func _point(at: Vector3) -> void: Fx.it.ring.glass = View.cam.unproject_position(at)

func _ground(id: String) -> void:
	var q: Array = AT[id]
	await _stand(q)
	var a := _mob(q[4], 5.0, 1.6)
	var b := _mob(q[4], 12.0, 2.0)
	await step(20)
	Combat.aim_at(a)
	await step(2)
	await pic(id + "_0new")
	await step(30)
	await pic(id + "_1chosen")
	want(Fx.it.ring.chosen.much > 0.99, "%s: the ring is there" % id)
	Combat.aim_at(null)
	for i in 20:
		_point(a.chest())
		await step()
	await pic(id + "_2pointed")
	want(Fx.it.ring.pointed.who == a and Fx.it.ring._worn.size() > 0, "%s: the pointer's ring and the edge of light" % id)
	Combat.aim_at(b)
	await step(20)
	await pic(id + "_3far")
	Fx.it.ring.glass = Vector2.INF
	Combat.aim_at(null)
	await step(20)
	want(Fx.it.ring._worn.is_empty() and Fx.it.ring.chosen.much == 0.0, "%s: nothing is left of it" % id)

func _water() -> void:
	World.at_hour(12.0)
	var best := [0.0, 0.0, 0.0]
	for i in 60: for j in 60:      # the deepest of the serpents' own water
		var x := 1350.0 + (i - 30) * 5.0
		var z := -820.0 + (j - 30) * 5.0
		var d := World.water(x, z) - World.height(x, z)
		if d > best[0] and d < 40.0: best = [d, x, z]
	await tp(best[1], best[2])
	Mobs.clear()
	Combat.aim_at(null)
	await step(60)
	for deep: bool in [false, true]:
		Mobs.clear()
		var u := _mob("sea_serpent", 7.0, 1.5)
		await step(40)
		Combat.aim_at(u)
		if deep: World.at_hour(23.0)
		await step(30)
		say("water %.1f m deep: it at %.1f, the face at %.1f, he at %.1f" % [best[0], u.at.y, World.water(u.at.x, u.at.z), hero().at.y])
		await pic("water_%s" % ("night" if deep else "day"))

func _sizes() -> void:
	await _stand(AT.grass)
	for q: Array in [["green_slime", 5.0], ["giant_bee", 6.0], ["mountain_troll", 8.0], ["ancient_dragon", 13.0], ["king_gloop", 13.0]]:
		Mobs.clear()
		var u := _mob(q[0], q[1], 1.5)
		if not want(u != null, "%s is there" % q[0]): continue
		await step(30)
		Combat.aim_at(u)
		await step(30)
		say("%s: r %.2f, the ring %.2f" % [q[0], u.r, Fx.it.ring.chosen.wide])
		await pic("size_" + q[0])

func _crowd() -> void:
	await _stand(AT.grass)
	var l: Array[Unit] = []
	for i in 9:
		var u := Mobs.spawn("goblin_scavenger", Trial.before(5.5 + 1.5 * (i / 3), (i % 3 - 1) * 1.7 + 0.4 * (i / 3)), 8, "")
		u.yaw = u.yaw_to(hero().at) + 0.5 * (i % 3 - 1)
		l.append(u)
	await step(30)
	Combat.aim_at(l[4])
	await step(30)
	await pic("crowd_1")
	Fx.mark("circle", {"at": Trial.before(6.5, 0.0), "r": 5.0, "t": 2.0})
	await step(40)
	await pic("crowd_2warned")
	await step(60)

func _folk() -> void:
	Mobs.clear()
	Combat.aim_at(null)
	World.at_hour(12.0)
	for who: String in ["emrys", "saffra"]:
		if not Folk.people.has(who): continue
		Folk.to(who)
		await step(60)
		main.view.yaw = hero().yaw
		await step(60)
		say("E: %s" % Folk.near())
		await pic("folk_%s_1near" % who)
		_point(Folk.people[who].at + Vector3(0, 1.0, 0))
		await step(20)
		await pic("folk_%s_2pointed" % who)
		var h := hero()
		h.place(h.at - Vector3(sin(h.yaw), 0, cos(h.yaw)) * 6.0)
		await step(60)
		_point(Folk.people[who].at + Vector3(0, 1.0, 0))
		await step(20)
		await pic("folk_%s_3far" % who)
		Fx.it.ring.glass = Vector2.INF
	for f: Dictionary in Folk.waystones():
		if not f.get("at") is Vector3 or f.at.distance_to(hero().at) > 200.0: continue
		await tp(f.at.x + 3.0, f.at.z + 1.0, f.at.x, f.at.z)
		await step(60)
		say("E: %s" % Folk.near())
		await pic("folk_stone")
		break

## With the real pointer, and all boards of the game on the glass: no board that covers the whole picture may silence it; over a board that he uses it is silent.
func _real() -> void:
	await _stand(AT.grass)
	Ui.it.hud.unseen = false
	var a := _mob("wild_boar", 5.0, 1.6)
	await step(20)
	for i in 20:
		mouse(get_viewport().get_final_transform() * View.cam.unproject_position(a.chest()) / Ui.unit)
		await step()
	var c := get_viewport().gui_get_hovered_control()
	want(Fx.it.ring.pointed.who == a, "the real pointer on a boar: %s, over it lies %s" % [Fx.it.ring.pointed.who, c])
	await pic("real_1pointed", true)
	click(get_viewport().get_final_transform() * View.cam.unproject_position(a.chest()) / Ui.unit)
	await step(20)
	want(Combat.target == a and Fx.it.ring.chosen.who == a and Fx.it.ring.pointed.who == null, "a click makes it whole, and there is one ring")
	await pic("real_2clicked", true)
	Mobs.clear()
	await step(20)
	want(Fx.it.ring.chosen.much == 0.0 and Fx.it.ring.pointed.much == 0.0, "it is gone with him")

## The three rings and the edge of light, with them and without, in short turns; of both the quiet tenth, for others use the card too.
func _cost() -> void:
	await _stand(AT.grass)
	var a := _mob("ancient_dragon", 8.0, 1.0)
	var b := _mob("king_gloop", 9.0, -6.0)
	await step(30)
	Combat.aim_at(a)
	var view := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	real = true
	var l := {true: [], false: []}
	for i in 720:
		var on := i / 12 % 2 == 0
		if on: _point(b.chest())
		else: Fx.it.ring.glass = Vector2.INF
		Combat.target = a if on else null
		if i % 12 == 0: Fx.it.ring._next = 0.0
		await step()
		var m := RenderingServer.viewport_get_measured_render_time_gpu(view)
		if i % 12 > 5 and m > 0.0: l[on].append(m)
	for k: bool in l: l[k].sort()
	var w: float = l[true][l[true].size() / 10]
	var o: float = l[false][l[false].size() / 10]
	say("cost: %.2f ms with them, %.2f without; the middle ones %.2f and %.2f, of %d pictures" % [w, o, l[true][l[true].size() / 2], l[false][l[false].size() / 2], l[true].size()])
	want(w - o < 0.5, "the rings and the edge cost no more than half a ms: %.2f" % (w - o))
	real = false
