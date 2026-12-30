extends Bot
## ALL somebody who presses everything: runs about, fights, opens boards and presses what is on them, for minutes=10 of play. seed=3 is another round. Looks after every second for what must never be

const SKIP := ["Leave the game", "To the start screen", "New hero", "Go on", "My heroes", "Play", "Let go", "Step into the world", "Stop", "Hear it", "The whole screen", "A window"]      ## what ends the run, or is for a person

var was := {}
var pressed := {}

func play() -> void:
	Save.began = true
	seed(int(Main.args.get("seed", "1")))
	if Sheet.known.is_empty(): Sheet.make("Monkey", ["warrior", "magician"].pick_random(), {})
	var end := float(Main.args.get("minutes", "10")) * 60.0
	var from := Time.get_ticks_msec()
	while played < end:
		await one()
		look()
		if hero().down:
			await until(func() -> bool: return Ui.panel == "over", 6.0)
			await press_on("Rise ")
			await secs(0.5)
	say("pressed: %s" % ", ".join(pressed.keys()).left(400))
	say("%.0f minutes of play in %.0f s; %d nodes, %d things" % [played / 60.0, (Time.get_ticks_msec() - from) / 1000.0, Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_COUNT)])

func one() -> void:
	match randi() % 14:
		0, 1, 2: await go(hero().at.x + randf_range(-30, 30), hero().at.z + randf_range(-30, 30), 2.0, 8.0)
		3, 4:
			for i in randi() % 6 + 1:
				if Combat.target: look_at_(Combat.target.at.x, Combat.target.at.z)
				act(["attack", "next"].pick_random())
				Combat.use(Sheet.known.keys().pick_random(), [null, hero().at, Combat.target].pick_random())
				await secs(randf() * 0.6)
		5: await fight(randf() * 8.0)
		6: for n: String in ["jump", "dodge", "use", "autorun", "sit", "mount", "next"]:
			if randf() < 0.4:
				act(n)
				await secs(randf() * 0.4)
		7: if Combat.others.size() < 8: dummy(randf_range(2, 12), randi() % 60 + 1, {"mortal": true, "walks": true, "hp_max": randf_range(10, 4000)})
		8: act("bar_%d" % (randi() % 12 + 1))
		9:
			if randf() < 0.2: warrior(randi() % 60 + 1, randf() < 0.5)
			elif randf() < 0.3: magician(randi() % 60 + 1, randf() < 0.5)
			else: Sheet.give(Items.make(Data.table("trinkets").keys().filter(func(k: String) -> bool: return not k.begins_with("_")).pick_random()), 1)
		10, 11, 12: await boards()
		13:      # keys held together, let go in another order
			var L := ["forward", "left", "right", "back", "attack"]
			for n: String in L: if randf() < 0.5: hold(n)
			await secs(randf() * 2.0)
			L.shuffle()
			for n: String in L: let(n)
	await step(randi() % 10)

func boards() -> void:
	var all: Array = Ui.it.boards.keys().filter(func(n: String) -> bool: return not n in ["title", "make", "saves", "ask", "over", "talk", "shop", "quest", "trainer"])
	var n: String = all.pick_random()
	if randf() < 0.15: stall()
	elif randf() < 0.15: Ui.talk({"who": "Somebody", "text": "Yes?", "choices": [["A shop", stall], ["Farewell"]]})
	elif randf() < 0.1: Ui.train({"title": "A trainer", "words": "Teaches", "level": randi() % 60 + 1})
	elif randf() < 0.1: Ui.quest(Quests.table().keys().pick_random(), "offer", "Somebody")
	else: Ui.open(n)
	await secs(0.2)
	for i in randi() % 8:
		if Ui.panel == "": break
		await get_tree().process_frame
		var L := []
		for p: String in Ui.shown: L.append_array(Ui.get_panel(p).find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.is_visible_in_tree() and not b.text in SKIP))
		if randf() < 0.45 or L.is_empty():      # a press anywhere, now and then a thing drawn from place to place
			var a := Vector2(randf(), randf()) * Ui.size()
			for p: String in Ui.shown:
				for c in Ui.get_panel(p).find_children("*", "UiCells", true, false): if randf() < 0.5: a = c.get_global_rect().position + Vector2(randf(), randf()) * c.size
			var ends := false
			for p: String in Ui.shown:
				for b in Ui.get_panel(p).find_children("*", "Button", true, false): if b.is_visible_in_tree() and b.text in SKIP and b.get_global_rect().grow(4.0).has_point(a): ends = true
			if ends: continue
			if randf() < 0.4: await drag(a, a + Vector2(randf_range(-200, 200), randf_range(-60, 60)))
			else: click(a, [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT].pick_random())
		else:
			var b: Button = L.pick_random()
			pressed[b.text if b.text else "a key"] = 1
			b.pressed.emit()
		await step(randi() % 8)
	for i in 6: if Ui.panel and Ui.panel != "over": act("menu")
	await step(2)

func stall() -> void: Ui.shop({"title": "A stall", "words": "All sorts", "sells": ["food_1", "potion_health_1", "sword_1", "shield_1"].map(func(id: String) -> Dictionary: return {"item": Items.make(id)})})

## What must never be.
func look() -> void:
	var h := hero()
	var p := h.at
	if not is_finite(p.x + p.y + p.z): return say("!! he is nowhere")
	if p.y < World.height(p.x, p.z) - 0.6 and World.water(p.x, p.z) < World.height(p.x, p.z): once("under", "!! he is %.1f m under the ground at %.0f, %.0f" % [World.height(p.x, p.z) - p.y, p.x, p.z])
	if p.x < Land.x0 or p.x > Land.x1 or p.z < Land.x0 or p.z > Land.x1: once("out", "!! he has left the world: %s" % p)
	if h.hp > h.hp_max + 0.01 or h.hp < 0.0: once("hp", "!! his health is %.1f of %.0f" % [h.hp, h.hp_max])
	if Sheet.coins < 0: once("coins", "!! he owes %d coins" % Sheet.coins)
	for u in Combat.everybody():
		if not is_finite(u.at.x + u.at.y + u.at.z): once("foe", "!! %s is nowhere" % u.name)
		if u.hp > u.hp_max + 0.01 or u.hp < 0.0: once("hp_" + u.id, "!! the health of %s is %.1f of %.0f" % [u.name, u.hp, u.hp_max])
	if Performance.get_monitor(Performance.OBJECT_NODE_COUNT) > 60000: once("nodes", "!! %d nodes" % Performance.get_monitor(Performance.OBJECT_NODE_COUNT))

func once(k: String, t: String) -> void:
	if was.has(k): return
	was[k] = 1
	say(t)
