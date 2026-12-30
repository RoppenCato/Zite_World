extends Boss
## Hrimgar, Jarl of the Frost Giants: his slam goes outward: stand near him, and then get away. His axe flies out along a line and comes back along another; from the hall's end the snow comes down in lanes.

func do_ring_slam(v: MobMove) -> void:
	v.sound("tell")
	var n := 2 if act == 0 else 4
	var s := 0.0
	for i in n:
		var secs := 2.3 if i == 0 else 1.45 / lerpf(1.0, quick, 0.5)
		var first := s
		v.after(first, func() -> void:
			v.tell(secs, v.own("attack2") if i % 2 == 0 else "attack2")
			if i % 2 == 0: v.mark("ring", {"at": at, "r0": 6.5, "r": 24.0, "t": secs})
			else: v.mark("circle", {"at": at, "r": 8.0, "t": secs})
			v.after(first + secs, func() -> void:
				v.sound("", 1.4)
				if i % 2 == 0:
					v.fx("", {"at": at, "r0": 6.5, "r": 24.0})
					v.hit_ring(at, 6.5, 24.0)
				else:
					v.fx("_in", {"at": at, "r": 8.0})
					v.hit_circle(at, 8.0)))
		s += secs + 0.25
	v.after(s + 0.4, v.done)

func do_avalanche(v: MobMove) -> void:
	v.tell(1.5, v.own("cast"))
	v.sound("tell")
	var waves := 2 if act == 0 else 3
	var a := rng.randf() * TAU
	for w in waves:
		v.after(w * 2.3, func() -> void:
			var n := 7
			var f := rng.randi() % 3      # from every lane it is one step to one that stays free
			lanes(v, middle(), a + w * PI * 0.5, n, (float(lair.r) * 2.0 + 4.0) / n, range(n).filter(func(i: int) -> bool: return i % 3 == f), 2.1, -1.0, 0.0, ""))
	v.after((waves - 1) * 2.3 + 2.7, v.done)

func do_axe_throw(v: MobMove) -> void:
	var secs := told_(1.3)
	v.tell(secs, v.own("attack"))
	v.sound("tell")
	var a := yaw_to(him().at)
	yaw = a
	face = a
	var far_ := minf(24.0, room(at, a))
	v.mark("line", {"at": at, "yaw": a, "long": far_, "wide": 2.8, "t": secs})
	v.after(secs, func() -> void:
		v.sound()
		var e := ahead(far_, a)
		v.fx("_fly", {"from": chest(), "to": e + Vector3(0, 1.2, 0), "t": 0.5, "scale": 2.0})
		v.hit_line(at, a, far_, 2.8)
		# it comes back to his hand by way of where he who fled it stands now
		v.after(secs + 0.6, func() -> void:
			var b := atan2(him().at.x - e.x, him().at.z - e.z)
			var l := Vector2(e.x - him().at.x, e.z - him().at.z).length() + 6.0
			v.mark("line", {"at": e, "yaw": b, "long": l, "wide": 2.8, "t": 1.2})
			v.after(secs + 1.8, func() -> void:
				v.sound("back")
				v.fx("_fly", {"from": e + Vector3(0, 1.2, 0), "to": e + Vector3(sin(b), 0, cos(b)) * l + Vector3(0, 1.2, 0), "t": 0.45, "scale": 2.0})
				v.hit_line(e, b, l, 2.8)
				v.after(secs + 2.4, v.done))))
