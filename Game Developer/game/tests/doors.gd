extends Bot
## ALL the calls that other systems make of the fight and the foes (the heads of src/fight.gd and src/foes.gd), each made once and measured

## So many frames of 1/60 s.
func frames(n: int) -> void: await step(ceili(n / 2.0))

func want_(what: String, ok: bool, more := "") -> void: want(ok, what + (": " + more if more else ""))

func play() -> void:
	Save.began = true
	if World.kind != "flat": hero().place(World.go("flat"))
	Main.it.goal = Goal.new({})
	Foes.clear()
	await step(5)
	var h := hero()
	var fell := []
	var struck := []
	Foes.it.fell.connect(func(b: Foe, by: Dictionary) -> void: fell.append([b.name_, by]))
	h.struck.connect(func(b: Foe, n: float) -> void: struck.append(n))
	var f := Vector3(sin(h.yaw), 0, cos(h.yaw))
	# a row over the row
	Foes.clear()
	var b := Foes.add("wolf", h.at + f * 5.0, {"name": "Old Grey", "hp": 200, "blow": 30, "run": 7.0, "size": 1.3, "tint": "8a8a92", "level": 7, "xp": 60, "own": "kept"})
	want_("Foes.add with a row", b.hp == 200.0 and b.hp_max == 200.0 and b.name_ == "Old Grey" and b.level == 7 and b.K.xp == 60 and b.K.own == "kept" and b.K.blow == 30, "tall %.2f r %.2f" % [b.K.tall, b.K.r])
	await frames(30)
	# a plain skill's blow
	var hp := b.hp
	var at := b.at
	var r := Fight.land(b, 25.0, {})
	want_("Fight.land takes just what it is told", r == "hit" and absf(hp - b.hp - 25.0) < 0.01, "%s %.1f" % [r, hp - b.hp])
	await frames(1)
	want_("and holds the breath as a blow does", Fight.pause > 0.0 or Fight._lead > 0.0)
	await frames(40)
	want_("it is thrown back a little", b.at.distance_to(at) > 0.15, "%.2f m" % b.at.distance_to(at))
	# a push
	Foes.clear()
	b = Foes.add("swordsman", h.at + f * 3.0, {"yaw": h.yaw + PI, "hp": 500, "still": true})
	await frames(5)
	at = b.at
	Fight.land(b, 10.0, {"push": 4.0})
	await frames(70)
	want_("push of 4 m", absf(b.at.distance_to(at) - 4.4) < 1.0, "%.2f m" % b.at.distance_to(at))
	# a stun
	Foes.clear()
	b = Foes.add("swordsman", h.at + f * 2.0, {"yaw": h.yaw + PI, "hp": 500})
	b.hunt()
	await frames(60)
	Fight.land(b, 10.0, {"stun": 3.0, "big": true})
	var t := 0.0
	while t < 6.0 and (b.st == "rest" or t < 0.1):
		await step()
		t += F
	want_("stun of 3 s", absf(t - 3.0) < 0.35, "%.2f s" % t)
	# slowed
	Foes.clear()
	b = Foes.add("wolf", h.at + f * 45.0, {"hp": 500, "leash": 1e6})
	b.hunt()
	await frames(80)
	var quick := b.v
	b.slow(0.4, 3.0)
	await frames(60)
	want_("slowed to 0.4", absf(b.v / quick - 0.4) < 0.08, "%.2f of %.2f m/s" % [b.v, quick])
	await frames(150)
	want_("and quick again after", b.v / quick > 0.9 or b.d < 12.0, "%.2f" % b.v)
	# his and theirs
	Foes.clear()
	b = Foes.add("swordsman", h.at + f * 1.7, {"yaw": h.yaw + PI, "hp": 500, "still": true, "block": 0})
	Fight.his = func(_n: float, _b: Foe, _o: Dictionary) -> float: return 77.0
	Fight.theirs = func(_n: float, _b: Foe, _A: Dictionary) -> float: return 3.0
	await frames(20)
	hp = b.hp
	act("strike")
	await frames(40)
	want_("Fight.his reckons his blow", absf(hp - b.hp - 77.0) < 0.01, "%.1f" % (hp - b.hp))
	hp = h.hp
	Fight.struck(20.0, b, {})
	want_("Fight.theirs reckons theirs", absf(hp - h.hp - 3.0) < 0.01, "%.1f" % (hp - h.hp))
	Fight.his = Callable()
	Fight.theirs = Callable()
	await frames(60)
	# a stroke lent to a skill, and a leap
	var on := []
	want_("Fight.skill", Fight.skill("heavy", {"on": func() -> void: on.append(main.clock)}))
	var t0 := main.clock
	await frames(60)
	want_("its blow lands once", on.size() == 1, "after %.2f s" % (on[0] - t0 if on else -1.0))
	Foes.clear()
	at = h.at + Vector3(f.z, 0, -f.x) * 6.0
	on = []
	want_("Fight.leap", Fight.leap(at, 6.0, {"on": func() -> void: on.append(h.at)}))
	var top := h.at.y
	for i in 40:
		await step()
		top = maxf(top, h.at.y)
	want_("he comes down where he was sent", on.size() == 1 and Vector2(h.at.x - at.x, h.at.z - at.z).length() < 0.6, "%.2f m off, %.2f m up" % [Vector2(h.at.x - at.x, h.at.z - at.z).length(), top - h.at.y])
	# falling, and told of
	fell.clear()
	b = Foes.add("boar", h.at + f * 3.0, {"name": "Tusk"})
	await frames(5)
	want_("dead", Fight.land(b, 999.0) == "dead" and b.dead)
	want_("Foes.it.fell", fell.size() == 1 and fell[0][0] == "Tusk" and fell[0][1].him and fell[0][1].how == "skill", str(fell))
	want_("hero.struck", struck.size() >= 5, str(struck.size()))
	# taken away, nothing left
	var n0 := Foes.it.get_child_count()
	Arrows.it.send({"p": h.at + Vector3(0, 2, 0), "v": f * 30.0 + Vector3(0, 20, 0), "g": 4.0, "d": 1.0})
	for k in ["wolf", "boar", "deer", "archer", "captain"]: Foes.add(k, h.at + f * 8.0 + Vector3(randf() * 6.0, 0, randf() * 6.0)).hunt()
	await frames(90)
	Foes.clear()
	await frames(3)
	for i in 2: await get_tree().process_frame      # what is freed goes at the end of a real frame
	want_("Foes.clear leaves nothing", Foes.list.is_empty() and Foes.it.get_child_count() == 0 and Arrows.it.fly.is_empty() and Fight.near == null, "%d before, now %d; arrows %d" % [n0, Foes.it.get_child_count(), Arrows.it.fly.size()])
	# another land
	Foes.add("wolf", h.at + f * 8.0)
	h.place(World.go("desert"))
	await frames(5)
	want_("World.go empties them", Foes.list.is_empty() and absf(h.at.y - World.floor_at(h.at.x, h.at.z, h.at.y + 0.3)) < 0.1)
