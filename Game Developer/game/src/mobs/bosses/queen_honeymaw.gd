extends Boss
## Queen Honeymaw: her drones come when she calls, honey lies where she lets it fall and holds the feet, and her great sting goes in a straight line. The one who leads her drones through the honey has them slow as well.

func do_drones(v: MobMove) -> void:
	v.tell(1.0, "call" if fig.has("call") else "cast")
	v.light("_cast", {"t": 1.0})
	v.sound("tell")
	v.after(1.0, func() -> void:
		var n := mini((3 if act == 0 else 4), 7 - alive(helpers).size())
		for i in n:
			var p := on_floor(yaw + PI + (i - n * 0.5) * 0.7, 3.5, at)
			helper("giant_bee", p, level - 1, {"name": "Royal Drone", "hp": 0.022, "dmg": 0.25, "scale": 0.85, "specials": []})
		v.after(1.4, v.done))

func do_honey_pool(v: MobMove) -> void:
	v.sound("tell")
	v.tell(0.8, "honey" if fig.has("honey") else "cast")
	v.light("_cast", {"t": 0.8})
	v.after(rain(v, 3 if act == 0 else 5, 3.4, 1.5, 0.4, 7.0, -1.0, {"lie": {"for": 16.0, "much": 0.12, "every": 1.0, "aura": {"id": "honeyed", "name": "Honeyed", "of": 1.3, "slow": 0.55, "bad": true, "text": "Sweet, and hard to walk in."},
		"each": func(q: Lies.One, _dt: float) -> void:
			for u: Mob in alive(helpers): if u.flat(q.at) < q.r and not u.has("honeyed"): Combat.lay(u, {"id": "honeyed", "of": 1.0, "slow": 0.6, "bad": true})}}) + 0.1, v.done)

func on_act(_n: int) -> void:
	special("great_sting").passes = 2
	cd.drones = 0.0
