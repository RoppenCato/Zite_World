extends Bot
## What a scroll does to be seen: the moment over a piece on a board, taken and lost, and the light of a weapon with five and more on it. Owner: Stan.
##   sh tools/play.sh charms C:/folder
## ARGS W=1600 H=900 hud=0 most=300

func play() -> void:
	Save.began = true
	Camps.on = false
	Ui.it.hud.unseen = true
	warrior(20)
	await _boards()
	for q: Array in [[[], 0], [["might_bold", "might_bold", "might_bold"], 1], [["might_mad", "might_mad", "might_mad", "might_mad", "might_mad"], 1]]:      # a real weapon with scrolls on it shines by itself
		var w: Dictionary = Sheet.gear.weapon
		w.scrolls = {"left": 5 - (q[0] as Array).size(), "took": q[0], "lost": 0}
		await step(45)
		var l := Fx.it.ones.filter(func(e: FxOne) -> bool: return e.id == "weapon_plus" and e.over == INF)
		want(l.size() == int(q[1]), "+%d: %d lights on it" % [Items.plus(w), l.size()])
		if q[1]: want(l.size() and l[0].n == Items.plus(w), "and of that number")
	Sheet.gear.weapon.erase("scrolls")
	await step(45)
	for q: Array in [["day", 12.0], ["night", 0.0]]:
		World.at_hour(q[1])
		await tp(20, 1080)
		Mobs.clear()
		main.view.yaw = 2.6
		hero().yaw = 0.6
		main.view.want = 3.2
		await step(40)
		for n: int in [0, 5, 10, 16, 22, 30]:
			var f := Fx.play("weapon_plus", {"unit": Combat.hero, "n": n}) if n else null
			await step(40)
			await pic("plus_%s_%02d" % [q[0], n])
			if f: f.stop()
			await step(20)

func _at(i: int) -> Rect2: return Rect2(Vector2(180 + (i % 4) * 380, 170 + (i / 4) * 270), Vector2(56, 56))

## Twelve squares, as pieces lie on a board: each is read, then four are sure, four are mad and four are lost.
func _boards() -> void:
	var over := ColorRect.new()
	over.color = Color("241c30")
	over.set_anchors_preset(Control.PRESET_FULL_RECT)
	Ui.it.add_child(over)
	var pics := ["sword_04", "warrior_chest_04", "greatsword_04", "shield_04"]
	for i in 3 * 4:
		var c := Control.new()
		c.size = Vector2(56, 56)
		c.position = Vector2(180 + (i % 4) * 380, 170 + (i / 4) * 270)
		over.add_child(c)
		var id: String = pics[i % 4]
		c.draw.connect(func() -> void: UiCells.draw_place(c, Rect2(Vector2.ZERO, c.size), {"icon": id, "rarity": "rare"}))
	await step(3)
	var fired := {}
	var t := 0.0
	for s: float in [0.0, 0.20, 0.45, 0.72, 0.84, 0.93, 1.07, 1.27, 1.45]:
		while t < s:
			await step()
			t += F
			if t >= 0.8 and t < 0.8 + F: for i in 3 * 4: FxBoard.play("scroll_lost" if i >= 8 else "scroll_took", over, _at(i), {"strong": 0 if i < 4 else 2})
		if fired.is_empty():
			for i in 3 * 4:
				var r := _at(i)
				fired[i] = FxBoard.play("scroll_read", over, r)
			continue
		await pic("board_%.2f" % s)
	over.queue_free()
	await step(2)
