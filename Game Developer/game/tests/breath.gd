extends Bot
## The little dragon's breath in a real fight, from the player's own eye: each of the three as it leaves its mouth, on the way and where it lands, and the light behind its wings as it flies beside him. Owner: Stan.
##   sh tools/play.sh breath C:/folder [only=wings,breath] [clock=23] [at=sand]
## ARGS W=1600 H=900 hud=0 most=600

const PLACES := {"grass": [20, 1080, 180], "sand": [700, 110, 90], "snow": [-812, -1090, 200]}

func play() -> void:
	Save.began = true
	Camps.on = false
	Ui.it.hud.unseen = true
	magician(40, true, "uncommon")
	Sheet.gain_skill("m_dragon")
	World.at_hour(float(Main.args.get("clock", "12")))
	var q: Array = PLACES[str(Main.args.get("at", "grass"))]
	await tp(q[0], q[1])
	Mobs.clear()
	main.view.yaw = deg_to_rad(q[2])
	hero().yaw = main.view.yaw
	await step(30)
	Combat.use("m_dragon")
	await until(func() -> bool: return Dawnling.it != null, 5.0)
	want(Dawnling.it != null, "it is there")
	if Dawnling.it == null: return
	var only := str(Main.args.get("only", "wings,breath"))
	await _shots("comes", [0.10, 0.30, 0.60])
	await step(60)
	want(_one("dawnling_wings") != null, "there is light behind its wings")
	if "wings" in only:
		hold("forward")
		await step(40)
		await _shots("wings", [0.1])
		Dawnling.it._begins("loops")
		await _shots("loop", [0.25, 0.5, 0.75, 1.0])
		let("forward")
		await step(60)
	if "breath" in only: for c: Array in [["fire", "m_fireball"], ["frost", "m_frostbolt"], ["thunder", "m_thunderbolt"]]: await _breathes(c[0], c[1])
	Dawnling.calls()
	await step(90)
	want(Dawnling.it == null and _one("dawnling_wings") == null, "it is gone, and its light with it")

func _breathes(c: String, spell: String) -> void:
	Mobs.clear()
	var q: Array = PLACES[str(Main.args.get("at", "grass"))]
	await tp(q[0], q[1])      # in the open: it needs a clear way for its breath
	main.view.yaw = deg_to_rad(q[2])
	hero().yaw = main.view.yaw
	await step(30)
	var u := Trial.mob("mountain_troll", 7.5)
	u.hp_max = 1e6      # it shall stand through more than one spell
	u.hp = 1e6
	Combat.aim_at(u)
	Combat.use(spell)
	var n := "dawnling_breath_" + c
	await step(20)
	for i in 400:
		if _one(n): break
		await step()
	var e := _one(n)
	want(e != null, "it breathes %s" % c)
	if e == null: say("it %s; he is in a fight: %s; the foe %.1f m off, dead: %s" % [Dawnling.it.does if Dawnling.it else "is not there", Combat.hero.in_fight, u.far(Combat.hero), u.dead])
	if e == null: return
	say("%s: %.1f m from its mouth to him, he is %.1f m off" % [c, e.from.distance_to(e.to), u.far(Combat.hero)])
	for t: float in [0.05, 0.13, 0.22, 0.34, 0.50, 0.75]:
		while e.t < t and not e.gone: await step()
		await pic("%s_%.2f" % [n.trim_prefix("dawnling_"), t])
	Combat.harm(Combat.hero, u, 1e7)
	await step(40)

func _one(id: String) -> FxOne:
	for e in Fx.it.ones: if e.id == id and not e.gone and e.over == INF: return e
	return null

func _shots(n: String, at: Array) -> void:
	var t := 0.0
	for s: float in at:
		while t < s:
			await step()
			t += F
		await pic("%s_%04.2f" % [n, s])
