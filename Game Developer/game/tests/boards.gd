extends Bot
## ALL every board opened by its key or button, looked at, and shut; pictures with out=C:/folder, only=bag,shop for a few, theme=wood|stone|clean

func play() -> void:
	Save.began = true
	for q: Array in [["sword", {}], ["ring", {}], ["necklace", {}], ["helm", {}], ["cloak", {}], ["axe", {}], ["meat", {"n": 7}], ["pelt", {"n": 3}], ["gem", {"n": 2}], ["roast", {"n": 4}], ["sword", {"name": "Sword of the wolf", "icon": "long_sword", "rare": "rare", "level": 4, "sums": {"blow": 6, "armour": 1}, "lines": [["Burns for 4 more", "good"]], "price": 180}]]:
		Bag.give(({"it": q[0]} as Dictionary).merged(q[1], true), 1, false)
	Bag.coins = 340
	Ui.level = 4
	Ui.bar("mana", 38, 60)
	Ui.bar("xp", 130, 400)
	Ui.mark("quest", hero().at + Vector3(20, 0, 14), "quest", "Edda")
	Ui.plate("edda", {"at": hero().at + Vector3(sin(hero().yaw) * 5.0 + 1.5, 0, cos(hero().yaw) * 5.0), "name": "Edda", "words": "Smith", "mark": "!"})
	var talk := {"who": "Edda", "words": "Smith", "text": "You there. If you go up to the old mine, take a torch and somebody you trust. The last two who went without came back as one.", "choices": [["Show me what you have", func() -> void: pass], ["What is in the mine?", func() -> Dictionary: return {"who": "Edda", "text": "Ask me when you have been.", "choices": [["Farewell"]]}], ["Farewell"]]}
	var stall := {"title": "Edda's smithy", "sells": [{"it": "sword"}, {"it": "axe"}, {"it": "helm"}, {"it": "potion_red", "n": 5}, {"it": "potion_green", "n": 0}, {"it": "necklace"}]}
	var L := {
		"hud": func() -> void: _much(),
		"title": func() -> void: Ui.open("title"),
		"menu": func() -> void: act("menu"),
		"bag": func() -> void: act("bag"),
		"map": func() -> void: act("map"),
		"settings": func() -> void: Ui.open("settings"),
		"saves": func() -> void: Ui.open("saves", "read"),
		"talk": func() -> void: Ui.talk(talk),
		"shop": func() -> void: Ui.shop(stall),
		"ask": func() -> void: Ui.ask("Sell the ring of the red stone?", "Sell", func() -> void: pass),
		"over": func() -> void: Ui.open("over", {"fell": true}),
		"reports": func() -> void: Ui.open("reports")}
	await secs(1.0)
	Save.write(1, "Level 4, the Green Meadows")
	Save.write(2, "Level 11, Frost Hollow")
	var only: String = Main.args.get("only", "")
	for n: String in L:
		if only and not n in only.split(","): continue
		L[n].call()
		await secs(1.6)
		if n != "hud": want(Ui.panel == n, "%s is open (%s)" % [n, Ui.panel])
		for p: String in Ui.shown: _whole(p)
		if n == "bag": mouse(_cell("bag", 1, 10))
		await secs(0.2)
		await pic(n)
		if n == "settings":
			for part: String in ["Picture", "Sound", "Play", "Keys", "Reports"]:
				await press_on(part)
				await secs(0.3)
				_whole("settings")
				await pic("settings_" + part.to_lower())
		if n == "talk":
			tap(KEY_2)
			await secs(0.3)
			want(Ui.panel == "talk" and Ui.get_panel("talk").what.text.begins_with("Ask me"), "a choice goes on with the next talk")
			tap(KEY_1)
			await secs(0.2)
			want(Ui.panel == "", "and the last one ends it")
		if n in ["title", "over"]: Ui.close()
		else:
			while Ui.panel: act("menu")
		await secs(0.3)
		want(Ui.panel == "", "%s is shut" % n)

func _cell(board: String, which: int, i: int) -> Vector2:
	var c: UiCells = Ui.get_panel(board).find_children("*", "UiCells", true, false)[which]
	return c.get_global_transform() * c.rect(i).get_center()

func _much() -> void:
	Ui.head("The Green Meadows", "Beasts of level 1 to 4")
	Ui.say("You found an old key")
	Ui.got("Ring of the red stone", "ring", 1, "rare")
	Ui.got("Raw meat", "meat", 3)
	Ui.prompt("Talk to Edda")
	Ui.goal("Fell the wolves by the mill", 3, 10)
	var p := hero().at + Vector3(0, 1.4, 0)
	for q: Array in [["24", "hit", -1.4], ["61", "crit", -0.4], ["12", "hurt", 0.5], ["+45", "heal", 1.2], ["+120", "xp", 2.0]]: Ui.number(p + Vector3(q[2], randf() * 0.6, 0), q[0], q[1])
	hero().hp = 62.0
	hero().breath = 48.0

## Nothing of a board may lie beyond the glass.
func _whole(n: String) -> void:
	var r := Ui.get_panel(n).get_global_rect()
	want(Rect2(Vector2(-1, -1), Ui.size() + Vector2(2, 2)).encloses(r), "%s stands whole on the glass (%s of %s)" % [n, r, Ui.size()])
