extends Bot
## A foe seen through a thinned awning, tent or roof is taken by a click, as in the open:     sh tools/play.sh click C:/folder

func play() -> void:
	Save.began = true
	warrior(20)
	Combat.lay(Combat.hero, {"id": "walker", "undying": true})
	for q: Array in [["a stall of Aurenhal", 20.6, 161.0, PI], ["another stall", 12.0, 143.0, deg_to_rad(30.0)], ["the tent of Saffra", 876.9, 36.0, deg_to_rad(170.0)], ["the market hall", -30.7, 150.9, PI * 0.5], ["the open field", 110.0, 1280.0, 0.0]]:
		Mobs.clear()
		await tp(q[1], q[2])
		hero().yaw = q[3]
		main.view.yaw = q[3]
		main.view.pitch = 0.30
		await secs(1.2)
		var m := Trial.mob("goblin_scavenger", 1.5, 20)
		for j in 20:
			m.at = hero().at + Vector3(sin(q[3]), 0, cos(q[3])).rotated(Vector3.UP, -0.9) * 1.3
			await step(1)
		m.in_fight = true      # else a click beside a stall's keeper means the keeper (Folk.rather)
		var got := 0
		for k in 6: if Does.under(View.cam.unproject_position(m.at + Vector3(0, m.tall * (0.2 + 0.13 * k), 0))) == m: got += 1
		Combat.aim_at(null)
		click(get_viewport().get_final_transform() * View.cam.unproject_position(m.chest()) / Ui.unit)      # the camera counts in the glass inside, a pointer in the window
		await step(2)
		want(got == 6 and Combat.target == m, "%s: %d of 6 points of the goblin are on it, a click takes it" % [q[0], got])
		await pic(str(q[0]).replace(" ", "_"), true)
