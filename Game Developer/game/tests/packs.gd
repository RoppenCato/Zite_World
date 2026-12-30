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
