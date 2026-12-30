extends Bot
## Bags, pegs, scrolls, the craft board, elixirs: pictures of each and what must hold.    sh tools/play.sh packs C:/folder [only=bags,scrolls,craft,elixirs]    Owner: Glenn.

func play() -> void:
	var only: PackedStringArray = Main.args.get("only", "bags").split(",", false)
	Ui.close()
	Camps.on = false
	Save.began = true
	for n in only: await call("_" + n)

func _bags() -> void:
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(40)
	Sheet.outfit(40, "rare")
	for sizes: Array in [[6], [8, 10, 12, 14], [20, 16, 16, 16], [20, 20, 20, 20]]:
		var m := []
		for k in 4: m.append({"id": "bag_%d" % (k + 1), "kind": "bag", "slot": "", "name": "Bag", "rarity": "uncommon", "icon": "bag_1", "places": sizes[k], "stats": {}, "text": "", "cls": "", "level": 1, "worth": 1} if k < sizes.size() else {})
		UiBagTools.mock = m
		Sheet.bag.resize(48)
		for i in sizes.reduce(func(a: int, b: int) -> int: return a + b, 0): Sheet.bag.append({"item": Items.make(["warrior_head_05", "potion_health_3", "sword_06", "food_2"][i % 4], ["common", "uncommon", "rare", "epic"][i % 4]), "n": 1} if i % 3 else {})
		Ui.open("character")
		Ui.open("bag")
		await secs(0.4)
		var B := Ui.get_panel("bag")
		var L := UiBagTools.windows()
		want(B._wins.size() == sizes.size(), "a window for each hung bag (%d)" % sizes.size())
		var all: Array = B._wins.map(func(w: Control) -> Rect2: return w.get_global_rect()) + [B.get_global_rect(), Ui.get_panel("character").get_global_rect()]
		var over := 0
		for a in all.size():
			if not Rect2(Vector2.ZERO, Ui.size()).encloses(all[a]): over += 1
			for b in a: if (all[a] as Rect2).intersects(all[b]): over += 1
		want(over == 0, "%s: all of them whole on the glass, none over another (cells of %d)" % [sizes, B._wins[0].get_child(0).px])
		await pic("bags_%d" % sizes.reduce(func(a: int, b: int) -> int: return a + b, 0))
	Ui.close()
	UiBagTools.mock = []
