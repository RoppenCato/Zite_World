extends Boss
## Mawgrim the Drowned Maw: three heads, three breaths. Fire sweeps before him, frost goes in lances with room between them, venom falls in pools. At half a fourth head wakes: then all breathe at once, and one side is left free.

func do_fire_breath(v: MobMove) -> void:
	var secs := told_(1.5)
	var a := yaw_to(him().at)
	var own := fig.breathes("fire_breath", secs, 2.6)      # the head goes from its right to its left by itself, 1.46 rad of the way
	var way_ := 1.0 if own or rng.randf() < 0.5 else -1.0
	yaw = a
	if not own: v.tell(secs, "cast")
	v.sound("tell")
	var h := v.mark("cone", {"at": at, "yaw": a - way_ * 0.7, "wide": 0.9, "r": 18.0, "t": secs})
	Trial.sweep("cone", {"at": at, "yaw": a - way_ * 0.7, "wide": 0.9, "r": 18.0}, way_ * 1.8 / 2.6, secs, 2.6)
	v.after(secs, func() -> void:
		h.stop()
		v.sound()
		var b := v.light("", {"at": at, "yaw": a - way_ * 0.7, "wide": 0.9, "r": 18.0, "from": spot("mouth_a"), "t": 2.6})
		var bite := [0.0]
		v.each = func(dt: float) -> void:
			var y := a + way_ * lerpf(-0.7, 1.1, clampf((v.t - secs) / 2.6, 0.0, 1.0))
			yaw = y - (lerpf(-0.73, 0.73, clampf((v.t - secs) / 2.6, 0.0, 1.0)) if own else 0.0)
			face = yaw
			MobMove.turn(b, y)
			bite[0] -= dt
			if bite[0] <= 0.0 and v.hit_cone(at, y, 0.8, 18.0, v.much() * 0.45): bite[0] = 0.6)
	v.after(secs + 2.7, v.done)

func do_frost_breath(v: MobMove) -> void:
	var secs := told_(1.4)
	var a := yaw_to(him().at)
	if not fig.breathes("frost_breath", secs, 1.3): v.tell(secs, "attack")
	v.sound("tell")
	var n := 5 if act == 0 else 7
	for w in 2:      # and then where there was room before
		var s := w * 1.3
		v.after(s, func() -> void:
			for i in n:
				var b := a + (i - (n - 1) * 0.5 + (0.5 if w == 1 else 0.0)) * 0.42
				v.mark("line", {"at": at, "yaw": b, "long": 24.0, "wide": 2.2, "t": secs})
				v.after(s + secs, func() -> void:
					v.fx("", {"at": at, "yaw": b, "long": 24.0, "wide": 2.2, "from": spot("mouth_b"), "to": ahead(24.0, b)})
					v.hit_line(at, b, 24.0, 2.2))
			v.after(s + secs, func() -> void: v.sound()))
	v.after(1.3 + secs + 0.4, v.done)

func do_venom_breath(v: MobMove) -> void:
	v.sound("tell")
	if not fig.breathes("venom_breath", 0.9, 2.0): v.tell(0.9, "cast")
	v.after(rain(v, 5 if act == 0 else 7, 3.0, 1.4, 0.4, 7.0, -1.0, {"throws": "mouth_c", "lie": {"for": 11.0, "much": 0.5, "every": 0.8}}) + 0.2, v.done)

func do_head_slam(v: MobMove) -> void:
	v.sound("tell")
	var n := 3 if act == 0 else 4
	for i in n:
		v.after(i * 0.85, func() -> void:
			var s := v.t
			var u := him().at - at
			var p := MobMove.ground(at + u.limit_length(11.0))
			v.tell(1.0, "head_slam" if fig.has("head_slam") and i == n - 1 else "attack" if i % 2 == 0 else "attack2")
			face = yaw_to(p)
			v.mark("circle", {"at": p, "r": 3.2, "t": 1.05})
			v.after(s + 1.05, func() -> void:
				v.fx("", {"at": p, "r": 3.2})
				v.sound()
				v.hit_circle(p, 3.2)))
	v.after(n * 0.85 + 0.7, v.done)

func do_all_heads(v: MobMove) -> void:
	var secs := 2.4
	v.tell(secs, "cast")
	v.sound("tell")
	var free := yaw_to(him().at) + (1.3 if rng.randf() < 0.5 else -1.3)      # to one side of him
	for i in 4:
		var a := free + PI + (i - 1.5) * deg_to_rad(72.0)
		var school_: String = ["fire", "frost", "nature", "shadow"][i]
		v.mark("cone", {"at": at, "yaw": a, "wide": deg_to_rad(72.0), "r": 24.0, "t": secs, "school": school_})
		v.after(secs, func() -> void:
			v.fx("", {"at": at, "yaw": a, "wide": deg_to_rad(72.0), "r": 24.0, "school": school_, "from": spot("mouth_" + "abcd"[i]), "t": 1.0})
			v.hit_cone(at, a, deg_to_rad(72.0), 24.0))
	v.after(secs, func() -> void: v.sound("", 1.5))
	v.after(secs + 0.9, v.done)

## The egg on his neck cracks, and there are four. While it does he is sealed and harms nobody.
func on_act(_n: int) -> void: if fig.has("fourth"): now({"id": "fourth", "rest": 0.6})

func do_fourth(v: MobMove) -> void:
	sealed(true)
	fig.one("fourth", fig.long("fourth"))
	v.after(2.9, func() -> void: Mobs.heard("%s_rage" % id, at, 1.4))
	v.after(fig.long("fourth") - 0.1, func() -> void:
		fig.form = "_4"
		v.done())
