extends UiPanel
## The Book of Beasts: who lives in each land, as pictures; how many he has felled; and of each one where it lives and what it drops. A page for each land (creatures at the left, bosses at the right), one for a creature by itself, one for what he searches.
## what: {"mob": id} opens at that one, {"item": id} at whoever drops that thing, {"find": "gloves"} at what is written. Parts: beasts_lore.gd (what it knows), beasts_tile.gd (one picture), beasts_stage.gd (the ground of every page), beasts_page.gd (one creature),
## beasts_figure.gd (alive). Owner: Vera.

const HUES := {"sunblossom": "b9e27a", "moonwhisper": "b79cff", "dragonspine": "a9cdf5", "goldsands": "ffcf7d", "mistveil": "9fdcae", "frostfang": "a6e6ff", "stormcoast": "86d3d6", "evernight": "b692ff"}
const EACH := 10                    ## so many found stand on a page

var page := "land"                  ## land, one, find
var land := ""
var one := ""
var found: Array = []
var words := ""                     ## what he searches, or the name of the thing it was opened with
var thing := ""                     ## the thing he asked for: it shines on the page of whoever leaves it
var from := 0
var tiles: Array[UiBeastTile] = []
var stage: UiBeastStage
var _tabs: HBoxContainer
var _field: LineEdit
var _keep := false                  ## he only went to look at the map
var _open := false
var _side: PanelContainer
var _more: Array[Button] = []

func make() -> void:
	heading = "The Book of Beasts"
	wide = 1240.0
	place = "mid"
	pauses = false
	sound = "book_open"
	shuts = "book_close"
	_tabs = begin_row(6)
	for l: Dictionary in UiBeastLore.lands():
		var b := button(l.short, func() -> void:
			_field.text = ""
			to_land(l.id), "Chip", "page")
		b.toggle_mode = true
		b.set_meta("land", l.id)
		b.add_theme_font_size_override("font_size", 15)
		b.draw.connect(func() -> void: _star(b))
	fill()
	_field = LineEdit.new()
	_field.placeholder_text = "Gloves, 20, copper ..."
	_field.custom_minimum_size = Vector2(218, 0)
	_field.max_length = 30
	_field.add_theme_font_size_override("font_size", 16)
	_field.clear_button_enabled = true
	_field.text_changed.connect(_search)
	_field.text_submitted.connect(func(_t: String) -> void: _field.release_focus())
	_field.focus_entered.connect(func() -> void:      # what he writes is not meant for his feet: the world waits so long
		pauses = true
		if Main.it and Main.it.hands: Main.it.hands.drop())
	_field.focus_exited.connect(func() -> void: pauses = false)
	_field.gui_input.connect(func(e: InputEvent) -> void: if e.is_action_pressed("ui_cancel"):
		_field.release_focus()
		_field.accept_event())
	put(_field)
	end()
	stage = UiBeastStage.new()
	stage.resized.connect(func() -> void: _lay())
	put(stage)
	gui_input.connect(func(e: InputEvent) -> void: if e is InputEventMouseButton: _field.release_focus())

## A land where somebody new waits to be looked at has a small star; one that is known to the last has its crystal.
func _star(b: Button) -> void:
	var L := UiBeastLore.of_land(str(b.get_meta("land")))
	if UiBeastLore.news().any(func(q: String) -> bool: return q in L):
		UiLook.put(b, "glow", Vector2(b.size.x - 7.0, 6.0), 40.0, Color(1.0, 0.85, 0.4, 0.8))
		Icons.draw_sign(b, "star", Vector2(b.size.x - 7.0, 6.0), 17.0, UiLook.hue("quest"))
	elif L.all(func(q: String) -> bool: return UiBeastLore.known(q)): UiLook.put(b, "gem", Vector2(b.size.x - 6.0, 5.0), 13.0)

func fit() -> void:
	var was := pauses
	pauses = false              # it does not move when he begins to write
	stage.custom_minimum_size.y = clampf(Ui.stage().size.y - 34.0 - LOW - _pad().y - 44.0 - 50.0, 420.0, 660.0)
	super.fit()
	pauses = was

func fresh() -> void:
	var q: Dictionary = what if what is Dictionary else {}
	what = null
	if q.has("mob"): to_one(str(q.mob))
	elif q.has("item"): to_thing(str(q.item))
	elif q.has("find"):
		_field.text = str(q.find)
		_search(_field.text)
	elif not _open and not _keep:
		_field.text = ""
		to_land(_first())
	elif _open:
		for t in tiles: t.again()
		for b: Node in _tabs.get_children(): if b is Button: b.queue_redraw()
		stage.queue_redraw()
	else: _lay()
	_open = true
	_keep = false

## Where somebody new waits to be seen; else the land he stands in; else the one of his level.
func _first() -> String:
	var here := str(Ui.place.zone)
	var N := UiBeastLore.news()
	if N: return here if N.any(func(q: String) -> bool: return UiBeastLore.land(q) == here) else UiBeastLore.land(N[-1])
	var best := ""
	for l: Dictionary in UiBeastLore.lands():
		if l.id == here: return here
		if best == "" or int(l.levels[0]) <= Sheet.level: best = l.id
	return best

func gone() -> void:
	_open = false
	pauses = false
	stage.show_one("")
	UiBeastLore.let_go(land)
	Ui.it.tip.away()

# ---------------------------------------------------------------- the pages

func to_land(id: String) -> void:
	page = "land"
	land = id
	_lay()

func to_one(id: String, for_ := "") -> void:
	if not id in UiBeastLore.all(): return to_land(_first())
	page = "one"
	thing = for_
	one = id
	land = UiBeastLore.land(id)
	_lay()

func to_thing(id: String) -> void:
	page = "find"
	thing = id
	from = 0
	words = str(UiBeastLore.thing(id).name)
	found = UiBeastLore.find_item(id)
	_field.text = ""
	if found.size() == 1: return to_one(found[0].id, id)      # nobody to choose from: where it lives is told at once
	_lay()

func _search(t: String) -> void:
	if t.strip_edges() == "": return to_land(land if land else _first())
	page = "find"
	thing = ""
	from = 0
	words = t.strip_edges()
	words = words.left(1).to_upper() + words.substr(1)
	found = UiBeastLore.find(t)
	_lay()

func to_map(id: String) -> void:
	_keep = true
	Ui.open("map", {"mob": id}, "beasts")

func hue() -> Color: return Color(str(HUES.get(land, "a9c4ff")))

## Lays the page that is open.
func _lay() -> void:
	if stage == null or stage.size.x < 50.0: return
	for t in tiles:
		stage.remove_child(t)
		t.queue_free()
	tiles.clear()
	for b in _more: b.queue_free()
	_more.clear()
	if _side:
		stage.remove_child(_side)
		_side.queue_free()
		_side = null
	Ui.it.tip.away()
	for b: Node in _tabs.get_children(): if b is Button:
		(b as Button).set_pressed_no_signal(page != "find" and b.get_meta("land") == land)
		b.queue_redraw()
	stage.land = land if land else _first()
	stage.hue = hue()
	stage.page = page
	stage.title = ""
	stage.words = ""
	stage.show_one(one if page == "one" else "")
	match page:
		"land": _lay_land()
		"one": _lay_one()
		"find": _lay_find()
	stage.queue_redraw()

func _tile(id: String, r: Rect2, great := false, things := []) -> void:
	var t := UiBeastTile.new(id, Color(str(HUES.get(UiBeastLore.land(id), "a9c4ff"))) if things else hue(), great)
	t.things = things
	t.place = page == "find" and thing != ""
	t.position = r.position.round()
	t.size = r.size.round()
	t.pressed.connect(func(q: String) -> void:
		Ui.sound("page")
		to_one.call_deferred(q, thing if page == "find" else ""))
	stage.add_child(t)
	tiles.append(t)

const HEAD := 62.0

func _lay_land() -> void:
	var L: Dictionary = {}
	for l: Dictionary in UiBeastLore.lands(): if l.id == land: L = l
	stage.title = str(L.name)
	stage.words = "Level %d to %d" % L.levels
	var s := stage.size
	var fold := roundf(s.x * 0.56)      # the bosses have the larger half for each of them
	stage.fold = fold
	var mobs: Array = L.mobs + ([L.rare] if L.rare else [])
	_rows(mobs, Rect2(14.0, HEAD, fold - 30.0, s.y - HEAD - 6.0), 3 if mobs.size() <= 6 else 4)
	var B: Array = L.bosses
	var r := Rect2(fold + 16.0, HEAD, s.x - fold - 30.0, s.y - HEAD - 6.0)
	if B.size() >= 3:      # the great one of the land by itself below
		var h := roundf(r.size.y * 0.46)
		for i in 2: _tile(B[i], Rect2(r.position.x + i * r.size.x * 0.5, r.position.y, r.size.x * 0.5, h), true)
		_tile(B[2], Rect2(r.position.x, r.position.y + h, r.size.x, r.size.y - h), true)
	else: for i in B.size(): _tile(B[i], Rect2(r.position.x, r.position.y + i * r.size.y / B.size(), r.size.x, r.size.y / B.size()), true)

func _rows(ids: Array, r: Rect2, cols: int, things := [], least := 2) -> void:
	var rows := ceili(ids.size() / float(cols))
	var w := r.size.x / cols
	var h := r.size.y / maxi(rows, least)
	for i in ids.size():
		var in_row := mini(cols, ids.size() - i / cols * cols)
		_tile(ids[i], Rect2(r.position.x + (r.size.x - in_row * w) * 0.5 + (i % cols) * w, r.position.y + i / cols * h, w, h), false, things[i] if things else [])

func _lay_find() -> void:
	stage.thing = thing
	stage.title = words
	var n := found.size()
	stage.words = "Nobody leaves that" if n == 0 else ""
	var some := found.slice(from, from + EACH)
	_rows(some.map(func(q: Dictionary) -> String: return q.id), Rect2(26.0, HEAD, stage.size.x - 52.0, stage.size.y - HEAD - (6.0 if some.size() > 3 else 60.0)), 5 if some.size() > 3 else 3, some.map(func(q: Dictionary) -> Array: return q.things if q.things else [""]), 2 if some.size() > 3 else 1)      # two or three stand large
	if from > 0: _arrow(-1, stage.size.y * 0.5, func() -> void:
		from -= EACH
		_lay.call_deferred())
	if from + EACH < n: _arrow(1, stage.size.y * 0.5, func() -> void:
		from += EACH
		_lay.call_deferred())

## A page on, a page back.
func _arrow(way: int, y: float, act: Callable, right := 0.0) -> void:
	var b := _loose("", act)
	b.custom_minimum_size = Vector2(34, 54)
	b.size = Vector2(34, 54)
	b.position = Vector2(10.0 if way < 0 else (right if right > 0.0 else stage.size.x) - 44.0, y - 27.0).round()
	b.draw.connect(func() -> void:
		var m := b.size * 0.5
		b.draw_polyline(PackedVector2Array([m + Vector2(-4 * way, -10), m + Vector2(5 * way, 0), m + Vector2(-4 * way, 10)]), UiLook.hue("head"), 3.0, true))

## A button that stands on the ground itself, not in a row.
func _loose(words_: String, act: Callable) -> Button:
	into = body
	var b := button(words_, act, "Chip", "page")
	body.remove_child(b)
	stage.add_child(b)
	_more.append(b)
	return b

func _lay_one() -> void:
	var s := stage.size
	var fold := roundf(s.x * 0.58)
	stage.fold = fold
	var L := UiBeastLore.of_land(land)
	var i := L.find(one)
	for way: int in [-1, 1]: _arrow(way, s.y * 0.52, func() -> void:
		to_one.call_deferred(L[posmod(i + way, L.size())]), fold)
	var b := _loose("All of %s" % UiBeastLore.lands().filter(func(l: Dictionary) -> bool: return l.id == land)[0].short, func() -> void: to_land.call_deferred(land))
	b.position = Vector2(12.0, s.y - 48.0)
	_side = PanelContainer.new()
	_side.theme_type_variation = "Low"
	stage.add_child(_side)
	_side.position = Vector2(fold, 12.0)
	_side.size = Vector2(s.x - fold - 12.0, s.y - 24.0)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 7)
	_side.add_child(v)
	into = v
	UiBeastPage.lay(self, one)
	into = body

func tick(dt: float) -> void:
	for t in tiles: t.tick(dt)
	stage.tick(dt)
	UiBeastLore.read_on()
	for b: Node in _tabs.get_children(): if b is Button and UiBeastLore.news(): b.queue_redraw()
