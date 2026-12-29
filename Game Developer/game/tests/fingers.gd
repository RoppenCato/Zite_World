extends Bot
## ALL a phone: the stick runs and sprints him, the right thumb turns the eye, the round buttons strike, guard, jump and dodge, the belt and the boards answer a finger
## ARGS touch=1 dp=1 W=412 H=915

func play() -> void:
	Foes.peace = true
	Save.began = true
	await tp(0, 0)
	await secs(0.3)
	var g := Ui.size()
	var T: UiTouch = Ui.it.touch
	want(T._on and Ui.small(), "stick and buttons stand on a glass of %.0f by %.0f" % [g.x, g.y])
	var was := hero().at
	var s := Vector2(90, g.y - 190.0)
	finger(0, s)
	finger_to(0, s + Vector2(0, -60))
	await secs(2.0)
	var run := hero().at.distance_to(was)
	want(run > 6.0, "the stick runs him %.1f m in 2 s" % run)
	was = hero().at
	finger_to(0, s + Vector2(0, -95))
	await secs(2.0)
	want(hero().at.distance_to(was) > run * 1.15, "pushed past its rim he sprints: %.1f m" % hero().at.distance_to(was))
	var yaw := main.view.yaw
	finger(1, Vector2(g.x * 0.6, g.y * 0.42))
	finger_to(1, Vector2(g.x * 0.6 - 70.0, g.y * 0.42))
	await step(3)
	want(absf(angle_difference(main.view.yaw, yaw)) > 0.2, "the other thumb turns the eye meanwhile (%.2f)" % angle_difference(main.view.yaw, yaw))
	finger_up(1)
	finger_up(0)
	await secs(0.8)
	was = hero().at
	await secs(0.5)
	want(hero().at.distance_to(was) < 0.05, "let go he stands")
	finger(0, T._place("jump")[0])
	finger_up(0)
	await secs(0.25)
	want(hero().at.y > was.y + 0.3, "he jumps")
	await secs(1.0)
	was = hero().at
	finger(0, T._place("dodge")[0])
	finger_up(0)
	await secs(0.6)
	want(hero().at.distance_to(was) > 1.0, "he dodges")
	await secs(0.6)
	finger(0, T._place("guard")[0])
	await secs(0.5)
	want(hero().guarding, "the shield is up while its button is held")
	finger_up(0)
	await secs(0.5)
	want(not hero().guarding, "and down again")
	Snd.heard.clear()
	finger(0, T._place("strike")[0])
	await step(2)
	finger_up(0)
	await secs(0.6)
	want(Snd.heard.any(func(n: String) -> bool: return n.begins_with("swish")), "he strikes")
	hero().hp = 40.0
	var b: Rect2 = Ui.it.hud._belt_at[0]
	finger(0, b.get_center())
	finger_up(0)
	await secs(0.6)
	want(hero().hp > 41.0, "the first of the belt is eaten")
	await pic("phone")
	for q: Array in T._tops():
		if q[0] == "report": continue
		finger(0, q[2])
		finger_up(0)
		await secs(0.3)
		want(Ui.panel == q[0], "its button opens %s" % q[0])
		if q[0] == "bag":
			var c: UiCells = Ui.get_panel("bag").find_children("*", "UiCells", true, false)[0]
			_touch(c.get_global_transform() * c.rect(1).get_center())
			await secs(0.2)
			want(Ui.it.tip.visible, "a finger on a thing lays its card beside it")
			await pic("phone_bag")
		Ui.close()
		await secs(0.2)

func _touch(at: Vector2) -> void:
	finger(0, at)
	finger_up(0)
