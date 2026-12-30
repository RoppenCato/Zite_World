extends Boss
## Mother Murkroot: break her hex, or hop. Pools bubble where one stands; and when she laughs there are four of her, and only one casts a shadow on the bog: the false ones burst at a blow.

func do_bog_pools(v: MobMove) -> void:
	v.sound("tell")
	v.tell(0.6, "bog_pools")
	v.after(rain(v, 4 if act == 0 else 6, 2.8, 1.4, 0.4, 6.0, -1.0, {"throws": true, "lie": {"for": 12.0, "much": 0.5, "every": 0.8}}) + 0.2, v.done)

func do_false_images(v: MobMove) -> void:
	v.sound("tell")
	if fig.has("false_images"): fig.meets("false_images", 0.95)
	else: fig.one("cast", 0.95)
	v.after(0.95, func() -> void:
		hides(true)
		var n := 3 if act == 0 else 4
		var me := rng.randi() % (n + 1)
		var a0 := rng.randf() * TAU
		v.after(2.05, func() -> void:
			for i in n + 1:
				var p := on_floor(a0 + TAU * i / (n + 1), float(lair.r) * 0.55)
				if i == me:
					at = p
					yaw = yaw_to(him().at)
					face = yaw
					hides(false)
					continue
				var q := helper("mother_murkroot_image", p, level, {"name": name, "hp": 0.004, "dmg": 0.35})
				q.K.boss = false
				Mobs.later(16.0, func() -> void: if q in Mobs.list and not q.dead: q.fall(null))
			v.done()))

func may(m: String) -> bool: return m != "false_images" or alive(helpers).is_empty()
