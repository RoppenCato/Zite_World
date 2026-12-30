extends Bot
## The little dragon's quest, from Emrys to its name, and all that can go wrong up there: he goes off in the middle, falls from the edge, dies, saves and leaves. He must never lose it and never get two (Dale).
## sh tools/play.sh dawn C:/folder      T=420 MOST=400 before it.   pics=1: a picture every second and a half of the scene (needs the card)

const D := "dawn"

var _third := -1.0      ## when the third one lit

func _dragons() -> int: return Combat.others.filter(func(u: Unit) -> bool: return u is Dawnling).size() + (1 if Dawnling.it else 0)

func _talk(words: Array) -> void:
	await _to_emrys()
	for i in 40:
		for w: String in words:
			if _there(w):
				await press_on(w)
				await step(8)
				return
			for b: Button in Ui.it.find_children("*", "Button", true, false):      # a row of a talk draws its words itself
				if b.is_visible_in_tree() and str(b.get_meta("words", "")) == w:
					click(b.get_global_rect().get_center())
					await step(8)
					return
		await step(2)
	want(false, "one may choose %s on '%s'" % [str(words), Ui.panel])

func _there(w: String) -> bool: return find_words(get_tree().root, w) != null

func _to_emrys() -> void:
	var p: Person = Folk.people.emrys
	await tp(p.at.x + 2.2, p.at.z + 1.0, p.at.x, p.at.z)
	await secs(0.6)
	Folk.speak("emrys")
	await step(8)

func _shut() -> void:
	for i in 5:
		if Ui.panel == "": return
		Ui.shut()
		await step(4)

## Onto the top, so many metres before one of them.
func _stand(s: String, metres: float) -> void:
	var t: Vector3 = DawnScene._at[s]
	var way: Vector3 = Vector3(-1, 0, 0) if s == "great" else (DawnScene._at.great - t) * Vector3(1, 0, 1)      # the great one looks west, to him
	var p: Vector3 = t + way.normalized() * metres
	hero().place(Vector3(p.x, World.floor_at(p.x, p.z, t.y + 1.5), p.z))
	look_at_(t.x, t.z)
	await step(12)

func _strike(s: String, spell: String) -> void:
	var u: Unit = DawnScene._hits.get(s)
	if not want(u != null, "the crystal for %s can be struck" % s): return
	Combat.hero.power = Combat.hero.power_max
	Combat.aim_at(u)
	await until(func() -> bool: return Combat.ready(spell).can, 8.0)
	Combat.use(spell)
	for i in 40:
		await secs(0.1)
		if _third < 0.0 and DawnScene.SMALL.keys().all(DawnScene.shines): _third = Combat.clock

func _light_all() -> void:
	for q: Array in [["fire", "m_fireball"], ["frost", "m_frostbolt"], ["thunder", "m_thunderbolt"]]:
		await _stand(q[0], 7.0)
		await _strike(q[0], q[1])
		want(DawnScene.shines(q[0]), "%s is lit by %s" % [q[0], q[1]])
		if Main.args.has("pics"): await pic("lit_" + q[0])

func play() -> void:
	Save.began = true
	if DisplayServer.get_name() == "headless": get_window().size = Vector2i(1600, 900)      # else the mouse finds nothing
	await get_tree().process_frame
	magician(30)
	await tp(828, -330, 828, -384)
	await secs(3.0)
	if not want(not DawnScene._at.is_empty(), "the four crystals stand"): return
	for q: String in Quests.table(): if not q in ["gs_sparks", "gs_made", "gs_dawn"]: Quests.done[q] = 1
	# ---- the first two steps, told by word: what falls and who lives where is tried by folk.sh
	for id: String in ["gs_sparks", "gs_made"]:
		Folk.to("saffra")
		await secs(1.0)
		await _talk(["I will do it", "I'll do it"])
		want(Quests.state(id) == "taken", "%s is taken (%s)" % [id, Quests.state(id)])
		await _shut()
		if id == "gs_sparks": for i in 12: _fell("sand_spirit")
		else: for q: Array in [["junk_undead_1", 3], ["junk_sand_1", 4], ["junk_insect_3", 3]]: Sheet.give(Items.make(q[0]), q[1])
		await step(4)
		want(Quests.state(id) == "ready", "%s is done (%s)" % [id, Quests.state(id)])
		await _talk(["Thank you"])
		want(Quests.state(id) == "done", "%s is handed in (%s)" % [id, Quests.state(id)])
		if id == "gs_made": want(Sheet.count("junk_undead_1") == 0 and Sheet.count("junk_sand_1") == 1, "he took what he had asked for and no more")
		await step(8)
		await _shut()
	if Quests.state("gs_dawn") == "open": await _talk(["I will do it", "I'll do it"])
	await _shut()
	want(Quests.state("gs_dawn") == "taken", "the third is taken (%s)" % Quests.state("gs_dawn"))
	# ---- the small ones
	await _stand("fire", 7.0)
	await secs(1.5)
	if Main.args.has("pics"): await pic("before")
	Combat.aim_at(DawnScene._hits.get("fire"))
	Combat.attack(true)
	want(await until(func() -> bool: return DawnScene._hits.fire._tickled, 8.0) and not DawnScene.shines("fire"), "her staff tickles it, and that is all")
	Combat.attack(false)
	await _strike("fire", "m_frostbolt")
	want(not DawnScene.shines("fire") and DawnScene._hits.fire._said > 0.0, "the wrong spell does not light it, and it says so")
	want(not Combat.hero.in_fight, "a crystal is no fight (in one: %s)" % str(Mobs.list.filter(func(u: Unit) -> bool: return u.in_fight).map(func(u: Unit) -> String: return "%s, %.0f m, after him %s" % [u.name, u.far(Combat.hero), u.target == Combat.hero])))
	want(DawnScene._warm == 0.0, "the great one is dark")
	_third = -1.0
	await _light_all()
	want(DawnScene._hits.is_empty(), "nothing is left to strike")
	want(DawnScene._warm > 0.2, "the great one glows at once (%.2f)" % DawnScene._warm)
	var called := 0
	for i in 4:      # as she stands, the great one at her back; then she turns round to it
		if i == 2: look_at_(DawnScene._at.great.x, DawnScene._at.great.z)
		if Main.args.has("pics") and DawnScene.phase == "": await pic("waits_%d" % i, true)
		var h := Combat.hero
		say("%.1f s after the third: quiet for %.1f, fight %s, casts %s, board '%s', glow %.2f" % [Combat.clock - _third, DawnScene._still, h.in_fight, not h.cast.is_empty(), Ui.panel, DawnScene._warm])
		await secs(0.8)
		called = maxi(called, DawnScene._called)
	# ---- what can go wrong
	want(await until(func() -> bool: return DawnScene.phase == "opens", 25.0), "it begins by itself when all is quiet")
	want(called == DawnScene.CALLS.size(), "it has called him from behind (%d times)" % called)
	want(_third > 0.0 and Combat.clock - _third < 7.0, "and soon: %.1f s after the third" % (Combat.clock - _third))
	want(Mobs.peace, "nobody minds him now")
	await secs(9.0)
	hero().place(Vector3(828, World.height(828, -300), -300))
	await secs(1.0)
	want(DawnScene.phase == "" and not DawnScene.has_it() and not Mobs.peace, "he went off: it is closed, he has nothing, the world is as it was")
	want(_dragons() == 0 and Quests.state("gs_dawn") == "taken", "no dragon, and the quest is his still")
	await _stand("great", 8.0)
	want(await until(func() -> bool: return DawnScene.phase == "opens", 25.0), "he comes back: it begins anew")
	await secs(12.0)
	want(Save.write(1), "saved in the middle")
	Save.read(1)
	await secs(2.0)
	want(not DawnScene.has_it() and Quests.state("gs_dawn") == "taken" and DawnScene.shines("fire") and DawnScene.shines("thunder"), "loaded: the small ones shine, the great one is closed")
	await _stand("great", 8.0)
	want(await until(func() -> bool: return DawnScene.phase == "opens", 25.0), "and again")
	Combat.fell(Combat.hero, null)
	await secs(1.0)
	want(DawnScene.phase == "" and not Mobs.peace, "he fell in the middle: it is closed")
	await until(func() -> bool: return not Folk.rises().is_empty(), 5.0)
	Folk.rise()
	await secs(2.0)
	# ---- the whole of it
	await _stand("great", 8.0)
	want(await until(func() -> bool: return DawnScene.phase == "opens", 25.0), "the last time")
	var n := 0
	while DawnScene.phase == "opens" and n < 40:
		if Main.args.has("pics"): await pic("s%02d" % n, true)
		await secs(1.5)
		n += 1
	want(DawnScene.phase == "born" and DawnScene.has_it() and _dragons() == 1, "it has fallen: he has the spell and one dragon (%d)" % _dragons())
	want(Quests.state("gs_dawn") == "ready", "and the quest is done with it (%s)" % Quests.state("gs_dawn"))
	while Ui.panel != "pet_name" and n < 80:
		if Main.args.has("pics"): await pic("s%02d" % n, true)
		await secs(1.5)
		n += 1
	if want(Ui.panel == "pet_name", "he is asked for its name"):
		var had: String = Ui.get_panel("pet_name")._field.text
		want(had != "", "a good one stands there: %s" % had)
		var q: Variant = UiHud.on_glass(Dawnling.it.at)
		want(q == null or not Ui.get_panel("pet_name").get_global_rect().has_point(q), "the board is not over it: %s, %s" % [q, Ui.get_panel("pet_name").get_global_rect()])
		if Main.args.has("pics"): await pic("name")
		await press_on("That is its name")
		await step(10)
		want(Dawnling.says_name() == had, "it is called %s" % Dawnling.says_name())
	await secs(8.0)
	want(DawnScene.phase == "" and not Mobs.peace, "it is over and the world goes on")
	want(Save.write(1), "saved")
	Save.read(1)
	await secs(3.0)
	want(_dragons() == 1 and DawnScene.has_it(), "loaded: one dragon, not two (%d)" % _dragons())
	await _stand("great", 8.0)
	await secs(9.0)
	want(DawnScene.phase == "" and DawnScene._hits.is_empty(), "nothing happens a second time")
	if Main.args.has("pics"): await pic("after")
	# ---- given back and taken again
	Quests.drop("gs_dawn")
	Quests.take("gs_dawn")
	want(Quests.state("gs_dawn") == "ready" and _dragons() == 1, "dropped and taken again: done at once, still one")
	Folk.to("saffra")
	await secs(1.0)
	await _talk(["Thank you"])
	want(Quests.state("gs_dawn") == "done", "Emrys has seen it")
	await _shut()
	await _talk(["Another name for %s" % Dawnling.says_name()])
	if want(Ui.panel == "pet_name", "Emrys lets him change its name (%s)" % Ui.panel):
		Ui.get_panel("pet_name")._field.text = "Marmalade"
		await press_on("That is its name")
		await step(10)
		want(Dawnling.says_name() == "Marmalade", "now it is %s" % Dawnling.says_name())

func _fell(mob: String) -> void:
	var u := Unit.new()
	u.id = mob
	u.name = mob
	u.level = 27
	var a: Dictionary = Quests.homes([mob])[0]
	u.at = Vector3(a.x, 0, a.z)
	Bus.it.felled.emit(u, Combat.hero)
