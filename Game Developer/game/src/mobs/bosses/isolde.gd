extends Boss
## Isolde, the Rime Queen: ice grows over the floor from where she lets it fall, so that there is less and less room; lances fly in a fan; and whoever is caught in her tomb must break it from within.

func do_ice_floor(v: MobMove) -> void:
	v.tell(1.2, v.own("cast"))
	v.light("_cast", {"t": 1.2})
	v.sound("tell")
	for i in (2 if act == 0 else 3):
		v.after(0.2 + i * 0.7, func() -> void:
			var s := v.t
			var p := MobMove.ground(him().at + (Vector3.ZERO if i == 0 else Vector3(rng.randf_range(-9, 9), 0, rng.randf_range(-9, 9))))
			v.mark("circle", {"at": p, "r": 3.0, "t": 1.3})
			v.after(s + 1.3, func() -> void:
				v.fx("", {"at": p, "r": 3.0})
				v.sound()
				v.hit_circle(p, 3.0, 1.2)
				leave(p, 3.0, 15.0, "ice_floor", {"grows": 0.6, "most": 8.0, "much": 0.4, "every": 0.8, "school": "frost", "aura": {"id": "rimed", "name": "Rime", "of": 1.4, "slow": 0.35, "bad": true}})))
	v.after(3.6, v.done)

func do_frost_lances(v: MobMove) -> void:
	var secs := told_(1.3)
	var waves := 1 if act == 0 else 2
	for w in waves:
		var s := w * 1.2
		v.after(s, func() -> void:
			v.tell(secs, v.own("attack"))
			v.sound("tell")
			var a := yaw_to(him().at)
			for i in 5:
				var b := a + (i - 2) * 0.32 + (0.16 if w == 1 else 0.0)
				v.mark("line", {"at": at, "yaw": b, "long": 28.0, "wide": 1.7, "t": secs})
				v.after(s + secs, func() -> void:
					v.fx("_fly", {"from": spot("hand_r"), "to": ahead(28.0, b) + Vector3(0, 1.2, 0), "t": 0.35, "yaw": b})
					v.hit_line(at, b, 28.0, 1.7))
			v.after(s + secs, func() -> void: v.sound()))
	v.after((waves - 1) * 1.2 + secs + 0.4, v.done)

func do_ice_tomb(v: MobMove) -> void:
	v.tell(1.6, v.own("cast"))
	v.light("_cast", {"t": 2.6})
	v.sound("tell")
	var ring := v.mark("circle", {"at": him().at, "r": 2.6, "t": 2.7})
	var p := [him().at]
	v.each = func(dt: float) -> void:
		if v.t < 1.7:
			p[0] = MobMove.ground((p[0] as Vector3).lerp(him().at, minf(1.0, dt * 6.0)))
			MobMove.shift(ring, p[0])
	v.after(2.7, func() -> void:
		v.fx("", {"at": p[0], "r": 2.6})
		v.sound()
		if v.hit_circle(p[0], 2.6): _tomb()
		v.done())

func _tomb() -> void:
	var q := helper("ice_tomb", him().at + Vector3(0.4, 0, 0.4), level, {"hp": 0.02, "ghost": 0.35})
	Mobs.lay(self, {"id": "entombed", "name": "Entombed", "of": 9.0, "root": true, "tick": 1.0, "dot": 0.45, "bad": true, "text": "Ice on every side. Strike it and it breaks."}, "%s_ice_tomb" % id)
	q.set_meta("tomb", true)
	Combat.aim_at(q)      # what holds him is what he strikes
	Mobs.later(9.0, func() -> void: if q in Mobs.list and not q.dead: q.fall(null))

func while_fighting(_dt: float) -> void:
	if not him().has("entombed"): return
	for q in helpers: if is_instance_valid(q) and q.has_meta("tomb") and not q.dead: return
	Mobs.lift("entombed")
	if Combat.target == null: Combat.aim_at(self)
