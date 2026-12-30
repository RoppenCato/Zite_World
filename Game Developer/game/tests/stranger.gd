extends Bot
## The town as a stranger meets it: by keys and mouse alone, a picture of each thing he sees. Nothing is judged here but by eye.    sh tools/play.sh stranger C:/folder [only=millbrook,tibby,bags,others,bookish  or  aurenhal,elixir,scroll,piece  or  checks,same,falls  or  emrys,wyverns,stair,dawn (a magician of 30 and her dragon)  or  home,sells,makers (a warrior of 12 with full bags)  or  reward,hems (a magician of 12 in Millbrook), gifts,inked,bottle,threadgold,way (of 22 in Aurenhal)]    Owner: Vera.

func play() -> void:
	Ui.close()
	Save.began = true
	seed(3)
	for n in str(Main.args.get("only", "millbrook")).split(",", false): await call("_" + n)

var _i := 0
func see(n: String) -> void:
	_i += 1
	for i in 3: await get_tree().process_frame      # also without a screen the boards are laid before the next press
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

# ---------------------------------------------------------------- the little dragon

func _thirty() -> void:
	_new("magician", 30)
	Combat.hero.hp = Combat.hero.hp_max
	Combat.hero.power = Combat.hero.power_max
	for q: String in Quests.table(): if not q in ["gs_sparks", "gs_made", "gs_dawn"]: Quests.done[q] = 1
	Quests._stale = true
	Folk.to("saffra")

## What she has to go by when no board is open: the line under the small map.
func track(n: String) -> void:
	Ui.close()
	await secs(0.6)
	await see(n)
	for q: Dictionary in Ui.it.find_children("*", "", true, false).filter(func(c: Node) -> bool: return c is UiTrack)[0]._rows: say("   follows: %s | ready %s %s | %s" % [q.name, q.ready, q.leads, q.tasks.map(UiTrack._words)])

## The log and the map she opens out of it.
func ask_map(n: String) -> void:
	tap(KEY_L)
	await secs(0.5)
	await look(n + "_log")
	await press_on("Show on the map")
	await secs(0.8)
	await look(n + "_map")
	Ui.close()

func felled_(mob: String, n: int) -> void:
	for i in n:
		var u := Unit.new()
		u.id = mob
		u.name = mob
		u.level = 27
		var a: Dictionary = Quests.homes([mob])[0]
		u.at = Vector3(a.x, 0, a.z)
		Bus.it.felled.emit(u, Combat.hero)

func _emrys() -> void:
	await _thirty()
	await stand_before("emrys", 14.0)
	await see("emrys_far")
	await speak("emrys")
	await look("first_word")
	await press_on("I will do it")
	await secs(0.6)
	await look("after_yes")
	await track("goes_out")
	await ask_map("sparks")
	var a := Zones.one("whispering_waste")
	await tp(a.x - 30.0, a.z - 20.0, a.x, a.z)
	await secs(3.0)
	await see("waste")
	tap(KEY_TAB)
	await secs(0.3)
	say("fight: %s" % await fight(25.0))
	await see("one_felled")
	say("standing: %s" % str(Quests.entry("gs_sparks")))
	felled_("sand_spirit", 12)
	await secs(0.5)
	await track("all_felled")
	await speak("emrys")
	await look("comes_back")
	await press_on("Thank you")
	await secs(0.6)
	await look("after_thanks")

func _wyverns() -> void:
	await _thirty()
	Quests.done["gs_sparks"] = 1
	Quests._stale = true
	await stand_before("emrys", 5.0)
	await speak("emrys")
	await look("second")
	await press_on("I will do it")
	await secs(0.6)
	await track("goes_out")
	await ask_map("made")
	Sheet.give(Items.make("junk_sand_1"), 6)
	Sheet.give(Items.make("junk_insect_3"), 3)
	await secs(0.5)
	await track("only_scales")
	await ask_map("scales")
	tap(KEY_B)
	await secs(0.4)
	await over(bagged("junk_sand_1"), "sand_card")
	words()
	Ui.close()
	Ui.open("beasts", {"item": "junk_undead_1"})
	await secs(1.0)
	await look("who_has_scales")
	Ui.close()
	Sheet.give(Items.make("junk_undead_1"), 6)
	await secs(0.5)
	await track("has_all")
	await speak("emrys")
	await look("gives")
	await press_on("Thank you")
	await secs(0.6)
	await look("after_thanks")

## The third step: from Emrys to the foot, up, and what she sees before each crystal.
func _stair() -> void:
	await _thirty()
	Quests.done["gs_sparks"] = 1
	Quests.done["gs_made"] = 1
	Quests._stale = true
	await stand_before("emrys", 5.0)
	await speak("emrys")
	await look("third")
	await press_on("I will do it")
	await secs(0.6)
	await track("goes_out")
	await ask_map("stair")
	var h := hero().at
	await tp(h.x + 14.0, h.z - 20.0, 828, -384)
	await secs(3.0)
	await see("from_the_town")
	await tp(870, -200, 828, -384)
	await secs(4.0)
	await see("from_the_road")
	await tp(846, -326, 843, -339)
	await secs(4.0)
	await see("foot")
	for q: Array in [["rest_2", 861.1, -383.9, 866, -400], ["rest_4", 846, -384.3, 830, -384]]:
		await tp(q[1], q[2], q[3], q[4])
		await secs(3.0)
		await see(q[0])
	await tp(818.4, -381.4, 830, -384)
	await secs(4.0)
	await see("top")
	await secs(6.0)
	await track("stands_there")
	tap(KEY_TAB)
	await secs(0.4)
	await see("tab")
	say("aims at %s" % (Combat.target.name if Combat.target else "nobody"))
	for q: Array in [["fire", "m_wand"], ["fire", "m_frostbolt"], ["frost", "m_fireball"], ["thunder", "m_chain_lightning"], ["fire", "m_fireball"], ["frost", "m_blizzard"], ["frost", "m_frostbolt"]]:
		var u: Unit = DawnScene._hits.get(q[0])
		if u == null:
			say("%s cannot be struck any more" % q[0])
			continue
		var t: Vector3 = DawnScene._at[q[0]]
		var way: Vector3 = ((DawnScene._at.great - t) * Vector3(1, 0, 1)).normalized() * 7.0
		hero().place(Vector3(t.x + way.x, World.floor_at(t.x + way.x, t.z + way.z, t.y + 1.5), t.z + way.z))
		look_at_(t.x, t.z)
		Combat.hero.power = Combat.hero.power_max
		Combat.aim_at(u)
		await secs(1.0)
		if q[1] == "m_fireball" and q[0] == "fire" or q[1] == "m_frostbolt" and q[0] == "fire": await see("before_%s" % q[0])
		say("%s at %s: %s" % [q[1], q[0], Combat.use(q[1], u.at if q[1] == "m_blizzard" else null)])
		if q[1] == "m_wand": Combat.attack(true)
		await secs(2.7)
		await see("%s_at_%s" % [q[1], q[0]])
		await secs(1.5)
		Combat.attack(false)
		say("   lit: %s" % str(DawnScene.SMALL.keys().filter(DawnScene.shines)))
	await track("lit_all")
	say("   waits: %.1f, phase '%s'" % [DawnScene._still, DawnScene.phase])
	await secs(2.0)
	await see("two_seconds_later")
	await secs(4.0)
	await see("it_begins")

## The scene, the name, and what she has then.
func _dawn() -> void:
	await _thirty()
	Quests.done["gs_sparks"] = 1
	Quests.done["gs_made"] = 1
	Quests._stale = true
	DawnScene.ready()
	await tp(818.4, -381.4, 830, -384)
	say("it opens: %s" % await until(func() -> bool: return DawnScene.phase == "opens", 25.0))
	var n := 0
	while Ui.panel != "pet_name" and n < 20:
		await secs(3.0)
		await see("scene")
		n += 1
	await look("name")
	await press_on("That is its name")
	await secs(1.0)
	await track("has_it")
	await secs(6.0)
	await see("beside_her")
	say("the spell lies on a bar: %s" % ("m_dragon" in Sheet.bar))
	tap(KEY_P)
	await secs(0.6)
	await look("book")
	Ui.close()
	await speak("emrys")
	await look("emrys_sees")
	await press_on("Thank you")
	await secs(0.6)
	await look("after_all")

# ---------------------------------------------------------------- home with full bags

## A warrior of twelve after an evening in the woods: twenty materials, what fell for him and for others, a few bottles. Not a place is free.
func _laden() -> void:
	_new("warrior", 12)
	for q: String in Quests.table(): Quests.done[q] = 1
	Quests._stale = true
	Sheet.coins = 180
	for g: Array in [["potion_health_2", 4], ["food_2", 3], ["elixir_firefly", 1], ["scroll_might_sure_1", 1], ["junk_beast_2", 11], ["junk_beast_3", 7], ["junk_beast_4", 3], ["junk_goblin_1", 5], ["junk_goblin_2", 9], ["junk_fae_1", 6], ["junk_fae_2", 4], ["junk_spider_1", 13], ["junk_spider_2", 5], ["junk_plant_1", 4], ["junk_plant_2", 2], ["junk_insect_1", 3], ["junk_insect_2", 2], ["junk_slime_1", 8], ["junk_slime_2", 2]]: Sheet.give(Items.make(g[0]), g[1])
	for q: Dictionary in Drops.some("uncommon", 6) + Drops.some("rare", 1): Sheet.give(q)
	for q: Dictionary in Drops.some("common", 60): if Sheet.bag_free() > 0: Sheet.give(q)
	var L := []      # as it fell, not in a row
	for p: Dictionary in Sheet.bag: L.append(p)
	L.shuffle()
	for i in L.size(): Sheet.bag[i] = L[i]
	Folk.to("lanternroot")
	var w := Stones.spot("lanternroot")
	await tp(w.x + 5.0, w.z + 5.0, Folk.people.tamsin.at.x, Folk.people.tamsin.at.z)
	await secs(9.0)

## All that lies in his bags, each with what the card says of it.
func _says(n: String) -> void:
	for i in Sheet.bag.size():
		var it := UiBagTools.item(i)
		if it.is_empty(): continue
		say("   %s: %s x%d, %s %s, sells for %d%s%s" % [n, it.name, int(Sheet.bag[i].n), it.get("rarity", ""), it.get("kind", it.get("slot", "")), int(it.get("worth", 0)) * int(Sheet.bag[i].n), ", not for him" if UiBagTools.why_not(it) else "", ", BETTER" if UiBagTools.better(it) else ""])

func _home() -> void:
	await _laden()
	await look("square")
	tap(KEY_B)
	await secs(0.5)
	await look("bag")
	_says("bag")
	for id: String in ["junk_spider_1", "junk_plant_1", "junk_goblin_2", "junk_beast_2"]:
		await over(bagged(id), "card_" + id)
		words()
		say("   wanted by %s for %s" % [Craft.users(id), Craft.made_of(id).slice(0, 5)])
	for i in Sheet.bag.size():
		if UiBagTools.better(UiBagTools.item(i)):
			await over(i, "better")
			words()
			break
	click(place_of(bagged("junk_spider_1")), MOUSE_BUTTON_RIGHT)
	await secs(0.4)
	await see("right_click_on_silk")
	await press_on("Sort")
	await secs(0.5)
	await look("sorted")

## The first stall he comes to.
func _sells() -> void:
	await _laden()
	Sheet.sort_bag()
	await speak("tamsin")
	await look("tamsin")
	if not "shop" in Ui.shown: await press_words("Show me what you have")
	await secs(0.4)
	await look("stall")
	var had := Sheet.coins
	var full := Sheet.bag.size() - Sheet.bag_free()
	var seen := {}
	for i in Sheet.bag.size():      # one of each sign, with what its card says
		var it := UiBagTools.item(i)
		if it.is_empty(): continue
		var k := "%s%s%s" % [UiBagTools.cell(i).get("sign", ""), "_arrow" if UiBagTools.better(it) else "", "_" + str(it.kind) if it.get("slot", "") == "" else "_gear"]
		if seen.has(k): continue
		seen[k] = true
		await over(i, "sign_" + k)
		words()
	await press_on("Sell ")
	await secs(0.4)
	await look("after_the_button")
	say("one press: %d coins, %d of %d things are gone, %d places are free" % [Sheet.coins - had, Trade.back.size(), full, Sheet.bag_free()])
	for i in Sheet.bag.size(): if UiBagTools.item(i): say("   kept: %s x%d, %s, '%s'%s" % [UiBagTools.item(i).name, int(Sheet.bag[i].n), UiBagTools.item(i).get("rarity", ""), UiBagTools.cell(i).sign, ", better" if UiBagTools.better(UiBagTools.item(i)) else ""])
	await press_on("Sold by you")
	await secs(0.4)
	await look("back")
	Ui.close()
	await secs(0.3)
	var w := Stones.spot("lanternroot")
	await speak("tamsin")
	if not "shop" in Ui.shown: await press_words("Show me what you have")
	var sold := Trade.back.size()
	say("still in the town: %d lie there" % sold)
	Ui.close()
	await speak("bettany")      # robes are nothing for a warrior: she buys all the same
	await look("bettany_for_him")
	await press_words("I have something to sell")
	await secs(0.4)
	await look("bettany_buys")
	want("shop" in Ui.shown and Trade.back.size() == sold and sold > 0 and Trade.now.sells.is_empty(), "she buys, and what he sold to Tamsin lies there too (%d)" % Trade.back.size())
	Ui.close()
	await tp(w.x + 260.0, w.z, w.x, w.z)
	await secs(1.0)
	say("out of it (%s): %d lie there" % [Zones.hub_at(hero().at.x, hero().at.z).get("id", "no town"), Trade.back.size()])
	for p: Variant in Folk.people.values(): if "sell" in p.row.does and Zones.hub_at(p.at.x, p.at.z).get("id", "") != p.row.hub: say("!! %s sells outside of %s" % [p.id, p.row.hub])

## The three who make things: what could he have had of what he brought?
func _makers() -> void:
	await _laden()
	Sheet.coins = 2000
	for who: String in ["gareth", "bettany", "sylvie"]:
		await speak(who)
		await look(who)
		if _said("Can you make me something?"): await press_words("Can you make me something?")      # who makes nothing for a warrior does not say it
		await secs(0.5)
		await look(who + "_board")
		var P := Ui.get_panel("craft")
		if "craft" in Ui.shown: for q: Dictionary in P._list: if int(q.item.get("tier", 0)) <= 3: say("   %s, level %d: %s | %d coins | %s" % [q.item.name, int(q.item.level), q.needs, q.coins, q.why if q.why else "CAN"])
		Ui.close()
	for i in Sheet.bag.size(): if UiBagTools.item(i).get("id", "") == "junk_spider_1": Sheet.bag[i] = {}
	await speak("bettany")
	await press_words("Can you make me something?")
	await secs(0.4)
	await look("without_silk")

# ---------------------------------------------------------------- a magician of twelve in Millbrook, of twenty-two in Aurenhal

func _fill(L: Array, green: int, white: int) -> void:
	for g: Array in L: Sheet.give(Items.make(g[0]), g[1])
	for q: Dictionary in Drops.some("uncommon", green) + Drops.some("rare", 1): Sheet.give(q)
	for q: Dictionary in Drops.some("common", 60): if white > 0 and Sheet.bag_free() > 0:
		Sheet.give(q)
		white -= 1
	var o := []      # as it fell, not in a row
	for p: Dictionary in Sheet.bag: o.append(p)
	o.shuffle()
	for i in o.size(): Sheet.bag[i] = o[i]

## Home to the valley with full bags, the walking hill felled and nobody told yet.
func _twelve() -> void:
	_new("magician", 12)
	for q: String in Quests.table(): if int(Quests.table()[q].level) < 12 and q != "sb_bristle": Quests.done[q] = 1
	Quests._stale = true
	Quests.take("sb_bristle")
	felled_("old_bristleback", 1)
	Sheet.coins = 190
	_fill([["potion_health_2", 3], ["potion_mana_2", 5], ["food_2", 3], ["junk_beast_2", 6], ["junk_beast_3", 4], ["junk_beast_1", 3], ["junk_goblin_1", 5], ["junk_goblin_2", 4], ["junk_fae_1", 2], ["junk_fae_2", 3], ["junk_spider_1", 7], ["junk_spider_2", 2], ["junk_insect_1", 3], ["junk_insect_2", 4], ["junk_slime_1", 8]], 5, 12)
	var w := Stones.spot("millbrook")
	Folk.to("millbrook")
	await tp(w.x + 6.0, w.z + 6.0, Folk.people.hettie.at.x, Folk.people.hettie.at.z)
	await secs(9.0)

## What Hettie gives: three things or two to pick from, and which of them is better is to be seen.
func _reward() -> void:
	await _twelve()
	await track("comes_home")
	await stand_before("hettie", 9.0)
	await see("hettie_far")
	await speak("hettie")
	await look("hettie")
	var L := Ui.get_panel("quest").find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.has_meta("pick"))
	for b: Button in L:
		mouse(b.get_global_rect().get_center())
		await secs(0.4)
		await look("one_of_them")
	mouse(Vector2(40, 400))
	if L: click((L[0] as Button).get_global_rect().get_center())
	await secs(0.4)
	await look("picked")
	await press_on("Thank you")
	await secs(1.0)
	await look("thanked")
	await secs(2.0)
	Ui.close()
	await see("after")
	tap(KEY_B)
	await secs(0.5)
	await see("bag")
	for i in Sheet.bag.size(): if UiBagTools.better(UiBagTools.item(i)):
		await over(i, "better_%s" % UiBagTools.item(i).slot)
		words()

## The Regent's gift: which of the two is better is to be seen.
func _gifts() -> void:
	await _twenty_two()
	for q: String in ["cr_zite", "cr_regent"]: Quests.done.erase(q)
	Quests.done["cr_zite"] = 1
	Quests._stale = true
	Quests.take("cr_regent")
	await speak("aurelie")
	await _picks("aurelie")
	Quests.log.clear()

func _picks(who: String) -> void:
	await secs(1.0)
	mouse(Vector2(40, 400))
	await look(who + "_gives")
	for b: Button in Ui.get_panel("quest").find_children("*", "Button", true, false): if b.has_meta("pick"):
		mouse(b.get_global_rect().get_center())
		await secs(0.4)
		await look(who + "_one")

## One stall: what the signs say of what she has, one press, and what she keeps.
func _stall_of(who: String) -> void:
	Sheet.sort_bag()
	await speak(who)
	await look(who)
	if not "shop" in Ui.shown: await press_words("Show me what you have")
	await secs(0.4)
	await look(who + "_stall")
	var seen := {}
	for i in Sheet.bag.size():
		var it := UiBagTools.item(i)
		if it.is_empty(): continue
		var k := "%s%s%s" % [UiBagTools.cell(i).get("sign", ""), "_arrow" if UiBagTools.better(it) else "", "_" + str(it.kind) if it.get("slot", "") == "" else "_gear"]
		if seen.has(k): continue
		seen[k] = true
		await over(i, "sign_" + k)
		words()
	var had := Sheet.coins
	await press_on("Sell ")
	await secs(0.4)
	await look("one_press")
	say("one press: %d coins" % (Sheet.coins - had))
	_says("kept")
	Ui.close()
	await secs(0.3)

## A robe made: from the menu to wearing it, and the Book out of what is lacking.
func _robe_by(who: String, slot: String) -> void:
	await speak(who)
	if _said("Can you make me something?"): await press_words("Can you make me something?")
	await secs(0.5)
	await look(who + "_board")
	var P := Ui.get_panel("craft")
	for q: Dictionary in P._list: if absi(int(q.item.level) - Sheet.level) <= 6: say("   %s, level %d: %s | %d coins | %s" % [q.item.name, int(q.item.level), q.needs, q.coins, q.why if q.why else "CAN"])
	var robe := {}
	for q: Dictionary in P._list: if q.item.slot == slot and int(q.item.level) <= Sheet.level: robe = q
	for n in 12: if _said(robe.item.name) == null: await press_on("<" if int(robe.item.tier) < P._tier else ">")
	await press_words(robe.item.name)
	for i in Sheet.bag.size(): if UiBagTools.item(i).get("id", "") == robe.needs[-1].id: Sheet.bag[i] = {}
	Ui.fresh("craft")
	mouse(Vector2(40, 400))
	await secs(0.3)
	await look("robe_lacking")
	var needs: Array = P._right.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.has_meta("words"))
	mouse((needs[-1] as Button).get_global_rect().get_center())
	await secs(0.3)
	await look("what_is_lacking")
	click((needs[-1] as Button).get_global_rect().get_center())
	await secs(1.2)
	await look("book")
	tap(KEY_ESCAPE)
	await secs(0.5)
	await look("back_from_the_book")
	for n: Dictionary in robe.needs: Sheet.give(Items.make(n.id), int(n.n))
	Ui.fresh("craft")
	await secs(0.4)
	await look("robe_can")
	await press_on("Make")
	await secs(1.0)
	await see("needle_goes")
	await secs(2.5)
	await look("robe_made")
	if find_words(get_tree().root, "Wear it"): await press_on("Wear it")
	await secs(0.6)
	await see("worn")
	Ui.close()
	await secs(0.4)
	tap(KEY_C)
	await secs(0.6)
	await look("character")
	Ui.close()

func _hems() -> void:
	await _twelve()
	Quests.finish("sb_bristle", 0)
	Ui.close()
	await _stall_of("tibby")
	await _robe_by("tibby", "chest")

func _twenty_two() -> void:
	_new("magician", 22)
	Sheet.outfit(20, "common", false)
	for q: String in Quests.table(): if int(Quests.table()[q].level) < 21: Quests.done[q] = 1
	Quests._stale = true
	Sheet.coins = 1500
	_fill([["potion_health_3", 4], ["potion_mana_3", 6], ["food_3", 4], ["junk_harpy_1", 5], ["junk_kobold_1", 3], ["junk_kobold_2", 4], ["junk_troll_1", 2], ["junk_troll_2", 5], ["junk_dragon_1", 3], ["junk_beast_3", 6], ["junk_plant_2", 4], ["junk_stone_1", 3]], 6, 10)
	var w := Stones.spot("aurenhal")
	Folk.to("aurenhal")
	await tp(w.x + 6.0, w.z + 6.0, w.x - 20.0, w.z - 20.0)
	await secs(9.0)

## The scribe: she buys one, lays it on her staff.
func _inked() -> void:
	await _twenty_two()
	await look("arrives")
	await speak("thaddeus")
	await look("thaddeus")
	await press_words("Show me what you have")
	await look("stall")
	var S := Ui.get_panel("shop")
	var id := str(S.what.sells[0].item.id)
	var b := _said(Items.make(id).name)
	say("she takes the first that lies there: %s" % Items.make(id).name)
	mouse(b.get_global_rect().get_center())
	await secs(0.3)
	await look("scroll_card")
	var spot := b.get_global_rect().get_center()
	var had := Sheet.coins
	for gap: float in [0.0, 0.05, 0.1, 0.4]:      # pressed again on the same place, sooner or later
		await secs(gap)
		for n in 3: await get_tree().process_frame      # the test's clock runs without the glass being laid: in the game each step is a picture
		click(spot)
	await secs(0.2)
	want(Sheet.count(id) == 4 and had - Sheet.coins == 4 * Items.price(Items.make(id)), "pressed four times on one place she has four of the same scroll (%d, %d coins)" % [Sheet.count(id), had - Sheet.coins])
	for n in 3: await get_tree().process_frame
	await look("bought")
	Ui.close()
	await secs(0.3)
	tap(KEY_B)
	await secs(0.4)
	await over(bagged(id), "in_her_bag")
	words()
	click(place_of(bagged(id)), MOUSE_BUTTON_RIGHT)
	await secs(0.4)
	await look("in_hand")
	if not "character" in Ui.shown: tap(KEY_C)      # the scroll opens it by itself
	await secs(0.5)
	var at: Vector2 = Ui.get_panel("character")._cells[1].glass_rect(0).get_center()
	mouse(at)
	await secs(0.3)
	await look("over_the_staff")
	click(at)
	await secs(1.0)
	await look("told")
	await secs(2.0)
	mouse(at + Vector2(1, 0))
	await secs(0.3)
	await look("staff_after")

## The apothecary: which bottle is hers, bought, drunk, and what tells her that it works.
func _bottle() -> void:
	await _twenty_two()
	await speak("mirabel")
	if not "shop" in Ui.shown: await press_words("Show me what you have")
	await look("mirabel_stall")
	var S := Ui.get_panel("shop")
	for t: String in ["Lesser Elixir of Might", "Lesser Elixir of Fortune", "Elixir of Might"]:
		var b := _said(t)
		if b == null:
			say("(no %s)" % t)
			continue
		S._scroll.ensure_control_visible(b)
		await secs(0.2)
		mouse(b.get_global_rect().get_center())
		await secs(0.3)
		await look("card_" + t.replace(" ", "_"))
	S._scroll.ensure_control_visible(_said("Lesser Elixir of Might"))
	await secs(0.2)
	await press_words("Lesser Elixir of Might")
	await look("bottle_bought")
	Ui.close()
	await secs(0.3)
	say_worn()
	tap(KEY_B)
	await secs(0.4)
	click(place_of(bagged("elixir_might_1")), MOUSE_BUTTON_RIGHT)
	await secs(0.8)
	await look("drunk")
	say_worn()
	Ui.close()
	await secs(0.5)
	await see("drunk_no_board")

func _threadgold() -> void:
	await _twenty_two()
	await _stall_of("cosmo")
	await _robe_by("cosmo", "chest")

## What tells her at twenty-two that there is an Emrys, where he is, and how far.
func _way() -> void:
	await _twenty_two()
	await speak("cassimir")
	await look("cassimir")
	if _said("Teach me something"): await press_words("Teach me something")
	await secs(0.4)
	await look("cassimir_more")
	Ui.close()
	tap(KEY_P)
	await secs(0.6)
	await look("spells")
	var P := Ui.get_panel("book")
	for t: String in ["Fire", "Frost", "Thunder", "Arcane"]:
		for b: Button in P.find_children("*", "Button", true, false): if b.text.strip_edges() == t: click(b.get_global_rect().get_center())
		await secs(0.4)
		await see("spells_" + t)
		for c: Control in P.find_children("*", "Control", true, false): if "id" in c and str(c.get("id")) == "m_dragon":
			P._scroll.ensure_control_visible(c)
			await secs(0.3)
			mouse(c.get_global_rect().get_center())
			await secs(0.4)
			await look("the_dragon")
			break
	Ui.close()
	tap(KEY_M)
	await secs(0.8)
	await look("map")
	var L := Quests.marks().filter(func(m: Dictionary) -> bool: return m.kind == "!")
	for m: Dictionary in L: say("   mark: %s" % m)
	Ui.close()
	Folk.to("saffra")
	await stand_before("emrys", 12.0)
	await secs(3.0)
	await see("emrys_at_22")
	await speak("emrys")
	await look("emrys_says")
