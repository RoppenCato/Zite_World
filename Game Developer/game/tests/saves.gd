extends Bot
## ALL a new game, saved, left, gone on with: he stands where he stood with what he had; the settings hold; a save of a newer game is let be; a broken one is seen

static var kept := {}

func play() -> void:
	Ui.open("title")
	await secs(0.3)
	await press_on("New hero")
	await secs(0.3)
	await press_on("As chance will have it")
	await secs(0.2)
	(Ui.get_panel("make").get("_field") as LineEdit).text = "Bramble"
	(Ui.get_panel("make").get("_field") as LineEdit).text_changed.emit("Bramble")
	await press_on("Step into the world")
	await secs(1.5)
	want(Save.began and Ui.panel == "", "a new game has begun")
	var s := World.spot("start")
	await go(s.x + 6.0, s.z + 5.0)
	Sheet.give(Items.make("potion_health_1"), 3)
	Sheet.coins = 77
	want(Combat.hero.share() == 1.0, "a new hero is whole (%.0f of %.0f)" % [hero().hp, hero().hp_max])
	Combat.hero.hp = 41.0
	World.at_hour(17.0)
	await step(3)
	kept = {"at": hero().at, "potions": Sheet.count("potion_health_1"), "hour": World.clock}
	act("menu")
	await secs(0.3)
	await press_on("Save")
	await secs(0.5)
	if not want(Save.list().size() == 1, "the game is written (%d in the list, the board is %s)" % [Save.list().size(), Ui.panel]): return
	Ui.close()
	await secs(1.0)
	Ui.go_on(Save.list()[0].slot)
	await secs(0.2)
	want(hero().at.distance_to(kept.at) < 0.8, "he stands where he stood (%.2f m off)" % hero().at.distance_to(kept.at))
	want(Sheet.coins == 77, "with his coins (%d)" % Sheet.coins)
	want(absf(hero().hp - 41.0) < 6.0, "and his health (%.0f of %.0f, level %d)" % [hero().hp, hero().hp_max, Sheet.level])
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

	Ui.begin(2, "Fern", "magician", {})
	await secs(0.5)
	want(Save.began and Sheet.coins != 77 and Combat.hero.share() == 1.0 and Combat.hero.power == Combat.hero.power_max and Sheet.name == "Fern" and World.kind != "", "and another new game knows nothing of the first (%d coins, %.0f of %.0f health, %s, %s)" % [Sheet.coins, hero().hp, hero().hp_max, Sheet.name, World.kind])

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
