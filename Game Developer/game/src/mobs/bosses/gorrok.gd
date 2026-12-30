extends Boss
## Gorrok Stonefist: throws rocks from his hoard, one after the other, to where one is going; his slam shakes the ground a second time further out. At half he is angry: three slams, faster and faster.

func do_throw_rock(v: MobMove) -> void:
	v.sound("tell")
	var n := 3 if act == 0 else 4
	for i in n:
		v.after(i * 1.0, func() -> void:
			v.tell(0.5, v.own("attack"))
			var s := v.t
			v.after(s + 0.45, func() -> void:
				var p := MobMove.where_he_goes(1.2) if i % 2 == 0 else MobMove.ground(him().at)
				v.mark("circle", {"at": p, "r": 3.0, "t": 1.3})
				v.fx("_fly", {"from": spot("hand_r") + Vector3(0, 1, 0), "to": p, "t": 1.3, "arc": 5.0, "scale": 2.0})
				v.sound()
				v.after(s + 1.75, func() -> void:
					v.fx("", {"at": p, "r": 3.0})
					Mobs.heard("%s_throw_rock_land" % id, p, 1.2)
					v.hit_circle(p, 3.0))))
	v.after(n * 1.0 + 1.0, v.done)

func do_king_slam(v: MobMove) -> void:
	var secs := [1.5] if act == 0 else [1.3, 1.0, 0.8]
	var s := 0.0
	for i in secs.size():
		var w: float = secs[i]
		var first := s
		v.after(first, func() -> void:
			v.tell(w, v.own("attack2"))
			v.sound("tell")
			yaw = lerp_angle(yaw, yaw_to(him().at), 0.8)
			face = yaw
			var p := ahead(3.4)
			v.mark("circle", {"at": p, "r": 5.0, "t": w})
			v.after(first + w, func() -> void:
				v.fx("", {"at": p, "r": 5.0})
				v.sound("", 1.4)
				v.hit_circle(p, 5.0)
				v.mark("ring", {"at": p, "r0": 6.2, "r": 11.0, "t": 0.9})
				v.after(first + w + 0.9, func() -> void:
					v.fx("_out", {"at": p, "r0": 6.2, "r": 11.0})
					v.hit_ring(p, 6.2, 11.0, 1.8))))
		s += w + 0.45
	v.after(s + 0.7, v.done)

func on_act(_n: int) -> void: cd.king_slam = 0.0
