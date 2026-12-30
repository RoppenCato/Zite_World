extends Boss
## Vexweave the Silkmother: her eggs hatch unless they are burst in time; lines of web are drawn over the floor, and stay sticky for a while. At half she climbs into the roof and falls on a marked place.

func do_eggs(v: MobMove) -> void:
	var secs := 1.4 if fig.has("eggs") else 0.9
	v.tell(secs, "eggs" if fig.has("eggs") else "cast")
	v.sound("tell")
	v.after(secs, func() -> void:
		var a0 := rng.randf() * TAU
		for i in (3 if act == 0 else 4):
			var e := helper("egg", on_floor(a0 + TAU * i / (3.0 if act == 0 else 4.0), float(lair.r) * 0.5), level, {"hp": 0.014, "lies": 0.5})
			Mobs.later(10.0, func() -> void: _hatch(e))
		v.after(secs + 0.4, v.done))

func _hatch(e: Mob) -> void:
	if dead or not began or e.dead or not e in Mobs.list: return
	helpers.erase(e)
	Fx.play("%s_eggs_hatch" % id, {"at": e.at, "r": 1.0, "school": "nature"})
	Mobs.heard("%s_eggs_hatch" % id, e.at)
	var p := e.at
	Mobs.remove(e)
	helper("giant_spider", p, level - 1, {"name": "Silk Daughter", "hp": 0.03, "dmg": 0.3, "scale": 0.6, "specials": [], "way": "melee"})

func do_web_lines(v: MobMove) -> void:
	v.tell(told_(1.6), "web" if fig.has("web") else "cast")
	v.light("_cast", {"t": 1.6})
	v.sound("tell")
	var n := 4 if act == 0 else 6
	var L: float = float(lair.r) * 2.0 + 4.0
	for i in n:
		var a := rng.randf() * TAU
		var c := MobMove.ground(him().at + Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)) * (0.5 if i == 0 else 9.0))
		var p := c - Vector3(sin(a), 0, cos(a)) * L * 0.5
		p.y = c.y
		v.mark("line", {"at": p, "yaw": a, "long": L, "wide": 1.8, "t": told_(1.6)})
		v.after(told_(1.6), func() -> void:
			v.fx("", {"at": p, "yaw": a, "long": L, "wide": 1.8, "from": p, "to": p + Vector3(sin(a), 0, cos(a)) * L})
			v.hit_line(p, a, L, 1.8)
			var o := leave(c, 2.0, 7.0, "strand", {"much": 0.0, "every": 0.5, "fx": "", "test": func(_q: Lies.One) -> bool: return MobMove.in_line(him(), p, a, L, 1.2), "bites": func(_q: Lies.One) -> void: Mobs.lay(self, {"id": "strand", "name": "Sticky Strand", "of": 0.8, "slow": 0.45, "bad": true}, "%s_web_lines" % id)})
			o.fx = Fx.play("%s_web_lines_lie" % id, {"at": p, "yaw": a, "long": L, "wide": 1.2, "t": 7.0, "from": p, "to": p + Vector3(sin(a), 0, cos(a)) * L}))
	v.after(told_(1.6) + 0.4, v.done)

func on_act(_n: int) -> void: now({"id": "drop", "hit": 3.2, "rest": 1.4, "shove": 6.0})

func do_drop(v: MobMove) -> void:

	v.each = func(dt: float) -> void: if v.t < 1.4: aloft(dt * 1.2, 16.0)
	sealed(true)
	v.after(1.4, func() -> void:
		hides(true)
		rain(v, 6, 2.4, 1.4, 0.5, 5.0, 1.6))
	var p := [at]
	v.after(5.4, func() -> void:
		p[0] = MobMove.ground(him().at)
		v.mark("circle", {"at": p[0], "r": 5.5, "t": 1.7}))
	v.after(6.8, func() -> void:
		at = p[0]
		hides(false)
		air = 16.0
		v.each = func(dt: float) -> void: air = maxf(0.0, air - dt * 55.0))
	v.after(7.1, func() -> void:
		air = 0.0
		v.fx("_land", {"at": at, "r": 5.5})
		Mobs.heard("%s_drop_land" % id, at, 1.4)
		v.hit_circle(at, 5.5)
		v.after(7.6, v.done))
