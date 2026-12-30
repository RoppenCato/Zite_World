extends Bot
## What Ross met in the first hour, looked at again: words that lie over words, the first keys told, every page of a task whole and with its level, the card of a reward beside the board, the made hero's face and the lack of a name, the title before its city stands.
## only=title,name,words,keys,quests,fallen. Pictures of each. Owner: Glenn.

func play() -> void:
	var only: PackedStringArray = Main.args.get("only", "title,name,words,keys,quests,fallen").split(",", false)
	Ui.close()
	Camps.on = false
	Mobs.lawless = true
	for n in only: await call("_" + n)

func _frames(n := 4) -> void:
	for i in n:
		await get_tree().process_frame
		await step()

func _title() -> void:
	var T := Ui.get_panel("title")
	Ui.open("title")
	for i in 3: await _frames(1)
	await pic("title_0")
	want(T._veil > 0.9 or T._stood, "the night lies over the world until the city stands")
	var t := 0.0
	var from := Time.get_ticks_msec()
	while not T._stood and t < 14.0:
		await _frames(1)
		t += 1.0 / 60.0
	say("the night begins to lift after %.1f s by the clock" % ((Time.get_ticks_msec() - from) / 1000.0))
	T._veil = 0.0      # what lies behind it at that very moment
	await pic("title_lift")
	var near := _in_reach()
	var lacks := near.filter(func(l: Places.Lot) -> bool: return l.node == null)
	T._veil = 1.0
	while T._veil > 0.0 and t < 16.0:
		await _frames(6)
		t += 0.1
	for i in 30: await _frames(6)
	var late := lacks.filter(func(l: Places.Lot) -> bool: return l.node != null)
	want(near.size() > 0 and late.is_empty(), "and nothing of it comes after that (%d pieces in reach then, %d of them not standing, %d of those came in the three seconds after)" % [near.size(), lacks.size(), late.size()])
	want(T._stands(), "all of the city stands when it goes (%.1f s)" % t)
	await pic("title_1")
	Ui.close()

## The pieces in reach of the title's eye. It drifts, so a count now and a count later are not of the same pieces.
func _in_reach() -> Array:
	var at: Vector3 = View.cam.global_position
	return Places.lots.filter(func(l: Places.Lot) -> bool: return at.distance_to(l.mid) - l.r < l.far)

func _name() -> void:
	Ui.open("make", null, "title")
	await _frames(6)
	for sex: String in ["m", "f"]:
		var M := Ui.get_panel("make")
		M.look.sex = sex
		M.look.skin = 0
		M.look.face = 1
		M._hero.show_look(M.cls, M.look)
		M._hero.far = 1.9
		M._hero.mid = 1.52
		await _frames(6)
		await pic("make_face_" + sex)
	var M2 := Ui.get_panel("make")
	M2._hero.far = 4.7
	M2._hero.mid = 0.98
	M2.name_ = ""
	await press_on("Step into the world")
	await _frames(6)
	want("make" in Ui.shown and M2._miss.visible and M2._miss.text == "A hero needs a name", "no name: it says so under the field")
	var f: Rect2 = M2._field.get_global_rect()
	var r: Rect2 = M2._miss.get_global_rect()
	want(r.position.y - f.end.y < 16.0 and r.position.y >= f.end.y - 1.0, "right under it")
	await pic("make_no_name")
	M2._field.text = "Robin"
	M2._field.text_changed.emit("Robin")
	want(not M2._miss.visible, "a letter, and it is gone")
	await _frames(2)
	want(Ui.it.hud._said.is_empty(), "nothing hangs in the world")
	Ui.close()

func _hero(level: int, cls := "warrior") -> void:
	Sheet.make("Robin", cls, {})
	Sheet.set_level(level)
	Save.began = true
	await secs(0.2)
	Ui.it.hud.hush()
	await step()

func _words() -> void:
	await _hero(2)
	var H: UiHud = Ui.it.hud
	var who: Dictionary = {}
	for f in Folk.list: if f.get("name", "") == "Dovey Kettle": who = f
	if not want(not who.is_empty(), "Dovey stands by the fire"): return
	var a: Vector3 = who.at
	await tp(a.x + 2.2, a.z + 1.6, a.x, a.z)
	for k in 2:
		H.hush()
		if k == 1: Ui.head("Hearthglade Camp", "Level 1 to 7")
		for w: String in ["Put on something new  1/1", "Something Up Your Sleeve: go back to Brannoc Stave", "Tusks in the Turnips is done"]: Ui.say(w, "quest")
		await secs(0.4)
		H.plates.queue_redraw()
		await pic("words_%d" % k)
		if k == 1:
			want(H.lines_area().size.x == 0.0, "the news waits while the name of the place stands there")
			await until(func() -> bool: return H.lines_area().size.x > 0.0, 6.0)
			await secs(0.3)
			H.plates.queue_redraw()
			await pic("words_2")
		var L := H.lines_area()
		want(L.size.x > 0.0 and not H.plates.boxes.any(func(b: Rect2) -> bool: return b.intersects(L)), "the news lies on no name and no bubble (%d of them there)" % H.plates.boxes.size())
		want(not L.intersects(H.place_area()), "nor on the name of the place")
		want(L.end.y < 340.0, "and high in the picture (ends at %d)" % L.end.y)
	H.hush()

func _keys() -> void:
	await _hero(1)
	Combat.aim_at(null)
	Does.attacking = false
	await tp(World.spot("start").x, World.spot("start").z)
	var H: UiHud = Ui.it.hud
	var a := hero().at
	await secs(0.4)
	want(H._lesson().is_empty(), "nobody near: nothing is taught")
	var m := Trial.mob("wild_boar", 9.0, 1)
	main.view.yaw = atan2(m.at.x - hero().at.x, m.at.z - hero().at.z)
	await secs(0.3)
	var l := H._lesson()
	want(l.size() == 2 and l[0] == "Tab", "a foe near: how to choose it (%s)" % [l])
	await pic("lesson_1")
	tap(KEY_TAB)
	await step(3)
	l = H._lesson()
	want(Combat.target == m and l.size() == 2 and "strike" in " ".join(l), "chosen: how to strike it (%s)" % [l])
	await pic("lesson_2")
	for i in 40:      # numbers beside the name
		await fight(0.1)
		if i in [12, 22, 34]: await pic("numbers_%d" % i)
	want(H._lesson().is_empty(), "and then it is known")
	Mobs.clear()

func _quests() -> void:
	await _hero(3)
	var P := Ui.get_panel("quest")
	var cut := 0
	var n := 0
	var rolls := []
	for id: String in Quests.table():
		for how: String in ["offer", "reward"]:
			Ui.quest(id, how, "Hettie Plumb")
			await _frames(5)
			n += 1
			var s: ScrollContainer = P._scroll
			var need: float = P.body.get_combined_minimum_size().y
			var room := Ui.stage().size.y - UiPanel.LOW - P.get_global_rect().end.y
			if need > s.size.y + 1.0 or s.get_v_scroll_bar().visible:
				if room > 6.0:
					cut += 1
					say("%s %s is cut: %d of %d, and %d free under it" % [id, how, s.size.y, need, room])
				else: rolls.append("%s %s %d" % [id, how, need - s.size.y])
	want(cut == 0, "no page of a task is cut while there is room under it (%d pages, %d longer than the glass)" % [n, rolls.size()])
	say("they roll: %s" % ", ".join(rolls))
	for q: Array in [["warrior", 3], ["magician", 3]]:
		await _hero(q[1], q[0])
		var done := 0
		for id: String in Quests.table():
			var c := UiQuestTools.card(id)
			if (c.get("pick", []) as Array).size() < 2 or done >= 2: continue
			done += 1
			Ui.quest(id, "reward", "Dovey Kettle")
			await _frames(5)
			for b: Button in P.find_children("*", "Button", true, false).filter(func(z: Button) -> bool: return z.has_meta("pick") and not z.is_queued_for_deletion()):
				click(b.get_global_rect().get_center())
				await _frames(2)
				var t: Rect2 = Ui.it.tip.get_global_rect()
				want(Ui.it.tip.visible and not t.intersects(P.get_global_rect()) and Rect2(Vector2.ZERO, Ui.size()).encloses(t), "%s: the card stands beside the board" % id)
			await pic("reward_%s_%d" % [q[0], done])
	await _hero(3)
	var seen := []
	for id: String in Quests.table():
		var over_ := int(Quests.row(id).level) - Sheet.level
		if over_ in [0, 3, 6] and not over_ in seen:
			seen.append(over_)
			Ui.quest(id, "offer", "Hettie Plumb")
			await _frames(5)
			await pic("level_of_%d" % over_)
	Ui.close()
	var got := 0
	for id: String in Quests.table():
		if got >= 4: break
		Quests.take(id)
		got += 1
	Ui.close()
	for q: Array in [[12.0, "day"], [0.5, "night"]]:
		World.at_hour(q[0])
		await secs(0.8)
		await pic("track_" + q[1])
	World.at_hour(10.0)

func _fallen() -> void:
	await _hero(4)
	Combat.hero.hp = 0.0
	Combat.hero.dead = true
	await step(2)
	await pic("fallen")
	Combat.hero.dead = false
	Combat.hero.hp = Combat.hero.hp_max
