extends Bot
## Bags, pegs, scrolls, the craft board, elixirs, the small map in the towns: pictures of each and what must hold.    sh tools/play.sh packs C:/folder [only=bags,scrolls,craft,elixirs,town,dragon]    Owner: Glenn.

func play() -> void:
	if DisplayServer.get_name() == "headless":      # what must hold is tried all the same, only without pictures
		out = ""
		get_window().size = Vector2i(int(OS.get_environment("W")) if OS.get_environment("W") else 1600, int(OS.get_environment("H")) if OS.get_environment("H") else 900)
		Ui.it.fit()
	var only: PackedStringArray = Main.args.get("only", "bags").split(",", false)
	Ui.close()
	Camps.on = false
	Save.began = true
	for n in only: await call("_" + n)

func _bags() -> void:
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(40)
	Sheet.outfit(40, "rare")
	for hung: Array in [["bag_1"], ["bag_2", "bag_3", "bag_4", "bag_5"], ["bag_zithrael", "bag_6", "bag_6", "bag_6"], ["bag_zithrael", "bag_zithrael", "bag_zithrael", "bag_zithrael"]]:
		for k in 4: if Sheet.bags[k]:
			for i in Sheet.bag.size(): Sheet.bag[i] = {}
			want(Sheet.unhang(k) == "", "an empty bag comes off its peg")
		for i in Sheet.bag.size(): Sheet.bag[i] = {}
		for id: String in hung:
			Sheet.give(Items.make(id))
			UiBagTools.hang(0)
		var sizes: Array = Sheet.windows().slice(1).map(func(q: Dictionary) -> int: return q.n)
		for i in Sheet.bag.size(): if i % 3: Sheet.bag[i] = {"item": Items.make(["warrior_head_05", "potion_health_3", "sword_06", "food_2"][i % 4], ["common", "uncommon", "rare", "epic"][i % 4]), "n": 1}
		Ui.open("character")
		Ui.open("bag")
		await secs(0.4)
		var B := Ui.get_panel("bag")
		want(B._wins.size() == hung.size(), "a window for each hung bag (%d)" % hung.size())
		var all: Array = B._wins.map(func(w: Control) -> Rect2: return w.get_global_rect()) + [B.get_global_rect(), Ui.get_panel("character").get_global_rect()]
		var over := 0
		for a in all.size():
			if not Rect2(Vector2.ZERO, Ui.size()).encloses(all[a]): over += 1
			for b in a: if (all[a] as Rect2).intersects(all[b]): over += 1
		want(over == 0, "%s: all of them whole on the glass, none over another (cells of %d)" % [sizes, B._wins[0].get_child(0).px])
		if over: say("   %s" % [all])
		await pic("bags_%d" % sizes.reduce(func(a: int, b: int) -> int: return a + b, 0))
	Ui.close()

func _at(c: UiCells, i: int) -> Vector2: return c.glass_rect(i).get_center()

func _scrolls() -> void:
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(40)
	Sheet.outfit(40, "rare", false)
	Sheet.gear.weapon.scrolls = {"left": 1, "took": ["might_bold_6", "might_bold_6", "fortune_sure_6"], "lost": 1}
	Sheet.gear.weapon = Items.whole(Items.thin(Sheet.gear.weapon))
	for i in Sheet.bag.size(): Sheet.bag[i] = {}
	for id: String in ["scroll_might_sure_6", "scroll_heart_bold_6", "scroll_vigour_mad_6", "scroll_stone_sure_6", "scroll_wind_bold_6", "scroll_fortune_mad_6", "scroll_clean"]: Sheet.give(Items.make(id), 5)
	for id: String in ["warrior_hands_08", "warrior_head_07", "sword_07", "magician_chest_08", "potion_health_3", "shield_08", "bag_3"]: Sheet.give(Items.make(id, "rare" if not id.begins_with("potion") and not id.begins_with("bag") else "common"))
	Ui.open("character")
	Ui.open("bag")
	await secs(0.5)
	var B: UiCells = Ui.get_panel("bag")._cells
	var C: UiCells = Ui.get_panel("character")._cells[1]
	mouse(_at(C, 0))
	await secs(0.2)
	want(Ui.it.tip.visible, "the sword's card is open")
	await pic("scroll_card")
	mouse(_at(B, 1))
	await secs(0.2)
	await pic("scroll_own_card")
	Ui.shut("character")
	UiBagTools.act(1)      # for armour
	await secs(0.2)
	want("character" in Ui.shown and "bag" in Ui.shown and UiScrolls.place == 1, "with a scroll on the pointer what he wears lies open beside the bags")
	C = Ui.get_panel("character")._cells[1]
	mouse(_at(B, 7) + Vector2(4, 0))
	await secs(0.2)
	var shining := range(Sheet.bag.size()).filter(func(i: int) -> bool: return UiBagTools.cell(i).get("shine", false)).map(func(i: int) -> String: return UiBagTools.item(i).id)
	want(shining.has("warrior_hands_08") and shining.has("shield_08") and not shining.has("sword_07") and not shining.has("potion_health_3"), "a scroll for armour lets armour shine (%s)" % [shining])
	Ui.it.tip.away()
	await pic("scroll_carried")
	UiScrolls.away()
	for q: Array in [["scroll_might_sure_6", "took"], ["scroll_fortune_mad_6", "lost"]]:
		var i := -1
		for k in Sheet.bag.size(): if UiBagTools.item(k).get("id", "") == q[0]: i = k
		Sheet.gear.weapon = Items.make("sword_08", "rare")
		var said := false
		for t in 5:      # until it goes as it should for the picture
			if (Items.scrolls(Sheet.gear.weapon).took.size() if q[1] == "took" else int(Items.scrolls(Sheet.gear.weapon).lost)) > 0: break
			UiScrolls.lay(i, {"gear": "weapon"}, C.glass_rect(0))
			await secs(0.45)
			if t == 0: await pic("scroll_read_" + q[1])
			await secs(0.6)
			said = true
			if (Items.scrolls(Sheet.gear.weapon).took.size() if q[1] == "took" else int(Items.scrolls(Sheet.gear.weapon).lost)) > 0: await pic("scroll_" + q[1])
			await secs(1.6)
		want(said, "the moment when it %s" % q[1])
	Ui.close()

## The smith, the tailor, the scribe: what they show him, what he lacks, and one piece made.
func _craft() -> void:
	for q: Array in [["warrior", "smith", "Edda", 22], ["magician", "tailor", "Tilly Thimble", 34], ["magician", "scribe", "Old Quill", 60], ["warrior", "tailor", "Tilly Thimble", 5]]:
		Sheet.make("Robin", q[0], {})
		Sheet.set_level(q[3])
		if q[3] > 5: Sheet.outfit(q[3], "uncommon", q[1] != "smith")
		for i in Sheet.bag.size(): Sheet.bag[i] = {}
		Sheet.coins = 50000
		var L := Craft.list(q[1], q[0])
		if not want(not L.is_empty(), "the %s has something for a %s (%d)" % [q[1], q[0], L.size()]): continue
		Ui.open("craft", {"who": q[1], "npc": q[2]})
		await secs(0.5)
		var P := Ui.get_panel("craft")
		var at_level := Craft.at_level(P._id)
		want(at_level <= maxi(q[3], 5) and at_level > q[3] - 5 or P._bags, "%s at %d: his own level's first (%d)" % [q[1], q[3], at_level])
		_whole_board(P)
		var rows: Array = _rows_of(P._left)
		var tall := P.get_global_rect()
		want(rows.size() == L.filter(func(z: Dictionary) -> bool: return UiBagTools.is_bag(z.item) == P._bags and (P._bags or int(z.item.tier) == P._tier)).size(), "every one of them has its row (%d)" % rows.size())
		await pic("craft_%s_%s" % [q[1], q[0]])
		# he has half of what it needs, then all of it
		var one: Dictionary = P._one()
		want(one.why != "" and _go_of(P).disabled, "without the makings he cannot press Make (%s)" % one.why)
		for w: Dictionary in one.needs: Sheet.give(Items.make(w.id), ceili(int(w.n) / 2.0) if w != one.needs[0] else int(w.n))
		await secs(0.2)
		await pic("craft_%s_%s_half" % [q[1], q[0]])
		for w: Dictionary in one.needs: Sheet.give(Items.make(w.id), int(w.n))
		await secs(0.2)
		want(P._one().why == "" and not _go_of(P).disabled, "with them he can")
		var made := []
		var hear := func(i: Dictionary) -> void: made.append(i.id)
		Bus.it.crafted.connect(hear)
		var had := Sheet.coins
		click(_go_of(P).get_global_rect().get_center())
		for i in 16: Ui.step(0.05)
		want(made.is_empty() and Sheet.coins == had, "while they are at it nothing is paid yet")
		await pic("craft_%s_%s_work" % [q[1], q[0]])
		for i in 14: Ui.step(0.05)
		await pic("craft_%s_%s_made" % [q[1], q[0]])
		Bus.it.crafted.disconnect(hear)
		want(made == [one.id] and Sheet.count(one.id) == 1 and Sheet.coins == had - int(one.coins), "%s is made and lies in his bag, %d coins paid" % [one.item.name, int(one.coins)])
		for i in 4:
			Ui.step(0.02)
			await get_tree().process_frame
		var on := _go_of(P)
		if want(on.text in ["Wear it", "Hang it on"], "the button says that it is done (%s)" % on.text):
			click(on.get_global_rect().get_center())
			await secs(0.2)
			var his: Array = Sheet.gear.values() + Sheet.bags
			want(Sheet.count(one.id) == 0 and his.any(func(z: Variant) -> bool: return z is Dictionary and z.get("id", "") == one.id), "a press and he has it on")
			want(_go_of(P).text == "Make", "and the button makes again")
		if P._tiers.size() > 1 and not P._bags:
			var t: int = P._tier
			var slot: String = P._one().item.slot
			await press_on(">" if P._tiers.find(t) < P._tiers.size() - 1 else "<")
			await secs(0.2)
			want(P._tier != t and P._one().item.slot == slot, "the arrow goes to another level and stays at the same place of him (%s)" % P._one().item.name)
			_whole_board(P)
			want(P.get_global_rect() == tall, "and the board stays as it stood (%s, %s)" % [tall, P.get_global_rect()])
		if L.any(func(z: Dictionary) -> bool: return UiBagTools.is_bag(z.item)) and P._tiers and not P._bags:
			await press_on("Bags")
			await secs(0.2)
			want(P._bags and UiBagTools.is_bag(P._one().item), "the tailor's bags have a page of their own")
			_whole_board(P)
			await pic("craft_%s_%s_bags" % [q[1], q[0]])
		if q[1] == "smith":      # over a row its card, with the difference to what he wears
			mouse(rows_at(P, 4))
			await secs(0.4)
			await pic("craft_card")
			mouse(Vector2(20, 400))
		if Ui.it.boards.has("beasts"):
			for i in Sheet.bag.size(): Sheet.bag[i] = {}
			Ui.fresh("craft")      # emptied behind its back
			for i in 4:      # and laid out before anybody presses on it: that wants real frames
				Ui.step(0.02)
				await get_tree().process_frame
			var need: Array = _rows_of(P._right)
			click(need[0].get_global_rect().get_center())
			await secs(0.4)
			want("beasts" in Ui.shown, "what he lacks opens the Book of Beasts")
			await pic("craft_%s_%s_book" % [q[1], q[0]])
			tap(KEY_ESCAPE)
			await secs(0.3)
			want("craft" in Ui.shown and P._one().id != "", "and out of it he is back at the %s's" % q[1])
		Ui.close()
		await secs(0.2)

	# a quest wants gloves of her: her board opens at them
	for q: Array in [["warrior", "sb_gloves", "smith", "bergit", "made_warrior_hands_01"], ["magician", "sb_mitts", "tailor", "tibby", "made_magician_hands_01"]]:
		Sheet.make("Robin", q[0], {})
		Sheet.set_level(12)
		Quests.log = [{"id": q[1], "counts": [0, 0, 0], "ready": false, "tracked": true, "dry": []}]
		Speech.craft(q[3])
		await secs(0.3)
		want(Ui.get_panel("craft")._id == q[4], "%s's board opens at the gloves the quest wants (%s)" % [q[3], Ui.get_panel("craft")._id])
		await pic("craft_quest_%s" % q[2])
		Quests.log = []
		Ui.close()
		await secs(0.2)

	# every one of them in the towns, as the talk opens them
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(12)
	var makers: Array = Data.table("npcs").people.filter(func(r: Dictionary) -> bool: return r.get("craft", "") != "")
	want(makers.size() >= 9, "the towns have makers (%d)" % makers.size())
	for r: Dictionary in makers:
		Speech.craft(r.id)
		await secs(0.1)
		if not ("craft" in Ui.shown and Ui.get_panel("craft").heading == r.name and Ui.get_panel("craft")._asked.who == r.craft): want(false, "%s, the %s, opens the board under his name" % [r.name, r.craft])
		Ui.close()
	# the makers who have nothing for him say so, and the board stands whole.
	for q: Array in [["magician", "smith"], ["warrior", "scribe"]]:
		Sheet.make("Robin", q[0], {})
		if Craft.list(q[1], q[0]): continue
		Ui.open("craft", {"who": q[1], "npc": "Edda"})
		await secs(0.4)
		_whole_board(Ui.get_panel("craft"))
		want(_rows_of(Ui.get_panel("craft")).is_empty(), "the %s has nothing for a %s, and says so" % q)
		await pic("craft_none_%s" % q[0])
		Ui.close()
		await secs(0.2)

func rows_at(P: Control, i: int) -> Vector2: return _rows_of(P._left)[i].get_global_rect().get_center()
func _rows_of(c: Control) -> Array: return c.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.has_meta("words") and not b.is_queued_for_deletion())
func _go_of(P: Control) -> Button: return P.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.text in ["Make", "Wear it", "Hang it on"] and not b.is_queued_for_deletion())[0]
func _whole_board(P: UiPanel) -> void:
	for i in 3: Ui.step(0.0)
	want(Rect2(Vector2.ZERO, Ui.size()).encloses(P.get_global_rect()) and not P._scroll.get_v_scroll_bar().visible, "the board stands whole and nothing rolls (%s)" % P.get_global_rect())

## The signs of a town on the small map: each readable, none on another; and they stand still while he walks.
func _town() -> void:
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(22)
	for t: String in ["millbrook", "aurenhal"]:
		Stones.known[t] = true
		Folk.travel(t)
		for i in 40:
			await secs(0.25)
			if Ui.place.hub == t and Main.it.hero.fixed == null: break
		if not want(Ui.place.hub == t, "he is in %s (%s)" % [t, Ui.where()]): continue
		await secs(1.0)
		var M: UiMini = Ui.it.hud.mini
		var h := Main.it.hero
		var stood := {}
		for turn in 6:
			h.at += Vector3(0.6, 0, 0.3)
			M.tick(0.05)
			await secs(0.2)
			var px := M.R / M._seen
			var near := UiMap.marks().filter(func(q: Dictionary) -> bool: return q.kind != "area" and Vector2(q.at.x - h.at.x, q.at.z - h.at.z).length() * px < M.R + 30.0)
			if not want(near.size() == M._off.size(), "%s: a place for every mark (%d, %d)" % [t, near.size(), M._off.size()]): break
			var least := INF
			var far := 0.0
			var jump := 0.0
			for i in near.size():
				far = maxf(far, M._off[i].length())
				if stood.has(near[i].words): jump = maxf(jump, stood[near[i].words].distance_to(M._off[i]))
				stood[near[i].words] = M._off[i]
				for j in i:
					if not (near[i].kind in UiMap.SERVES or near[j].kind in UiMap.SERVES): continue
					least = minf(least, (Vector2(near[i].at.x, near[i].at.z) * px + M._off[i]).distance_to(Vector2(near[j].at.x, near[j].at.z) * px + M._off[j]))
			if turn in [0, 5]: want(least > 15.0 and far < 30.0 and jump < 3.0, "%s: %d marks, the closest two %.1f apart, none pushed more than %.1f, a jump of %.1f while he walks" % [t, near.size(), least, far, jump])
		await pic("town_" + t)

## What the glass says of the magician's little dragon: who has it, that it grows; nothing over its birth; its crystals are no foes; the nearest task on the map.
func _dragon() -> void:
	Sheet.make("Robin", "magician", {})
	Sheet.set_level(29)
	Stones.known["saffra"] = true
	Folk.travel("saffra")
	for i in 40:
		await secs(0.25)
		if Ui.place.hub == "saffra" and Main.it.hero.fixed == null: break
	var F: UiFanfare = Ui.it.hud.fan
	var says := func(l: int) -> Array:
		F.hush()
		Sheet.set_level(l)
		F._next.clear()
		F._level(l)
		return F._next[-1].words
	var w: Array = says.call(30)
	want(w.has("Emrys Glass in Saffra has something for you") and not str(w).contains("Dawnling"), "at 30 he is told who has something for him (%s)" % [w])
	await secs(1.0)
	await pic("dragon_level_30")
	Ui.open("book")
	await secs(0.4)
	await press_on("      Arcane")
	await secs(0.3)
	await pic("dragon_book")
	Ui.close()
	Quests.log = [{"id": "gs_sparks", "counts": [0, 0, 0], "ready": false, "tracked": true, "dry": [0, 0, 0]}]
	w = says.call(31)
	want(not str(w).contains("Emrys"), "and no more once he has the quest (%s)" % [w])
	Quests.log = []
	Sheet.gain_skill("m_dragon")
	w = says.call(40)
	want(w.has("Your little dragon grows"), "at 40 it grows (%s)" % [w])
	for cls: String in ["magician", "warrior"]:      # with a board open its words keep to the middle that is left
		Sheet.make("Robin", cls, {})
		w = says.call(40)
		want(w.filter(func(q: String) -> bool: return q.begins_with("New at the trainer: ") and not q.contains(",")).size() == 1, "%s: one name at the trainer (%s)" % [cls, w])
		F._next = F._next.slice(-1)
		Ui.open("character")
		Ui.open("bag")
		await secs(1.0)
		var r := F.area()
		for n in Ui.shown:
			var p := Ui.get_panel(n)
			want(F.busy() and (p.place == "mid" or not p.get_global_rect().intersects(r)), "%s: the banner of the new level is not under %s (%s, %s)" % [cls, n, r, p.get_global_rect()])
		await pic("level_boards_%s" % cls)
		Ui.close()
		F.hush()
	Sheet.make("Robin", "magician", {})
	Sheet.set_level(40)
	Sheet.gain_skill("m_dragon")
	F.hush()
	await secs(0.5)

	# its birth: nothing over it
	var H: UiHud = Ui.it.hud
	H.hush()
	F._level(40)      # one stands there when it begins
	await secs(0.6)
	want(F.busy(), "a banner stands there")
	DawnScene.phase = "born"
	Ui.say("Learnt: Call Dawnling", "good")
	Ui.head("The Dawn Stair", "Golden Sands")
	F._level(40)
	for i in 5:
		await secs(0.1)
		if H.lines_area().size.y > 0.0 or H.place_area().size.x > 0.0 or F.busy(): want(false, "nothing is told while it is born")
	await pic("dragon_born")
	DawnScene.phase = ""
	await secs(0.3)
	want(F.busy(), "and after it the banner comes")
	var told := false
	for i in 80:      # the banner that stood there, the new one, the place, then the words
		await secs(0.25)
		told = told or H.lines_area().size.y > 0.0
	want(told, "and then the words")
	H.hush()

	# a crystal, and the post in the yard
	var h := Main.it.hero
	var f := (-View.cam.global_basis.z * Vector3(1, 0, 1)).normalized()
	var c := DawnScene.Small.new("thunder", h.at + f * 6.0)
	Combat.others.append(c)
	want(UiHud.thing(c), "a crystal of the Stair is no foe")
	Combat.aim_at(c)
	await secs(0.4)
	await pic("dragon_crystal")
	c.gone()
	Combat.aim_at(null)

	# the map opens where the nearest of it is
	Quests.log = [{"id": "gs_made", "counts": [0, 0, 0], "ready": false, "tracked": true, "dry": [0, 0, 0]}]
	Quests._stale = true
	Ui.open("map", {"quest": "gs_made"})
	await secs(0.4)
	var M: Variant = Ui.get_panel("map")._pic
	var all := UiMap.marks().filter(func(q: Dictionary) -> bool: return q.get("id", "") == "gs_made")
	var at := UiMap.uv(h.at.x, h.at.z)
	var least := INF
	for q: Dictionary in all: least = minf(least, UiMap.uv(q.at.x, q.at.z).distance_to(at))
	want(all.size() > 1 and M._aim.distance_to(at) < least + 0.03, "the map opens on the nearest of %d places (%.3f of the land away, the nearest %.3f)" % [all.size(), M._aim.distance_to(at), least])
	await pic("dragon_map")
	Ui.close()
	Quests.log = []

## Elixirs beside his other auras, and what the cards of small things say.
func _elixirs() -> void:
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(40)
	Sheet.outfit(40, "rare", false)
	for i in Sheet.bag.size(): Sheet.bag[i] = {}
	var h := Combat.hero
	for a in h.auras.duplicate(): Combat.lift(h, a.id)
	var B := ["elixir_might_2", "elixir_vigour_2", "elixir_bigly", "elixir_gillwater", "elixir_firefly", "elixir_might_3", "scroll_heart_bold_5", "scroll_clean", "scroll_wind_sure_5", "junk_slime_1"]
	for id: String in B: Sheet.give(Items.make(id), 2)
	Ui.open("bag")
	await secs(0.5)
	await _frames_()
	var C: UiCells = Ui.get_panel("bag")._cells
	var of := func(id: String) -> int:
		for i in Sheet.bag.size(): if UiBagTools.item(i).get("id", "") == id: return i
		return -1
	var hear := []
	var ear := func(w: String) -> void: hear.append(w)
	Bus.it.refused.connect(ear)
	Combat.lay(h, {"id": "short", "name": "A short one", "icon": "w_war_cry", "of": 30.0, "school": "nature"})
	for id: String in ["elixir_might_2", "elixir_bigly", "elixir_gillwater", "elixir_firefly"]:
		click(_at(C, of.call(id)), MOUSE_BUTTON_RIGHT)
		await secs(2.4)
		await _frames_()
	var on := h.auras.filter(func(a: Dictionary) -> bool: return a.has("good")).map(func(a: Dictionary) -> String: return a.good)
	want(on.size() == 4 and Sheet.count("elixir_might_2") == 1, "a right click drinks each of the four, and all four are on him (%s) %s" % [on, hear])
	click(_at(C, of.call("elixir_vigour_2")), MOUSE_BUTTON_RIGHT)
	await secs(2.4)
	on = h.auras.filter(func(a: Dictionary) -> bool: return a.has("good")).map(func(a: Dictionary) -> String: return a.good)
	want(on.size() == 4 and "elixir_vigour_2" in on and not "elixir_might_2" in on, "a second strong one takes the place of the first (%s)" % [on])
	hear.clear()
	click(_at(C, of.call("elixir_might_3")), MOUSE_BUTTON_RIGHT)
	await secs(0.2)
	want(hear == ["Needs level 50"] and Sheet.count("elixir_might_3") == 2, "one above his level is not drunk, and that is said (%s)" % [hear])
	Bus.it.refused.disconnect(ear)
	await pic("elixirs")
	var F: Control = Ui.it.hud.frames
	var S: Array = F._spots.filter(func(s: Array) -> bool: return s[0].size == Vector2(F.AURA, F.AURA))
	want(S.size() >= 5 and S[0][1].call().title == h.auras.filter(func(a: Dictionary) -> bool: return a.has("good"))[0].name, "they stand first in the row")
	mouse(F.get_global_transform() * S[0][0].get_center())
	await secs(0.3)
	await pic("elixir_card")
	for id: String in ["scroll_heart_bold_5", "scroll_clean", "scroll_wind_sure_5", "junk_slime_1", "elixir_vigour_2"]:
		var q := UiCard.item(Items.make(id))
		say("   %s: %s | %s | %s" % [q.title, q.lines[0].l, q.lines[0].get("r", ""), q.text])
	for id: String in ["scroll_heart_bold_5", "junk_slime_1"]:
		mouse(_at(C, of.call(id)))
		await secs(0.3)
		await pic("card_" + id)
	Ui.close()

func _frames_() -> void:
	for i in 4:
		await get_tree().process_frame
		Ui.step(0.0)
