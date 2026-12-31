extends Bot
## What the glass shows in a fight, with real foes: a boss that wakes is to be seen (no name of a place, no plate over him, his words low), and a new level in the middle of a fight stands high, is soon gone and lies on no name. Pictures with out=C:/folder; only=boss,level; of=king_gloop one boss

func play() -> void:
	if DisplayServer.get_name() == "headless":      # what must hold is tried all the same, only without pictures
		out = ""
		get_window().size = Vector2i(int(OS.get_environment("W")) if OS.get_environment("W") else 1600, int(OS.get_environment("H")) if OS.get_environment("H") else 900)
		Ui.it.fit()
	var only: PackedStringArray = Main.args.get("only", "near,taught,asks,laid,rides,crowd,boss,level,together,fallen,rising").split(",", false)
	Ui.close()
	Save.began = true
	Camps.on = false         # nobody but whom the test sets out
	Mobs.lawless = true      # they fight in the camp too, where the boars are set out
	if "near" in only: await _near()
	if "taught" in only: await _taught()
	if "asks" in only: await _asks()
	if "laid" in only: await _laid()
	if "rides" in only: await _rides()
	if "crowd" in only: await _crowd()
	if "boss" in only:
		for id: String in Main.args.get("of", "king_gloop,vexweave,nyxaroth").split(",", false):
			for cls: String in Main.args.get("cls", "warrior,magician").split(",", false): await _boss(id, cls)
	if "level" in only: await _level()
	if "together" in only: await _together()
	if "fallen" in only: await _fallen()
	if "rising" in only: await _rising()

## What stands beside him (Robin, 2026-12-30): his bows, what is laid on him, whom he has chosen, his quests. At a standstill, against three, with boards open: none lies on another, and none on whom he strikes.
func _near() -> void:
	var H: UiHud = Ui.it.hud
	for cls: String in ["warrior", "magician"]:
		Mobs.clear()
		Drops.clear()
		Sheet.make("Robin", cls, {})
		Sheet.set_level(22)
		Sheet.outfit(20, "rare", true)
		Sheet.learn_all()
		await tp(-150, 1240)
		Quests.log = []
		for id: String in ["sb_gloves", "gs_sparks", "sb_tusks", "sb_road"]: if Quests.row(id): Quests.log.append({"id": id, "counts": Quests.row(id).tasks.map(func(_t: Dictionary) -> int: return 0), "ready": false, "tracked": true, "dry": Quests.row(id).tasks.map(func(_t: Dictionary) -> int: return 0)})
		var h := Combat.hero
		h.hp = h.hp_max
		await secs(12.0)      # the greater names are gone, and he is whole
		H.hush()
		await pic("near_%s_rest" % cls)
		_apart("%s at rest" % cls, null)
		var L: Array[Unit] = []
		for m: float in [3.0, 4.5, 6.0]: L.append(Trial.mob("goblin_scavenger", m, 21))
		L.append(Trial.mob("goblin_hexer" if Data.table("mobs").has("goblin_hexer") else "goblin_slinger", 9.0, 22))
		for u in L:
			u.hp_max *= 8.0
			u.hp = u.hp_max
		Combat.aim_at(L[0])
		_turn(L[0])
		Combat.lay(h, {"id": "slimed", "name": "Slimed", "icon": "wild_boar", "of": 12.0, "bad": true, "school": "nature"})
		Combat.lay(h, {"id": "might", "name": "Might", "icon": "w_war_cry", "of": 90.0})
		Combat.lay(L[0], {"id": "bleeds", "name": "Open Wounds", "icon": "w_rend", "of": 12.0, "bad": true, "school": "physical"})
		for i in 12:
			h.hp = maxf(h.hp, h.hp_max * 0.55)
			await fight(0.5)
			if i == 3: L[0].cast = {"id": "goblin_bolt", "name": "Mudball", "t": 0.4, "of": 9.0, "icon": "m_fireball", "can_break": true}
			if i == 4: Quests.log[1].counts[0] = 3
			if i in [4, 5, 9]: await pic("near_%s_%d" % [cls, i])
			if i > 1: _apart("%s against three, %.1f s" % [cls, i * 0.5], Combat.target)
		Mobs.clear()
		L = [Trial.mob("goblin_scavenger", 3.0, 21)]
		Combat.aim_at(L[0])
		for b: String in ["character", "bag"]:
			Ui.open(b)
			await fight(0.6)
			await pic("near_%s_%s" % [cls, b])
			for n in Ui.shown: want(not Ui.get_panel(n).get_global_rect().intersects(H.frames.target_rect()), "%s: the frame of whom he has chosen is beside %s" % [cls, n])
		Ui.close()
	Quests.log = []
	Mobs.clear()

const MAIN := ["w_crushing_blow", "w_cyclone", "w_mortal_wound", "w_headsman", "w_blood_frenzy", "w_shield_slam", "w_earthshaker", "w_skyfall", "w_faultline", "w_worldbreaker"]
## What his talents and skills lay on him (round 3): each with its own painted picture, its name, words and time, Grounded without a number and outside of all; the ten keys glow while Executioner waits for one of them, and no other does.
func _laid() -> void:
	var H: UiHud = Ui.it.hud
	Mobs.clear()
	Sheet.make("Theoderic", "warrior", {})
	Sheet.set_level(60)
	Sheet.outfit(60, "epic", true)
	Sheet.learn_all()
	for t: String in ["warlord", "berserker"]: for q: Dictionary in Data.table("talents")[t].talents: for i in int(q.max): Sheet.put_talent(q.id)
	for i in 24: Sheet.set_bar(i, "")
	var K := MAIN + ["w_hamstring", "w_charge", "w_second_wind", "w_bladestorm"]
	for i in K.size(): Sheet.set_bar(i, K[i])
	await tp(-150, 1240)
	var h := Combat.hero
	h.hp = h.hp_max
	H.hush()
	await secs(5.0)
	var a := Trial.mob("wild_boar", 3.0, 58)
	var b := Trial.mob("wild_boar", 3.4, 60)
	b.hp_max *= 40.0
	b.hp = b.hp_max
	for k: String in ["elixir_might_3", "elixir_gillwater"]: Combat.lay(h, Rules.use_of(k).aura)
	Combat.aim_at(b)
	_turn(b)
	await secs(0.2)
	want(_glows(K).is_empty(), "before it no key glows (%s)" % [_glows(K)])
	Combat.harm(h, a, 1e6)
	await _seen()
	_told("executioner", true)
	var on := MAIN.filter(func(k: String) -> bool: return Sheet.known.has(k) and not k in ["w_shield_slam", "w_headsman"])
	want(_glows(K) == on, "the keys that Executioner waits for glow, and no other: %s; not a shield's blow without a shield, not Headsman's Due on one who is well" % [_glows(K)])
	b.hp = b.hp_max * 0.2
	want("w_headsman" in _glows(K), "that one glows when he is badly wounded")
	b.hp = b.hp_max
	await pic("laid_executioner")
	await _hovers("executioner")
	h.power = 100.0
	Combat.use("w_crushing_blow")
	await secs(1.2)
	want(not h.has("executioner") and not "w_cyclone" in _glows(K), "one of them has used it, and they are dark again (%s)" % [_glows(K)])
	h.hp = h.hp_max * 0.4
	Combat.use("w_second_wind")
	await _seen(0.6)
	_told("w_second_wind", true)
	await _hovers("w_second_wind")
	Combat.lift(h, "w_second_wind")
	Does.waits.clear()
	Does.shared = [0.0, 0.0]
	h.hp = h.hp_max
	Combat.use("w_bladestorm")
	await _seen(0.8)
	_told("w_bladestorm", true)
	await pic("laid_bladestorm")
	_spot("w_bladestorm")[2].call(MOUSE_BUTTON_RIGHT)
	want(h.has("w_bladestorm"), "a right click does not end it before its time")
	Mobs.clear()
	h.auras.clear()
	Hero.it.finish()
	Sheet.make("Elowen", "magician", {"sex": "f"})
	Sheet.set_level(60)
	Sheet.outfit(60, "epic", true)
	Sheet.learn_all()
	for t: String in ["cryomancer", "stormweaver"]: for q: Dictionary in Data.table("talents")[t].talents: if int(q.row) < 5: for i in int(q.max): Sheet.put_talent(q.id)
	await tp(-150, 1240)
	h = Combat.hero
	await secs(1.0)
	for k: String in ["elixir_might_3", "elixir_gillwater"]: Combat.lay(h, Rules.use_of(k).aura)
	for i in 60: if not h.has("cold_blood"): Extras._cold_blood()
	await _seen()
	_told("cold_blood", true)
	_told("grounded", false)
	var X: Array = H.frames._spots.filter(func(s: Array) -> bool: return s[1].is_valid())
	want(X[-1][1].call().title == "Grounded", "Grounded stands outside of all, so that nothing moves as it comes and goes (%s)" % [X.map(func(s: Array) -> String: return s[1].call().title)])
	await pic("laid_magician")
	await _hovers("grounded")
	await _hovers("cold_blood")
	hold("forward")
	await _seen(0.5)
	want(not h.has("grounded") and _spot("grounded").is_empty(), "she walks, and it is gone")
	hold("forward", false)
	h.auras.clear()

## His row is drawn in a real frame, and time here is moved by hand.
func _seen(s := 0.3) -> void:
	await secs(s)
	for i in 2: await get_tree().process_frame

func _glows(of: Array) -> Array: return of.filter(func(k: String) -> bool: return UiBars.shines(k, Combat.ready(k)))

## The place in his row where this one is drawn: [rect, card, what a click does]
func _spot(id: String) -> Array:
	var a := Combat.hero.aura(id)
	for s: Array in Ui.it.hud.frames._spots: if a and s[1].is_valid() and s[1].call().title == a.name: return s
	return []

func _told(id: String, ends: bool) -> void:
	var a := Combat.hero.aura(id)
	if not want(not a.is_empty(), "%s lies on him" % id): return
	var s := _spot(id)
	if not want(not s.is_empty(), "   and is seen in his row"): return
	var c: Dictionary = s[1].call()
	want(Icons.of(str(a.icon)) != null and c.title != "" and str(c.text).length() > 12 and (c.sub != "") == ends, "   with a picture, a name, words%s: %s, %s, \"%s\"" % [" and its time" if ends else ", no time", c.title, c.sub, c.text])

func _hovers(id: String) -> void:
	var s := _spot(id)
	if s.is_empty(): return
	mouse((s[0] as Rect2).get_center())
	await secs(0.2)
	want(Ui.it.tip.visible, "   the card of %s comes on hovering" % id)
	await pic("laid_card_" + id)
	mouse(Vector2(800, 5))
	await secs(0.1)

## The first steps, one at a time, each until he has done it: strike, the next foe, the dodge, running on.
func _taught() -> void:
	var H: UiHud = Ui.it.hud
	Mobs.clear()
	Sheet.make("Robin", "warrior", {})
	await tp(-150, 1240)
	H.hush()
	await secs(5.0)
	Does.attacking = false
	Combat.aim_at(null)
	want(H._lesson().is_empty(), "nobody near: nothing is taught (%s)" % [H._lesson()])
	var a := Trial.mob("wild_boar", 9.0, 1)
	var b := Trial.mob("wild_boar", 10.0, 1)
	await secs(0.3)
	want(H._lesson() == ["", "Right click a foe to attack it"], "a foe near: how to strike (%s)" % [H._lesson()])
	await pic("taught_strike")
	Combat.aim_at(a)
	Does.attacking = true
	await secs(0.3)
	Combat.aim_at(null)
	Does.attacking = false
	await secs(0.2)
	want(H._lesson().size() == 2 and H._lesson()[0] == Ui.key_of("next"), "and then the next one (%s)" % [H._lesson()])
	await pic("taught_next")
	tap(KEY_TAB)
	await step(3)
	want(H._did.has("next") and H._lesson().is_empty(), "known now (%s)" % [H._lesson()])
	Mobs.clear()
	var m := Trial.mob("goblin_miner" if Data.table("mobs").has("goblin_miner") else "wild_boar", 4.0, 2)
	m.hp_max *= 20.0
	m.hp = m.hp_max
	Combat.aim_at(m)
	_turn(m)
	var saw := false
	var t := 0.0
	while t < 40.0 and not saw:
		Combat.hero.hp = Combat.hero.hp_max
		await secs(0.1)
		t += 0.1
		saw = H._lesson().size() == 2 and H._lesson()[0] == Ui.key_of("dodge")
	want(saw, "the first told blow: how to dodge it (after %.1f s)" % t)
	await pic("taught_dodge")
	main.hands.dodge = true
	await step(3)
	want(H._did.has("dodge") and hero().dash_wait > 0.0, "he dodged, and it is known")
	await pic("dodge_wait")
	Mobs.clear()
	Combat.hero.in_fight = false
	H._ran = 6.0
	want(H._lesson().size() == 2 and H._lesson()[1] == "keeps you running", "he runs and runs: the button for it (%s)" % [H._lesson()])

## Before somebody he can speak to: the key stands beside his name, on nothing of the bows. And under water: the ring of his breath beside him.
func _asks() -> void:
	var H: UiHud = Ui.it.hud
	Mobs.clear()
	Folk.to("millbrook")
	await secs(6.0)
	var who: Array = Folk.list.filter(func(f: Dictionary) -> bool: return f.get("kind", "") == "person" and f.get("mark", "") != "")
	if want(not who.is_empty(), "somebody in Millbrook has something for him"):
		var f: Dictionary = who[0]
		await tp(f.at.x + sin(f.yaw) * 2.4, f.at.z + cos(f.yaw) * 2.4)
		hero().yaw = atan2(f.at.x - hero().at.x, f.at.z - hero().at.z)
		main.view.yaw = hero().yaw
		await secs(7.0)
		want(not Folk.near().is_empty(), "he stands before somebody (%s)" % [Folk.near().get("name", "")])
		await pic("asks")
	# far off, and under the name of the land: the marks are there all the same
	Folk.to("millbrook")
	await secs(1.0)
	var far: Array = Folk.list.filter(func(f: Dictionary) -> bool: return f.get("mark", "") != "")
	if not want(not far.is_empty(), "and somebody seen from far"): return
	var g: Dictionary = far[0]
	for m: float in [40.0, 70.0]:
		await tp(g.at.x + m, g.at.z)
		main.view.yaw = -PI * 0.5
		H.head("Millbrook", "a village")
		await secs(1.2)
		want(H.place_area().size.x > 0.0, "the great words stand")
		await pic("marks_%d_words" % m)
		await secs(6.0)
		await pic("marks_%d" % m)

## On each of the three mounts the bows stand clear of it, and above his bars.
func _rides() -> void:
	var H: UiHud = Ui.it.hud
	Mobs.clear()
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(60)
	Sheet.outfit(60, "epic", true)
	await tp(-150, 1240)
	Combat.hero.hp = Combat.hero.hp_max
	H.hush()
	for m: String in ["mount_moonstag", "mount_emberlion", "mount_starwyrm"]:
		Mounts.owned[m] = true
		Folk.mount(m)
		await until(func() -> bool: return hero().mount != null, 6.0)
		if not want(hero().mount != null, "he rides the %s" % m): continue
		await secs(3.0)
		want(H.vitals.areas().all(func(r: Rect2) -> bool: return r.end.y < H.bars.rect(12).position.y - 90.0 and r.position.y > 60.0 and r.position.x > 0.0), "%s: his bows stand over his bars (%s)" % [m, H.vitals.areas()])
		await pic("rides_%s" % m)
		Folk.mount("")
		await secs(1.5)

func _apart(when: String, u: Unit) -> void:
	var H: UiHud = Ui.it.hud
	var F := H.fast()
	var bad := []
	var n: Array = F.keys()
	for x in n.size(): for y in x:
		if str(n[x]).get_slice(" ", 0) == str(n[y]).get_slice(" ", 0): continue
		if (F[n[x]] as Rect2).grow(-1.0).intersects((F[n[y]] as Rect2).grow(-1.0)): bad.append([n[x], n[y]])
	want(bad.is_empty() and F.has("bows 0") and F.has("quests"), "%s: his bows, their row, the frame and his quests lie apart (%s of %s)" % [when, bad, n])
	var over := 0
	var O: Array = H.plates.of.values()
	for x in O.size(): for y in x: if (O[x] as Rect2).grow(-2.0).intersects((O[y] as Rect2).grow(-2.0)): over += 1
	want(over == 0, "%s: no foe's name lies over another's (%d of %d)" % [when, over, O.size()])
	if u == null or u.dead: return
	var at: Variant = UiHud.on_glass(u.chest())
	if at != null: want(not n.any(func(k: String) -> bool: return not k.begins_with("bars") and (F[k] as Rect2).has_point(at)), "%s: none of it lies on whom he strikes (%s)" % [when, at])

## In the middle of a town full of people no name lies over another, and whoever has something for him keeps his.
func _crowd() -> void:
	var P: UiPlates = Ui.it.hud.plates
	for hub: String in ["aurenhal", "saffra"]:
		Folk.to(hub)
		await secs(8.0)
		var looked := 0
		var over := 0
		var most := 0
		for i in 48:
			main.view.yaw += TAU / 48.0
			await secs(0.5)      # who gives way fades over a fifth of a second
			P.queue_redraw()
			if DisplayServer.get_name() == "headless": await get_tree().process_frame
			else: await RenderingServer.frame_post_draw
			var L: Array = P.boxes.filter(func(r: Rect2) -> bool: return r.size.x > 8.0 and r.size.y > 8.0)      # a name that is not written now has no room
			most = maxi(most, L.size())
			for a in L.size():
				for b in a:
					looked += 1
					if (L[a] as Rect2).grow(-3.0).intersects((L[b] as Rect2).grow(-3.0)):
						over += 1
						if over == 1: await pic("crowd_%s" % hub)
		want(looked > 40 and over <= looked / 100, "%s: names keep off each other (%d pairs looked at, %d over each other, %d names at the most)" % [hub, looked, over, most])

## What lies round his feet while a boss speaks: no name under the words, and none on another.
func _fallen() -> void:
	var H: UiHud = Ui.it.hud
	for cls: String in ["warrior", "magician"]:
		Sheet.make("Robin", cls, {})
		Sheet.set_level(40)
		H.hush()
		await tp(-150, 1240)
		Drops.clear()
		for k in 8: Drops.lay(hero().at + Vector3(sin(TAU * k / 8.0), 0, cos(TAU * k / 8.0)) * (2.6 if k % 2 else 3.8), Drops.some(["uncommon", "rare", "epic"][k % 3], 1))
		H._told = {"name": "King Gloop", "text": "King Gloop: Kneel. All kneel for the crown, and whoever does not kneel shall be shown how it is done.", "t": 0.5, "for": 90.0}
		main.view.yaw = 0.0
		await secs(1.0)
		for k in 3:      # and three where the words themselves stand, at whatever size
			var on_it := H.words_now().position + H.words_now().size * Vector2(0.25 + 0.25 * k, 1.3)
			var from := View.cam.project_ray_origin(on_it)
			var ray := View.cam.project_ray_normal(on_it)
			if ray.y < -0.05: Drops.lay(from + ray * ((from.y - hero().at.y) / -ray.y), Drops.some("rare", 1))
		await until(func() -> bool: return Drops.list.all(func(q: Drops.Piece) -> bool: return q.lain > 0.7), 9.0)
		var would := 0
		var on := 0
		var most := 0
		for i in 36:
			main.view.yaw = TAU * i / 36.0
			await secs(0.12)
			if DisplayServer.get_name() == "headless": await get_tree().process_frame
			else: await RenderingServer.frame_post_draw
			var b := H.words_now()
			var R: Array = Drops._tag_at.values()
			most = maxi(most, R.size())
			for q: Drops.Piece in Drops.list:
				var p: Variant = UiHud.on_glass(q.node.position + Vector3(0, q.half.y + 0.24, 0))
				if p != null and b.has_point(p): would += 1
			for x in R.size():
				if (R[x] as Rect2).intersects(b): on += 1
				for y in x: if (R[x] as Rect2).intersects(R[y]): on += 1
			if i in [0, 12, 24]: await pic("fallen_%s_%d" % [cls, i])
		want(would > 0 and most > 3 and on == 0, "%s: the names of what lies there keep off a boss's words (%d would have lain there, %d do, %d names at the most)" % [cls, would, on, most])
		H._told = {}
		Drops.clear()

## Numbers rise all over the glass while his quests, the small map, the frames, the bars and a boss's words stand there: none on any of them.
func _rising() -> void:
	var H: UiHud = Ui.it.hud
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(40)
	H.hush()
	await tp(-150, 1240)
	Quests.log = []
	for id: String in ["sb_gloves", "gs_sparks", "sb_tusks"]: Quests.log.append({"id": id, "counts": Quests.row(id).tasks.map(func(_t: Dictionary) -> int: return 0), "ready": false, "tracked": true, "dry": Quests.row(id).tasks.map(func(_t: Dictionary) -> int: return 0)})
	H._told = {"name": "King Gloop", "text": "King Gloop: Kneel. All kneel for the crown.", "t": 0.5, "for": 90.0}
	await until(func() -> bool: return H.track.area().has_area(), 6.0)
	Ui.open("bag")      # what changes under an open bag is there when it is shut
	await until(func() -> bool: return not H.track.area().has_area(), 3.0)
	Quests.log[0].counts[0] = 1
	await secs(2.0)
	Ui.close()
	await until(func() -> bool: return H.track.area().has_area(), 3.0)
	want(["quests", "map", "words", "frame 0"].all(func(n: String) -> bool: return H.fast().has(n)), "his quests, the small map, his frame and the words stand there (%s; %s, boards %s)" % [H.fast().keys(), H.track._rows.map(func(q: Dictionary) -> String: return q.name), Ui.shown])
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	var s := Ui.size()
	var pushed := {}
	var on := {}
	var jump := 0.0
	var looked := 0
	for i in 240:
		if i % 4 == 0:
			var at := Vector2(dice.randf_range(0.0, s.x), dice.randf_range(0.0, s.y))
			if i % 8 == 0: at = Vector2(H.track.area().position.x + dice.randf_range(-30.0, 260.0), H.track.area().end.y + dice.randf_range(-120.0, 80.0))      # half of them where Vera saw one: under his quests
			H.numbers.put(View.cam.project_position(at, 12.0), "%d" % dice.randi_range(20, 900), "crit" if i % 12 == 0 else "hit")
		await step(2)
		if DisplayServer.get_name() == "headless": await get_tree().process_frame
		else: await RenderingServer.frame_post_draw
		var F := H.fast()
		for q: Dictionary in H.numbers._all:
			for n: String in q.get("ways", {}): pushed[n] = int(pushed.get(n, 0)) + 1
		for r in H.numbers.boxes:
			looked += 1
			for n: String in F: if r.grow(-1.0).intersects(F[n]):
				on[n] = int(on.get(n, 0)) + 1
				if on[n] < 4: say("   %s lies on %s %s: %s" % [r, n, F[n], H.numbers._all.map(func(q: Dictionary) -> String: return "%s t %.2f %s %s" % [q.text, q.t, q.get("ways", {}), q.get("off", 0)])])
		if i in [60, 150, 220]: await pic("rising_%d" % i)
	want(pushed.has("quests") and pushed.size() >= 4 and on.is_empty(), "no number lies on what stands fast (%d looked at, kept off %s, lying on %s)" % [looked, pushed, on])
	H._told = {}
	Quests.log = []

func _turn(u: Unit) -> void: main.view.yaw = atan2(u.at.x - hero().at.x, u.at.z - hero().at.z)

func _boss(id: String, cls: String) -> void:
	Sheet.make("Theoderic", cls, {})
	Sheet.set_level(60)
	Sheet.outfit(60, "epic", true)
	Sheet.learn_all()
	Combat.hero.hp = Combat.hero.hp_max
	var b := Trial.boss(id)
	if not want(b != null, "%s stands in his lair" % id): return
	b.hp_max *= 100.0      # one blow of 60 would fell the first ones before they are seen
	b.hp = b.hp_max
	Ui.it.hud._told = {}      # not what the last one said
	Combat.aim_at(b)
	_turn(b)
	Ui.head("The Name of a Zone", "Level 1 to 7")      # as when he has just come in
	var H: UiHud = Ui.it.hud
	hold("forward")      # he runs in, and is seen
	var woke := await until(func() -> bool:
		_turn(b)
		return H.frames.boss(), 9.0)
	let("forward")
	if not woke: say("he stands %.1f m from it (it sees to %.1f), it is %s, began %s, his health %.0f, board %s, dialogue %s, moves %s" % [hero().at.distance_to(b.at), float((b as Boss).lair.r), b.st, (b as Boss).began, Combat.hero.hp, Ui.panel, Ui.pauses(), hero().at])
	if not want(woke, "%s wakes" % id): return
	await secs(0.35)
	Ui.head("Another Name", "Level 1 to 7")
	Ui.say("Not enough rage", "bad")
	await step(2)
	want(H._head.is_empty() and H._sub.is_empty() and not H.fan.busy(), "%s: 0.35 s after he woke no name of a place and no fanfare stands there, and none comes" % id)
	if H._told.is_empty():
		say("he says nothing by himself yet; a line of his is put in")
		Mobs.says(b, "I looked into the wound of the crystal, and it looked for a very long time into me.")
	await secs(0.5)
	await pic("boss_%s_%s_a" % [id, cls])
	_look("%s, %s" % [id, cls], b)
	Mobs.says(b, "Kneel. All kneel for the crown, and whoever does not kneel shall be shown how it is done, slowly, one knee after the other, until the floor is polished.")
	await secs(0.5)
	_look("%s, %s, a long word" % [id, cls], b, true)
	if cls == "magician":      # her cast stands under the words
		Combat.aim_at(b)
		Combat.use("m_fireball", null)
		await secs(0.4)
	await pic("boss_%s_%s_long" % [id, cls])
	for i in 16:
		Combat.hero.hp = Combat.hero.hp_max
		await fight(0.25)
	await pic("boss_%s_%s_b" % [id, cls])
	Mobs.clear()
	await secs(1.0)
	want(not H.frames.boss(), "%s: his bar goes with him" % id)

func _look(id: String, b: Unit, long := false) -> void:
	var H: UiHud = Ui.it.hud
	var s := Ui.stage()
	want(not H._told.is_empty(), "%s: his words are told in their band" % id)
	var band := H.words_band(s)
	var feet: Variant = UiHud.on_glass(hero().at)
	# where the feet are on the glass goes with the ground: 675 to 711 of 900
	if feet != null: want(band.position.y >= (feet as Vector2).y - (70.0 if long else 45.0), "%s: his words lie no higher than the hero's shins (%.0f, the feet %.0f)" % [id, band.position.y, feet.y])
	want(band.end.y <= H.bars.rect(12).position.y - (58.0 if Sheet.cls == "magician" else 10.0), "%s: and over his bars (hers: over her cast and charges)" % id)
	var head: Variant = UiHud.on_glass(b.head() + Vector3(0, 0.32, 0))
	if head != null: want(not H.plates.boxes.any(func(r: Rect2) -> bool: return absf(r.get_center().x - head.x) < 3.0 and r.has_point(head)), "%s: no plate over his head" % id)
	want(H.frames.boss_end() < 100.0 or H.frames.room() <= 0.0, "%s: his bar ends at %.0f of %.0f" % [id, H.frames.boss_end(), s.size.y])

func _level() -> void:
	Mobs.clear()
	Sheet.make("Theoderic", "warrior", {})
	Sheet.set_level(9)
	Sheet.outfit(9, "rare", true)
	Sheet.learn_all()
	var p := World.spot("start")
	tp(p.x, p.z)
	await secs(5.0)      # the greater names are gone
	var L: Array[Unit] = []
	for m: float in [4.0, 6.0, 9.0]: L.append(Trial.mob("wild_boar", m, 9))
	Sheet.xp = int(Rules.xp_to(9)) - 1
	var H: UiHud = Ui.it.hud
	var up := [false]
	Bus.it.level_up.connect(func(_l: int) -> void: up[0] = true, CONNECT_ONE_SHOT)
	var t := 0.0
	var shown := 0.0
	var over := 0
	var fought := 0.0
	var names := 0
	var pics := 0
	while t < 40.0 and not (up[0] and shown > 0.0 and not H.fan.busy()):
		Combat.hero.hp = Combat.hero.hp_max
		await fight(0.1)
		t += 0.1
		if not up[0] or not H.fan.busy(): continue
		shown += 0.1
		if Combat.hero.in_fight: fought += 0.1
		H.plates.queue_redraw()
		if roundi(shown * 10.0) in [4, 9, 16] and pics < 3:
			pics += 1
			await pic("level_%d" % pics)
		for r in H.plates.boxes:
			if r.intersects(H.fan.area()): say("   before the drawing: a name under it, %.1f s after the banner came" % shown)
		if DisplayServer.get_name() == "headless": await get_tree().process_frame
		else: await RenderingServer.frame_post_draw      # the names as they stand under this banner, not as they were drawn before it came
		var A := H.fan.area()
		for r in H.plates.boxes:
			names += 1
			if r.intersects(A):
				over += 1
				say("   after the drawing: a name under it, %.1f s after the banner came" % shown)
	want(up[0], "a real boar falls, and he is of level %d (%.1f s)" % [Sheet.level, t])
	want(fought > 1.0, "in the middle of a fight (%.1f s of it)" % fought)
	want(shown <= 2.8, "the level stands there for %.1f s" % shown)
	want(names > 0 and over == 0, "and lies on none of the names over heads (%d looked at, %d under it)" % [names, over])
	Mobs.clear()
	var told := await until(func() -> bool: return H._said.any(func(q: Dictionary) -> bool: return "talent point" in q.text or "trainer" in q.text), 14.0)
	want(told and not Combat.hero.in_fight, "what it brought is told when the fight is over (%s)" % [H._said.map(func(q: Dictionary) -> String: return q.text)])
	await pic("level_after")

## All of it at once: four elixirs and a shout on him, a boss who speaks, a level gained, and a piece that falls.
func _together() -> void:
	Mobs.clear()
	Sheet.make("Theoderic", "warrior", {})
	Sheet.set_level(59)
	Sheet.outfit(59, "epic", true)
	Sheet.learn_all()
	var h := Combat.hero
	h.hp = h.hp_max
	var b := Trial.boss("king_gloop")
	if not want(b != null, "the king stands in his lair"): return
	b.hp_max *= 100.0
	b.hp = b.hp_max
	for id: String in ["elixir_might_3", "elixir_bigly", "elixir_gillwater", "elixir_firefly"]: Combat.lay(h, Rules.use_of(id).aura)
	Ui.it.hud._told = {}
	Combat.aim_at(b)
	var H: UiHud = Ui.it.hud
	hold("forward")
	var woke := await until(func() -> bool:
		_turn(b)
		return H.frames.boss(), 9.0)
	let("forward")
	if not want(woke, "he wakes"): return
	Combat.use("w_war_cry", null)
	Combat.lay(h, {"id": "slimed", "name": "Slimed", "icon": "wild_boar", "of": 12.0, "bad": true, "school": "nature"})
	await fight(1.0)
	h.hp = h.hp_max
	Mobs.says(b, "Kneel. All kneel for the crown, and whoever does not kneel shall be shown how it is done, slowly, one knee after the other.")
	Sheet.gain_xp(int(Rules.xp_to(Sheet.level)))
	Drops.lay(b.at, [Items.make("sword_11", "epic"), Items.make("warrior_head_11", "legendary"), Items.make("bag_4")], true, 1.6, 2.4, 0.1)
	var pairs := 0
	var close := 0
	for i in 28:
		h.hp = h.hp_max
		await fight(0.25)
		if i == 12:
			Ui.say("Your bag is full", "bad")
			await fight(0.05)      # a line just said: the numbers go down with their next step
		if DisplayServer.get_name() == "headless": await get_tree().process_frame
		else: await RenderingServer.frame_post_draw
		var L := {}
		var s := H.frames._spots.map(func(q: Array) -> Rect2: return q[0])
		for k in s.size(): L["mark %d" % k] = s[k]
		if not H._told.is_empty(): L["his words"] = H.words_band(Ui.stage())
		if H.fan.busy(): L["the level"] = H.fan.area()
		if H.frames.room() > 0.0: L["his bar"] = Rect2(Ui.stage().get_center().x - minf(470.0, H.frames.room()) * 0.5, 0, minf(470.0, H.frames.room()), H.frames.boss_end())
		for k in 24: L["place %d" % k] = H.bars.rect(k)
		if H.lines_area().size.y > 0.0: L["what is told"] = H.lines_area()
		var N := H.numbers.boxes
		for k in N.size(): L["number %d" % k] = N[k]
		var bad := []
		for x in N.size(): for y in x:
			pairs += 1
			if N[x].grow(-3.0).intersects(N[y].grow(-3.0)): close += 1
		var n: Array = L.keys()
		for x in n.size(): for y in x: if (L[n[x]] as Rect2).grow(-2.0).intersects((L[n[y]] as Rect2).grow(-2.0)) and not ["mark", "number", "place"].any(func(w: String) -> bool: return n[x].begins_with(w) and n[y].begins_with(w)): bad.append("%s on %s" % [n[x], n[y]])
		if i in [1, 5, 9, 14, 20, 26]: await pic("together_%d" % i)
		if bad or i in [1, 14, 26]: want(bad.is_empty(), "%.2f s: nothing lies on another (%d looked at) %s" % [(i + 1) * 0.25, n.size(), bad])
	want(close <= pairs / 40, "the numbers keep off each other (%d pairs, %d close)" % [pairs, close])
	say("   pieces on the ground: %d" % Drops.list.size())
	want(h.auras.filter(func(a: Dictionary) -> bool: return a.has("good")).size() == 4, "and his four elixirs are still on him")
	Drops.clear()
	Mobs.clear()
	await secs(1.0)
