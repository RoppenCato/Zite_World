extends Bot
## ALL every kind of goal an idea file can set, won and lost, and what a file may say of its foes (src/goal.gd, src/idea.gd)

func begin(idea: Dictionary) -> Goal:
	Foes.clear()
	hero().rise(World.spot("start"))
	hero().hp_max = float(idea.get("hp", 100.0))
	hero().hp = hero().hp_max
	Idea.people(idea)
	main.goal = Goal.new(idea)
	return main.goal

func ends(what: String, won: bool, g: Goal, by: Callable, most := 60.0) -> void:
	var came := []
	g.ended.connect(func(w: bool) -> void: came.append(w))
	var t := 0.0
	while came.is_empty() and t < most:
		await by.call()
		t += F
	want(came == [won], "%s is %s (%d of %d, %.0f s)" % [what, "won" if won else "lost", g.n, g.of, main.clock])
	Ui.close()
	await step(2)

func play() -> void:
	Save.began = true
	Idea.tell("(what this test makes up on purpose is told below)")
	var boars := {"foes": [{"name": "Boar", "body": "boar", "count": 3, "hp": 5, "at": "round"}]}
	var fights := func() -> void: await fight(1.0)
	var waits := func() -> void: await step()
	await ends("fell two boars", true, begin(boars.merged({"goal": {"kind": "fell", "what": "Boar", "count": 2}})), fights)
	var g := begin({"goal": {"kind": "gather", "what": "Flint", "count": 3}})
	want(g.things.size() == 5, "what is to be gathered lies about")
	await ends("gather three", true, g, func() -> void:
		var to: Vector3 = g.things[0].position
		await go(to.x, to.z, 1.0, 20.0))
	g = begin({"goal": {"kind": "reach", "at": "far"}})
	hero().place(g.at + Vector3(14, 0, 0), 0.0)
	await ends("reach the far end", true, g, func() -> void: await go(g.at.x, g.at.z, 2.0, 20.0))
	await ends("last four seconds", true, begin({"goal": {"kind": "last", "seconds": 4}}), waits)
	await ends("fell one in three seconds, doing nothing", false, begin({"foes": [{"body": "boar", "at": "far"}], "goal": {"kind": "fell", "what": "Boar", "seconds": 3}}), waits)
	await ends("last with two axemen and little health", false, begin({"hp": 20, "foes": [{"body": "man", "weapon": "axe", "count": 2, "at": "round"}], "goal": {"kind": "last", "seconds": 90}}), waits, 90.0)
	# who hunts and who waits; one that fell comes again
	begin({"foes": [{"name": "Hunter", "body": "wolf", "mood": "hunts", "at": "round"}, {"name": "Waiter", "body": "wolf", "at": "far", "again": 1}, {"name": "Odd", "body": "nobody", "hp": "many"}], "goal": {"kind": "none"}})
	want(Foes.list.map(func(b: Foe) -> bool: return b.calm()) == [false, true, true] or Foes.list.size() == 3 and not Foes.list.filter(func(b: Foe) -> bool: return b.name_ == "Hunter")[0].calm(), "one hunts, the others wait")
	Foes.list.filter(func(b: Foe) -> bool: return b.name_ == "Waiter")[0].hurt(999.0, Vector3.ZERO)
	await secs(1.5)
	want(Foes.list.filter(func(b: Foe) -> bool: return b.name_ == "Waiter" and b.alive).size() == 1, "one that fell comes again")
