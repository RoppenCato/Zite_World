extends "res://tests/first_hour.gd"
## The bosses against Ross's own player (first_hour.gd: his eyes, his feet, one key in a third of a second), in what a hero really has on when he comes there, with the points of his level: so that a boss can be turned without playing the hour again each time.
##     FLAGS=--headless M=2400 sh tools/play.sh first_bosses C:/folder [who=king_gloop,vexweave] [cls=both] [n=5] [under=1] [potions=2]      Owner: Curt.

const Bosses := preload("res://tests/bosses.gd")
const Plays := preload("res://tests/plays.gd")
var by := {}
var worst := {}
var out_ := false          ## the boss went home

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	Trial.watches = true
	_busy = true      # no pictures
	_log = FileAccess.open(out.path_join("notes.txt"), FileAccess.WRITE)
	Bus.it.hit.connect(func(s: Unit, u: Unit, n_: float, how: Dictionary) -> void:
		if u != Combat.hero or not s is Mob: return
		var k := str(how.get("id", "?"))
		by[k] = float(by.get(k, 0.0)) + n_ / u.hp_max
		worst[k] = maxf(float(worst.get(k, 0.0)), n_ / u.hp_max))
	Bus.it.boss_ended.connect(func(_u: Unit, won: bool) -> void: if not won: out_ = true)
	for id: String in str(Main.args.get("who", "king_gloop,old_bristleback,queen_honeymaw,vexweave,elderbark")).split(","):
		for c: String in (["warrior", "magician"] if Main.args.get("cls", "both") == "both" else [str(Main.args.cls)]):
			cls = c
			by = {}
			worst = {}
			var n := int(Main.args.get("n", "5"))
			var won := 0
			var long := 0.0
			var lines := []
			for i in n:
				var o := await _once(id)
				won += 1 if o.won else 0
				long += o.t
				lines.append("%s %.0f s, %.0f %% left, %d potions%s%s" % ["won" if o.won else "LOST", o.t, o.hp * 100.0, o.drunk, "" if o.won else ", it had %.0f %%" % (o.boss * 100.0), ", it went home" if o.out else ""])
			var l := by.keys()
			l.sort_custom(func(x: String, y: String) -> bool: return by[x] > by[y])
			var w := worst.keys()
			w.sort_custom(func(x: String, y: String) -> bool: return worst[x] > worst[y])
			say("%-16s %-8s won %d of %d, %.0f s, cost him %.2f of his health: %s" % [id, c, won, n, long / n, by.values().reduce(func(x: float, y: float) -> float: return x + y, 0.0) / n, " | ".join(lines)])
			say("   %s %s, worst blow %s; hurt by: %s" % [id, c, "%.2f (%s)" % [worst[w[0]], w[0]] if w else "none", ", ".join(l.slice(0, 7).map(func(k: String) -> String: return "%s %.2f" % [k, by[k] / n]))])

func _once(id: String) -> Dictionary:
	Mobs.clear()
	Lies.clear()
	Trial.reds.clear()
	Combat.let_go()
	var L := Camps.lair(id)
	var at: Vector3 = L.at
	if hero().down: Combat.rise(at + Vector3(0, 0, 14))
	await tp(at.x, at.z + float(L.r) * 0.8, at.x, at.z)
	var level := int(L.row.level)
	_be(cls, maxi(1, level - int(Main.args.get("under", "0"))), false, "common")
	var words := Bosses.as_he_comes()
	if by.is_empty(): say(words)
	if Plays.points(Plays.tree(cls)) > 0: say("!! %d points could not be put" % Sheet.points_free())
	var pot := "potion_health_%d" % (2 if level >= 12 else 1)
	for q in ["potion_health_1", "potion_health_2"]: Sheet.take(q, Sheet.count(q))
	var most := int(Main.args.get("potions", "2"))
	Sheet.give(Items.make(pot), most)
	Sheet.bar[9] = "potion:" + pot
	Extras._waits.clear()
	var h := Combat.hero
	h.auras.clear()
	h.dead = false
	h.hp = h.hp_max
	if h.power_kind == "mana": h.power = h.power_max
	await secs(1.0)
	var b := Camps.stand_boss(id, at) as Boss
	out_ = false
	var t := played
	while played - t < 300.0 and is_instance_valid(b) and not b.dead and not hero().down and not h.dead and not out_: await _fights(b)
	var won: bool = not is_instance_valid(b) or b.dead
	var o := {"won": won, "t": played - t, "hp": h.share(), "boss": 0.0 if won else b.share(), "drunk": most - Sheet.count(pot), "out": out_}
	await secs(0.5)
	return o
