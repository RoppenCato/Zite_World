extends Boss
## Captain Dreadmoor: his ghost ship fires over the deck in rows, and between two rows there is room; the crew comes when he whistles; the pistol is aimed along a line, and at half the hook comes after it.

func do_cannon_rows(v: MobMove) -> void:
	v.tell(1.2, v.own("cast"))
	v.sound("tell")
	var waves := 2 if act == 0 else 4
	var a: float = lair.yaw + (0.0 if rng.randf() < 0.5 else PI * 0.5)
	for w in waves:
		v.after(w * 1.7, func() -> void:
			var n := 9
			var odd := w % 2
			var free: Array = range(n).filter(func(i: int) -> bool: return i % 2 == odd)
			lanes(v, middle(), a if act == 0 or w < 2 else a + PI * 0.5, n, (float(lair.r) * 2.0 + 4.0) / n, free, told_(1.7)))
	v.after((waves - 1) * 1.7 + told_(1.7) + 0.5, v.done)

func do_ghost_crew(v: MobMove) -> void:
	v.tell(1.0, v.own("cast"))
	v.sound("tell")
	v.after(1.0, func() -> void:
		for i in mini(3, 5 - alive(helpers).size()): helper("pirate_cutthroat", on_floor(yaw + PI + (i - 1) * 0.8, 5.0, at), level - 1, {"name": "Drowned Hand", "hp": 0.022, "dmg": 0.16, "ghost": 0.45, "specials": []})
		v.after(1.6, v.done))

func do_pistol(v: MobMove) -> void:
	var n := 1 if act == 0 else 3
	for i in n:
		v.after(i * 1.0, func() -> void:
			var s := v.t
			var a := yaw_to(him().at)
			yaw = a
			face = a
			v.tell(0.95, v.own("attack"))
			v.sound("tell")
			v.mark("line", {"at": at, "yaw": a, "long": 30.0, "wide": 1.5, "t": 0.95})
			v.after(s + 0.95, func() -> void:
				v.sound("", 1.3)
				v.fx("", {"from": spot("hand_l"), "to": ahead(30.0, a) + Vector3(0, 1.2, 0), "at": at, "yaw": a, "long": 30.0, "wide": 1.5})
				v.hit_line(at, a, 30.0, 1.5)))
	if act == 0:
		v.after(1.4, v.done)
		return
	# the hook: along one more line, and it pulls him in to a wide blow
	v.after(n * 1.0 + 0.2, func() -> void:
		var s := v.t
		var a := yaw_to(him().at)
		yaw = a
		face = a
		v.mark("line", {"at": at, "yaw": a, "long": 20.0, "wide": 1.8, "t": 1.1})
		v.after(s + 1.1, func() -> void:
			v.fx("_hook", {"from": spot("hand_l"), "to": ahead(20.0, a) + Vector3(0, 1.0, 0), "at": at, "yaw": a, "long": 20.0})
			v.sound("hook")
			if v.hit_line(at, a, 20.0, 1.8, 0.8): Combat.shove(him(), ahead(2.4, a), 0.35, 2.0)
			v.tell(1.1, "attack2")
			v.mark("circle", {"at": at, "r": 4.6, "t": 1.2})
			v.after(s + 2.3, func() -> void:
				v.fx("_cut", {"at": at, "r": 4.6})
				v.hit_circle(at, 4.6, 2.4)
				v.after(s + 2.7, v.done))))
