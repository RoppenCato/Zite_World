extends Bot
## ALL a hero made, saved, left, gone on with: he stands where he stood with what he had; a second hero knows nothing of him; the settings hold; a save of a newer game is let be; a broken one is seen

func play() -> void:
	if DisplayServer.get_name() == "headless":      # what must hold is tried all the same, only without pictures
		out = ""
		get_window().size = Vector2i(int(OS.get_environment("W")) if OS.get_environment("W") else 1600, int(OS.get_environment("H")) if OS.get_environment("H") else 900)
		Ui.it.fit()
	Ui.open("title")
	await secs(0.3)
	await _make("Asta")
	want(Save.began and Ui.panel == "" and Save.place == 1, "a hero has stepped into the world, in the first place (%d)" % Save.place)
	want(Combat.hero.share() == 1.0 and World.kind != "", "she is whole (%.0f of %.0f)" % [Combat.hero.hp, Combat.hero.hp_max])
	var s := hero().at
	await go(s.x + 6.0, s.z + 5.0)
	Sheet.give(Items.make("potion_health_1"), 3)
	Sheet.coins = 77
	Sheet.set_bar(7, "potion:potion_health_1")
	Combat.hero.hp = 41.0
	World.at_hour(17.0)
	await step(3)
	var kept := {"at": hero().at, "potions": Sheet.count("potion_health_1"), "bag": Sheet.bag_free()}
	act("menu")
	await secs(0.3)
	await press_on("Save")
	await secs(0.3)
	if not want(Save.list().size() == 1, "the game is written (%d in the list)" % Save.list().size()): return
	Ui.close()
	Ui.to_title()
	await secs(0.6)
	want(Ui.panel == "title", "he goes back to the start screen (%s)" % Ui.panel)
	await press_on("My heroes")
	await secs(0.3)
	want(Ui.panel == "saves", "his heroes are listed")
	await press_on("New hero")
	await secs(0.3)
	await _make("Bram")
	want(Save.place == 2 and Sheet.name == "Bram" and Sheet.coins != 77 and Sheet.bar[7] == "" and Combat.hero.hp > 41.0, "a second hero has a place of his own and knows nothing of the first (place %d, %d coins)" % [Save.place, Sheet.coins])
	Ui.go_on(1)
	await secs(1.0)
	want(Sheet.name == "Asta", "the first is gone on with (%s)" % Sheet.name)
	want(hero().at.distance_to(kept.at) < 0.8, "she stands where she stood (%.2f m off)" % hero().at.distance_to(kept.at))
	want(Sheet.coins == 77 and Sheet.count("potion_health_1") == kept.potions and Sheet.bag_free() == kept.bag, "with her coins and her bags (%d)" % Sheet.coins)
	want(Sheet.bar[7] == "potion:potion_health_1", "and her bar")
	want(Combat.hero.hp < 80.0, "and her health (%.0f)" % Combat.hero.hp)
	want(absf(World.clock - 17.0) < 0.3, "at the same hour (%.2f)" % World.clock)
	_files()
	Save.settings.lens = 61.0
	Ui.bind("jump", KEY_J)
	Save.save_settings()
	Save.settings.lens = 40.0
	Save.load_settings()
	want(Save.settings.lens == 61.0 and Ui.key_of("jump") == "J", "the settings hold, a key moved too")
	Ui.keys_as_they_were()
	want(Ui.key_of("jump") == "Space", "and can be as they were")

func _make(name_: String) -> void:
	if Ui.panel == "title": await press_on("New hero")
	await secs(0.4)
	if not want(Ui.panel == "make", "a hero is made (%s)" % Ui.panel): return
	(Ui.get_panel("make").find_children("*", "LineEdit", true, false)[0] as LineEdit).text = name_
	(Ui.get_panel("make").find_children("*", "LineEdit", true, false)[0] as LineEdit).text_changed.emit(name_)
	await press_on("Step into the world")
	await secs(1.2)

func _files() -> void:
	var good := FileAccess.get_file_as_string(Save.path(1))
	var f := FileAccess.open(Save.path(7), FileAccess.WRITE)
	f.store_string(good.left(good.length() / 2))
	f.close()
	want(not Save.read(7), "a file cut in half is not opened")
	DirAccess.remove_absolute(Save.path(7))
	var i := good.find("\n")
	var head: Dictionary = JSON.parse_string(good.left(i))
	say("the head of a save: %s" % JSON.stringify(head).left(200))
	for k: String in ["v", "version"]: if head.has(k): head[k] = 999
	if head.has("parts"): for k: String in head.parts: head.parts[k] = 999
	f = FileAccess.open(Save.path(8), FileAccess.WRITE)
	f.store_string(JSON.stringify(head) + good.substr(i))
	f.close()
	want(not Save.read(8), "one written by a newer game is not opened")
	want(FileAccess.file_exists(Save.path(8)), "and is let be")
	DirAccess.remove_absolute(Save.path(8))
