extends Bot
## he and his foe at the player's eye: what of a goblin and a boar is to be seen past him, both classes, at close quarters. out=C:/folder gives foe.png: a row for each class and creature, a column for each way the eye can stand.
## off=9 how far; near=3 the foe before him; ways=0:0:0.3,0.12:0.10:0.24 (to his right and higher for each metre it is off, how far it looks down)

func play() -> void:
	if DisplayServer.get_name() == "headless":      # it counts the points of drawn pictures
		want(false, "foe needs the card")
		return
	Save.began = true
	Ui.it.hud.unseen = true
	var V := main.view
	var ways: Array = Array(str(Main.args.get("ways", "0:0:0.3,%s:%s:%s" % [View.SIDE, View.HIGH, V.pitch])).split(",")).map(func(q: String) -> PackedFloat64Array: return q.split_floats(":"))
	var W := 460
	var H := 330
	var im := Image.create_empty(W * ways.size(), H * 4, false, Image.FORMAT_RGB8)
	var r := 0
	for cls: String in ["warrior", "magician"]:
		for id: String in ["goblin_scavenger", "wild_boar"]:
			Mobs.clear()
			_be(cls, 4, true, "common")
			var s := World.spot("start")
			await tp(s.x, s.z)
			hero().yaw = PI
			V.yaw = PI
			V.want = float(Main.args.get("off", 9.0))
			var m := Trial.mob(id, 2.6, 4)
			Combat.aim_at(m)
			await secs(1.5)
			for i in ways.size():
				View.SIDE = ways[i][0]
				View.HIGH = ways[i][1]
				V.pitch = ways[i][2]
				if hero().yaw != V.yaw: V.yaw = hero().yaw
				Combat.hero.hp = Combat.hero.hp_max
				for j in 12:      # it stays where it is, before him
					m.at = hero().at + Vector3(sin(hero().yaw), 0, cos(hero().yaw)) * float(Main.args.get("near", 3.0))
					m.at.y = World.height(m.at.x, m.at.z)
					await step(3)
				await RenderingServer.frame_post_draw
				var p := main.get_viewport().get_texture().get_image()
				if out and r in [0, 3]: p.save_png(out.path_join("whole_%d_%d.png" % [r, i]))
				p.convert(Image.FORMAT_RGB8)
				var k := p.get_height() / 720.0
				var c := Rect2i(int(p.get_width() * 0.5 - W * 0.5 * k), int(p.get_height() * 0.5 - H * 0.42 * k), int(W * k), int(H * k))
				p = p.get_region(c)
				p.resize(W, H, Image.INTERPOLATE_LANCZOS)
				im.blit_rect(p, Rect2i(0, 0, W, H), Vector2i(W * i, H * r))
			r += 1
	if out: im.save_png(out.path_join("foe.png"))
