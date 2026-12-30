extends Boss
## King Zithrael, the Evernight King. Three acts. The sword: three cleaves, each wider than the last, and waves that run from its blade. The night: the sky falls, and lances of dark cross the hall. The heart: it beats, and with each beat a ring goes out from him: through the gaps, while all the rest goes on.

func do_great_cleave(v: MobMove) -> void:
	v.sound("tell")
	var L := [[1.3, 2.0, 7.0], [0.8, 3.2, 7.5], [1.2, TAU, 8.5]]
	if act == 2: L.append([1.0, 2.0, 13.0])
	var s := 0.0
	for i in L.size():
		var q: Array = L[i]
		var first := s
		v.after(first, func() -> void:
			var a := yaw_to(him().at)
			yaw = lerp_angle(yaw, a, 0.75)
			face = yaw
			if d > 2.0: vel = Vector2(sin(yaw), cos(yaw)) * minf(9.0, d * 2.5)
			var p := ahead(0.6)
			var y := yaw
			v.tell(q[0], "attack2" if i % 2 == 0 else "attack")
			if q[1] > 6.0: v.mark("circle", {"at": p, "r": q[2], "t": q[0]})
			else: v.mark("cone", {"at": p, "yaw": y, "wide": q[1], "r": q[2], "t": q[0]})
			v.after(first + q[0], func() -> void:
				v.sound("", 1.2)
				v.fx("", {"at": p, "yaw": y, "wide": q[1], "r": q[2], "n": i + 1})
				if q[1] > 6.0: v.hit_circle(p, q[2])
				else: v.hit_cone(p, y, q[1], q[2], v.much() * 0.7)))
		s += float(q[0]) + 0.2
	v.after(s + 0.5, v.done)

func do_sword_wave(v: MobMove) -> void:
	v.sound("tell")
	var n := 1 if act == 0 else 2
	for w in n:
		v.after(w * 1.5, func() -> void:
			var s := v.t
			var a := yaw_to(him().at)
			yaw = a
			face = a
			v.tell(1.2, "sword_wave" if fig.has("sword_wave") else "attack")
			for i in 3:
				var b := a + (i - 1) * 0.42 + (0.21 if w == 1 else 0.0)
				v.mark("line", {"at": at, "yaw": b, "long": 30.0, "wide": 2.8, "t": 1.2})
				Trial.sweep("line", {"at": at, "yaw": b, "long": 30.0, "wide": 2.8}, 0.0, 1.2, 1.2)
				v.after(s + 1.2, func() -> void:
					var f := Vector3(sin(b), 0, cos(b))
					Lies.put({"at": at + f * 1.6, "r": 1.4, "for": 30.0 / 19.0, "way": Vector2(f.x, f.z) * 19.0, "every": 9.0, "src": self, "id": "sword_wave", "school": "shadow", "much": v.much(), "shove": 3.0, "fx": "%s_sword_wave_fly" % id, "test": func(q: Lies.One) -> bool: return MobMove.in_line(him(), q.at - f * 1.0, b, 2.0, 2.8)}))
			v.after(s + 1.2, func() -> void: v.sound()))
	v.after((n - 1) * 1.5 + 2.0, v.done)

func do_falling_sky(v: MobMove) -> void:
	v.sound("tell")
	v.light("_cast", {"t": 2.0})
	var e := rain(v, 9 if act == 1 else 7, 3.4, 1.7, 0.42, 6.0)
	if fig.has("falling_sky"): fig.through("falling_sky", [1.2, e + 1.7, e + 2.2], [1.3, 2.8, 3.22])      # the sword to the sky, and into the ground with the great one
	else: fig.holds("cast")
	v.after(e, func() -> void:      # and one great one: leave the middle of it
		var s := v.t
		var p := MobMove.ground(him().at)
		v.mark("circle", {"at": p, "r": 9.0, "t": 2.2})
		v.fx("_fly", {"from": p + Vector3(6, 26, 4), "to": p, "t": 2.2, "scale": 3.0})
		v.after(s + 2.2, func() -> void:
			v.fx("", {"at": p, "r": 9.0, "scale": 2.4})
			v.sound("land", 1.5)
			v.hit_circle(p, 9.0)
			v.after(s + 2.6, v.done)))

func do_night_lances(v: MobMove) -> void:
	v.sound("tell")
	var a := rng.randf() * TAU
	for w in 3:
		v.after(w * 1.5, func() -> void:
			v.tell(1.35, v.own("sword_wave" if fig.has("sword_wave") else "cast"))
			var n := 9
			var free: Array = range(n).filter(func(i: int) -> bool: return i % 2 == w % 2)
			lanes(v, middle(), a + (PI * 0.5 if w == 1 else 0.0 if w == 0 else PI * 0.25), n, (float(lair.r) * 2.0 + 4.0) / n, free, 1.6))
	v.after(3.0 + 1.6 + 0.4, v.done)

func do_heartbeat(v: MobMove) -> void:
	if not fig.has("heartbeat") or not fig.breathes("heartbeat", 1.3, 4.3): fig.holds("cast")
	v.sound("tell")
	v.light("_cast", {"t": 5.0})
	for w in 4:      # near is safe, then far, then near again
		v.after(w * 1.35, func() -> void:
			Mobs.heard("%s_heartbeat_tell" % id, at, 1.0)
			var L := [[5.0, 10.0], [15.0, 21.0]] if w % 2 == 0 else [[0.0, 5.0], [10.0, 15.0], [21.0, 27.0]]
			for q: Array in L:
				if q[0] <= 0.1: v.mark("circle", {"at": at, "r": q[1], "t": 1.5})
				else: v.mark("ring", {"at": at, "r0": q[0], "r": q[1], "t": 1.5})
			v.after(w * 1.35 + 1.5, func() -> void:
				v.sound("", 1.3)
				for q: Array in L:
					v.fx("", {"at": at, "r0": q[0], "r": q[1]})
					v.hit_ring(at, q[0], q[1])))
	v.after(3 * 1.35 + 1.5 + 0.6, v.done)

func on_act(n: int) -> void:
	Fx.play("%s_act_%d" % [id, n + 1], {"at": middle(), "r": lair.r, "school": "shadow"})
	cd.falling_sky = 0.0 if n == 1 else 6.0
	if n == 2: cd.heartbeat = 0.0
