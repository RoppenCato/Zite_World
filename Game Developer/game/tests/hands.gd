extends Bot
## What a hand does with the mouse, through Godot's own drag from the press to the letting go, every event as from the computer:     FLAGS=--headless W=1600 H=900 sh tools/play.sh hands C:/folder
## only=runs: he runs and steers under open boards, B and Shift+B. only=looks: Shift lays what he wears beside a thing, and the pointer says what a click does. Without a display it must be: with one Godot asks the real pointer where a thing is let go, and that is Robin's. There are no pictures of it; those are in boards.

var used: Array = []

func play() -> void:
	if DisplayServer.get_name() != "headless":
		say("!! run it with FLAGS=--headless (see its head)")
		return
	get_window().size = Vector2i(int(OS.get_environment("W")) if OS.get_environment("W") else 1600, int(OS.get_environment("H")) if OS.get_environment("H") else 900)
	Ui.close()
	Save.began = true
	Bus.it.used.connect(func(id: String) -> void: used.append(id))
	Bus.it.cast_began.connect(func(u: Unit, id: String, _s: float) -> void: if u == Combat.hero: used.append(id))
	await secs(0.5)
	say("the glass is %s units, the window %s, the unit %.3f" % [Ui.size(), get_window().size, Ui.unit])
	var only: PackedStringArray = str(Main.args.get("only", "")).split(",", false)
	if only.is_empty() or "runs" in only: await _runs()
	if only.is_empty() or "looks" in only: await _looks()
	if only: return
	await _spells()
	await _things()
	await _pegs()
	await _scrolls()
	await _stall()
	await _real_stall()
	await _wild()

# ---------------------------------------------------------------- the hand

func _frames(n := 2) -> void:
	for i in n:
		await get_tree().process_frame
		Ui.step(0.0)

## Presses, draws in many small steps, lets go. True: something hung on the pointer on the way.
func _draw_to(from: Vector2, to: Vector2, on_way := Callable()) -> bool:
	mouse(from)
	await _frames()
	button(MOUSE_BUTTON_LEFT, true, from)
	await _frames(1)
	var hung := false
	for i in 14:
		mouse(from.lerp(to, (i + 1) / 14.0) + (Vector2(randf() - 0.5, randf() - 0.5) * 3.0 if i < 13 else Vector2.ZERO), MOUSE_BUTTON_MASK_LEFT)
		await step(1)
		await _frames(1)
		hung = hung or get_viewport().gui_is_dragging()
		if i == 7 and on_way.is_valid(): on_way.call()
	button(MOUSE_BUTTON_LEFT, false, to)
	await _frames(3)
	want(not get_viewport().gui_is_dragging(), "", true)
	return hung

func _right(at: Vector2) -> void:
	mouse(at)
	await _frames()
	button(MOUSE_BUTTON_RIGHT, true, at)
	await _frames(1)
	button(MOUSE_BUTTON_RIGHT, false, at)
	await _frames()

func want(ok: bool, what: String, only_bad := false) -> bool:
	if ok and only_bad: return true
	return super(ok, what if what else "nothing hangs on the pointer when it is let go")

func _bar(i: int) -> Vector2: return Ui.it.hud.bars.rect(i).get_center()

## In the middle of the world, where no board and no bar is.
func _open_place() -> Vector2: return Vector2(Ui.stage().get_center().x + 60.0, Ui.size().y * 0.42)

func _spell(id: String) -> Control:
	for q: Control in Ui.get_panel("book").find_children("*", "Control", true, false): if "rank" in q and "a" in q and q.id == id and not q.is_queued_for_deletion(): return q
	return null

func _page() -> Array:
	return Ui.get_panel("book").find_children("*", "Control", true, false).filter(func(q: Control) -> bool: return "rank" in q and "a" in q and not q.is_queued_for_deletion() and q.rank > 0 and q.a.get("kind", "") != "passive").map(func(q: Control) -> String: return q.id)

func _show(n: String) -> void:
	Ui.open(n)
	await secs(0.4)
	await _frames(3)

# ---------------------------------------------------------------- he runs on under open boards

## The mouse is drawn so far while the pointer is hidden: it stays where it is, in the middle.
func _turn(by: float) -> void:
	var e := InputEventMouseMotion.new()
	e.position = _px(Ui.size() * 0.5)
	e.global_position = e.position
	e.screen_relative = Vector2(by, 0)
	e.relative = e.screen_relative
	e.button_mask = MOUSE_BUTTON_MASK_RIGHT
	_send(e)

## How far the eye turns and how far he comes in a third of a second, with the mouse drawn all the while.
func _goes() -> Array:
	var a := hero().at
	var y: float = main.view.yaw
	for i in 20:
		_turn(8.0)
		await step(1)
	return [absf(wrapf(main.view.yaw - y, -PI, PI)), Vector2(hero().at.x - a.x, hero().at.z - a.z).length()]

func _runs() -> void:
	Sheet.make("Handy", "warrior", {})
	Sheet.set_level(40)
	Sheet.learn_all()
	Camps.on = false
	Mobs.clear()
	Quests.take(Quests.table().keys()[0])
	for id: String in ["bag_2", "bag_3", "warrior_chest_06"]: Sheet.give(Items.make(id))
	for k in 2: UiBagTools.hang(range(Sheet.bag.size()).filter(func(i: int) -> bool: return UiBagTools.is_bag(UiBagTools.item(i)))[0])
	var mid := Ui.size() * 0.5
	for n: String in ["bag", "character", "book", "talents", "quests", "map", "beasts"]:
		await tp(-60, 1100)
		key(KEY_W)
		mouse(mid)
		button(MOUSE_BUTTON_RIGHT, true, mid)
		await secs(0.4)
		Ui.open(n)
		await _frames(2)
		var g: Array = await _goes()
		want(g[0] > 0.2 and g[1] > 1.0, "%s opens while he runs and steers: the eye turns on (%.2f), he runs on (%.1f m)" % [n, g[0], g[1]])
		button(MOUSE_BUTTON_RIGHT, false, mid)
		await step(2)
		g = await _goes()
		want(g[0] < 0.001 and g[1] > 1.0 and not main.hands.holds(), "%s: the button is let go over it: the eye rests (%.3f), he runs on (%.1f m)" % [n, g[0], g[1]])
		var P := Ui.get_panel(n)
		var on := P.get_global_rect().position + Vector2(70, 22)      # on its glass, where nothing lies
		var t := Combat.target
		mouse(on)
		button(MOUSE_BUTTON_RIGHT, true, on)
		await secs(0.3)
		g = await _goes()
		var own: bool = Ui._takes_right(P, on)      # on the map it zooms out
		want(own == (n == "map") and (g[0] > 0.2 or own) and g[1] > 1.0, "%s: pressed on the board itself it %s (%.2f, %.1f m)" % [n, "does the board's own" if own else "steers him", g[0], g[1]])
		button(MOUSE_BUTTON_RIGHT, false, on)
		await step(1)
		button(MOUSE_BUTTON_RIGHT, true, on)
		button(MOUSE_BUTTON_RIGHT, false, on)
		await step(2)
		want(n in Ui.shown and Combat.target == t and not Does.attacking, "%s: a short press there is no click on what stands behind" % n)
		key(KEY_W, false)
		await secs(0.4)
		tap(KEY_R)
		await secs(0.6)
		g = await _goes()
		want(g[1] > 1.0, "%s: he runs by himself under it (%.1f m)" % [n, g[1]])
		tap(KEY_R)
		Ui.close()
	# the bags: B the main one, Shift+B all
	var B := Ui.get_panel("bag")
	tap(KEY_B)
	await _frames(3)
	want("bag" in Ui.shown and not B._side.is_visible_in_tree(), "B: the main bag alone")
	key(KEY_B, true, true)
	key(KEY_B, false, true)
	await _frames(3)
	want("bag" in Ui.shown and B._side.is_visible_in_tree() and B._wins.size() == 2, "Shift+B: the others come beside it")
	want(not B.covers(mid) and not B.covers(mid + Vector2(160, 0)), "and the middle is free")
	key(KEY_B, true, true)
	key(KEY_B, false, true)
	await _frames(2)
	want(not "bag" in Ui.shown, "Shift+B again: shut")
	key(KEY_B, true, true)
	key(KEY_B, false, true)
	tap(KEY_B)
	await _frames(2)
	want(not "bag" in Ui.shown, "B shuts them too")
	tap(KEY_TAB)
	await _frames(2)
	want(Ui.shown.is_empty(), "Tab opens no board")
	Ui.open("bag")
	await _frames(3)
	var i := _place("warrior_chest_06")
	var y: float = main.view.yaw
	await _right(_in_bag(i))
	want(Sheet.gear.chest.id == "warrior_chest_06" and main.view.yaw == y, "a right click on a thing still wears it")
	Ui.close()
	# a key of his own goes before one the game lays there
	Save.settings.keys = {"next": KEY_TAB, "mount": KEY_B | KEY_MASK_SHIFT}
	Ui.keys_from_settings()
	want(Ui.key_of("mount") == "Shift B" and Ui.key_of("bags") == "" and Ui.key_of("next") == "Tab" and Save.settings.keys.keys() == ["mount"], "a key he chose himself is kept (%s, %s)" % [Ui.key_of("mount"), Save.settings.keys])
	Ui.keys_as_they_were()
	want(Ui.key_of("bags") == "Shift B" and Ui.key_of("mount") == "Z", "and all are as they came")

# ---------------------------------------------------------------- what he wears beside it, and the pointer

func _whole_glass(L: Array) -> bool:
	for a in L.size():
		if not Rect2(Vector2.ZERO, Ui.size()).encloses(L[a]): return false
		for b in a: if (L[a] as Rect2).grow(-1.0).intersects(L[b]): return false
	return true

## Shift on a thing: so many cards of what he wears, all whole, none over another nor over the pointer.
func _shift(at: Vector2, n: int, words: String) -> Array:
	var T := Ui.it.tip
	mouse(at)
	await _frames(3)
	want(T.visible and T._worn.is_empty(), "%s: its card lies there alone" % words)
	key(KEY_SHIFT)
	await _frames(3)
	var L: Array = [T.get_global_rect()] + T._worn.map(func(c: Control) -> Rect2: return c.get_global_rect())
	want(T._worn.size() == n and T._worn.all(func(c: Control) -> bool: return c.is_visible_in_tree()), "%s, Shift: %d beside it (%d)" % [words, n, T._worn.size()])
	want(_whole_glass(L) and not L.any(func(r: Rect2) -> bool: return r.has_point(at)), "%s: all whole, none over another or the pointer (%s)" % [words, L])
	var said: Array = T._worn.map(func(c: UiCard) -> String: return " / ".join(c.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text)))
	key(KEY_SHIFT, false)
	await _frames(3)
	want(T.visible and T._worn.is_empty(), "%s: let go, they are gone" % words)
	return said

func _looks() -> void:
	Sheet.make("Handy", "warrior", {})
	Sheet.set_level(40)
	Sheet.outfit(40, "rare", false)
	Camps.on = false
	Mobs.clear()
	Drops.clear()
	await tp(-60, 1100)
	var A := Data.table("trinkets")
	var T := A.keys().filter(func(k: String) -> bool: return A[k] is Dictionary and Items.make(k).get("cls", "none") in ["", "warrior"])
	Sheet.gear.trinket1 = Items.make(T[0])
	Sheet.gear.trinket2 = Items.make(T[1])
	for id: String in ["warrior_chest_05", "greatsword_07", T[2], "magician_chest_05", "potion_health_3"]: Sheet.give(Items.make(id))
	await _show("bag")
	var said := await _shift(_in_bag(_place("warrior_chest_05")), 1, "a breastplate")
	want(said and "You wear" in said[0] and str(Sheet.gear.chest.name) in said[0], "it is the one he wears (%s)" % [said])
	said = await _shift(_in_bag(_place("greatsword_07")), 2, "a sword for both hands")
	want(said.size() == 2 and str(Sheet.gear.offhand.name) in said[1], "the sword and the shield he would take off")
	said = await _shift(_in_bag(_place(T[2])), 2, "a trinket")
	want(said.size() == 2 and str(Sheet.gear.trinket1.name) in said[0] and str(Sheet.gear.trinket2.name) in said[1], "both trinkets")
	await _shift(_in_bag(_place("magician_chest_05")), 0, "a robe")
	await _shift(_in_bag(_place("potion_health_3")), 0, "a potion")
	Sheet.gear.erase("offhand")
	Sheet.gear.weapon = Items.make("greatsword_06")
	Sheet.give(Items.make("shield_07"))
	Ui.fresh("bag")
	await _frames(3)
	said = await _shift(_in_bag(_place("shield_07")), 1, "a shield, with a greatsword in his hands")
	want(said and str(Sheet.gear.weapon.name) in said[0], "it is the greatsword that goes")
	want(UiCard.item(Items.make("shield_07")).compare.any(func(l: Dictionary) -> bool: return l.stat == "Damage a second" and l.by < 0.0), "and the shield's card says what damage goes with it")
	Ui.open("character")
	await _frames(3)
	var C: UiCells = _cells("character")[0]
	await _shift(C.glass_rect(0).get_center(), 0, "what he wears himself")
	Ui.close()
	# the pointer
	var far := func(m: float, side := 0.0) -> Vector3: return Vector3(hero().at.x + sin(hero().yaw) * m + cos(hero().yaw) * side, 0, hero().at.z + cos(hero().yaw) * m - sin(hero().yaw) * side)
	var see := func(p: Vector3) -> Vector2: return View.cam.unproject_position(p)
	mouse(Vector2(800, 200))
	await secs(0.3)
	want(UiPointer.now == "plain", "over the sky: the plain one (%s)" % UiPointer.now)
	var m := Trial.mob("wild_boar", 7.0, 40)
	await secs(0.3)
	mouse(see.call(m.chest()))
	await secs(0.15)
	want(UiPointer.now == "attack", "over a foe: the sword (%s)" % UiPointer.now)
	Ui.open("bag")
	mouse(Ui.get_panel("bag").get_global_rect().get_center())
	await secs(0.15)
	want(UiPointer.now == "plain", "over a board: the plain one (%s)" % UiPointer.now)
	Ui.close()
	Mobs.clear()
	Sheet.outfit(40, "rare", false)
	Drops.lay(far.call(6.0), [Items.make("warrior_chest_06", "rare")])
	await secs(3.0)
	var q: Drops.Piece = Drops.list[0]
	mouse(see.call(q.node.position))
	await secs(0.2)
	want(UiPointer.now == "take", "over a piece on the ground: the hand (%s)" % UiPointer.now)
	await _shift(see.call(q.node.position), 1, "a piece on the ground")
	mouse(Vector2(800, 200))
	await secs(0.2)
	want(not Ui.it.tip.visible, "the pointer goes, and its card with it")
	Drops.clear()
	var P: Array = Folk.list
	await tp(World.spot("start").x, World.spot("start").z)
	await secs(1.0)
	P = Folk.list.filter(func(w: Dictionary) -> bool: return w.get("kind", "") == "person")
	if want(not P.is_empty(), "somebody stands there"):
		for d: float in [3.0, 9.0]:
			var w: Dictionary = P[0]
			hero().at = w.at + Vector3(0, 0.2, d)
			main.view.yaw = PI
			hero().yaw = PI
			await secs(0.6)
			for z: Dictionary in Folk.list: if z.id == w.id: w = z
			mouse(see.call(w.at + Vector3(0, 1.0, 0)))
			await secs(0.2)
			var u := Does.under(Ui.mouse_at)
			var is_ := Does._person(Ui.mouse_at)
			if u or is_.get("id", "") != w.id or not UiPointer._free(): say("   (%s stands behind something at %.0f m: %s)" % [w.id, d, is_.get("id", "nobody")])
			else: want(UiPointer.now == ("speak" if d < 5.0 else "no"), "%s at %.0f m: %s" % [w.id, d, UiPointer.now])
	Mobs.clear()

# ---------------------------------------------------------------- spells

func _spells() -> void:
	for cls: String in ["magician", "warrior"]:
		Sheet.make("Handy", cls, {})
		Sheet.set_level(40)
		Sheet.learn_all()
		for i in 24: Sheet.set_bar(i, "")
		Ui.close()
		await _show("book")
		var ids := _page()
		if not want(ids.size() >= 3, "%s: the first page has spells to draw (%d)" % [cls, ids.size()]): return
		used.clear()
		var at0 := main.view.yaw as float
		for k: Array in [[0, 0], [1, 5], [2, 11], [0, 12], [1, 23]]:      # both bars, both ends
			var hung: bool = await _draw_to(_spell(ids[k[0]]).get_global_rect().get_center(), _bar(k[1]))
			want(hung and Sheet.bar[k[1]] == ids[k[0]], "%s: %s is drawn from the book to place %d of the bars" % [cls, ids[k[0]], k[1] + 1])
		await _draw_to(_spell(ids[2]).get_global_rect().get_center(), _bar(0))
		want(Sheet.bar[0] == ids[2], "%s: on a taken place it takes that place" % cls)
		await _draw_to(_bar(0), _bar(5))
		want(Sheet.bar[5] == ids[2] and Sheet.bar[0] == ids[1], "%s: two on the bars change places" % cls)
		await _draw_to(_bar(5), _bar(8))
		want(Sheet.bar[8] == ids[2] and Sheet.bar[5] == "", "%s: one goes to a free place" % cls)
		await _draw_to(_bar(8), _open_place())
		want(Sheet.bar[8] == "", "%s: a spell is drawn off the bar into the open and is gone from it" % cls)
		await _draw_to(_bar(11), Ui.get_panel("book").get_global_rect().get_center())
		want(Sheet.bar[11] == "", "%s: and so it is when it is let go over the book" % cls)
		await _draw_to(_spell(ids[0]).get_global_rect().get_center(), _open_place())
		want(not ids[0] in [Sheet.bar[8], Sheet.bar[11]], "%s: a spell let go in the open goes nowhere" % cls)
		await _draw_to(_spell(ids[2]).get_global_rect().get_center(), _bar(3), func() -> void: Ui.fresh("book"))
		want(Sheet.bar[3] == ids[2], "%s: though the page is written anew on the way" % cls)
		var free := Sheet.bar.find("")
		for i in 24: if Sheet.bar[i] == ids[1]: Sheet.set_bar(i, "")
		free = Sheet.bar.find("")
		await _right(_spell(ids[1]).get_global_rect().get_center())
		want(Sheet.bar[free] == ids[1], "%s: a right click puts a spell on the first free place (%d)" % [cls, free + 1])
		await _right(_spell(ids[1]).get_global_rect().get_center())
		want(Sheet.bar.count(ids[1]) == 1, "%s: and not twice" % cls)
		want(used.is_empty(), "%s: nothing was cast by all the drawing (%s)" % [cls, used])
		want(absf(main.view.yaw - at0) < 0.001, "%s: and the eye did not turn" % cls)
		# no board open: only with Shift, so that nothing is torn off in a fight
		Ui.close()
		await secs(0.3)
		var was := Sheet.bar.duplicate()
		var i0 := was.find(ids[1])
		var i1 := was.rfind("")
		await _draw_to(_bar(i0), _bar(i1))
		want(Sheet.bar == was, "%s: with no board open the bars hold what lies on them" % cls)
		key(KEY_SHIFT)
		await _draw_to(_bar(i0), _bar(i1))
		key(KEY_SHIFT, false)
		want(Sheet.bar[i1] == ids[1] and Sheet.bar[i0] == "", "%s: with Shift held it goes" % cls)

# ---------------------------------------------------------------- things

func _all() -> Array:
	var o := []
	for q: Variant in Sheet.bag: if q is Dictionary and q.has("item"): o.append("%s x%d" % [q.item.id, int(q.get("n", 1))])
	for q: Dictionary in Sheet.bags: if q: o.append("%s x1" % q.id)
	for q: Variant in Sheet.gear.values(): if q is Dictionary and q.has("id"): o.append("%s x1" % q.id)
	o.sort()
	return o

## So many of each, wherever they lie: two heaps that were laid together are no loss.
func _sum() -> Dictionary:
	var o := {}
	for q: Dictionary in Sheet.bag: if q: o[q.item.id] = int(o.get(q.item.id, 0)) + int(q.n)
	for q: Dictionary in Sheet.bags + Sheet.gear.values(): if q: o[q.id] = int(o.get(q.id, 0)) + 1
	return o

func _place(id: String) -> int:
	for i in Sheet.bag.size(): if UiBagTools.item(i).get("id", "") == id: return i
	return -1

func _cells(n: String) -> Array: return Ui.get_panel(n).find_children("*", "Control", true, false).filter(func(q: Control) -> bool: return q is UiCells)
func _in_bag(i: int) -> Vector2:
	var W := Sheet.windows()
	for k in range(W.size() - 1, -1, -1):      # in the main one, or in the window of a hung bag
		if i < int(W[k].from): continue
		var c: UiCells = _cells("bag")[0] if k == 0 else Ui.get_panel("bag")._wins[k - 1].get_child(0)
		return c.get_global_transform() * c.rect(i - int(W[k].from)).get_center()
	return Vector2.ZERO

func _on_peg(k: int) -> Vector2:
	var c: UiCells = Ui.get_panel("character")._cells[3]
	return c.get_global_transform() * c.rect(k).get_center()

func _on_him(slot: String) -> Vector2:
	var B: UiPanel = Ui.get_panel("character")
	for q: Array in [[B.LEFT, 0], [B.LOW_, 1], [B.RIGHT, 2]]:
		var L: Array = q[0]
		var c: UiCells = B._cells[q[1]]
		if slot in L: return c.get_global_transform() * c.rect(L.find(slot)).get_center()
	return Vector2.ZERO

func _things() -> void:
	Sheet.make("Handy", "warrior", {})
	for id: String in ["warrior_chest_00", "warrior_feet_00"]:      # a new hero has neither; here one is taken off for another
		Sheet.give(Items.make(id))
		Sheet.wear(_place(id))
	Sheet.set_level(40)
	for id: String in ["warrior_chest_06", "warrior_head_06", "warrior_legs_06", "warrior_feet_05", "sword_06", "shield_06", "magician_chest_06"]: Sheet.give(Items.make(id))
	Sheet.give(Items.make("potion_health_1"), 4)
	Ui.close()
	await _show("character")
	await _show("bag")
	want("character" in Ui.shown and "bag" in Ui.shown, "his bags and he himself stand open side by side")
	var all := _all()
	var hung: bool = await _draw_to(_in_bag(_place("warrior_chest_06")), _on_him("chest"))
	want(hung and Sheet.gear.chest.id == "warrior_chest_06" and _place("warrior_chest_06") < 0 and _place("warrior_chest_00") >= 0, "a chest piece is drawn from the bag to its place on the hero, the old one lies in the bag")
	var fig: Control = Ui.get_panel("character")._hero
	await _draw_to(_in_bag(_place("warrior_head_06")), fig.get_global_rect().get_center())
	want(Sheet.gear.get("head", {}).get("id", "") == "warrior_head_06", "a helmet let go on himself finds his head")
	await _draw_to(_in_bag(_place("warrior_legs_06")), _on_him("feet"))
	want(Sheet.gear.legs.id != "warrior_legs_06" and Sheet.gear.feet.id != "warrior_legs_06" and _place("warrior_legs_06") >= 0, "trousers do not go on the feet, they stay in the bag")
	await _draw_to(_in_bag(_place("magician_chest_06")), _on_him("chest"))
	want(Sheet.gear.chest.id == "warrior_chest_06" and _place("magician_chest_06") >= 0, "a magician's robe does not go on a warrior")
	await _draw_to(_in_bag(_place("warrior_legs_06")), _open_place())
	want(_place("warrior_legs_06") >= 0, "a thing let go in the open stays in the bag")
	var to := 40
	await _draw_to(_on_him("head"), _in_bag(to))
	want(Sheet.gear.get("head", {}).is_empty() and _place("warrior_head_06") >= 0, "the helmet is drawn from him into the bag")
	var a := _place("sword_06")
	var b := _place("shield_06")
	await _draw_to(_in_bag(a), _in_bag(b))
	want(_place("sword_06") == b and _place("shield_06") == a, "two things in the bag change places")
	await _right(_in_bag(_place("warrior_legs_06")))
	want(Sheet.gear.legs.id == "warrior_legs_06", "a right click wears the trousers")
	await _right(_in_bag(_place("sword_06")))
	want(Sheet.gear.weapon.id == "sword_06", "and the sword")
	await _right(_on_him("chest"))
	want(Sheet.gear.get("chest", {}).is_empty() and _place("warrior_chest_06") >= 0, "a right click on him takes the chest piece off")
	await _draw_to(_in_bag(_place("potion_health_1")), _bar(14))
	want(Sheet.bar[14] == "potion:potion_health_1" and Sheet.count("potion_health_1") == int(Data.table("classes").warrior.first.bag.get("potion_health_1", 0)) + 4, "a potion is drawn to the bars, and none is lost")
	want(_all() == all, "nothing was lost and nothing came of it (%d things)" % all.size())

## Bags: laid on a peg, their places used, changed, taken off.
func _pegs() -> void:
	for id: String in ["bag_1", "bag_2", "bag_4"]: Sheet.give(Items.make(id))
	await _frames(3)
	var all := _all()
	var hung: bool = await _draw_to(_in_bag(_place("bag_2")), _on_peg(1))
	want(hung and Sheet.bags[1].get("id", "") == "bag_2" and Sheet.bag.size() == 56, "a bag is drawn onto the second peg, and he has eight places more")
	await _frames(3)
	want(Ui.get_panel("bag")._wins.size() == 1, "its window stands beside the main bag")
	var a := _place("warrior_chest_06")
	await _draw_to(_in_bag(a), _in_bag(50))
	want(UiBagTools.item(50).get("id", "") == "warrior_chest_06" and UiBagTools.item(a).is_empty(), "a thing is drawn from the main bag into it")
	await _right(_in_bag(50))
	want(Sheet.gear.get("chest", {}).get("id", "") == "warrior_chest_06", "a right click in it wears the piece")
	await _draw_to(_on_him("chest"), _in_bag(51))
	want(Sheet.gear.get("chest", {}).get("id", "") != "warrior_chest_06" and _place("warrior_chest_06") >= 0, "and it is drawn off him again")
	await _right(_in_bag(_place("bag_1")))
	want(Sheet.bags[0].get("id", "") == "bag_1" and Sheet.bag.size() == 62, "a right click hangs a bag on the first free peg")
	await _frames(3)
	await _draw_to(_on_peg(0), _on_peg(3))
	want(Sheet.bags[0].is_empty() and Sheet.bags[3].get("id", "") == "bag_1", "a bag goes from peg to peg")
	await _frames(3)
	await _draw_to(_in_bag(_place("bag_4")), _on_peg(3))
	want(Sheet.bags[3].get("id", "") == "bag_4" and _place("bag_1") >= 0, "a larger one is laid on it, and the small one lies in the bag")
	await _frames(3)
	await _draw_to(_in_bag(_place("sword_00")) if _place("sword_00") >= 0 else _in_bag(_place("bag_1")), _on_peg(0) if _place("sword_00") >= 0 else _open_place())
	want(Sheet.bags[0].is_empty(), "nothing but a bag hangs on a peg")
	await _right(_on_peg(3))
	want(Sheet.bags[3].is_empty() and Sheet.bag.size() == 56, "a right click takes one off")
	await _frames(3)
	var no := []
	var hear := func(w: String) -> void: no.append(w)
	Bus.it.refused.connect(hear)
	var stuffed := []
	for i in Sheet.bag.size(): if Sheet.bag[i].is_empty():
		Sheet.bag[i] = {"item": Items.make("sword_00"), "n": 1}
		stuffed.append(i)
	Ui.fresh("bag")
	await _frames(3)
	await _right(_on_peg(1))
	want(Sheet.bags[1].get("id", "") == "bag_2" and no == ["Empty it first"], "a full one stays, and that is said (%s)" % [no])
	Bus.it.refused.disconnect(hear)
	for i: int in stuffed: Sheet.bag[i] = {}
	Ui.fresh("bag")
	await _frames(3)
	want(_all() == all, "and nothing was lost (%d things)" % all.size())
	await _draw_to(_in_bag(_place("bag_4")), Ui.get_panel("character")._hero.get_global_rect().get_center())
	want(Sheet.bags.any(func(q: Dictionary) -> bool: return q.get("id", "") == "bag_4"), "a bag let go on himself finds a peg")
	await press_on("Sort")
	await _frames(3)
	want(_all() == all and not UiBagTools.item(0).is_empty() and UiBagTools.item(Sheet.bag.size() - 1).is_empty(), "sorted over all of them, nothing lost")

## Scrolls: drawn onto a piece, or carried to it by the pointer.
func _scrolls() -> void:
	Sheet.gear.weapon = Items.make("sword_04")
	Sheet.gear.erase("offhand")
	for id: String in ["scroll_might_sure_6", "scroll_heart_sure_6", "scroll_might_mad_6", "scroll_clean"]: Sheet.give(Items.make(id), 3)
	Sheet.give(Items.make("warrior_hands_04"))
	Sheet.give(Items.make("trk_" + str(Data.table("trinkets").keys().filter(func(k: String) -> bool: return not k.begins_with("_"))[0]).trim_prefix("trk_")))
	Bus.it.worn.emit("weapon", Sheet.gear.weapon)
	await _frames(3)
	var no := []
	var hear := func(w: String) -> void: no.append(w)
	Bus.it.refused.connect(hear)
	var seen := [{}, {}, {}]
	var hands := _place("warrior_hands_04")
	var hung: bool = await _draw_to(_in_bag(_place("scroll_might_sure_6")), _on_him("weapon"), func() -> void: seen[0] = Ui.get_panel("character")._cells[1].of.call(0); seen[1] = UiBagTools.cell(hands))
	want(hung and seen[0].get("shine", false) and seen[1].get("dim", false), "while it is drawn his sword shines and the gloves go dim")
	want(Sheet.count("scroll_might_sure_6") == 3, "while it is read nothing is used up")
	await secs(0.9)
	want(Items.plus(Sheet.gear.weapon) == 1 and Sheet.count("scroll_might_sure_6") == 2, "a scroll is drawn onto the sword he holds: %s" % Items.title(Sheet.gear.weapon))
	want(not UiBagTools.cell(hands).get("dim", false), "and then nothing is dim any more")
	await secs(1.6)
	await _draw_to(_in_bag(_place("scroll_heart_sure_6")), _in_bag(hands))
	await secs(0.9)
	want(Items.plus(UiBagTools.item(hands)) == 1, "one is drawn onto gloves in the bag")
	await secs(1.6)
	await _draw_to(_in_bag(_place("scroll_heart_sure_6")), _on_him("weapon"))
	want(Items.plus(Sheet.gear.weapon) == 1 and no == ["That scroll is for armour"], "one for armour does not go on a sword, and that is said (%s)" % [no])
	no.clear()
	var s := _place("scroll_might_sure_6")
	await _right(_in_bag(s))
	want(UiScrolls.place == s and is_instance_valid(UiScrolls._pic), "a right click, and the pointer carries it")
	mouse(_on_him("weapon"))
	await _frames(2)
	want(UiScrolls._pic.get_global_rect().position.distance_to(_on_him("weapon")) < 40.0, "it goes with the pointer")
	click(_on_him("weapon"))
	await secs(0.9)
	await _frames(2)
	want(Items.plus(Sheet.gear.weapon) == 2 and Sheet.count("scroll_might_sure_6") == 1, "a click on the sword reads it")
	click(_on_him("weapon"))
	await _frames(2)
	want(Sheet.count("scroll_might_sure_6") == 1, "a second click in the same moment reads no other")
	await secs(1.6)
	want(UiScrolls.place >= 0, "there is one more of it, and it stays on the pointer")
	await _right(_on_him("weapon"))
	want(UiScrolls.place < 0 and Sheet.gear.has("weapon"), "a right click puts it away and takes nothing off")
	await _right(_in_bag(_place("scroll_might_sure_6")))
	tap(KEY_ESCAPE)
	await _frames(2)
	want(UiScrolls.place < 0 and "bag" in Ui.shown, "so does Esc, and the bags stay open")
	await _right(_in_bag(_place("scroll_might_sure_6")))
	click(_open_place())
	await _frames(2)
	want(UiScrolls.place < 0, "and a click into the world")
	var tries := 0
	while int(Items.scrolls(Sheet.gear.weapon).lost) == 0 and Sheet.count("scroll_might_mad_6") > 0:
		tries += 1
		await _draw_to(_in_bag(_place("scroll_might_mad_6")), _on_him("weapon"))
		await secs(1.6)
	var q := Items.scrolls(Sheet.gear.weapon)
	want(int(q.lost) == 1 and Sheet.gear.weapon.id == "sword_04", "a mad one fails, a place is used up and the sword is whole (%s, after %d)" % [q, tries])
	await _draw_to(_in_bag(_place("scroll_clean")), _on_him("weapon"))
	await secs(0.9)
	want(int(Items.scrolls(Sheet.gear.weapon).lost) == 0, "a Clean Page gives the place back")
	Bus.it.refused.disconnect(hear)
	await secs(1.6)
	Sheet.give(Items.make("scroll_might_sure_6"))
	var had := Sheet.count("scroll_might_sure_6")
	await _draw_to(_in_bag(_place("scroll_might_sure_6")), _on_him("weapon"))
	Ui.close()
	await secs(1.2)
	want(Sheet.count("scroll_might_sure_6") == had, "shut while it is read: broken off, and he has it still")
	await _show("character")
	await _show("bag")

## At Dale's real stalls, as he meets them.
func _real_stall() -> void:
	Ui.close()
	Sheet.give(Items.make("warrior_chest_07"))
	Trade.open("pim")
	await secs(0.5)
	await _frames(3)
	if not want("shop" in Ui.shown and "bag" in Ui.shown, "Pim's stall is open"): return
	var had := Sheet.coins
	await _right(_in_bag(_place("warrior_chest_07")))
	want(_place("warrior_chest_07") < 0 and Sheet.coins > had, "a right click sells to Pim (%d coins)" % (Sheet.coins - had))
	want(Sheet.gear.get("chest", {}).get("id", "") != "warrior_chest_07", "and does not put it on")
	var row: Array = Ui.get_panel("shop").find_children("*", "Button", true, false).filter(func(q: Button) -> bool: return q.has_meta("words") and not q.is_queued_for_deletion())
	Sheet.coins = 5000
	click(row[0].get_global_rect().get_center())
	await _frames(3)
	want(Sheet.coins < 5000, "and a click buys of him (%d coins)" % (5000 - Sheet.coins))
	Ui.close()
	# with no seller there: words, and no fault
	Ui.shop({"title": "", "sells": []})
	await secs(0.2)
	var stone: String = Data.table("quests").things.keys()[0]      # a thing for a quest
	Sheet.give(Items.make(stone))
	await _right(_in_bag(_place(stone)))
	want(_place(stone) >= 0, "what nobody buys stays, and that is said")
	for i in Sheet.bag.size(): if UiBagTools.item(i).get("id", "") == stone: Sheet.bag[i] = {}
	Ui.close()

func _stall() -> void:
	Ui.close()
	Ui.shop({"title": "Edda's Smithy", "words": "Iron, honestly priced", "sells": [{"item": Items.make("food_2")}]})
	await secs(0.5)
	await _frames(3)
	if not want("shop" in Ui.shown and "bag" in Ui.shown, "the stall is open and his bags beside it"): return
	var i := _place("warrior_chest_06")
	var worth := int(UiBagTools.item(i).get("worth", 0))
	var had := Sheet.coins
	await _right(_in_bag(i))
	want(_place("warrior_chest_06") < 0 and Sheet.coins == had + worth and worth > 0, "a right click at a stall sells the chest piece for %d" % worth)
	want(Sheet.gear.get("chest", {}).is_empty(), "and does not put it on")
	had = Sheet.coins
	await press_on("Sold by you")
	await secs(0.2)
	await _frames(3)
	var row: Array = Ui.get_panel("shop").find_children("*", "Button", true, false).filter(func(q: Button) -> bool: return q.has_meta("words") and not q.is_queued_for_deletion())
	if want(row.size() == 1, "it lies among what he has sold (%d)" % row.size()):
		click(row[0].get_global_rect().get_center())
		await _frames(3)
		want(_place("warrior_chest_06") >= 0 and Sheet.coins == had - worth, "and a click brings it back for the same")
	await press_on("For sale")
	i = _place("magician_chest_06")
	had = Sheet.coins
	mouse(_in_bag(i))
	await _frames()
	for n in 2:      # a hand that clicks twice
		var e := InputEventMouseButton.new()
		for on: bool in [true, false]:
			e = InputEventMouseButton.new()
			e.button_index = MOUSE_BUTTON_LEFT
			e.pressed = on
			e.double_click = on and n == 1
			e.position = _px(_in_bag(i))
			e.global_position = e.position
			_send(e)
	await _frames()
	want(_place("magician_chest_06") < 0 and Sheet.coins > had, "a double click sells as well")
	Ui.close()

## A hundred times from anywhere to anywhere, with the boards going and coming: no fault, and nothing lost.
func _wild() -> void:
	seed(int(Main.args.get("seed", "3")))
	await _show("character")
	await _show("bag")
	# down on an empty place of the bar, up over the potion: that is no click
	Sheet.set_bar(9, "potion:potion_health_1")
	Sheet.set_bar(8, "")
	if Sheet.count("potion_health_1") == 0: Sheet.give(Items.make("potion_health_1"), 5)
	var drunk := Sheet.count("potion_health_1")
	await _draw_to(_bar(8), _bar(9))
	want(Sheet.count("potion_health_1") == drunk, "a press beside the potion that ends on it drinks nothing")
	var had := _sum()
	var read_ := {}
	var hear := func(i: Dictionary, n: int) -> void: if i.get("kind", "") == "scroll": read_[i.id] = int(read_.get(i.id, 0)) + n
	Bus.it.lost.connect(hear)
	var spots := func() -> Array:
		var o: Array = [_open_place(), Ui.get_panel("character")._hero.get_global_rect().get_center(), Ui.get_panel("bag").get_global_rect().position + Vector2(30, 20)]
		for q in 8: o.append(_in_bag(randi() % Sheet.bag.size()))
		for q: String in ["head", "chest", "legs", "feet", "weapon", "offhand"]: o.append(_on_him(q))
		for q in 4: o.append(_bar(randi() % 24))
		for q in 4: o.append(_on_peg(q))
		return o
	var many := int(Main.args.get("wild", "60"))
	for n in many:
		var L: Array = spots.call()
		var a: Vector2 = L.pick_random()
		var b: Vector2 = L.pick_random()
		if a == b: continue      # that is a click, and a click on a potion drinks it
		await _draw_to(a, b, (func() -> void: Ui.fresh("bag")) if n % 5 == 0 else (func() -> void: tap(KEY_B)) if n % 17 == 3 else Callable())
		if not "bag" in Ui.shown: await _show("bag")
		if not "character" in Ui.shown: await _show("character")
	await secs(1.0)
	Bus.it.lost.disconnect(hear)
	var now := _sum()
	for id: String in read_: had[id] = int(had[id]) - int(read_[id])      # a scroll let go on a piece is read: that is right, and only that may be gone
	var off := []
	for id: String in had: if int(had[id]) != int(now.get(id, 0)): off.append("%s %d, now %d" % [id, had[id], now.get(id, 0)])
	for id: String in now: if not had.has(id): off.append("%s came" % id)
	want(off.is_empty(), "after %d wild drags he has what he had (%d kinds of things; read: %s) %s" % [many, now.size(), read_, off])
