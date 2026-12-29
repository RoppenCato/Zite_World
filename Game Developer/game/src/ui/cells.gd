class_name UiCells
extends Control
## Places for things, side by side: a bag, a shop, what he wears, a row of powers. It draws them, tells what the pointer is on (the thing's card comes by itself), and things are drawn from one place to another.
##
##     var c := cells(8, 40, func(i): return Bag.at(i))        # columns, how many, what lies in each: {} or a thing's row (card.gd), with "n" how many, "on" lit, "dim" out of reach, "left" and "of" its waiting time
##     c.press = func(i): ...                                  # the left button, or a finger
##     c.use = func(i): ...                                    # the right button, a double press
##     c.carry = "bag"                                         # its things can be drawn away; what is given with them: {"from": "bag", "i": 3, "q": row}
##     c.take = func(i, d): Bag.move(d.i, i)                   # a thing is let go here; c.takes = func(i, d) -> bool says whether it may
##     c.acts = func(i): return [["Wear", func(): ...]]        # on a phone: the buttons under its card
## empty: the pictures of what goes there, drawn faintly. labels: a small word in each corner (keys).

var columns := 8
var count := 0
var of: Callable
var px := 54.0
var sep := 5.0
var press := Callable()
var use := Callable()
var carry := ""
var gives := Callable()            ## func(i) -> Dictionary: more that goes with what is drawn away
var take := Callable()
var takes := Callable()
var acts := Callable()
var empty: Array = []
var labels: Array = []
var chosen := -1
var _over := -1
var _held := -1

func _init(columns_: int, count_: int, of_: Callable) -> void:
	columns = columns_
	count = count_
	of = of_
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_exited.connect(func() -> void:
		_over = -1
		if not Ui.touching: Ui.it.tip.away())

func _get_minimum_size() -> Vector2: return Vector2(columns * (px + sep) - sep, ceilf(count / float(columns)) * (px + sep) - sep)

func room(w: float, small := 44.0, most := 60.0) -> UiCells:      ## as large as fits in so wide a place
	px = clampf(floorf((w + sep) / columns - sep), small, most)
	update_minimum_size()
	return self

func rect(i: int) -> Rect2: return Rect2(Vector2(i % columns, i / columns) * (px + sep), Vector2(px, px))

func at(p: Vector2) -> int:
	for i in count: if rect(i).grow(sep * 0.5).has_point(p): return i
	return -1

func _process(_dt: float) -> void: if is_visible_in_tree(): queue_redraw()

func _draw() -> void:
	for i in count:
		var q: Dictionary = of.call(i)
		draw_place(self, rect(i), q, i == _over or i == chosen, empty[i] if i < empty.size() else "", labels[i] if i < labels.size() else "", i == _held)

## One place with what lies in it, drawn anywhere: the belt is drawn with it too.
static func draw_place(c: CanvasItem, r: Rect2, q: Dictionary, over := false, faint := "", label := "", away := false) -> void:
	UiLook.lay(c, "cell", r)
	var mid := r.get_center()
	var kind := str(q.get("hue", q.get("rare", "")))
	if q.is_empty() or away:
		if faint: UiLook.draw_icon(c, faint, mid, r.size.x * 0.62, Color(0.75, 0.75, 0.8, 0.34))
	else:
		if kind and kind != "common":
			var g := UiLook.hue(kind)
			c.draw_rect(r.grow(-r.size.x * 0.1), Color(g, 0.20))
			c.draw_rect(r.grow(-r.size.x * 0.085), Color(g, 0.85), false, 1.6)
		UiLook.draw_icon(c, q.get("icon", ""), mid, r.size.x * 0.80, Color(0.5, 0.5, 0.55, 0.65) if q.get("dim", false) else Color.WHITE)
		var left := float(q.get("left", 0.0))
		if left > 0.0:
			var k := clampf(left / maxf(float(q.get("of", left)), 0.01), 0.0, 1.0)
			_sweep(c, r.grow(-r.size.x * 0.08), k)
			UiLook.write(c, "%d" % ceili(left) if left >= 1.0 else "%.1f" % left, mid + Vector2(0, 7), 20, UiLook.hue("hud"), UiLook.strong, 0.5, 3.0)
		var n := int(q.get("n", 1))
		if n > 1 or q.has("n") and n == 0: UiLook.write(c, str(n), r.end - Vector2(5, 6), 15, UiLook.hue("hud") if n else UiLook.hue("bad"), UiLook.strong, 1.0, 2.5)
	if over or q.get("on", false): UiLook.lay(c, "cell_on", r)
	if label: UiLook.write(c, label, r.position + Vector2(5, 14), 12, UiLook.hue("hud", 0.9), UiLook.strong, 0.0, 2.0)

## The dark that turns away from it as a clock's hand while it waits.
static func _sweep(c: CanvasItem, r: Rect2, k: float) -> void:
	var m := r.get_center()
	var h := r.size.x * 0.5
	var p := PackedVector2Array([m])
	var n := maxi(3, ceili(k * 24.0))
	for i in n + 1:
		var a := -PI * 0.5 + TAU * (1.0 - k * (1.0 - i / float(n)))
		var d := Vector2(cos(a), sin(a))
		p.append(m + d * h / maxf(absf(d.x), absf(d.y)))
	if k > 0.004: c.draw_colored_polygon(p, Color(0, 0, 0, 0.62))

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		var i := at(e.position)
		if i != _over and not Ui.touching:
			_over = i
			var q: Dictionary = of.call(i) if i >= 0 else {}
			if q.is_empty(): Ui.it.tip.away()
			else: Ui.card(q)
	elif e is InputEventMouseButton:
		var i := at(e.position)
		if i < 0: return
		accept_event()
		var q: Dictionary = of.call(i)
		if e.button_index == MOUSE_BUTTON_RIGHT and e.pressed or e.double_click and e.button_index == MOUSE_BUTTON_LEFT and not Ui.touching:
			Ui.it.tip.away()
			_over = -1
			if use.is_valid() and not q.is_empty(): use.call(i)
		elif e.button_index == MOUSE_BUTTON_LEFT and not e.pressed and _held < 0:
			if press.is_valid(): press.call(i)
			if Ui.touching and not q.is_empty(): Ui.it.tip.lay(q, acts.call(i) if acts.is_valid() else [], get_global_transform() * rect(i))

func _get_drag_data(p: Vector2) -> Variant:
	var i := at(p)
	var q: Dictionary = of.call(i) if i >= 0 else {}
	if carry == "" or q.is_empty(): return null
	Ui.it.tip.away()
	var pic := Control.new()
	pic.draw.connect(func() -> void: UiLook.draw_icon(pic, q.get("icon", ""), Vector2.ZERO, px, Color(1, 1, 1, 0.92)))
	set_drag_preview(pic)
	_held = i
	Snd.play("take", 0.4)
	var d := {"from": carry, "i": i, "q": q}
	if gives.is_valid(): d.merge(gives.call(i), true)
	return d

func _can_drop_data(p: Vector2, d: Variant) -> bool:
	var i := at(p)
	return i >= 0 and d is Dictionary and d.has("from") and take.is_valid() and (not takes.is_valid() or takes.call(i, d))

func _drop_data(p: Vector2, d: Variant) -> void:
	take.call(at(p), d)
	Snd.play("lay", 0.5)

func _notification(what: int) -> void: if what == NOTIFICATION_DRAG_END: _held = -1
