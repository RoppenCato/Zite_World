extends Boss
## Ankhamet, the Buried King: beams of the sun turn round him like the spokes of a wheel: walk with them. His guards rise from the sand; his curse is a cast that can be broken.

func do_sun_beams(v: MobMove) -> void:
	at = at.move_toward(MobMove.ground(middle()), 0.0)
	v.light("_cast", {"t": 1.8})
	v.sound("tell")
	if fig.has("sun_beams"):
		v.tell(1.8, "sun_beams")
		v.after(1.8 + fig.long("sun_beams") * 0.5, func() -> void: fig.keep("cast"))
	else: fig.holds("cast")
	var way_ := 1.0 if rng.randf() < 0.5 else -1.0
	if act == 0: spokes(v, 4, 6.5, 0.5 * way_, 1.9, 0.0, -1.0, 1.8)
	else:
		spokes(v, 5, 4.2, 0.52 * way_, 1.9, 0.0, -1.0, 1.8)
		v.after(6.4, func() -> void: spokes(v, 5, 4.2, -0.52 * way_, 1.9, 0.0, -1.0, 1.4))      # and back again
	v.after(8.4 if act == 0 else 12.2, v.done)

func do_raise_guards(v: MobMove) -> void:
	v.tell(1.2, v.own("cast"))
	v.sound("tell")
	v.after(1.2, func() -> void:
		for i in mini(2, 4 - alive(helpers).size()): helper("mummy", on_floor(yaw + (0.9 if i == 0 else -0.9), 5.0, at), level - 1, {"name": "Guard of the King", "hp": 0.04, "dmg": 0.45, "specials": []})
		v.after(1.8, v.done))
