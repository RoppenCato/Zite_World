extends Boss
## Nyxaroth, the Evernight Dragon: he flies over his eyrie and breathes down whole lanes of it; when he puts out the stars, only by the pale lights does one live; behind him sweeps the tail, before him the wings drive one back.

const LIGHT := [["tube", [0, 1.2, 0], [0.7, 2.4, 0.7], "8a86a8", "body"], ["ball", [0, 2.8, 0], [0.9, 0.9, 0.9], "fff2c8", "body", 1]]

func do_breath_lanes(v: MobMove) -> void:
	sealed(true)
	v.sound("tell")
	fig.keep("fly")
	v.each = func(dt: float) -> void: aloft(dt, 12.0)
	var wide := (float(lair.r) * 2.0 + 4.0) / 7.0
	var n := 2 if act == 0 else 3
	var a0 := rng.randf() * TAU
	for i in n:
		var a := a0 + i * PI * 0.5
		var s := 1.0 + i * 3.0
		var f := rng.randi() % 3      # from every lane it is one step to one that stays free
		var free: Array = range(7).filter(func(k: int) -> bool: return k % 3 == f)
		var side := Vector3(cos(a), 0, -sin(a))
		v.after(s, func() -> void:
			for k in 7:
				if k in free: continue
				var p := middle() + side * (k - 3) * wide - Vector3(sin(a), 0, cos(a)) * (float(lair.r) + 4.0)
				v.mark("line", {"at": p, "yaw": a, "long": float(lair.r) * 2.0 + 8.0, "wide": wide * 0.95, "t": 2.3}))
		v.after(s + 1.1, func() -> void: if fig.has("breath_lanes"): fig.breathes("breath_lanes", 1.1, 1.0))
		v.after(s + 2.05, func() -> void:
			var t0 := v.t
			var did := [false]
			v.sound("", 1.5)
			v.each = func(_dt: float) -> void:
				var u := (v.t - t0) / 1.0
				var L := float(lair.r) * 2.0 + 20.0
				var p := middle() + Vector3(sin(a), 0, cos(a)) * L * (clampf(u, 0.0, 1.0) - 0.5)
				at = Vector3(p.x, World.height(p.x, p.z), p.z)
				yaw = a
				face = a
				air = 9.0
				if did[0] or u < 0.25: return
				did[0] = true
				for k in 7:
					if k in free: continue
					var q := middle() + side * (k - 3) * wide
					var e := q - Vector3(sin(a), 0, cos(a)) * (float(lair.r) + 4.0)
					v.fx("", {"at": e, "from": e, "to": q + Vector3(sin(a), 0, cos(a)) * (float(lair.r) + 4.0), "yaw": a, "long": float(lair.r) * 2.0 + 8.0, "wide": wide})
					v.hit_line(e, a, float(lair.r) * 2.0 + 8.0, wide * 0.95))
	var e := 1.0 + n * 3.0
	v.after(e, func() -> void:
		at = MobMove.ground(middle())
		air = 11.0
		v.each = func(dt: float) -> void: air = maxf(0.0, air - dt * 14.0))
	v.after(e + 0.9, v.done)

func do_darkness(v: MobMove) -> void:
	var secs := 4.6 if act == 0 else 4.0
	v.light("_cast", {"t": secs})
	v.sound("tell")
	if fig.has("darkness"): fig.through("darkness", [0.9, secs - 0.25, secs], [1.0, 1.8, 2.0])      # the wings round her, and flung open
	else: fig.holds("cast")
	v.cast(secs, "Darkness", func() -> void: pass, false)
	var L: Array = []
	var a0 := rng.randf() * TAU
	var n := 3 if act == 0 else 2
	for i in n:
		var p := on_floor(a0 + TAU * i / n, float(lair.r) * 0.6)
		L.append(p)
		var q := prop("ruins/evernight/safe_light", LIGHT, p)
		v.light("_safe", {"at": p, "r": 4.0, "t": secs + 0.4, "unit": null, "school": "light"})
		v.after(secs + 0.6, func() -> void: breaks_thing(q))
	Trial.sweep("but", {"at": L, "r": 4.0}, 0.0, 0.0, secs + 0.1)
	v.after(secs, func() -> void:
		v.sound("", 1.5)
		v.fx("", {"at": middle(), "r": float(lair.r) + 6.0, "safe": L})
		for p: Vector3 in L: if MobMove.in_circle(him(), p, 4.0): return
		if Vector2(him().at.x - lair.at.x, him().at.z - lair.at.z).length() < float(lair.r) + 12.0: v.hit())
	v.after(secs + 0.7, v.done)

func do_tail_sweep(v: MobMove) -> void:
	var secs := told_(1.3)
	var back: bool = absf(angle_difference(yaw, yaw_to(him().at))) > 1.4
	v.tell(secs, "tail_sweep" if back and fig.has("tail_sweep") else "attack2")
	v.sound("tell")
	var a := yaw + (PI if back else 0.0)
	v.mark("cone", {"at": at, "yaw": a, "wide": 3.6, "r": 10.5, "t": secs})
	v.after(secs, func() -> void:
		v.sound()
		v.fx("", {"at": at, "yaw": a, "wide": 3.6, "r": 10.5})
		v.hit_cone(at, a, 3.6, 10.5))
	v.after(secs + 0.4, v.done)

func do_wing_gust(v: MobMove) -> void:
	v.tell(1.4, "wing_gust" if fig.has("wing_gust") else "cast")
	v.sound("tell")
	var a := yaw_to(him().at)
	yaw = a
	face = a
	v.mark("cone", {"at": at, "yaw": a, "wide": 1.5, "r": 20.0, "t": 1.4})
	v.after(1.4, func() -> void:
		v.sound()
		v.fx("", {"at": at, "yaw": a, "wide": 1.5, "r": 20.0})
		if v.hit_cone(at, a, 1.5, 20.0): Mobs.throw_him(at, 9.0, 0.5, 3.0))
	v.after(1.9, v.done)
