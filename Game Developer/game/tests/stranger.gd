extends Bot
## The town as a stranger meets it: by keys and mouse alone, a picture of each thing he sees. Nothing is judged here but by eye.    sh tools/play.sh stranger C:/folder [only=millbrook,tibby,bags,others,bookish  or  aurenhal,elixir,scroll,piece  or  checks,same,falls]    Owner: Vera.

func play() -> void:
	Ui.close()
	Save.began = true
	seed(3)
	for n in str(Main.args.get("only", "millbrook")).split(",", false): await call("_" + n)

var _i := 0
func see(n: String) -> void:
	_i += 1
	await pic("%02d_%s" % [_i, n])

func bagged(id: String) -> int:
	for i in Sheet.bag.size(): if UiBagTools.item(i).get("id", "") == id: return i
	return -1

func place_of(i: int) -> Vector2:
	var B := Ui.get_panel("bag")
	return B._cells.glass_rect(i).get_center()

func over(i: int, n: String) -> void:
	mouse(place_of(i))
	await secs(0.3)
	await see(n)

func stand_before(id: String, d: float) -> void:
	var p: Vector3 = Folk.people[id].at
	var y: float = Folk.people[id].yaw if "yaw" in Folk.people[id] else 0.0
	await tp(p.x + sin(y) * d, p.z + cos(y) * d, p.x, p.z)
	await secs(1.0)

func words() -> void:      # all that is written on the boards now
	for n: String in Ui.shown:
		var P := Ui.get_panel(n)
		var L: PackedStringArray = [P.heading]
		for c in P.find_children("*", "", true, false):
			if not (c is CanvasItem) or not c.is_visible_in_tree(): continue
			if c is Label and c.text: L.append(c.text)
			elif c is Button: L.append("[%s]" % (c.text if c.text else str(c.get_meta("words", ""))))
			elif c is LineEdit: L.append("{%s}" % c.placeholder_text)
		say("%s: %s" % [n, " | ".join(L).replace("\n", " / ")])
	if Ui.it.tip.visible: say("   card: %s" % " | ".join(Ui.it.tip.find_children("*", "Label", true, false).filter(func(l: Label) -> bool: return not l.is_queued_for_deletion()).map(func(l: Label) -> String: return l.text)))

func look(n: String) -> void:
	await see(n)
	words()

func _new(cls: String, level: int) -> void:
	Sheet.make("Wanderer", cls, {})
	Sheet.set_level(level)
	Sheet.outfit(level, "common", cls == "warrior")
	Sheet.learn_all()
	for i in Sheet.bag.size(): Sheet.bag[i] = {}

func _girl() -> void:
	_new("magician", 6)
	for id: String in ["sb_awake", "sb_drops", "sb_dress", "sb_tusks", "sb_road", "sb_teacher", "sb_talent"]: Quests.done[id] = 1
	Quests._stale = true
	Sheet.coins = 260
	for g: Array in [["potion_health_1", 3], ["junk_beast_2", 1], ["junk_slime_1", 4], ["junk_goblin_1", 2], ["scroll_vigour_bold_1", 2], ["bag_1", 1], ["food_1", 4], ["magician_feet_01", 1]]: Sheet.give(Items.make(g[0]), g[1])
	var w := Stones.spot("millbrook")
	Folk.to("millbrook")
	await tp(w.x + 6.0, w.z + 6.0, Folk.people.hettie.at.x, Folk.people.hettie.at.z)
	await secs(9.0)

## She walks up to one and speaks.
func speak(id: String) -> void:
	Ui.close()
	await stand_before(id, 2.2)
	act("use")
	await secs(0.5)

func _millbrook() -> void:
	await _girl()
	await look("square")
	for id: String in ["tibby", "quentin", "bergit"]:
		await stand_before(id, 11.0)
		await look(id + "_far")

## Tibby: the quest, the stall, the craft board, the Book out of it.
func _tibby() -> void:
	await _girl()
	await speak("tibby")
	await look("quest")
	await press_on("I will do it")
	await secs(0.6)
	await look("after_yes")
	act("use")
	await secs(0.5)
	await look("again")
	if find_words(get_tree().root, "I am on my way"): await press_on("I am on my way")
	await secs(0.3)
	Ui.close()
	Speech._talk("tibby")
	await secs(0.4)
	await look("menu")
	tap(KEY_2)
	await secs(0.5)
	await look("choice_2")
	Ui.close()
	Speech._talk("tibby")
	await secs(0.4)
	tap(KEY_3)
	await secs(0.5)
	await look("choice_3")
	var P := Ui.get_panel("craft")
	if not "craft" in Ui.shown: Ui.open("craft", {"who": "tailor", "npc": "tibby"})
	await secs(0.4)
	var L: Array = P.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.has_meta("words"))
	for b: Button in L: say("   row: %s %s" % [b.get_meta("words"), b.get_global_rect()])
	mouse((L[0] as Button).get_global_rect().get_center())
	await secs(0.3)
	await look("row_card")
	var needs: Array = P._right.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.has_meta("words"))
	mouse((needs[-1] as Button).get_global_rect().get_center())
	await secs(0.3)
	await look("need_card")
	click((needs[-1] as Button).get_global_rect().get_center())
	await secs(0.6)
	await look("book_from_need")
	tap(KEY_ESCAPE)
	await secs(0.5)
	await look("back")

## Her bags, by right clicks and by pointing alone.
func _bags() -> void:
	await _girl()
	tap(KEY_B)
	await secs(0.5)
	await look("bag")
	for id: String in ["junk_beast_2", "scroll_vigour_bold_1", "bag_1", "magician_feet_01"]: 
		await over(bagged(id), "card_" + id)
		words()
	click(place_of(bagged("scroll_vigour_bold_1")), MOUSE_BUTTON_RIGHT)
	await secs(0.3)
	await look("scroll_in_hand")
	mouse(place_of(bagged("magician_feet_01")))
	await secs(0.3)
	await look("scroll_over_sandals")
	mouse(place_of(bagged("junk_goblin_1")))
	await secs(0.3)
	await look("scroll_over_spoons")
	click(place_of(bagged("junk_goblin_1")))
	await secs(0.3)
	await look("scroll_on_spoons")
	click(place_of(bagged("magician_feet_01")))
	await secs(0.5)
	await look("scroll_read")
	await secs(0.5)
	await look("scroll_told")
	await secs(1.5)
	mouse(place_of(bagged("magician_feet_01")))
	await secs(0.3)
	await look("sandals_after")
	tap(KEY_ESCAPE)
	await secs(0.3)
	await look("after_esc")
	Ui.close()
	tap(KEY_B)
	await secs(0.4)
	click(place_of(bagged("bag_1")), MOUSE_BUTTON_RIGHT)
	await secs(0.5)
	await look("bag_hung")
	tap(KEY_C)
	await secs(0.5)
	await look("character")
	mouse(Vector2(1000, 300))

## Quentin, and Bergit who has nothing for her.
func _others() -> void:
	await _girl()
	await speak("quentin")
	await look("quentin")
	await press_on("I will do it")
	await secs(0.6)
	await look("quentin_yes")
	Speech._talk("quentin")
	await secs(0.4)
	await look("quentin_menu")
	await press_words("Show me what you have")
	await look("quentin_shop")
	Ui.close()
	Speech._talk("quentin")
	await secs(0.4)
	await press_words("Can you make me something?")
	await look("quentin_craft")
	Ui.close()
	await stand_before("bergit", 2.2)
	Speech._talk("bergit")
	await secs(0.4)
	await look("bergit_menu")
	await press_words("Can you make me something?")
	await look("bergit_craft")
	Ui.close()
	await stand_before("tibby", 2.2)
	Speech._talk("tibby")
	await secs(0.4)
	await press_words("Show me what you have")
	await look("tibby_shop")
	await over(bagged("junk_slime_1"), "tibby_shop_jelly")
	words()

func press_words(t: String) -> void:
	for b: Button in get_tree().root.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and str(b.get_meta("words", "")) == t:
			click(b.get_global_rect().get_center())
			await secs(0.6)
			return
	say("(nothing says %s)" % t)

## The Book, opened by its key with nothing asked.
func _bookish() -> void:
	await _girl()
	mouse(Vector2(1304, 805))
	await secs(0.4)
	await look("button_card")
	tap(KEY_J)
	await secs(0.8)
	await look("book")

func _man() -> void:
	_new("warrior", 22)
	Sheet.outfit(20, "uncommon", false)
	for id: String in Quests.table():
		if int(Quests.table()[id].get("level", 1)) < 20: Quests.done[id] = 1
	Quests._stale = true
	Sheet.coins = 1800
	for g: Array in [["potion_health_3", 6], ["junk_troll_2", 5], ["junk_kobold_2", 3], ["junk_troll_1", 1], ["junk_dragon_1", 2], ["junk_harpy_1", 4], ["sword_03", 1], ["warrior_head_03", 1], ["magician_chest_04", 1], ["bag_3", 1]]: Sheet.give(Items.make(g[0]), g[1])
	var w := Stones.spot("aurenhal")
	Folk.to("aurenhal")
	await tp(w.x + 6.0, w.z + 6.0, w.x - 20.0, w.z - 20.0)
	await secs(9.0)

func say_worn() -> void: say("   coins %d, health %d, auras %s" % [Sheet.coins, roundi(Combat.hero.hp_max), Combat.hero.auras.map(func(a: Dictionary) -> String: return str(a.get("id", "")))])

func _aurenhal() -> void:
	await _man()
	await look("arrives")
	tap(KEY_M)
	await secs(0.6)
	await look("map")
	tap(KEY_M)
	for id: String in ["mirabel", "thaddeus", "osric", "greta", "cosmo"]:
		await stand_before(id, 9.0)
		await look(id + "_far")

func _elixir() -> void:
	await _man()
	await speak("mirabel")
	await look("mirabel")
	Ui.close()
	Speech._talk("mirabel")
	await secs(0.3)
	await press_words("Show me what you have")
	await look("shop")
	var S := Ui.get_panel("shop")
	S._scroll.scroll_vertical = 330
	await secs(0.3)
	await look("shop_down")
	for t: String in ["Lesser Elixir of Might", "Elixir of Might", "Firefly Syrup"]:
		var b := _said(t)
		if b == null:
			say("(no %s)" % t)
			continue
		S._scroll.ensure_control_visible(b)
		await secs(0.2)
		mouse(b.get_global_rect().get_center())
		await secs(0.3)
		await look("card_" + t.replace(" ", "_"))
	await press_words("Lesser Elixir of Might")
	await look("bought")
	await over(bagged("sword_03"), "sell_sword")
	words()
	click(place_of(bagged("sword_03")), MOUSE_BUTTON_RIGHT)
	await secs(0.4)
	click(place_of(bagged("junk_harpy_1")), MOUSE_BUTTON_RIGHT)
	await secs(0.4)
	await look("sold")
	say_worn()
	Ui.close()
	await secs(0.3)
	tap(KEY_B)
	await secs(0.4)
	var i := bagged("elixir_might_1")
	await over(i, "own_elixir")
	words()
	click(place_of(i), MOUSE_BUTTON_RIGHT)
	await secs(0.8)
	await look("elixir_used")
	say_worn()
	say("   elixirs left %d" % Sheet.count("elixir_might_1"))

func _said(t: String) -> Control:
	for b: Button in get_tree().root.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and str(b.get_meta("words", "")) == t: return b
	return null

func _scroll() -> void:
	await _man()
	await speak("thaddeus")
	await look("thaddeus")
	await press_words("Show me what you have")
	await look("shop")
	var S := Ui.get_panel("shop")
	say("   %d scrolls lie there" % (S.what.sells as Array).size())
	var b := _said("Bold Scroll of Might III")
	if b:
		S._scroll.ensure_control_visible(b)
		await secs(0.2)
		mouse(b.get_global_rect().get_center())
		await secs(0.3)
		await look("card")
		click(b.get_global_rect().get_center())
		await secs(0.3)
		click(b.get_global_rect().get_center())
		await secs(0.3)
	var m := bagged("scroll_might_bold_3")
	Ui.close()
	await secs(0.3)
	tap(KEY_B)
	await secs(0.4)
	click(place_of(m), MOUSE_BUTTON_RIGHT)
	await secs(0.4)
	mouse(Vector2(700, 400))
	await secs(0.3)
	await look("in_hand_bag_alone")
	tap(KEY_C)
	await secs(0.5)
	await look("in_hand_character")
	var C := Ui.get_panel("character")
	var at: Vector2 = C._cells[1].glass_rect(0).get_center()
	mouse(at)
	await secs(0.3)
	await look("over_weapon")
	click(at)
	await secs(1.0)
	await look("told")
	await secs(2.0)
	mouse(at + Vector2(1, 0))
	await secs(0.3)
	await look("weapon_after")

func _piece() -> void:
	await _man()
	await speak("osric")
	await look("osric")
	Ui.close()
	Speech._talk("osric")
	await secs(0.4)
	await press_words("Can you make me something?")
	await look("board")
	await press_words("Gauntlets of the Dwarf Forge")
	var P := Ui.get_panel("craft")
	for q: Dictionary in P._list: if int(q.item.tier) == P._tier: say("   %s: %s | %d coins | %s" % [q.item.name, q.needs, q.coins, q.why])
	var hands := ""
	for q: Dictionary in P._list: if int(q.item.tier) == P._tier and q.item.slot == "hands": hands = q.item.name
	await press_words(hands)
	mouse(_said(hands).get_global_rect().get_center())
	await secs(0.3)
	await look("gloves")
	await press_on("Make")
	await secs(0.7)
	await look("working")
	await secs(1.0)
	await look("made")
	await secs(3.0)
	Ui.close()
	await look("after")
	tap(KEY_B)
	await secs(0.4)
	var id := ""
	for i in Sheet.bag.size(): if str(UiBagTools.item(i).get("id", "")).begins_with("made_"): id = UiBagTools.item(i).id
	await over(bagged(id), "made_card")
	words()
	click(place_of(bagged(id)), MOUSE_BUTTON_RIGHT)
	await secs(0.5)
	tap(KEY_C)
	await secs(0.5)
	await look("worn")
	tap(KEY_J)
	await secs(0.8)
	await look("book")
	await press_on("Dragonspine")
	await secs(0.6)
	await look("book_dragonspine")

## What was left open: does the bottle work if somebody calls for it by its name, what leads back out of the Book, what the scribe reads, who drops a thing of many and of one.
func _checks() -> void:
	await _girl()
	Sheet.give(Items.make("elixir_firefly"), 2)
	say("drunk by its name: %s" % Combat.use("potion:elixir_firefly"))
	await secs(1.0)
	say_worn()
	for way: String in ["esc", "cross", "key"]:
		Ui.close()
		Ui.open("craft", {"who": "tailor", "npc": "tibby"})
		await secs(0.4)
		Ui.open("beasts", {"item": "junk_beast_2"}, "craft")
		await secs(0.6)
		if way == "esc": await look("who_drops_pelts")
		if way == "esc": tap(KEY_ESCAPE)
		elif way == "key": tap(KEY_J)
		else:
			var P := Ui.get_panel("beasts")
			var r := P.get_global_rect()
			click(Vector2(r.end.x - 34.0, r.position.y + 34.0))
		await secs(0.5)
		say("out of the Book by %s: %s" % [way, Ui.shown])
	Ui.close()
	for id: String in ["junk_insect_2", "junk_slime_1"]:
		Ui.open("beasts", {"item": id})
		await secs(1.2)
		await look("who_drops_" + id)
	Ui.close()
	Quests.take("sb_scroll")
	await stand_before("quentin", 2.2)
	Speech._talk("quentin")
	await secs(0.4)
	say("scrolls before: vigour bold %d, heart sure %d" % [Sheet.count("scroll_vigour_bold_1"), Sheet.count("scroll_heart_sure_1")])
	for i in 3:
		await press_words("Read one of my scrolls for me" if i == 0 else "Another one")
		await look("reads_%d" % i)
		say("scrolls: vigour bold %d, heart sure %d, quest %s" % [Sheet.count("scroll_vigour_bold_1"), Sheet.count("scroll_heart_sure_1"), Quests.state("sb_scroll")])
	Ui.close()
	tap(KEY_C)
	await secs(0.5)
	mouse(Ui.get_panel("character")._cells[0].glass_rect(3).get_center())
	await secs(0.3)
	await look("gloves_after")

## Two readings that end alike: is the second taken for the first, and the talk shut?
func _same() -> void:
	await _girl()
	for i in Sheet.bag.size(): Sheet.bag[i] = {}
	Sheet.give(Items.make("scroll_vigour_sure_1"), 5)
	var a := {"choices": [["x", Speech._reads.bind("quentin"), "craft"]]}
	var b := {"choices": [["x", Speech._reads.bind("quentin"), "craft"]]}
	say("two talks with the same words are the same: %s" % (a == b))
	await stand_before("quentin", 2.2)
	Speech._talk("quentin")
	await secs(0.4)
	for i in 3:
		await press_words("Read one of my scrolls for me" if i == 0 else "Another one")
		say("reading %d: %s left, on the glass %s" % [i + 1, Sheet.count("scroll_vigour_sure_1"), Ui.shown])
	words()
	Ui.close()
	await secs(0.3)
	Sheet.coins = 5
	Ui.open("craft", {"who": "tailor", "npc": "tibby"})
	Sheet.give(Items.make("junk_beast_2"), 9)
	Sheet.give(Items.make("junk_insect_2"), 9)
	Ui.fresh("craft")
	await secs(0.4)
	await look("no_coins")

## What falls: she sees it, takes one, and then the bags are full.
func _falls() -> void:
	await _girl()
	await tp(hero().at.x + 14.0, hero().at.z + 26.0)
	Drops.lay(hero().at + Vector3(sin(main.view.yaw), 0, cos(main.view.yaw)) * 3.0, Drops.some("uncommon", 1) + Drops.some("rare", 1))
	await secs(1.6)
	await look("lies")
	var q: Drops.Piece = Drops.list[-1]
	var there := await go(q.to.x, q.to.z, 0.6, 5.0)
	say("%s: she came %s, %.2f m off, %.2f higher, it has lain %.1f s" % [q.item.name, there, dist(q.to.x, q.to.z), q.to.y - hero().at.y, q.lain])
	say("taken by standing on it: %s" % await until(func() -> bool: return not q in Drops.list, 4.0))
	await look("taken")
	for i in Sheet.bag.size(): if Sheet.bag[i].is_empty(): Sheet.bag[i] = {"item": Items.make("food_1"), "n": 20}
	Drops.lay(hero().at + Vector3(sin(main.view.yaw), 0, cos(main.view.yaw)) * 3.0, Drops.some("epic", 1))
	await secs(1.6)
	await look("epic")
	q = Drops.list[-1]
	await go(q.to.x, q.to.z, 0.6, 5.0)
	await secs(0.6)
	await look("full")
