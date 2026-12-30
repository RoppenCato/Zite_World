extends Boss
## Skarn, the Crystal Colossus: crystals stand round his vault, and light leaps from one to another along lines one can see before. Now and then three rise that shield him: nothing much goes through until they are broken.

const CRYSTAL := [["cone", [0, 1.9, 0], [1.3, 3.8, 1.3], "ff8fe0", "body", 0.7], ["cone", [0.7, 0.9, 0.2], [0.7, 1.9, 0.7], "8fc8ff", "body", 0.7], ["cone", [-0.6, 0.8, -0.3], [0.7, 1.6, 0.7], "ff8fe0", "body", 0.7]]
var posts: Array = []

func arena() -> void:
	posts = []
	for i in 6: 
		var n := prop("nature/dragonspine/crystal_%s" % "abcd"[i % 4], CRYSTAL, on_floor(lair.yaw + 0.5 + TAU * i / 6.0, float(lair.r) * 0.92), i * 1.3, 1.3)
		wall(n, 1.0, 4.0)
		posts.append(n)

func do_beams(v: MobMove) -> void:
	v.tell(told_(1.6), v.own("cast"))
	v.light("_cast", {"t": 1.6})
	v.sound("tell")
	var waves := 2 if act == 0 else 3
	for w in waves: v.after(w * 2.0, _net.bind(v, 3 if act == 0 else 4))
	v.after((waves - 1) * 2.0 + told_(1.6) + 0.9, v.done)

func _net(v: MobMove, n: int) -> void:
	var s := v.t
	var secs := told_(1.6)
	# one of them always goes near him: from the post at his back to the one before him
	var L := posts.duplicate()
	if L.size() < 4: return
	L.shuffle()
	for i in n:
		var a: Vector3 = (L[i % L.size()] as Node3D).position
		var b: Vector3 = (L[(i + 1 + i / 3) % L.size()] as Node3D).position
		if i == 0: b = MobMove.ground(a + (him().at - a).normalized() * maxf(18.0, a.distance_to(him().at) + 8.0))
		var yaw_ := atan2(b.x - a.x, b.z - a.z)
		var long := Vector2(b.x - a.x, b.z - a.z).length()
		v.mark("line", {"at": a, "yaw": yaw_, "long": long, "wide": 2.2, "t": secs})
		v.after(s + secs, func() -> void:
			v.fx("_beam", {"from": a + Vector3(0, 1.4, 0), "to": b + Vector3(0, 1.4, 0), "t": 0.6, "wide": 2.2})
			v.sound()
			v.hit_line(a, yaw_, long, 2.2))

func do_shield_crystals(v: MobMove) -> void:
	v.tell(1.3, v.own("cast"))
	v.sound("tell")
	v.after(1.3, func() -> void:
		for i in 3:
			var q := helper("crystal", on_floor(yaw + 0.5 + TAU * i / 3.0, 8.5, at), level, {"name": "Shield Crystal", "hp": 0.022})
			link(q, "shield_crystals")
		auras = auras.filter(func(a: Dictionary) -> bool: return a.id != "crystal_shield")
		Combat.lay(self, {"id": "crystal_shield", "name": "Crystal Shield", "icon": "crystal_shield", "of": 0.0, "less": 0.85, "bad": false, "school": "arcane", "text": "Almost nothing goes through. Break the crystals that feed it."})
		v.after(1.9, v.done))

func may(m: String) -> bool: return m != "shield_crystals" or alive(helpers).is_empty()
func while_fighting(_dt: float) -> void:
	if has("crystal_shield") and alive(helpers).is_empty():
		Combat.lift(self, "crystal_shield")
		Fx.play("%s_shield_crystals_off" % id, {"at": at, "r": r * 1.5, "school": "arcane"})
		dazes(2.5, 0.25)

func do_colossal_stomp(v: MobMove) -> void:
	var secs := told_(2.0)
	v.tell(secs, v.own("attack2"))
	v.sound("tell")
	v.light("_cast", {"t": secs})
	v.after(rings(v, [[0.0, 9.0]] if act == 0 else [[0.0, 9.0], [9.0, 16.0]], secs, 1.2) + 0.3, v.done)
