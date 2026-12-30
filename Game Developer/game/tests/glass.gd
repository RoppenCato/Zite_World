extends Bot
## What the glass shows in a fight, with real foes: a boss that wakes is to be seen (no name of a place, no plate over him, his words low), and a new level in the middle of a fight stands high, is soon gone and lies on no name. Pictures with out=C:/folder; only=boss,level; of=king_gloop one boss

func play() -> void:
	var only: PackedStringArray = Main.args.get("only", "boss,level").split(",", false)
	Ui.close()
	Save.began = true
	Camps.on = false         # nobody but whom the test sets out
	Mobs.lawless = true      # they fight in the camp too, where the boars are set out
	if "boss" in only:
		for id: String in Main.args.get("of", "king_gloop,vexweave,nyxaroth").split(",", false): await _boss(id)
	if "level" in only: await _level()

func _turn(u: Unit) -> void: main.view.yaw = atan2(u.at.x - hero().at.x, u.at.z - hero().at.z)

func _boss(id: String) -> void:
	Sheet.make("Theoderic", "warrior", {})
	Sheet.set_level(60)
	Sheet.outfit(60, "epic", true)
	Sheet.learn_all()
	Combat.hero.hp = Combat.hero.hp_max
	var b := Trial.boss(id)
	if not want(b != null, "%s stands in his lair" % id): return
	Combat.aim_at(b)
	_turn(b)
	Ui.head("The Name of a Zone", "Level 1 to 7")      # as when he has just come in
	var H: UiHud = Ui.it.hud
	hold("forward")      # he runs in, and is seen
	var woke := await until(func() -> bool:
		_turn(b)
		return H.frames.boss(), 9.0)
	let("forward")
	if not want(woke, "%s wakes" % id): return
	await secs(0.35)
	Ui.head("Another Name", "Level 1 to 7")
	Ui.say("Not enough rage", "bad")
	await step(2)
	want(H._head.is_empty() and H._sub.is_empty() and not H.fan.busy(), "%s: 0.35 s after he woke no name of a place and no fanfare stands there, and none comes" % id)
	if H._told.is_empty():
		say("he says nothing by himself yet; a line of his is put in")
		Mobs.says(b, "I looked into the wound of the crystal, and it looked for a very long time into me.")
	await secs(0.5)
	await pic("boss_%s_a" % id)
	_look(id, b)
	Mobs.says(b, "Kneel. All kneel for the crown, and whoever does not kneel shall be shown how it is done, slowly, one knee after the other, until the floor is polished.")
	await secs(0.5)
	_look(id + ", a long word", b)
	await pic("boss_%s_long" % id)
	for i in 16:
		Combat.hero.hp = Combat.hero.hp_max
		await fight(0.25)
	await pic("boss_%s_b" % id)
	Mobs.clear()
	await secs(1.0)
	want(not H.frames.boss(), "%s: his bar goes with him" % id)

func _look(id: String, b: Unit) -> void:
	var H: UiHud = Ui.it.hud
	var s := Ui.stage()
	want(not H._told.is_empty(), "%s: his words are told in their band" % id)
	var band := H.words_band(s)
	var feet: Variant = UiHud.on_glass(hero().at)
	if feet != null: want(band.position.y >= (feet as Vector2).y - 14.0, "%s: his words are under the hero's feet (%.0f, the feet %.0f)" % [id, band.position.y, feet.y])
	want(band.end.y <= H.bars.rect(12).position.y - 100.0, "%s: and over his bars" % id)
	var head: Variant = UiHud.on_glass(b.head() + Vector3(0, 0.32, 0))
	if head != null: want(not H.plates.boxes.any(func(r: Rect2) -> bool: return absf(r.get_center().x - head.x) < 3.0 and r.has_point(head)), "%s: no plate over his head" % id)
	want(H.frames.boss_end() < 100.0 or H.frames.room() <= 0.0, "%s: his bar ends at %.0f of %.0f" % [id, H.frames.boss_end(), s.size.y])

func _level() -> void:
	Mobs.clear()
	Sheet.make("Theoderic", "warrior", {})
	Sheet.set_level(9)
	Sheet.outfit(9, "rare", true)
	Sheet.learn_all()
	var p := World.spot("start")
	tp(p.x, p.z)
	await secs(5.0)      # the greater names are gone
	var L: Array[Unit] = []
	for m: float in [4.0, 6.0, 9.0]: L.append(Trial.mob("wild_boar", m, 9))
	Sheet.xp = int(Rules.xp_to(9)) - 1
	var H: UiHud = Ui.it.hud
	var up := [false]
	Bus.it.level_up.connect(func(_l: int) -> void: up[0] = true, CONNECT_ONE_SHOT)
	var t := 0.0
	var shown := 0.0
	var over := 0
	var fought := 0.0
	var names := 0
	var pics := 0
	while t < 40.0 and not (up[0] and shown > 0.0 and not H.fan.busy()):
		Combat.hero.hp = Combat.hero.hp_max
		await fight(0.1)
		t += 0.1
		if not up[0] or not H.fan.busy(): continue
		shown += 0.1
		if Combat.hero.in_fight: fought += 0.1
		H.plates.queue_redraw()
		if roundi(shown * 10.0) in [4, 9, 16] and pics < 3:
			pics += 1
			await pic("level_%d" % pics)
		for r in H.plates.boxes:
			if r.intersects(H.fan.area()): say("   before the drawing: a name under it, %.1f s after the banner came" % shown)
		await RenderingServer.frame_post_draw      # the names as they stand under this banner, not as they were drawn before it came
		var A := H.fan.area()
		for r in H.plates.boxes:
			names += 1
			if r.intersects(A):
				over += 1
				say("   after the drawing: a name under it, %.1f s after the banner came" % shown)
	want(up[0], "a real boar falls, and he is of level %d (%.1f s)" % [Sheet.level, t])
	want(fought > 1.0, "in the middle of a fight (%.1f s of it)" % fought)
	want(shown <= 2.8, "the level stands there for %.1f s" % shown)
	want(names > 0 and over == 0, "and lies on none of the names over heads (%d looked at, %d under it)" % [names, over])
	Mobs.clear()
	var told := await until(func() -> bool: return H._said.any(func(q: Dictionary) -> bool: return "talent point" in q.text or "trainer" in q.text), 14.0)
	want(told and not Combat.hero.in_fight, "what it brought is told when the fight is over (%s)" % [H._said.map(func(q: Dictionary) -> String: return q.text)])
	await pic("level_after")
