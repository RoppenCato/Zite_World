extends UiPanel
## The spellbook: every ability of his class by its school, with its rank; those still to come grey, with the level they come at. Drawn onto the bars, or put on the next free place by a right click. Owner: Glenn.

const TABS := {"magician": [["fire", "Fire", "flame"], ["frost", "Frost", "snow"], ["thunder", "Thunder", "bolt"], ["other", "Arcane", "star"], ["mounts", "Mounts", "mount"]],
	"warrior": [["blows", "Blows", "sword"], ["round", "Sweeps", "whirl"], ["self", "Cries and guards", "horn"], ["other", "Always", "book"], ["mounts", "Mounts", "mount"]]}

var tab := ""
var _seen := {}
var _tabs: Array[Button] = []

func make() -> void:
	heading = "Spellbook"
	wide = 560.0
	tall = 470.0
	place = "left"
	pauses = false
	sound = "book_open"
	shuts = "book_close"

## In which part of the book an ability stands.
static func part(a: Dictionary) -> String:
	if a.get("kind", "") == "passive": return "other"
	if a.get("cls", "") == "magician": return a.school if a.get("school", "") in ["fire", "frost", "thunder"] else "other"
	return "self" if a.get("aim", "") in ["self", "free"] else "round" if a.get("aim", "") in ["round", "place", "line"] else "blows"

func fresh() -> void:
	var T: Array = TABS.get(Sheet.cls, [])
	if not T.any(func(q: Array) -> bool: return q[0] == tab): tab = T[0][0]
	var roll := _scroll.scroll_vertical
	clear()
	var r := begin_row(6)
	r.alignment = BoxContainer.ALIGNMENT_CENTER
	for q: Array in T:
		var b := button("      " + q[1], func() -> void:
			tab = q[0]
			fresh.call_deferred(), "Chip", "page")
		b.toggle_mode = true
		b.button_pressed = q[0] == tab
		b.draw.connect(func() -> void: Icons.draw_sign(b, q[2], Vector2(24, b.size.y * 0.5), 22.0, UiLook.hue(q[0]) if Rules.SCHOOLS.has(q[0]) else UiLook.hue("head")))
	end()
	var L := []
	for id: String in Data.table("abilities"):
		var a: Variant = Data.table("abilities")[id]
		if a is Dictionary and a.get("cls", "") == Sheet.cls and part(a) == tab: L.append(id)
	var at := func(id: String) -> int:
		var a := Rules.ability(id)
		return (100 if a.has("talent") else 0) + int(a.ranks[0].get("level", 1)) if a.get("ranks", []) and a.ranks[0] is Dictionary else 200
	L.sort_custom(func(a: String, b: String) -> bool: return at.call(a) < at.call(b))
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 10)
	g.add_theme_constant_override("v_separation", 8)
	put(g)
	if tab == "mounts":      # Dale's: which he has, which comes when he calls, and what is still to come
		g.columns = 1
		for id: String in Mounts.ALL: g.add_child(Ride.new(id, self))
		note("The one you click comes when you call (%s). You may draw them to your bars as well." % Ui.key_of("mount"), "Small").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		return
	for id: String in L:
		var s := Spell.new(id)
		g.add_child(s)
	if L.is_empty(): note("The pages are empty yet.")
	note("Draw a spell to your bars, or right click it: it takes the next free place.", "Small").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_scroll.set_deferred("scroll_vertical", roll)

## One mount on the page.
class Ride extends Control:
	const H := 76.0
	var id := ""
	var his := false
	var _on := false
	var _book: Control
	func _init(id_: String, book: Control) -> void:
		id = id_
		_book = book
		his = Mounts.owned.has(id)
		custom_minimum_size = Vector2(230, H)
		size_flags_horizontal = Control.SIZE_EXPAND_FILL
		set_meta("words", str(Mounts.row(id).name))
		mouse_entered.connect(func() -> void:
			_on = true
			queue_redraw())
		mouse_exited.connect(func() -> void:
			_on = false
			queue_redraw())
	func _draw() -> void:
		var r := Mounts.row(id)
		var comes := his and Mounts.best() == id
		UiLook.lay(self, "line_over" if _on and his else "line", Rect2(Vector2.ZERO, size))
		UiCells.draw_place(self, Rect2(6, 6, H - 12, H - 12), {"icon": id, "dim": not his})
		UiLook.write_in(self, r.name, Vector2(H + 8, 32), size.x - H - 180, 19, Items.COLOURS.get(r.rarity, Color.WHITE) if his else UiLook.hue("dim"), UiLook.strong, 0.0)
		UiLook.write_in(self, "Runs %s" % Mounts.how_fast(id), Vector2(H + 8, 55), size.x - H - 180, 15, UiLook.hue("text" if his else "dim"), UiLook.soft, 0.0)
		UiLook.write(self, "Comes when you call" if comes else "" if his else "Waits for you at level %d" % int(r.level) if Sheet.level < int(r.level) else "Waits for you: see your quests", Vector2(size.x - 16, 43), 15, UiLook.hue("good" if comes else "dim"), UiLook.soft, 1.0)
	func _gui_input(e: InputEvent) -> void:
		if not (e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]) or not his: return
		accept_event()
		Mounts.choose(id)
		_book.fresh.call_deferred()
	func _get_drag_data(_p: Vector2) -> Variant:
		if not his: return null
		set_drag_preview(UiCells.carried("mount:" + id, UiBars.PX))
		Ui.sound("drag")
		return {"from": "book", "id": "mount:" + id}

## One ability on the page.
class Spell extends Control:
	const H := 60.0
	var id := ""
	var a := {}
	var rank := 0
	var _on := false
	func _init(id_: String) -> void:
		id = id_
		a = Rules.ability(id)
		rank = int(Sheet.known.get(id, 0))
		custom_minimum_size = Vector2(230, H)
		size_flags_horizontal = Control.SIZE_EXPAND_FILL
		mouse_entered.connect(func() -> void:
			_on = true
			queue_redraw()
			Ui.it.tip.lay(UiCard.ability(id, 0, "Right click puts it on a free place" if rank and a.get("kind", "") != "passive" and not id in Sheet.bar else ""), self))
		mouse_exited.connect(func() -> void:
			_on = false
			queue_redraw()
			Ui.it.tip.away(self))
	func _draw() -> void:
		UiLook.lay(self, "line_over" if _on else "line", Rect2(Vector2.ZERO, size))
		UiCells.draw_place(self, Rect2(5, 5, H - 10, H - 10), {"icon": id, "dim": rank == 0})
		var c := UiLook.hue("text") if rank else UiLook.hue("dim")
		UiLook.write_in(self, a.get("name", id), Vector2(H + 5, 26), size.x - H - 12, 17, c, UiLook.strong, 0.0)
		var ranks: Array = a.get("ranks", [])
		var first := int(ranks[0].get("level", 1)) if ranks and ranks[0] is Dictionary else 1
		var w := "Rank %d" % rank if ranks.size() > 1 else "Known"
		var hue := UiLook.hue("dim")
		if rank == 0:
			w = "From a talent" if a.has("talent") else "Level %d" % first
			if a.has("quest") and Sheet.level >= first: w = "From a quest: %s" % UiQuestTools.giver_of(id)
			elif not a.has("talent") and Sheet.level >= first:
				w = "At the trainer"
				hue = UiLook.hue("good")
		elif rank < ranks.size() and Sheet.level >= int(ranks[rank].get("level", 1)) and not a.has("talent") and not a.has("quest"):
			w += ", the next at the trainer"
			hue = UiLook.hue("good")
		elif a.get("kind", "") == "passive":
			var left := UiCard.back(id)
			w += ", always at work" if left <= 0.0 else ", ready in %s" % UiLook.lasts(left)
		UiLook.write_in(self, w, Vector2(H + 5, 46), size.x - H - 12, 14, hue, UiLook.soft, 0.0)
		if id in Sheet.bar: UiLook.put(self, "gem", Vector2(size.x - 11, 15), 9.0)
	func takes_right(_p: Vector2) -> bool: return true
	func _gui_input(e: InputEvent) -> void:
		if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_RIGHT): return
		accept_event()
		if rank == 0 or a.get("kind", "") == "passive": return
		if UiBars.lay_free(id): Ui.sound("drop")
		else: Ui.say("It lies on your bars already" if id in Sheet.bar else "No place is free on your bars", "bad")
	func _get_drag_data(_p: Vector2) -> Variant:
		if rank == 0 or a.get("kind", "") == "passive": return null
		set_drag_preview(UiCells.carried(id, UiBars.PX))
		Ui.it.tip.away()
		Ui.sound("drag")
		return {"from": "book", "id": id}
