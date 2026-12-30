extends Bot
## The Book of Beasts: opened by its key and by its small button, every land, every creature, felled and not, the first joy, the search, the map, from a thing to whoever drops it. Faults for a missing picture, words that run out of their place,
## a creature without a home or a line. Pictures with out=C:/folder; only=lore,open,lands,joy,ones,search,map,save a few parts. Look at W=1600 H=900 and W=3440 H=1440. Long: T=600 MOST=580.      Owner: Vera.

const SLOW := 0.12                 ## seconds a page may take to be laid, on a computer where others work too
var B: UiPanel

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	Ui.close()
	warrior(20)
	UiBeastLore.test("all", 0)
	await secs(0.6)
	B = Ui.get_panel("beasts")
	for n: String in str(Main.args.get("only", "lore,open,lands,joy,ones,search,map,save")).split(",", false):
		Ui.close()
		await secs(0.1)
		await call("_" + n)

# ---------------------------------------------------------------- what the book knows

func _lore() -> void:
	var all := UiBeastLore.all()
	want(all.size() == 74, "74 creatures stand in the book (%d)" % all.size())
	for t: String in ["mobs", "bosses"]:
		for id: String in Data.table(t):
			if id.begins_with("_") or Zones.homes(id).is_empty() and Data.table(t)[id].get("adds", false): continue
			if not id in all: want(not Zones.homes(id), "%s lives somewhere and stands in no land of the book" % id)
	for id in all:
		if UiBeastLore.homes(id).is_empty(): want(false, "%s has no home" % id)
		var l := UiBeastLore.line(id)
		if l == "" or l.length() > 112: want(false, "%s has no line, or too long a one (%d)" % [id, l.length()])
		for f: String in ["res://ui/beasts/%s.webp" % id]: if not ResourceLoader.exists(f): want(false, "%s has no picture" % id)
		var F := UiBeastFigure.frame(id)
		if F.is_empty(): want(false, "%s has no frame: the living one would jump" % id)
		elif F.cut[0] <= 0.0 or F.cut[1] <= 0.0 or F.cut[2] >= 1.0 or F.cut[3] >= 1.0: want(false, "%s is cut off by the edge of its picture %s" % [id, F.cut])
		for c: String in ["warrior", "magician"]:
			Sheet.cls = c
			var P := UiBeastLore.pieces(id)
			if P[0].is_empty() and not UiBeastLore.is_boss(id): want(false, "%s leaves nothing in particular for a %s" % [id, c])      # a boss leaves anything
			if P[0].size() + P[1].size() < 6: want(false, "%s leaves only %d pieces for a %s" % [id, P[0].size() + P[1].size(), c])
			for q: String in UiBeastLore.pieces(id)[0] + UiBeastLore.pieces(id)[1]: if not UiBeastLore.thing(q).get("cls", c) in ["", c]: want(false, "%s would show %s to a %s" % [id, q, c])
		Sheet.cls = "warrior"
		if UiBeastLore.is_boss(id) and UiBeastLore.plainest(id) in ["common", "uncommon"]: want(false, "the boss %s leaves plain pieces" % id)
	for l: Dictionary in UiBeastLore.lands(): want(ResourceLoader.exists("res://ui/beasts/land_%s.webp" % l.id), "%s has its picture" % l.name)

# ---------------------------------------------------------------- opened

func _open() -> void:
	want(not InputMap.action_get_events("beasts").is_empty(), "the book has a key")
	act("beasts")
	await secs(0.3)
	want("beasts" in Ui.shown, "its key opens it (%s)" % [Ui.shown])
	want(B.page == "land" and B.land == Ui.place.zone, "at the land he stands in (%s, he is in %s)" % [B.land, Ui.place.zone])
	_whole()
	act("beasts")
	await secs(0.2)
	want(Ui.panel == "", "and shuts it")
	var bars: Control = Ui.it.find_children("*", "Control", true, false).filter(func(c: Node) -> bool: return c is UiBars)[0]
	var i: int = UiBars.BOARDS.find(UiBars.BOARDS.filter(func(q: Array) -> bool: return q[0] == "beasts")[0])
	click(bars.get_global_transform() * (bars._button(i) as Rect2).get_center())
	await secs(0.3)
	want("beasts" in Ui.shown, "and so does its small button")
	tap(KEY_ESCAPE)
	await secs(0.2)
	want(Ui.panel == "", "Esc shuts it")

func _whole() -> void:
	var r := B.get_global_rect()
	want(Rect2(Vector2(-1, -1), Ui.size() + Vector2(2, 2)).encloses(r), "the book stands whole on the glass (%s of %s)" % [r, Ui.size()])
	want(r.size.y > 560.0, "and has room (%d high)" % r.size.y)

## Every word and every button lies where it belongs.
func _words(what: String) -> void:
	for i in 3: await get_tree().process_frame      # it is laid out between two pictures, not between two steps
	var S: Control = B.stage
	var room := S.get_global_rect().grow(1.5)
	for c: Node in B.find_children("*", "Control", true, false):
		if not (c as Control).is_visible_in_tree() or c.is_queued_for_deletion(): continue
		if c is Label:
			var l := c as Label
			if l.autowrap_mode != TextServer.AUTOWRAP_OFF:
				if l.get_line_count() * l.get_line_height() > l.size.y + 2.0: want(false, "%s: '%s' has too many lines for its place" % [what, l.text])
			elif UiLook.wide(l.text, l.get_theme_font_size("font_size"), l.get_theme_font("font")) > l.size.x + 2.0: want(false, "%s: '%s' runs out of its place" % [what, l.text])
		if S.is_ancestor_of(c) and (c is Button or c is Label or c is UiCells) and not room.encloses((c as Control).get_global_rect()): want(false, "%s: %s stands out of the page (%s of %s)" % [what, c, (c as Control).get_global_rect(), room])
	for t: UiBeastTile in B.tiles:
		if not room.encloses(t.get_global_rect()): want(false, "%s: the tile of %s stands out of the page" % [what, t.id])
		for q: Array in [[t._name[0], 22 if t.great else 17, UiLook.title], [UiBeastLore.homes(t.id)[0].area, 15, UiLook.strong]]:
			if UiLook.wide(q[0], q[1], q[2]) * 0.75 > t.size.x - 4.0: want(false, "%s: '%s' has to be written very small" % [what, q[0]])
		for u: UiBeastTile in B.tiles: if u != t and t.get_global_rect().grow(-2.0).intersects(u.get_global_rect()): want(false, "%s: %s lies over %s" % [what, t.id, u.id])

## The time a page takes until it is laid, of our own code.
func _quick(what: String, act_: Callable) -> void:
	var t := Time.get_ticks_usec()
	act_.call()
	Ui.step(0.0)
	var s := (Time.get_ticks_usec() - t) / 1e6
	most_ = maxf(most_, s)
	if s > SLOW: want(false, "%s takes %.0f ms" % [what, s * 1000.0])
var most_ := 0.0

# ---------------------------------------------------------------- the lands

func _lands() -> void:
	UiBeastLore._pics.clear()      # as when the game has just begun
	var t0 := Time.get_ticks_usec()
	_quick("the first opening", func() -> void: Ui.open("beasts"))
	var long := 0.0
	var last := t0
	var there := -1.0
	for i in 240:
		await get_tree().process_frame
		Ui.step(0.016)
		var now := Time.get_ticks_usec()
		long = maxf(long, (now - last) / 1000.0)
		last = now
		if B.stage._came >= 1.0 and B.tiles.all(func(t: UiBeastTile) -> bool: return t._here >= 1.0):
			there = (now - t0) / 1000.0
			break
	say("the first opening: every picture stands after %.0f ms, the longest frame %.0f ms" % [there, long])
	want(there >= 0.0 and there < 1500.0, "the first page is whole at once (%.0f ms)" % there)
	for l: Dictionary in UiBeastLore.lands():
		await press_on(l.short)
		await secs(0.7)
		want(B.land == l.id and B.page == "land", "%s opens by its name" % l.name)
		want(B.tiles.size() == l.mobs.size() + l.bosses.size() + (1 if l.rare else 0), "with everyone who lives there (%d)" % B.tiles.size())
		await until(func() -> bool: return B.tiles.all(func(t: UiBeastTile) -> bool: return t._tex != null), 8.0)      # they are read beside the game: how long that takes hangs on what else the computer does
		for t: UiBeastTile in B.tiles:
			if t.fill > 0.0: want(false, "%s shows its colours and he never felled one" % t.id)
			if t._tex == null: want(false, "%s has no picture on its page" % t.id)
			if t.card().title != UiBeastLore.row(t.id).name: want(false, "the card of %s does not say its name" % t.id)
		await _words(l.id)
		await until(func() -> bool: return B.stage._came >= 1.0 and B.stage._was == l.id, 8.0)
		await pic("night_" + l.id)
	var i := 0
	for id in UiBeastLore.all():
		UiBeastLore.test(id, [3, 14, 57, 128, 512, 1, 1204][i % 7])
		i += 1
	Ui.close()
	for l: Dictionary in UiBeastLore.lands():
		var id: String = l.id
		_quick(l.name, func() -> void:
			Ui.open("beasts")
			B.to_land(id))
		await secs(0.7)
		await _words(l.id)
		for t: UiBeastTile in B.tiles: if t.fill < 1.0: want(false, "%s stands in the night and he has felled %d" % [t.id, UiBeastLore.felled(t.id)])
		await pic("day_" + l.id)
	say("the slowest page took %.0f ms to be laid" % (most_ * 1000.0))
	UiBeastLore.test("all", 0)

# ---------------------------------------------------------------- the first of its kind

func _joy() -> void:
	UiBeastLore.test("all", 0)
	want(UiBeastLore.news().is_empty(), "nobody waits in the book")
	var u := Unit.new()
	u.id = "green_slime"
	u.name = "Green Slime"
	u.level = 20
	u.foe = true
	Bus.it.felled.emit(u, Combat.hero)
	await secs(0.2)
	want(UiBeastLore.felled("green_slime") == 1, "one is felled and one is counted (%d)" % UiBeastLore.felled("green_slime"))
	want("green_slime" in UiBeastLore.news(), "and it waits in the book")
	UiBeastLore.test("king_gloop", 1, false)
	await pic("waits")
	Ui.open("beasts")
	want(B.land == UiBeastLore.land("green_slime"), "the book opens where it waits (%s)" % B.land)
	await secs(0.3)
	var T: UiBeastTile = B.tiles.filter(func(t: UiBeastTile) -> bool: return t.id == "green_slime")[0]
	want(T.fill == 0.0, "still a shape of the night")
	want(await until(func() -> bool: return T.fill > 0.40, 4.0), "then the colours rise")
	await pic("joy_1")
	await until(func() -> bool: return T.fill > 0.62, 2.0)
	await pic("joy_2")
	want(await until(func() -> bool: return T.fill >= 1.0, 3.0), "until it is whole")
	want(await until(func() -> bool: return UiBeastLore.news().is_empty(), 4.0), "and nobody waits any more")
	await secs(1.6)
	await pic("joy_3")
	Ui.close()
	Ui.open("beasts")
	await secs(0.3)
	T = B.tiles.filter(func(t: UiBeastTile) -> bool: return t.id == "green_slime")[0]
	want(T.fill == 1.0, "the second time it stands in its colours at once")

# ---------------------------------------------------------------- one by one

func _ones() -> void:
	UiBeastLore.test("all", 0)
	var few: PackedStringArray = str(Main.args.get("who", "green_slime,rare_moonfang,skarn,morvane,giant_spider")).split(",")
	Ui.open("beasts")
	for on: bool in [false, true]:
		var i := 0
		for id in UiBeastLore.all():
			if on: UiBeastLore.test(id, [3, 14, 57, 128, 512][i % 5])
			i += 1
			_quick(id, func() -> void: Ui.open("beasts", {"mob": id}))
			await secs(0.15)
			if B.page != "one" or B.one != id: want(false, "%s does not open" % id)
			await _words(id + (" felled" if on else ""))
			if id in few:
				want(await until(func() -> bool: return B.stage._live >= 1.0, 12.0), "%s comes alive" % id)
				await secs(0.4)
				await pic(("one_" if on else "dark_") + id)
	say("the slowest page took %.0f ms to be laid" % (most_ * 1000.0))
	# it is turned by the hand, it answers a click, and one leafs on
	Ui.open("beasts", {"mob": "skarn"})
	await until(func() -> bool: return B.stage._live >= 1.0, 12.0)
	await secs(0.3)
	var S: UiBeastStage = B.stage
	var m := (S.get_global_transform() * Rect2(S._alive.position, S._alive.size)).get_center()
	var was := S._fig.turn
	await drag(m, m + Vector2(120, 0))
	want(absf(S._fig.turn - was) > 0.8, "a hand turns it (%.2f)" % (S._fig.turn - was))
	click(m)
	await secs(0.2)
	want(not S._fig.fig._one.is_empty(), "a click, and it shows what it can do")
	await pic("answers")
	var c: UiCells = B.find_children("*", "Control", true, false).filter(func(q: Node) -> bool: return q is UiCells and q.get_meta("kind", "") == "first")[0]
	mouse(c.get_global_rect().position + Vector2(25, 25))
	await secs(0.6)
	await pic("card")
	await press_on("All of Dragonspine")
	await secs(0.3)
	want(B.page == "land" and B.land == "dragonspine", "and back to its land (%s, %s)" % [B.page, B.land])

# ---------------------------------------------------------------- the search

func _search() -> void:
	UiBeastLore.test("all", 0)
	for id: String in ["green_slime", "wild_boar", "kobold_digger", "stone_golem", "harpy"]: UiBeastLore.test(id, 12)
	Ui.open("beasts")
	await secs(0.4)
	var at := hero().at
	click(B._field.get_global_rect().get_center())
	await secs(0.1)
	want(B._field.has_focus() and Ui.pauses(), "he writes, and his feet wait")
	hold("forward")
	await secs(0.4)
	let("forward")
	want(hero().at.distance_to(at) < 0.1, "a letter does not walk him off (%.2f m)" % hero().at.distance_to(at))
	for w: String in ["gloves", "gloves 20", "20", "copper", "trinket", "slime", "skarn", "sword", "zzzz"]:      # Skarn is not felled: his name leads to him all the same
		B._field.text = w
		_quick("the search for " + w, func() -> void: B._field.text_changed.emit(w))
		await secs(0.5)
		var n: int = B.found.size()
		want(B.page == "find" and (n > 0 or w == "zzzz"), "'%s' finds %d" % [w, n])
		await _words("search " + w)
		var last := -1
		for q: Dictionary in B.found.filter(func(q: Dictionary) -> bool: return not q.named):
			if q.off < last: want(false, "'%s': %s stands before one that is nearer to his level" % [w, q.id])
			last = q.off
		await pic("search_" + w.replace(" ", "_"))
	click(B.stage.get_global_rect().position + Vector2(40, 300))
	await secs(0.1)
	want(not B._field.has_focus() and not Ui.pauses(), "a click beside it, and the world goes on")
	B._field.text = ""
	B._field.text_changed.emit("")
	want(B.page == "land", "nothing written: the land again")
	for item: String in ["warrior_hands_04", UiBeastLore.loot("green_slime").things[0].id, UiBeastLore.loot("skarn").own[0]]:
		Ui.open("beasts", {"item": item})
		await secs(0.5)
		want(B.found.size() > 0 and B.page == ("one" if B.found.size() == 1 else "find") and B.thing == item, "%s: %d leave it, on the page '%s'" % [item, B.found.size(), B.page])
		await _words("item " + item)
		await pic("item_" + item)
	want("skarn" in B.found.map(func(q: Dictionary) -> String: return q.id), "Skarn's own thing leads to Skarn")

# ---------------------------------------------------------------- the map

func _map() -> void:
	for q: Array in [["green_slime", 4], ["skarn", 0], ["giant_spider", 9]]:
		UiBeastLore.test(q[0], q[1])
		Ui.open("beasts", {"mob": q[0]})
		await secs(0.4)
		for i in 3: await get_tree().process_frame      # laid out: or it is asked where it stands before it stands there
		var W: Array = B.find_children("*", "Button", true, false).filter(func(b: Node) -> bool: return b is UiBeastPage.Where_ and not b.is_queued_for_deletion())
		var w: Control = W[0]
		var c: Vector2 = w.get_global_rect().get_center()
		mouse(c)
		await get_tree().process_frame
		var under := get_viewport().gui_get_hovered_control()
		click(c)
		await secs(0.8)
		if not "map" in Ui.shown: say("clicked at %s, %d such places, this one %s, visible %s, under the pointer %s" % [c, W.size(), w.get_global_rect(), w.is_visible_in_tree(), under])
		want("map" in Ui.shown and not "beasts" in Ui.shown, "its place opens the map (%s)" % [Ui.shown])
		var M: Control = Ui.get_panel("map")._pic
		want(M.mob == q[0] and M._homes.size() == UiBeastLore.homes(q[0]).size(), "with the grounds of %s ringed (%d)" % [q[0], M._homes.size()])
		await pic("map_" + q[0])
		Ui.shut("map")
		await secs(0.3)
		want("beasts" in Ui.shown and B.one == q[0], "and the way back leads to its page (%s, %s)" % [Ui.shown, B.one])
	Ui.close()
	await secs(0.1)
	var left := UiBeastLore._pics.values().filter(func(q: Variant) -> bool: return q is Texture2D).size()
	want(left <= 12, "a shut book lets go of its pictures (%d are left)" % left)
	Ui.open("map")
	await secs(0.3)
	want(Ui.get_panel("map")._pic.mob == "", "a map that is opened by itself shows no grounds")

# ---------------------------------------------------------------- what is kept

func _save() -> void:
	UiBeastLore.test("all", 0)
	UiBeastLore.test("green_slime", 7)
	UiBeastLore.test("skarn", 1, false)
	var d: Dictionary = JSON.parse_string(JSON.stringify(Save.parts.beasts.give.call()))
	UiBeastLore.seen = {}
	Save.parts.beasts.take.call(d)
	want(d.seen == ["green_slime"], "who was looked at is kept (%s)" % [d])
	want("skarn" in UiBeastLore.news() and not "green_slime" in UiBeastLore.news(), "and who was not, still waits")
