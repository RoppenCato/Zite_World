extends Boss
## Sekhar the Deathstalker: digs himself in, and the ground shows where he goes: beneath one's feet, until it stops. Then one has a second. Poison lies in pools; his tail falls along a line.

func do_burrow(v: MobMove) -> void: _dig(v, 1 if act == 0 else 3)

func _dig(v: MobMove, left: int) -> void:
	var s := v.t
	var R := 4.2
	v.tell(0.8, v.own("cast"))
	v.sound("tell")
	var chase := 2.2 if left == 1 or act == 0 else 1.5
	v.after(s + 0.8, func() -> void:
		hides(true, "_burrow")
		var ring := v.mark("circle", {"at": at, "r": R, "t": chase + 1.0})
		var p := [at]
		v.each = func(dt: float) -> void:
			if v.t < s + 0.8 + chase:
				p[0] = MobMove.ground((p[0] as Vector3).move_toward(him().at, dt * 13.0))
				MobMove.shift(ring, p[0])
				at = p[0]
		v.after(s + 1.8 + chase, func() -> void:
			v.each = Callable()
			hides(false, "_burrow")
			fig.one("emerge" if fig.has("emerge") else "attack2", 0.8)
			v.fx("_up", {"at": at, "r": R})
			v.sound("", 1.4)
			if MobMove.in_circle(him(), at, R):
				v.hit()
				Mobs.throw_him(at, 5.0, 0.6, 6.0)
			if left > 1: v.after(s + 2.6 + chase, _dig.bind(v, left - 1))
			else: v.after(s + 2.2 + chase, v.done)))

func do_poison_pool(v: MobMove) -> void:
	v.sound("tell")
	v.tell(0.8, v.own("attack"))
	v.after(rain(v, 3 if act == 0 else 5, 3.0, 1.4, 0.45, 6.5, -1.0, {"throws": true, "lie": {"for": 13.0, "much": 0.45, "every": 0.8}}) + 0.2, v.done)

func do_tail_line(v: MobMove) -> void:
	var secs := told_(1.3)
	v.tell(secs, v.own("attack2"))
	v.sound("tell")
	var a := yaw_to(him().at)
	yaw = a
	face = a
	for i in ([0] if act == 0 else [-1, 0, 1]):
		var b: float = a + i * 0.5
		v.mark("line", {"at": at, "yaw": b, "long": 18.0, "wide": 2.6, "t": secs})
		v.after(secs, func() -> void:
			v.fx("", {"at": at, "yaw": b, "long": 18.0, "wide": 2.6, "from": chest(), "to": ahead(18.0, b)})
			v.hit_line(at, b, 18.0, 2.6))
	v.after(secs, func() -> void: v.sound())
	v.after(secs + 0.4, v.done)
