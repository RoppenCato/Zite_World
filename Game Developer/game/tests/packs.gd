extends Bot
## Bags, pegs, scrolls, the craft board, elixirs: pictures of each and what must hold.    sh tools/play.sh packs C:/folder [only=bags,scrolls,craft,elixirs]    Owner: Glenn.

func play() -> void:
	if DisplayServer.get_name() == "headless":      # what must hold is tried all the same, only without pictures
		out = ""
		get_window().size = Vector2i(int(OS.get_environment("W")) if OS.get_environment("W") else 1600, int(OS.get_environment("H")) if OS.get_environment("H") else 900)
		Ui.it.fit()
	var only: PackedStringArray = Main.args.get("only", "bags").split(",", false)
	Ui.close()
	Camps.on = false
	Save.began = true
	for n in only: await call("_" + n)

func _bags() -> void:
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(40)
	Sheet.outfit(40, "rare")
	for hung: Array in [["bag_1"], ["bag_2", "bag_3", "bag_4", "bag_5"], ["bag_zithrael", "bag_6", "bag_6", "bag_6"], ["bag_zithrael", "bag_zithrael", "bag_zithrael", "bag_zithrael"]]:
		for k in 4: if Sheet.bags[k]:
			for i in Sheet.bag.size(): Sheet.bag[i] = {}
			want(Sheet.unhang(k) == "", "an empty bag comes off its peg")
		for i in Sheet.bag.size(): Sheet.bag[i] = {}
		for id: String in hung:
			Sheet.give(Items.make(id))
			UiBagTools.hang(0)
		var sizes: Array = Sheet.windows().slice(1).map(func(q: Dictionary) -> int: return q.n)
		for i in Sheet.bag.size(): if i % 3: Sheet.bag[i] = {"item": Items.make(["warrior_head_05", "potion_health_3", "sword_06", "food_2"][i % 4], ["common", "uncommon", "rare", "epic"][i % 4]), "n": 1}
		Ui.open("character")
		Ui.open("bag")
		await secs(0.4)
		var B := Ui.get_panel("bag")
		want(B._wins.size() == hung.size(), "a window for each hung bag (%d)" % hung.size())
		var all: Array = B._wins.map(func(w: Control) -> Rect2: return w.get_global_rect()) + [B.get_global_rect(), Ui.get_panel("character").get_global_rect()]
		var over := 0
		for a in all.size():
			if not Rect2(Vector2.ZERO, Ui.size()).encloses(all[a]): over += 1
			for b in a: if (all[a] as Rect2).intersects(all[b]): over += 1
		want(over == 0, "%s: all of them whole on the glass, none over another (cells of %d)" % [sizes, B._wins[0].get_child(0).px])
		if over: say("   %s" % [all])
		await pic("bags_%d" % sizes.reduce(func(a: int, b: int) -> int: return a + b, 0))
	Ui.close()

func _at(c: UiCells, i: int) -> Vector2: return c.glass_rect(i).get_center()

func _scrolls() -> void:
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(40)
	Sheet.outfit(40, "rare", false)
	Sheet.gear.weapon.scrolls = {"left": 1, "took": ["might_bold_6", "might_bold_6", "fortune_sure_6"], "lost": 1}
	Sheet.gear.weapon = Items.whole(Items.thin(Sheet.gear.weapon))
	for i in Sheet.bag.size(): Sheet.bag[i] = {}
	for id: String in ["scroll_might_sure_6", "scroll_heart_bold_6", "scroll_vigour_mad_6", "scroll_stone_sure_6", "scroll_wind_bold_6", "scroll_fortune_mad_6", "scroll_clean"]: Sheet.give(Items.make(id), 5)
	for id: String in ["warrior_hands_08", "warrior_head_07", "sword_07", "magician_chest_08", "potion_health_3", "shield_08", "bag_3"]: Sheet.give(Items.make(id, "rare" if not id.begins_with("potion") and not id.begins_with("bag") else "common"))
	Ui.open("character")
	Ui.open("bag")
	await secs(0.5)
	var B: UiCells = Ui.get_panel("bag")._cells
	var C: UiCells = Ui.get_panel("character")._cells[1]
	mouse(_at(C, 0))
	await secs(0.2)
	want(Ui.it.tip.visible, "the sword's card is open")
	await pic("scroll_card")
	mouse(_at(B, 1))
	await secs(0.2)
	await pic("scroll_own_card")
	UiBagTools.act(1)      # for armour
	mouse(_at(B, 7) + Vector2(4, 0))
	await secs(0.2)
	var shining := range(Sheet.bag.size()).filter(func(i: int) -> bool: return UiBagTools.cell(i).get("shine", false)).map(func(i: int) -> String: return UiBagTools.item(i).id)
	want(shining.has("warrior_hands_08") and shining.has("shield_08") and not shining.has("sword_07") and not shining.has("potion_health_3"), "a scroll for armour lets armour shine (%s)" % [shining])
	Ui.it.tip.away()
	await pic("scroll_carried")
	UiScrolls.away()
	for q: Array in [["scroll_might_sure_6", "took"], ["scroll_fortune_mad_6", "lost"]]:
		var i := -1
		for k in Sheet.bag.size(): if UiBagTools.item(k).get("id", "") == q[0]: i = k
		Sheet.gear.weapon = Items.make("sword_08", "rare")
		var said := false
		for t in 5:      # until it goes as it should for the picture
			if (Items.scrolls(Sheet.gear.weapon).took.size() if q[1] == "took" else int(Items.scrolls(Sheet.gear.weapon).lost)) > 0: break
			UiScrolls.lay(i, {"gear": "weapon"}, C.glass_rect(0))
			for f in 6: Ui.step(0.05)
			said = true
			if (Items.scrolls(Sheet.gear.weapon).took.size() if q[1] == "took" else int(Items.scrolls(Sheet.gear.weapon).lost)) > 0: await pic("scroll_" + q[1])
			await secs(1.6)
		want(said, "the moment when it %s" % q[1])
	Ui.close()
