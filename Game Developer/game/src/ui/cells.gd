class_name UiCells
extends Control
## Places for things, side by side: the bags, what he wears, a page of the spellbook, a row at a stall. It draws them, shows the card of the one under the pointer, and things are drawn from one place to another. Owner: Glenn.
##
##     var c := cells(8, 48, func(i): return UiBagTools.cell(i))      # columns, how many, what lies in each: {} or {"icon", "n" how many, "rarity", "dim" (true: grey), "left" and "of" its wait, "on" lit, "new" a small star, "up" better than what he wears, "sign" at a stall: "quest", "smith", "tailor", "scribe" want it, "coin" it is only to sell}
##     c.card = func(i): return UiCard.item(...)               # its card (card.gd)
##     c.press = func(i): ...                                  # the left button
##     c.use = func(i): ...                                    # the right button, a double press
##     c.carry = "bag"                                         # its things can be drawn away; what goes with them: {"from": "bag", "i": 3, "id": icon's id} and what c.gives(i) adds
##     c.take = func(i, d): move(d.i, i)                       # a thing is let go here;  c.takes = func(i, d) -> bool says whether it may
## empty: the signs of what goes there, drawn faintly. labels: a small word in a corner. It is drawn when the pointer moves on it and when somebody says fresh().

var columns := 8
var count := 0
var of: Callable
var px := 50.0:
	set(v):
		px = v
		update_minimum_size()
var sep := 4.0:
	set(v):
		sep = v
		update_minimum_size()
var card := Callable()
var press := Callable()
var use := Callable()
var carry := ""
var gives := Callable()
var take := Callable()
var takes := Callable()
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
		queue_redraw()
		Ui.it.tip.away(self))

func _get_minimum_size() -> Vector2: return Vector2(columns * (px + sep) - sep, ceilf(count / float(columns)) * (px + sep) - sep)
func glass_rect(i: int) -> Rect2: return get_global_transform() * rect(i)
func rect(i: int) -> Rect2: return Rect2(Vector2(i % columns, i / columns) * (px + sep), Vector2(px, px))

func at(p: Vector2) -> int:
	for i in count: if rect(i).grow(sep * 0.5).has_point(p): return i
	return -1

## Something lies there that a right click uses: then the button does not turn the eye (Ui._input).
func takes_right(p: Vector2) -> bool:
	var i := at(get_global_transform().affine_inverse() * p)
	return i >= 0 and use.is_valid() and not (of.call(i) as Dictionary).is_empty()

## What lies there has changed.
func fresh() -> void:
	queue_redraw()
	if _over >= 0: _tell()

func _tell() -> void:
	var q: Dictionary = of.call(_over) if _over >= 0 and _over < count else {}
	if q.is_empty() or not card.is_valid(): Ui.it.tip.away(self)
	else: Ui.it.tip.lay(card.call(_over), self)

func _draw() -> void:
	for i in count:
		draw_place(self, rect(i), of.call(i), i == _over or i == chosen, empty[i] if i < empty.size() else "", labels[i] if i < labels.size() else "", i == _held)

## One place with what lies in it, drawn anywhere: the bars are drawn with it too.
static func draw_place(c: CanvasItem, r: Rect2, q: Dictionary, over := false, faint := "", label := "", away := false) -> void:
	var to := c.get_canvas_item()
	UiBox.nine(to, "cell", r)
	var k := r.size.x / 50.0
	if q.is_empty() or away:
		if faint: Icons.draw_sign(c, faint, r.get_center(), r.size.x * 0.56, Color(0.55, 0.65, 1.0, 0.28))
	else:
		var i := r.grow(-2.6 * k)
		var tint: Color = q.get("tint", Color.WHITE)
		if q.get("dim", false): tint = Color(0.40, 0.42, 0.52)
		Icons.draw(c, str(q.get("icon", "")), i, tint)
		var rarity := str(q.get("rarity", ""))
		if rarity and rarity != "common": UiBox.nine(to, "cell_rim", r, Items.COLOURS.get(rarity, Color.WHITE))
		else: UiBox.nine(to, "cell_rim", r, Color(0.62, 0.70, 0.95, 0.75))
		var left := float(q.get("left", 0.0))
		if left > 0.0:
			sweep(c, i, clampf(left / maxf(float(q.get("of", left)), 0.01), 0.0, 1.0))
			if float(q.get("of", left)) > 1.6: UiLook.write(c, UiLook.time(left), r.get_center() + Vector2(0, 7 * k), roundi((20.0 if left < 90.0 else 17.0) * k), UiLook.hue("swing") if left > 3.0 else UiLook.hue("bad"), UiLook.strong, 0.5, 3.0)
		var n := int(q.get("n", 1))
		if n > 1 or q.get("counts", false): UiLook.write(c, str(n), r.end - Vector2(5, 6) * k, roundi(14 * k), UiLook.hue("hud") if n else UiLook.hue("bad"), UiLook.strong, 1.0, 2.5)
		if int(q.get("plus", 0)) > 0: UiLook.write(c, "+%d" % int(q.plus), Vector2(r.end.x - 4 * k, r.position.y + 14 * k), roundi(13 * k), UiLook.hue("coin"), UiLook.strong, 1.0, 2.5)
		if q.get("shine", false): UiBox.nine(to, "cell_on", r.grow(2.0 * k), UiLook.hue("coin"))
		if q.get("new", false): UiLook.put(c, "gem", r.position + Vector2(8, 11) * k, 9.0 * k)
		if q.get("sign", ""): _sign(c, str(q.sign), Vector2(r.position.x + 10.0 * k, r.end.y - 10.0 * k), k)
		if q.get("up", false): arrow(c, r.position + Vector2(10, 10) * k, 9.0 * k)
	if over or q.get("on", false): UiBox.nine(to, "cell_on", r, UiLook.hue("head"))
	if label: UiLook.write(c, label, r.position + Vector2(5, 13) * k, roundi(12 * k), UiLook.hue("hud", 0.92), UiLook.strong, 0.0, 2.2)

## The small green arrow: better than what he wears. Always from inside a drawing, never by a cell's signal `draw`: that comes before the cell draws itself, and lay under it unseen.
static func arrow(c: CanvasItem, p: Vector2, s := 9.0, a := 1.0) -> void:
	c.draw_circle(p, s, Color(DISC, DISC.a * a), true, -1.0, true)
	var l := PackedVector2Array()
	for q: Vector2 in [Vector2(0, -0.70), Vector2(0.66, 0.02), Vector2(0.27, 0.02), Vector2(0.27, 0.62), Vector2(-0.27, 0.62), Vector2(-0.27, 0.02), Vector2(-0.66, 0.02), Vector2(0, -0.70)]: l.append(p + q * s)
	c.draw_colored_polygon(l.slice(0, 7), Color(UP, a))
	c.draw_polyline(l, Color(UP, a), 0.8, true)

const UP := Color("7dff7a")
const DISC := Color(0.02, 0.03, 0.10, 0.88)      ## under every small sign: the pictures have all colours, the arrow's too
const SIGN := {"quest": ["mark", "coin"], "smith": ["hammer", "hud"], "tailor": ["needle", "hud"], "scribe": ["quill", "hud"], "coin": ["coin", "coin"]}      ## the makers' as on the small map

static func _sign(c: CanvasItem, n: String, p: Vector2, k: float) -> void:
	c.draw_circle(p, 9.0 * k, DISC, true, -1.0, true)
	Icons.draw_sign(c, SIGN[n][0], p, (14.0 if n in ["quest", "coin"] else 17.0) * k, UiLook.hue(SIGN[n][1]))

## The dark that turns away from it as a clock's hand while it waits.
static func sweep(c: CanvasItem, r: Rect2, k: float) -> void:
	if k <= 0.004: return
	if k >= 0.999: return c.draw_rect(r, Color(0.01, 0.02, 0.08, 0.66))
	var m := r.get_center()
	var h := r.size.x * 0.5
	var p := PackedVector2Array([m])
	var n := maxi(3, ceili(k * 24.0))
	for i in n + 1:
		var a := -PI * 0.5 + TAU * (1.0 - k * (1.0 - i / float(n)))
		var d := Vector2(cos(a), sin(a))
		p.append(m + d * h / maxf(absf(d.x), absf(d.y)))
	c.draw_colored_polygon(p, Color(0.01, 0.02, 0.08, 0.66))
	c.draw_line(m, p[1], Color(1, 0.95, 0.75, 0.55), 1.4, true)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		var i := at(e.position)
		if i != _over:
			_over = i
			queue_redraw()
			_tell()
	elif e is InputEventMouseButton:
		var i := at(e.position)
		if i < 0 or e.button_index > MOUSE_BUTTON_RIGHT: return
		accept_event()
		if UiScrolls.place >= 0:      # a scroll hangs on the pointer: it is meant for this piece, or it is put away
			if e.pressed: _scroll_on(i, e.button_index == MOUSE_BUTTON_LEFT)
			return
		var q: Dictionary = of.call(i)
		if e.button_index == MOUSE_BUTTON_RIGHT and e.pressed or e.double_click and e.button_index == MOUSE_BUTTON_LEFT:
			if use.is_valid() and not q.is_empty(): use.call(i)
			fresh()
		elif e.button_index == MOUSE_BUTTON_LEFT and not e.pressed and _held < 0 and press.is_valid(): press.call(i)

func _scroll_on(i: int, yes: bool) -> void:
	var d: Dictionary = gives.call(i) if yes and gives.is_valid() and not (of.call(i) as Dictionary).is_empty() else {}
	if carry == "bag" and d and int(d.i) != UiScrolls.place: UiScrolls.lay(UiScrolls.place, {"bag": d.i}, glass_rect(i))
	elif carry == "gear" and d: UiScrolls.lay(UiScrolls.place, {"gear": d.slot}, glass_rect(i))
	else: UiScrolls.away()

func _get_drag_data(p: Vector2) -> Variant:
	if UiScrolls.place >= 0: return null
	var i := at(p)
	var q: Dictionary = of.call(i) if i >= 0 else {}
	if carry == "" or q.is_empty(): return null
	var d := {"from": carry, "i": i, "id": str(q.get("icon", ""))}
	if gives.is_valid(): d.merge(gives.call(i), true)
	if d.get("id", "") == "": return null
	set_drag_preview(carried(str(d.get("icon", d.id)), px))
	_held = i
	queue_redraw()
	Ui.it.tip.away()
	Ui.sound("drag")
	return d

## What hangs on the pointer while a thing is carried.
static func carried(id: String, w: float) -> Control:
	var pic := Control.new()
	pic.draw.connect(func() -> void:
		UiBox.nine(pic.get_canvas_item(), "shadow", Rect2(-w * 0.5 - 14, -w * 0.5 - 14, w + 28, w + 28))
		UiLook.draw_icon(pic, id, Vector2.ZERO, w * 0.94)
		UiBox.nine(pic.get_canvas_item(), "cell_rim", Rect2(-w * 0.5, -w * 0.5, w, w), UiLook.hue("metal")))
	return pic

func _can_drop_data(p: Vector2, d: Variant) -> bool:
	var i := at(p)
	return i >= 0 and d is Dictionary and d.has("from") and take.is_valid() and (not takes.is_valid() or takes.call(i, d))

func _drop_data(p: Vector2, d: Variant) -> void:
	take.call(at(p), d)
	Ui.sound("drop")

func _notification(what: int) -> void:
	if what in [NOTIFICATION_DRAG_BEGIN, NOTIFICATION_DRAG_END] and carry in ["bag", "gear"]: queue_redraw()      # a scroll lets shine what it fits
	if what == NOTIFICATION_DRAG_END and _held >= 0:
		_held = -1
		queue_redraw()
