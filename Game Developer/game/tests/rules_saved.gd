extends Bot
## The sheet in the game itself: a new hero, his things and talents, written, another hero, opened again: he is who he was. And a new game after it knows nothing of him. Owner: Norm.
##   sh tools/run.sh bot=rules_saved

const Plays := preload("res://tests/plays.gd")

func play() -> void:
	want(Save.parts.has("sheet"), "Save knows of the sheet before anybody makes a hero")
	Ui.begin(1, "Kept", "magician", {"sex": "f"})
	await secs(0.3)
	Sheet.set_level(20)
	Sheet.learn_all()
	for i in 3: Sheet.put_talent("bitter_wind")
	Sheet.outfit(20, "rare")
	Sheet.give(Items.make("junk_slime_1"), 7)
	Sheet.gain_coins(77 - Sheet.coins)
	Sheet.give(Items.make("bag_3"))
	var at := Sheet.bag.find_custom(func(q: Dictionary) -> bool: return q.get("item", {}).get("id", "") == "bag_3")
	want(Sheet.hang(at) == "" and Sheet.bag.size() == 58, "a bag is hung")
	Sheet.bag[55] = {"item": Items.make("scroll_heart_sure_2"), "n": 2}
	want(Sheet.scroll(55, {"gear": "chest"}).took and Items.title(Sheet.gear.chest).ends_with("+1"), "a scroll is laid on her robe")
	Sheet.felled = {"wild_boar": 12}
	Combat.lay(Combat.hero, Rules.use_of("elixir_gillwater").aura)
	Combat.lay(Combat.hero, Rules.use_of("elixir_might_1").aura)
	for a in Combat.hero.auras: a.left = float(a.left) - 100.0
	var brews := func() -> Array: return Combat.hero.auras.filter(func(a: Dictionary) -> bool: return a.has("good")).map(func(a: Dictionary) -> String: return "%s %d" % [a.id, roundi(a.left / 10.0)])
	var plain := func() -> String:      # all but what is left of an elixir: that runs on
		var d := Sheet._give()
		d.erase("brews")
		return var_to_str(d)
	var was: String = plain.call()
	want(Save.write(1), "it is written")
	want("Kept" in str(Save.list()[0].words) if Save.list() else false, "and the list says whose it is")
	Ui.begin(2, "Other", "warrior", {})
	await secs(0.3)
	want(Sheet.name == "Other" and Sheet.coins != 77 and Sheet.points.is_empty() and Sheet.count("junk_slime_1") == 0 and Sheet.bag.size() == 48 and Sheet.felled.is_empty() and brews.call().is_empty(), "another hero has nothing of hers")
	Ui.go_on(1)
	await secs(0.3)
	await get_tree().process_frame      # her elixirs are laid at the end of a real frame, and these seconds are steps by hand
	want(plain.call() == was, "opened again she is who she was")
	want(Sheet.name == "Kept" and Sheet.coins == 77 and Sheet.talent("bitter_wind") == 3 and Sheet.count("junk_slime_1") == 7 and Sheet.gear.has("weapon"), "with her coins, talents, bag and staff")
	want(Sheet.bag.size() == 58 and int(Sheet.bag[55].get("n", 0)) == 1 and Items.title(Sheet.gear.chest).ends_with("+1") and Sheet.felled == {"wild_boar": 12}, "the hung bag, the scroll on the robe, twelve boars")
	want(brews.call() == ["gills 50", "elixir 170"], "and her elixirs run on where they were: %s" % str(brews.call()))
	Sheet.start()
	want(plain.call() == was, "and stays so when a scene starts again")
	# two great weapons through the bag and a real save; the talent gone with a full bag, saved, opened, room made
	Ui.begin(3, "Twice", "warrior", {})
	await secs(0.3)
	Sheet.set_level(60)
	Sheet.outfit(60, "rare")
	want(Plays.points("berserker") >= 0 and Sheet.two_great(), "he comes to Warcrime")
	Sheet.give(Items.make("greataxe_12", "epic", null, "flaming"))
	var axe := func() -> int: return Sheet.bag.find_custom(func(q: Dictionary) -> bool: return q.get("item", {}).get("id", "") == "greataxe_12")
	want(Sheet.wear(axe.call(), "offhand") == "" and Sheet.second().get("id", "") == "greataxe_12" and Sheet.stats().off.size() == 3, "the axe lies in his other hand")
	var twice: String = plain.call()
	want(Save.write(3), "it is written")
	Ui.go_on(1)
	await secs(0.3)
	want(Sheet.name == "Kept" and Sheet.stats().off.is_empty(), "she has nothing of it")
	Ui.go_on(3)
	await secs(0.3)
	want(plain.call() == twice and Sheet.second().get("id", "") == "greataxe_12", "opened again he holds both")
	for i in Sheet.bag.size(): if Sheet.bag[i].is_empty(): Sheet.bag[i] = {"item": Items.make("sword_01"), "n": 1}
	Sheet.reset_talents()
	want(Sheet.gear.offhand.id == "greataxe_12" and Sheet.second().is_empty() and Sheet.stats().off.is_empty(), "the talent gone, the bag full: it stays and does nothing")
	want(Save.write(3), "written so")
	Ui.go_on(1)
	await secs(0.3)
	Ui.go_on(3)
	await secs(0.3)
	want(Sheet.gear.get("offhand", {}).get("id", "") == "greataxe_12" and axe.call() < 0, "and opened so: it is not lost")
	Sheet.sell(0)
	await secs(0.2)
	want(not Sheet.gear.has("offhand") and axe.call() >= 0, "room for one: it goes into the bag")
	# the worst of the old trees through a real save: his points come back free, told once
	Sheet.points = {"heavy_hand": 5, "deep_cuts": 3, "quick_study": 2, "bloodscent": 3, "long_stride": 2, "tactician": 3, "rolling_blows": 3, "opened_guard": 2, "mortal_wound": 1, "weapon_lore": 5, "ruin": 3, "merciless": 2, "gorestorm": 2, "executioner": 3, "red_harvest": 1}
	want(Save.write(3), "a hero with the old Red Harvest is written")
	Ui.go_on(1)
	await secs(0.3)
	Ui.go_on(3)
	await get_tree().process_frame
	want(not Sheet.points.has("red_harvest") and Sheet.talent("executioner") == 3 and Sheet.points_free() == 20, "its point is his again, the rest stands (%d free)" % Sheet.points_free())
