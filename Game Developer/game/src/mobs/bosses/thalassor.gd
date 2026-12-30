extends Boss
## Thalassor, the Leviathan: he rises round the rock and does not leave it. A wave comes over the whole of it with one gap; the whirlpool draws one in; his breath sweeps over the stone.

func setup() -> void:
	K.run = 0.0
	K.walk = 0.0
	K.way = "caster"
	K.range = 60.0
	K.bolt = {"name": "Brine Spit", "hit": 1.0, "cast": 1.3, "speed": 20.0}

func do_tidal_wave(v: MobMove) -> void:
	v.tell(1.6, v.own("cast"))
	v.sound("tell")
	var R := float(lair.r)
	var a := rng.randf() * TAU
	var last_ := 0.0
	for w in (1 if act == 0 else 2):
		v.after(w * 3.2, func() -> void:
			var b := a + w * PI * 0.5
			var u := him().at - middle()
			var his := u.x * cos(b) - u.z * sin(b)      # the gap is a few steps to one side of him
			surge(v, b, clampf(his + (9.0 if his < 0.0 else -9.0) * rng.randf_range(0.7, 1.2), -R + 5.0, R - 5.0), 7.0 if act == 0 else 6.0, 11.0, 2.2))
		last_ = w * 3.2 + 2.2 + (R + 3.0) * 2.0 / 11.0
	v.after(last_ + 0.2, v.done)

func do_whirlpool(v: MobMove) -> void:
	v.tell(1.2, v.own("cast"))
	v.sound("tell")
	var n := 1 if act == 0 else 2
	for i in n:
		var p := on_floor(yaw_to(him().at) + (i * 2.4) + rng.randf_range(-0.6, 0.6), float(lair.r) * 0.62)
		v.mark("circle", {"at": p, "r": 3.4, "t": 1.6})
		v.after(1.6, func() -> void:
			v.sound()
			leave(p, 13.0, 7.5, "whirlpool", {"pulls": 3.3, "every": 0.7, "much": v.much() * 0.3, "school": "water", "test": func(q: Lies.One) -> bool: return MobMove.in_circle(him(), q.at, 3.4)}))
	v.after(2.4, v.done)

func on_act(_n: int) -> void: special("sea_breath").arc = 300.0
