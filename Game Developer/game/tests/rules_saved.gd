extends Bot
## The sheet in the game itself: a new hero, his things and talents, written, another hero, opened again: he is who he was. And a new game after it knows nothing of him. Owner: Norm.
##   sh tools/run.sh bot=rules_saved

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
	var was := var_to_str(Sheet._give())
	want(Save.write(1), "it is written")
	want("Kept" in str(Save.list()[0].words) if Save.list() else false, "and the list says whose it is")
	Ui.begin(2, "Other", "warrior", {})
	await secs(0.3)
	want(Sheet.name == "Other" and Sheet.coins != 77 and Sheet.points.is_empty() and Sheet.count("junk_slime_1") == 0, "another hero has nothing of hers")
	Ui.go_on(1)
	await secs(0.3)
	want(var_to_str(Sheet._give()) == was, "opened again she is who she was")
	want(Sheet.name == "Kept" and Sheet.coins == 77 and Sheet.talent("bitter_wind") == 3 and Sheet.count("junk_slime_1") == 7 and Sheet.gear.has("weapon"), "with her coins, talents, bag and staff")
	Sheet.start()
	want(var_to_str(Sheet._give()) == was, "and stays so when a scene starts again")
