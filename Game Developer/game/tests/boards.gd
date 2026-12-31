extends Bot
## ALL the glass: a hero is made on the start screen, then one of level 60 of each class with full bags opens every board, draws, wears, learns, puts talents, buys and sells. Pictures with out=C:/folder; cls=magician only one; only=bag,talents
## a few boards. Look at the pictures at W=1600 H=900, W=1920 H=1080 and W=3440 H=1440.

var only: PackedStringArray = []
var him: Unit

func play() -> void:
	only = Main.args.get("only", "").split(",", false)
	if DisplayServer.get_name() == "headless":      # what must hold is tried all the same, only without pictures
		out = ""
		get_window().size = Vector2i(int(OS.get_environment("W")) if OS.get_environment("W") else 1600, int(OS.get_environment("H")) if OS.get_environment("H") else 900)
		Ui.it.fit()
	await secs(0.6)
	if _wanted("title"): await _begin()
	for c: String in ["warrior", "magician"] if not Main.args.has("cls") else [Main.args.cls]:
		_great(c)
		await secs(0.4)
		if _wanted("hud"): await _hud(c)
		await _open("character", c, "character", _character)
		await _open("bag", c, "bag", _bag.bind(c))
		await _open("book", c, "book", _book)
		await _open("talents", c, "talents", _talents)
		if _wanted("trees"): await _trees(c)
		if _wanted("waits"): await _waits(c)
		if _wanted("two") and c == "warrior": await _two()
		if _wanted("cards"): await _cards(c)
		if _wanted("news") and c == "warrior": await _news()
		if _wanted("trainer"): await _trainer(c)
		if _wanted("shop"): await _shop(c)
		if _wanted("craft"): await _craft(c)
	await _open("map", "map", "map", _map)
	if _wanted("quests"): await _quests()
	if _wanted("reward"): await _reward()
	if _wanted("talk"): await _talk()
	if _wanted("menu"): await _menu()

func _wanted(n: String) -> bool: return only.is_empty() or n in only

# ---------------------------------------------------------------- the start

func _begin() -> void:
	Ui.open("title")
	await secs(1.5)
	_whole("title")
	await pic("title")
	var T: UiPanel = Ui.get_panel("title")
	var round_: float = TAU * T.SWING / T.PACE
	for k: float in [0.0, 0.125, 0.25, 0.5, 0.75]:      # the whole swing of the eye
		T._t = round_ * k
		await secs(0.4)
		var by := _clear(T.view(T._t)[0], 6.0)
		want(by == "", "nothing stands within 6 m of the title's eye at %.3f of its round %s" % [k, by])
		if k in [0.25, 0.75]: await pic("title_%d" % roundi(k * 100))
	T._t = 0.0
	want(Combat.hero != null, "there is somebody to play")
	await press_on("New hero")
	await secs(0.8)
	want(Ui.panel == "make", "the making of a hero is open (%s)" % Ui.panel)
	await pic("make_warrior")
	var m: UiPanel = Ui.get_panel("make")
	var b: Array = m._left.find_children("*", "Button", true, false).filter(func(q: Button) -> bool: return not q.is_queued_for_deletion())
	click((b[1] as Button).get_global_rect().get_center())
	await secs(0.3)
	want(m.cls == "magician", "a click takes the other class")
	await press_on("Woman")
	await secs(0.3)
	want(m.look.sex == "f", "and the other sex")
	m._field.text = "Elowen"
	m._field.text_changed.emit("Elowen")
	await carry(m._hero.get_global_rect().get_center(), m._hero.get_global_rect().get_center() + Vector2(120, 0))
	await secs(0.5)
	await pic("make_magician")
	await press_on("Step into the world")
	await secs(3.0)
	want(Ui.panel == "" and Sheet.name == "Elowen" and Sheet.cls == "magician" and Save.place == 1, "she stands in the world (%s, %s, place %d)" % [Sheet.name, Sheet.cls, Save.place])
	want(Save.list().any(func(q: Dictionary) -> bool: return q.slot == 1), "and is kept")
	want(Combat.hero.hp > Combat.hero.hp_max - 1.0 and Combat.hero.power > Combat.hero.power_max - 1.0, "whole and with all her mana (%.0f of %.0f, %.0f of %.0f)" % [Combat.hero.hp, Combat.hero.hp_max, Combat.hero.power, Combat.hero.power_max])
	await pic("first_steps")
	Ui.open("title")
	await secs(0.5)
	await pic("title_again")
	Ui.open("saves", "read", "title")
	await secs(0.5)
	_whole("saves")
	await pic("saves")
	await press_on("Play")
	await secs(1.0)
	want(Ui.panel == "" and Sheet.name == "Elowen", "and comes back out of the save")

# ---------------------------------------------------------------- a hero of level 60 with everything

## Nothing stands within r metres of the eye: every mesh of the world is asked, trees one by one.
func _clear(at: Vector3, r: float) -> String:
	for n: Node in main.find_children("*", "GeometryInstance3D", true, false):
		if not (n as GeometryInstance3D).is_visible_in_tree(): continue
		if n is MultiMeshInstance3D and n.multimesh and n.multimesh.mesh:
			var M: MultiMesh = n.multimesh
			var box := M.mesh.get_aabb()
			if box.size.length() < 1.0: continue
			for i in (M.instance_count if M.visible_instance_count < 0 else M.visible_instance_count):
				var x: Transform3D = n.global_transform * M.get_instance_transform(i)
				if x.origin.distance_to(at) < 60.0 and (x * box).grow(r).has_point(at): return "%s at %s" % [n.get_path(), x.origin]
		elif n is MeshInstance3D and n.mesh:
			var b: AABB = n.global_transform * n.mesh.get_aabb()
			if b.size.length() < 200.0 and b.grow(r).has_point(at): return "%s" % n.get_path()
	return ""

func _great(c: String) -> void:
	Ui.close()
	Save.began = true
	Sheet.make("Theoderic" if c == "warrior" else "Elowen", c, {"sex": "m" if c == "warrior" else "f"})
	Sheet.set_level(60)
	Sheet.learn_all()
	Sheet.outfit(55, "rare")
	Sheet.gain_coins(123456)
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	var L := ["%s_head_12" % c, "%s_chest_12" % c, "%s_feet_11" % c, "%s_hands_03" % c, "greatsword_12", "shield_12", "sword_12", "staff_12", "wand_12", "orb_12", "potion_health_6", "potion_mana_6", "food_6"]
	for i in L.size():
		var it := Items.make(L[i], Items.RARITY[mini(4, i % 5)] if i < 10 else "common", dice, "flaming" if i == 4 else "frozen" if i == 7 else "")
		if it: Sheet.give(it, 7 if i >= 10 else 1)
	var T: Array = Data.table("trinkets").keys().filter(func(k: String) -> bool: return not k.begins_with("_"))
	for i in mini(6, T.size()): Sheet.give(Items.make(T[i], Items.RARITY[1 + i % 4]))
	for k: String in Data.table("goods"): if not k.begins_with("_") and Sheet.bag_free() > 8: Sheet.give(Items.make(k), 1)
	for t: String in Talents.ids(c):
		for q: Dictionary in Data.table("talents")[t].talents: for i in int(q.max): if Sheet.points_free() > 4: Sheet.put_talent(q.id)
	Ui.it.hud._got.clear()
	Ui.it.hud.fan._next.clear()
	Ui.it.hud.fan._now = {}

# ---------------------------------------------------------------- while he plays

const HOW := {"id": "", "school": "physical", "crit": false, "miss": false, "dot": false, "blocked": 0.0, "absorbed": 0.0}      ## a blow as Combat.harm tells it
func _hud(c: String) -> void:
	var h := hero()
	var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
	him = Unit.new()
	him.id = "sample"
	him.name = "Harvest Golem"
	him.level = 61
	him.rank = "elite"
	him.hp_max = 8400.0
	him.hp = 5230.0
	him.tall = 2.4
	him.at = h.at + f * 7.0 + Vector3(f.z, 0, -f.x) * 1.4
	him.auras = [{"id": "w_open_wounds", "name": "Open Wounds", "icon": "w_open_wounds", "left": 7.2, "of": 12.0, "stacks": 1, "bad": true, "school": "physical", "text": "Bleeds for 120 every 2 seconds."}, {"id": "m_fireball", "name": "Burning", "icon": "burning", "left": 3.0, "of": 8.0, "stacks": 3, "bad": true, "school": "fire", "text": "Burns."}]
	him.cast = {"id": "slam", "name": "Ground Slam", "icon": "burst", "t": 1.2, "of": 2.5, "channel": false, "can_break": true, "school": "nature"}
	Mobs.list.append(him)
	var more := Unit.new()
	more.name = "Green Slime"
	more.level = 57
	more.hp = 30.0
	more.tall = 0.8
	more.at = h.at + f * 9.0 - Vector3(f.z, 0, -f.x) * 2.6
	Mobs.list.append(more)
	Combat.aim_at(him)
	var U := Combat.hero
	U.auras.append({"id": "w_battle_cry", "name": "Battle Cry", "icon": "w_battle_cry", "left": 1500.0, "of": 1800.0, "stacks": 1, "bad": false, "school": "holy", "text": "You do 10 % more damage."})
	U.auras.append({"id": "dazed", "name": "Dazed", "icon": "dazed", "left": 3.2, "of": 5.0, "stacks": 1, "bad": true, "school": "physical", "text": "You run at half your pace."})
	Ui.plate("edda", {"at": h.at + f * 6.0 - Vector3(f.z, 0, -f.x) * 4.5, "name": "Edda", "words": "Smith", "mark": "!"})
	Ui.head("Sunblossom Valley", "Level 1 to 7")
	Ui.prompt("Talk to Edda")
	await secs(0.7)
	await pic(c + "_hud_zone")
	Ui.it.hud._head = {}
	Ui.say("You are too far away", "bad")
	Bus.it.got.emit(Items.make("%s_head_12" % c, "epic"), 1)
	Bus.it.got.emit(Items.make("potion_health_6"), 3)
	Bus.it.coins.emit(48, Sheet.coins)
	for i in 5:
		Bus.it.hit.emit(U, him, 180.0 + i * 13.0, HOW.merged({"id": "m_fireball", "school": ["fire", "frost", "thunder", "physical", "holy"][i], "crit": i == 2}, true))
		Bus.it.hit.emit(U, him, 31.0, HOW.merged({"id": "burn", "school": "fire", "dot": true}, true))
		await secs(0.13)
	Bus.it.hit.emit(him, U, 214.0, HOW)
	Bus.it.healed.emit(U, U, 320.0, {"id": "potion", "school": "holy", "dot": false})
	await secs(0.22)
	await pic(c + "_hud_fight")
	await secs(2.6)
	Bus.it.boss_began.emit(him)
	Bus.it.got.emit(Items.make("greatsword_12" if c == "warrior" else "staff_12", "legendary", null, "flaming"), 1)
	await secs(3.2)
	Bus.it.level_up.emit(60)
	await pic(c + "_hud_found")
	await secs(5.0)
	await pic(c + "_hud_level")
	Combat.aim_at(null)
	Mobs.list.erase(him)
	Mobs.list.erase(more)
	Bus.it.boss_ended.emit(him, true)
	U.auras.clear()
	Ui.plate("edda", {})
	Ui.prompt("")

# ---------------------------------------------------------------- the boards

func _open(n: String, tag: String, act_: String, more: Callable) -> void:
	if not _wanted(n): return
	act(act_)
	await secs(0.5)
	want(n in Ui.shown, "%s is open (%s)" % [n, Ui.shown])
	if not n in Ui.shown: return
	_whole(n)
	await pic(tag if tag == n else tag + "_" + n)
	await more.call()
	mouse(Vector2(800, 5))
	Ui.close()
	await secs(0.2)

func _cells(board: String, which := 0) -> UiCells: return Ui.get_panel(board).find_children("*", "UiCells", true, false)[which]
func _cell(board: String, i: int, which := 0) -> Vector2:
	var c := _cells(board, which)
	return c.get_global_transform() * c.rect(i).get_center()

func _place(id: String) -> int:
	for i in Sheet.bag.size(): if UiBagTools.item(i).get("id", "") == id: return i
	return -1

func _row(board: String, words: String) -> Button:
	for b: Button in Ui.get_panel(board).find_children("*", "Button", true, false): if b.has_meta("words") and not b.is_queued_for_deletion() and str(b.get_meta("words")).begins_with(words): return b
	return null

func _character() -> void:
	mouse(_cell("character", 0))
	await secs(0.3)
	want(Ui.it.tip.visible, "a card lies beside the pointer")
	await pic(Sheet.cls + "_character_card")
	var had := Sheet.gear.size()
	click(_cell("character", 0), MOUSE_BUTTON_RIGHT)
	await secs(0.2)
	want(Sheet.gear.size() == had - 1 and not Sheet.gear.has("head"), "a right click takes the helmet off")

func _bag(c: String) -> void:
	var i := _place("%s_chest_12" % c)
	want(i >= 0, "the new chest lies in the bag")
	mouse(_cell("bag", i))
	await secs(0.3)
	await pic(c + "_bag_card")
	click(_cell("bag", i), MOUSE_BUTTON_RIGHT)
	await secs(0.2)
	want(Sheet.gear.chest.id == "%s_chest_12" % c, "a right click wears it")
	var a := 0
	var b := 47
	var id: String = UiBagTools.item(a).id
	await carry(_cell("bag", a), _cell("bag", b))
	await secs(0.2)
	want(UiBagTools.item(b).get("id", "") == id, "a thing is drawn to another place")
	var p := _place("food_6")
	if p >= 0:
		await carry(_cell("bag", p), Ui.it.hud.bars.rect(23).get_center())
		await secs(0.2)
		want(Sheet.bar[23] == "potion:food_6", "food is drawn onto the bar (%s)" % Sheet.bar[23])
	await press_on("Sort")
	await secs(0.2)
	await pic(c + "_bag_sorted")

func _book() -> void:
	var B: UiPanel = Ui.get_panel("book")
	var s: Array = B.find_children("*", "Control", true, false).filter(func(q: Control) -> bool: return "rank" in q and q.rank > 0 and q.a.get("kind", "") != "passive")
	want(s.size() > 0, "the book has pages")
	if s.is_empty(): return
	var q: Control = s[0]
	var id: String = q.id
	await carry(q.get_global_rect().get_center(), Ui.it.hud.bars.rect(20).get_center())
	await secs(0.2)
	want(Sheet.bar[20] == id, "a spell is drawn onto the bar (%s)" % Sheet.bar[20])
	await carry(Ui.it.hud.bars.rect(20).get_center(), Ui.it.hud.bars.rect(21).get_center())
	await secs(0.2)
	want(Sheet.bar[21] == id and Sheet.bar[20] != id, "and from there to the next place")
	await carry(Ui.it.hud.bars.rect(21).get_center(), Vector2(Ui.stage().get_center().x + 120, 420))
	await secs(0.2)
	want(Sheet.bar[21] == "", "and let go in the open it is off the bar")
	for i in 24: if Sheet.bar[i] == id: Sheet.set_bar(i, "")
	await secs(0.2)
	for k in 2: await get_tree().process_frame      # boards are laid out in a real frame, and time here is moved by hand
	s = B.find_children("*", "Control", true, false).filter(func(z: Control) -> bool: return "rank" in z and not z.is_queued_for_deletion() and z.id == id)
	click((s[0] as Control).get_global_rect().get_center(), MOUSE_BUTTON_RIGHT)
	await secs(0.2)
	want(id in Sheet.bar, "a right click puts it on a free place")
	await pic(Sheet.cls + "_book_card")

func _talents() -> void:
	var t: Array = Ui.get_panel("talents")._trees
	want(t.size() == 3, "three trees stand there")
	var n := Sheet.points_free()
	var id := ""
	for k: Control in t: for q: String in k.by: if id == "" and Talents.why_not(q) == "":
		id = q
		var p: Vector2 = k.get_global_transform() * k._rect(k.by[q]).get_center()
		mouse(p)
		await secs(0.3)
		await pic(Sheet.cls + "_talents_card")
		click(p)
		await secs(0.2)
		want(Sheet.points_free() == n - 1, "a click puts a point in")
		click(p, MOUSE_BUTTON_RIGHT)
		await secs(0.2)
		want(Sheet.points_free() == n, "a right click takes it back")
	await press_on("Take all back")
	await secs(0.3)
	want(Sheet.points_free() == 59, "all of them are free again (%d)" % Sheet.points_free())
	for k: Control in t:      # one that hangs on another tells what is missing
		for q: String in k.by:
			var n2: String = k.by[q].get("needs", "")
			if n2 == "" or int(k.by[q].row) == 0: continue
			mouse(k.get_global_transform() * k._rect(k.by[q]).get_center())
			await secs(0.2)
			var l: Array = k.missing(q)
			want(l.size() == 2 and str(Talents.asks(int(k.by[q].row))) in l[0] and str(k.by[n2].name) in l[1], "%s says what it lacks: %s" % [q, l])
			break
	await pic(Sheet.cls + "_talents_empty")

## Warcrime: a great weapon in each hand. Without the talent the off hand's place takes none and says why; with it a right click goes for the weaker one, Shift or a drag into the off hand; arrow, card and craft board go by the weaker.
func _two() -> void:
	if not Talents.rows().has("warcrime"): return say("Warcrime is not there yet: two great weapons are not tried")
	_great("warrior")
	Sheet.reset_talents()
	for i in range(Sheet.bag.size() - 1, -1, -1): Sheet.bag[i] = {}
	var A := Items.make("greatsword_11", "rare")
	var B := Items.make("greataxe_10", "rare")
	var C := Items.make("greatmace_12", "epic")
	Sheet.gear.erase("offhand")
	Sheet.gear.weapon = A
	Sheet.give(B)
	Sheet.stale()
	Ui.open("character")
	Ui.open("bag")
	await _drawn()
	want(not Sheet.two_great() and not UiBagTools.better(B), "without Warcrime a weaker one is no better")
	var no := [""]
	var hear := func(w: String) -> void: no[0] = w
	Bus.it.refused.connect(hear)
	await carry(_cell("bag", _place("greataxe_10")), _cell("character", 1, _hands()))
	await _drawn()
	want(no[0] != "" and not Sheet.gear.has("offhand"), "and the off hand takes none: %s" % no[0])
	await pic("two_without")
	for q: Dictionary in Data.table("talents").berserker.talents: for i in int(q.max): Sheet.put_talent(q.id)
	want(Sheet.two_great(), "he has Warcrime")
	Ui.fresh("bag")
	Ui.fresh("character")
	await _drawn()
	want(UiBagTools.better(B), "with it whatever fills the free hand is better")
	mouse(_cell("bag", _place("greataxe_10")))
	await _drawn()
	await pic("two_card_free")
	click(_cell("bag", _place("greataxe_10")), MOUSE_BUTTON_RIGHT)
	await _drawn()
	want(is_same(Sheet.gear.weapon, A) and is_same(Sheet.gear.get("offhand", {}), B), "a right click takes it into the free hand")
	want(Sheet.stats().get("off", []).size() == 3, "and it has a line of its own on his page (%s)" % [Sheet.stats().get("off")])
	Sheet.give(C)
	Ui.fresh("bag")
	await _drawn()
	want(UiBagTools.better(C) and is_same(UiBagTools.gives_way(C), B), "a third one is held against the weaker of the two")
	mouse(_cell("bag", _place("greatmace_12")))
	await _drawn()
	await pic("two_page")
	key(KEY_SHIFT)
	await _drawn()
	await pic("two_beside")
	want(Ui.it.tip._worn.size() == 2, "Shift lays both beside it (%d)" % Ui.it.tip._worn.size())
	key(KEY_SHIFT, false)
	click(_cell("bag", _place("greatmace_12")), MOUSE_BUTTON_RIGHT)
	await _drawn()
	want(is_same(Sheet.gear.weapon, C) and is_same(Sheet.gear.offhand, A) and _place("greataxe_10") >= 0, "the best goes into his main hand, that one into the other, the weakest into the bag (%s, %s)" % [Sheet.gear.weapon.name, Sheet.gear.offhand.name])
	want(not UiBagTools.better(B), "which is no better now")
	await carry(_cell("bag", _place("greataxe_10")), _cell("character", 1, _hands()))
	await _drawn()
	want(is_same(Sheet.gear.weapon, C) and is_same(Sheet.gear.offhand, B), "a drag takes it into the off hand all the same")
	await carry(_cell("bag", _place("greatsword_11")), _cell("character", 0, _hands()))
	await _drawn()
	want(is_same(Sheet.gear.weapon, A) and is_same(Sheet.gear.offhand, B), "or into the main hand")
	await carry(_cell("character", 0, _hands()), _cell("character", 1, _hands()))
	await _drawn()
	want(is_same(Sheet.gear.weapon, B) and is_same(Sheet.gear.offhand, A), "and drawn from one hand to the other they change")
	_whole("character")
	await pic("two_after")
	while Sheet.bag_free() > 0: Sheet.give(Items.make("greatsword_01"))
	Sheet.reset_talents()
	want(Sheet.news.size() == 1, "no room for the second one, and he shall be told (%s)" % [Sheet.news])
	Ui.close()
	await secs(0.5)
	await pic("two_told")
	Sheet.news.clear()
	Ui.it.hud._said.clear()
	for i in 6: Sheet.bag[i] = {}
	Sheet._let_go()
	for q: Dictionary in Data.table("talents").berserker.talents: for i in int(q.max): Sheet.put_talent(q.id)
	Bus.it.refused.disconnect(hear)
	Ui.open("craft", {"who": "smith", "npc": "Edda"})
	var K := Ui.get_panel("craft")
	for q: Dictionary in K._list: if UiBagTools.great(q.item) and int(q.item.tier) == 12: K._id = q.id
	K._tier = 12
	Ui.fresh("craft")
	await secs(0.4)
	await _drawn()
	want(K._hero._own.held.has("R") and K._hero._own.held.has("L"), "the craft board shows him with both")
	await pic("two_craft")
	Ui.close()

## What he shall be told once: one after the other, long enough to be read, never while a boss has his bar; and what is told while a board covers the place stands at the foot of that board.
func _news() -> void:
	var H: UiHud = Ui.it.hud
	Ui.close()
	H.hush()
	await secs(0.2)
	Sheet.news.assign(["The talent trees have changed: 12 points are yours again to spend", "Your bag is full: Greataxe of the Fallen King stays in your other hand, but does nothing until there is room for it"])
	var seen := {}
	var t := 0.0
	while t < 24.0 and (Sheet.news or H._said):
		await secs(0.1)
		t += 0.1
		want(H._said.filter(func(q: Dictionary) -> bool: return q.has("for")).size() <= 1, "one at a time") if H._said.size() > 1 else null
		for q: Dictionary in H._said: if q.has("for"): seen[q.text] = seen.get(q.text, 0.0) + 0.1
		if absf(t - 1.0) < 0.05: await pic("news")
	want(seen.size() == 2 and seen.values().all(func(s: float) -> bool: return s > 5.0), "both were told, each long enough: %s" % [seen.values()])
	Ui.open("talents")
	await _drawn()
	want(H.covered().has_area(), "the talents lie over the place where he is told something")
	Ui.say("Bloodscent needs it", "bad")
	await _drawn()
	await pic("news_board")
	Ui.close()
	await _drawn()
	want(not H.covered().has_area(), "and without a board nothing does")
	H.hush()

func _hands() -> int:
	var L := Ui.get_panel("character")._cells as Array
	return L.find(L.filter(func(q: UiCells) -> bool: return q.count == 2)[0])

func _drawn() -> void:
	await secs(0.2)
	for k in 2: await get_tree().process_frame

## The longest cards there are, whole on the glass and none of their words cut off.
func _cards(c: String) -> void:
	var L := []
	for a in Rules.abilities(c): L.append([Rules.words(a, Rules.ability(a).ranks.size()).length(), UiCard.ability(a, Rules.ability(a).ranks.size()), a])
	for t in Talents.ids(c): for q: Dictionary in Data.table("talents")[t].talents: L.append([Talents.words(q.id, 1).length(), UiCard.talent(q, Data.table("talents")[t], ["Needs 20 points in the rows above: you have 3", "Needs Merciless: 1 of 2"]), q.id])
	var sums := RegEx.create_from_string("([\\d ]+) to ([\\d ]+) damage[^(]{0,60}\\((\\d+) % weapon damage(?: and ([\\d ]+) more)?\\)")
	var page := roundf(Sheet.weapon_damage())      # what stands on his page
	var tried := 0
	var off := []
	for a in Rules.abilities(c):
		var m := sums.search(Rules.words(a, Rules.ability(a).ranks.size()))
		if m == null: continue
		tried += 1
		var n := func(i: int) -> float: return float(m.get_string(i).replace(" ", ""))
		var is_: float = (n.call(1) + n.call(2)) * 0.5
		var by: float = page * n.call(3) / 100.0 + n.call(4)
		if absf(is_ - by) > page * 0.006 + 1.5: off.append("%s: %s, but %.0f" % [a, m.get_string(), by])
	want(tried > 6 and off.is_empty(), "%d cards can be reckoned with the %d on his page %s" % [tried, page, off])
	L.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
	Ui.close()
	for i in 6:
		mouse(Ui.stage().get_center() - Vector2(0, 200))
		Ui.it.tip.lay(L[i][1])
		await _drawn()
		var r := Ui.it.tip.get_global_rect()
		want(Rect2(Vector2.ZERO, Ui.size()).encloses(r) and r.size.y < 420.0, "%s: %d letters on a card of %d x %d" % [L[i][2], L[i][0], r.size.x, r.size.y])
		if i < 2: await pic("%s_longest_%d" % [c, i])
	for id: String in ["w_crushing_blow", "w_shield_slam"] if c == "warrior" else ["m_fireball"]:      # percent of weapon damage and so much more
		Ui.it.tip.lay(UiCard.ability(id))
		want("% weapon damage" in UiCard.ability(id).text or "% of your shield's armour" in UiCard.ability(id).text, "%s: %s" % [id, UiCard.ability(id).text])
		await _drawn()
		await pic("card_" + id)
	Ui.it.tip.away()

## Waits of minutes on the keys ("30m", "4m"), of seconds, and what has charges; and one that is always at work tells in the book and on its card when it is there again.
func _waits(c: String) -> void:
	var L := ["w_worldbreaker", "w_charge", "w_ancestors", "w_cyclone", "w_titan"] if c == "warrior" else ["m_cataclysm", "m_blink", "m_stormcaller", "m_time_warp", "m_ice_lance"]
	var secs_ := [1800.0, 260.0, 95.0, 48.0, 7.4]
	var had := Sheet.bar.duplicate()
	for i in L.size():
		Sheet.set_bar(i, L[i])
		var uses := maxi(1, int(Rules.numbers(L[i], 1).uses))
		for k in uses: Does.wait(L[i], secs_[i] / uses)
	await secs(0.2)
	for k in 2: await get_tree().process_frame
	for q: Array in [[1800.0, "30m", "30 min"], [260.0, "4m", "4 min"], [95.0, "2m", "2 min"], [89.0, "89", "89 s"], [7.4, "8", "8 s"], [0.8, "0.8", "0.8 s"], [7300.0, "2h", "2 h"]]: want(UiLook.time(q[0]) == q[1] and UiLook.lasts(q[0]) == q[2], "%.1f s is said as %s and %s (%s, %s)" % [q[0], q[1], q[2], UiLook.time(q[0]), UiLook.lasts(q[0])])
	await pic(c + "_waits")
	if c == "warrior":
		Does.wait("w_unbroken", 1200.0)
		Ui.open("book")
		Ui.get_panel("book").tab = "other"
		Ui.get_panel("book").fresh()
		await secs(0.2)
		for k in 2: await get_tree().process_frame
		var s: Array = Ui.get_panel("book").find_children("*", "Control", true, false).filter(func(q: Control) -> bool: return "rank" in q and not q.is_queued_for_deletion() and q.id == "w_unbroken")
		if want(s.size() == 1, "Unbroken stands in the book"):
			mouse((s[0] as Control).get_global_rect().get_center())
			await secs(0.2)
			want(UiCard.ability("w_unbroken").lines.any(func(l: Dictionary) -> bool: return l.l == "Ready in 20 min"), "and tells when it is there again")
			await pic(c + "_waits_book")
		Ui.close()
	Does.waits.clear()
	for i in 24: Sheet.set_bar(i, had[i])

## Nothing over another in any of the six trees: talents, their points, the arrows, the numbers at the edge, the name.
func _trees(c: String) -> void:
	Ui.open("talents")
	for full: bool in [false, true]:
		if full: _great(c)
		else: Sheet.reset_talents()
		Ui.open("talents")
		await secs(0.4)
		for k in 2: await get_tree().process_frame
		_whole("talents")
		for t: Control in Ui.get_panel("talents")._trees:
			var L: Array = t.by.values()
			var bad := []
			for i in L.size():
				var r: Rect2 = t._rect(L[i])
				var own := r.merge(t.chip(L[i]))
				if not Rect2(Vector2(34, 50), t.size - Vector2(38, 54)).encloses(own): bad.append("%s hangs out" % L[i].id)
				for j in L.size():
					if j > i and own.grow(3.0).intersects(t._rect(L[j]).merge(t.chip(L[j]))): bad.append("%s over %s" % [L[i].id, L[j].id])
					var w: PackedVector2Array = t.way(L[j])
					if L[j].id == L[i].id or L[j].get("needs", "") == L[i].id: continue
					for k in range(1, w.size()): for m in 21: if own.grow(3.0).has_point(w[k - 1].lerp(w[k], m / 20.0)) and not "the arrow to %s through %s" % [L[j].id, L[i].id] in bad: bad.append("the arrow to %s through %s" % [L[j].id, L[i].id])
			want(bad.is_empty(), "%s, %s: nothing lies over another %s" % [t.id, "full" if full else "empty", ", ".join(bad)])
			var name_ := UiLook.wide(str(t.T.name), 21, UiLook.title)
			want(name_ < t.size.x - 60.0, "%s: its name has room" % t.id)
		await pic("%s_trees%s" % [c, "" if full else "_empty"])
	Ui.close()

func _trainer(c: String) -> void:
	Sheet.make("Pupil", c, {"sex": "m"})
	Sheet.set_level(14)
	Sheet.gain_coins(400)
	Ui.train({"title": "Bram Ironbark", "words": "Warrior Trainer", "level": 20})
	await secs(0.4)
	_whole("trainer")
	await pic(c + "_trainer")
	var k := Sheet.known.size()
	var L: Array = Ui.get_panel("trainer").find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.has_meta("words") and not b.is_queued_for_deletion())
	click((L[0] as Button).get_global_rect().get_center())
	await secs(0.2)
	want(Sheet.known.size() >= k, "a click learns")
	await press_on("Learn all you can")
	await secs(0.3)
	want(Sheet.can_learn(20).filter(func(q: Dictionary) -> bool: return q.ok).is_empty(), "and the great button all the rest his coins allow")
	Ui.close()
	_great(c)

func _shop(c: String) -> void:
	var W := []
	for id: String in ["food_6", "drink_6", "potion_health_6", "potion_mana_6", "sword_11", "shield_11", "%s_head_11" % c, "%s_legs_12" % c]: W.append({"item": Items.make(id)})
	Ui.shop({"title": "Edda's Smithy", "words": "Iron, honestly priced", "sells": W})
	await secs(0.5)
	want("shop" in Ui.shown and "bag" in Ui.shown, "the stall and the bags stand side by side")
	_whole("shop")
	_whole("bag")
	await pic(c + "_shop")
	var coins := Sheet.coins
	var n := Sheet.count("food_6")
	click(_row("shop", W[0].item.name).get_global_rect().get_center())
	await secs(0.2)
	want(Sheet.count("food_6") == n + 1 and Sheet.coins < coins, "a click buys")
	coins = Sheet.coins
	var i := _place("%s_feet_11" % c)
	click(_cell("bag", i), MOUSE_BUTTON_RIGHT)
	await secs(0.2)
	want(Sheet.coins > coins and _place("%s_feet_11" % c) < 0, "a right click sells")
	await press_on("Sold by you")
	await secs(0.3)
	await pic(c + "_shop_back")
	click(_row("shop", "").get_global_rect().get_center())
	await secs(0.2)
	want(Sheet.coins == coins and _place("%s_feet_11" % c) >= 0, "and it can be had back for the same")
	Ui.close()

## The smith for the one, the tailor for the other: packs.gd goes into it, here it only stands with the rest.
func _craft(c: String) -> void:
	Ui.open("craft", {"who": "smith" if c == "warrior" else "tailor", "npc": "Edda" if c == "warrior" else "Tilly Thimble"})
	await secs(0.5)
	want("craft" in Ui.shown, "the craft board is open")
	_whole("craft")
	await pic(c + "_craft")
	Ui.close()

func _map() -> void:      # all it can: tests/map.gd
	var m: UiMapPage = Ui.get_panel("map")._pic
	click(m.get_global_rect().get_center(), MOUSE_BUTTON_RIGHT)
	await secs(0.5)
	want(m.page != "" and not m.near and UiPages.over(m.page) == "" or m.page == "crownlands", "the right button goes a step farther off (%s)" % m.page)
	await pic("map_far")

## Of every quest there is, what he gets for it is to be seen without rolling, when it is offered and when it is done.
func _reward() -> void:
	for cls: String in ["warrior", "magician"]:
		Sheet.make("Robin", cls, {})
		var under := []
		var n := 0
		for id: String in Quests.table():
			var r: Dictionary = Quests.row(id)
			if r.get("cls", cls) != cls: continue
			Sheet.set_level(maxi(1, int(r.get("level", 1))))
			for how: String in ["offer", "reward"]:
				Ui.quest(id, how, "Maela Fern")
				var P := Ui.get_panel("quest")
				for i in 4:
					Ui.step(0.0)
					await get_tree().process_frame
				n += 1
				var over: float = P.seen_short()
				if over > 0.5: under.append("%s %s %.0f" % [id, how, over])
		want(under.is_empty(), "%s: what he gets stands in sight on all %d pages; not on %d: %s" % [cls, n, under.size(), ", ".join(under.slice(0, 40))])
	Ui.quest("gs_made", "offer", "Emrys Glass")      # the longest of them
	await secs(0.4)
	_whole("quest")
	await pic("quest_long")
	Ui.close()

func _quests() -> void:
	var t := Quests.table()
	var n := 0
	for id: String in t:
		if Quests.state(id) == "open" and n < 5:
			if n == 0:
				Ui.quest(id, "offer", "Maela Fern")
				await secs(0.4)
				_whole("quest")
				await pic("quest_offer")
				await press_on("I will do it")
				await secs(0.2)
				want(Quests.state(id) in ["taken", "ready"], "a quest is taken")
			else: Quests.take(id)
			n += 1
	var things := t.keys().filter(func(id: String) -> bool: return Quests.card(id).get("tasks", []).any(func(k: Dictionary) -> bool: return k.get("icon", "") != ""))
	if want(not things.is_empty(), "there are quests that want a thing brought (%d)" % things.size()):
		Ui.quest(things[0], "offer", "Maela Fern")
		await secs(0.4)
		_whole("quest")
		await pic("quest_things")
	Ui.close()
	await secs(0.8)
	await pic("tracker")
	act("quests")
	await secs(0.4)
	_whole("quests")
	await pic("quests")
	Ui.close()
	for id: String in t:
		if (t[id].get("pick", []) as Array).size() > 1:
			var q := {"id": id, "counts": [], "ready": true, "tracked": true, "dry": []}
			for k in t[id].tasks: q.counts.append(int(k.n))
			for k in t[id].tasks: q.dry.append(0)
			Quests.log.append(q)
			Ui.quest(id, "reward", "Maela Fern")
			await secs(0.4)
			_whole("quest")
			var b: Array = Ui.get_panel("quest").find_children("*", "Button", true, false).filter(func(z: Button) -> bool: return z.has_meta("pick") and not z.is_queued_for_deletion())
			click((b[1] as Button).get_global_rect().get_center())
			await secs(0.2)
			await pic("quest_reward")
			await press_on("Thank you")
			await secs(0.2)
			want(Quests.state(id) == "done", "a piece is picked and the quest is done")
			break
	Ui.close()

func _talk() -> void:
	Ui.talk({"who": "Edda", "words": "Smith", "text": "You there. If you go up to the old mine, take a torch and somebody you trust. The last two who went without came back as one.", "choices": [["Slimes in the Dew", func() -> void: pass, "quest_open"], ["The Lost Spoon", func() -> void: pass, "quest_ready"],
		["Tell me of the mine", func() -> Dictionary: return {"who": "Edda", "words": "Smith", "text": "Ask me tomorrow.", "choices": [["Farewell"]]}, ""], ["Show me what you have", func() -> void: pass, "sell"], ["Farewell", Ui.shut, "bye"]]})
	await secs(0.4)
	_whole("talk")
	await pic("talk")
	tap(KEY_3)
	await secs(0.2)
	want(Ui.panel == "talk" and Ui.get_panel("talk").what.text.begins_with("Ask me"), "a choice goes on with the next talk")
	tap(KEY_1)
	await secs(0.2)
	want(Ui.panel == "", "and the last one ends it")

func _menu() -> void:
	act("menu")
	await secs(0.4)
	want(Ui.panel == "menu", "Esc opens the menu")
	_whole("menu")
	await pic("menu")
	Ui.open("settings", null, "menu")
	for part: String in ["Picture", "Sound", "Play", "Keys", "Reports"]:
		await press_on(part)
		await secs(0.3)
		_whole("settings")
		await pic("settings_" + part.to_lower())
	await press_on("Picture")
	for q: String in ["Low", "High"] if DisplayServer.get_name() != "headless" else []:      # it waits for a drawn frame, and there is none
		await secs(0.2)
		await press_on(q)
		await until(func() -> bool: return Save.settings.picture == q.to_lower() and not Ui.get_panel("settings")._drawing, 6.0)
		want(Save.settings.picture == q.to_lower() and World.level() == (0 if q == "Low" else 2), "the world is drawn anew: %s (level %d)" % [q, World.level()])
	await pic("settings_drawn")
	Ui.bind("bag", KEY_G)
	want(Ui.key_of("bag") == "G", "a key is bound anew")
	Ui.keys_as_they_were()
	want(Ui.key_of("bag") == "B", "and is as it was")
	act("menu")
	await secs(0.2)
	want(Ui.panel == "menu", "Esc goes back to the menu")
	Ui.close()
	Ui.open("reports")
	await secs(0.3)
	_whole("reports")
	Ui.close()
	Ui.ask("Throw the ring of the red stone away?", "Throw away", func() -> void: pass)
	await secs(0.3)
	_whole("ask")
	await pic("ask")
	Ui.close()
	Ui.open("over", {"fell": true})
	await secs(0.3)
	_whole("over")
	await pic("over")
	Ui.close()

## Nothing of a board may lie beyond the glass.
func _whole(n: String) -> void:
	var r := Ui.get_panel(n).get_global_rect()
	want(Rect2(Vector2(-1, -1), Ui.size() + Vector2(2, 2)).encloses(r), "%s stands whole on the glass (%s of %s)" % [n, r, Ui.size()])

## A thing is drawn from one place to another. Godot looks for where it is let go under the real pointer, and a test's window is out of sight: so the last step, the letting go, is asked of the place by the same two functions here.
func carry(from: Vector2, to: Vector2) -> void:
	mouse(from)
	button(MOUSE_BUTTON_LEFT, true, from)
	for i in 6:
		mouse(from.lerp(to, (i + 1) / 6.0), MOUSE_BUTTON_MASK_LEFT)
		await get_tree().process_frame
	var v := get_viewport()
	var d: Variant = v.gui_get_drag_data() if v.gui_is_dragging() else null
	var c := v.gui_get_hovered_control()
	button(MOUSE_BUTTON_LEFT, false, to)
	await get_tree().process_frame
	if d == null or v.gui_is_drag_successful() or c == null or not c.has_method("_can_drop_data"): return
	var at := c.get_global_transform().affine_inverse() * to
	if c.call("_can_drop_data", at, d): c.call("_drop_data", at, d)
