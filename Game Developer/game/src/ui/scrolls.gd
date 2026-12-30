class_name UiScrolls
extends RefCounted
## A scroll laid on a piece: drawn there from the bag, or a right click on it and then a click on the piece (the pointer carries it). While one is in his hand the pieces it fits shine and all else goes dim. Owner: Glenn. The rules are Sheet's (Norm).
## It stays on the pointer as long as there is another of the same; a right click or Esc puts it away.

const LONG := 0.85              ## the moment over the piece, in seconds

static var place := -1          ## where in the bag the scroll lies that hangs on the pointer; -1: none
static var _id := ""
static var _pic: Control = null
static var _moment := {}        ## {"at": Rect2, "took": bool, "words", "t"}
static var _over: Control = null

static func is_scroll(it: Dictionary) -> bool: return it.get("kind", "") == "scroll"

## The scroll in his hand now, drawn or carried; {} when there is none.
static func in_hand() -> Dictionary:
	if place >= 0: return UiBagTools.item(place)
	var v := Ui.it.get_viewport()
	var d: Variant = v.gui_get_drag_data() if v.gui_is_dragging() else null
	return d.item if d is Dictionary and d.get("from", "") == "bag" and is_scroll(d.get("item", {})) else {}

## A place as cells draw it, while a scroll is in his hand.
static func shown(o: Dictionary, it: Dictionary) -> Dictionary:
	if o.is_empty(): return o
	var s := in_hand()
	if s.is_empty(): return o
	if it == s: return o
	o["shine" if Sheet.scroll_fits(s, it) == "" else "dim"] = true
	return o

## The right click on a scroll in the bag.
static func pick(i: int) -> void:
	away()
	place = i
	_id = str(UiBagTools.item(i).get("id", ""))
	_pic = UiCells.carried(UiBagTools.icon(UiBagTools.item(i)), 44.0)
	_pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	Ui.it.over_.add_child(_pic)
	Ui.it.tip.away()
	Snd.play("scroll_read")
	_boards()
	tick(0.0)

static func away() -> void:
	if place < 0: return
	place = -1
	if is_instance_valid(_pic): _pic.queue_free()
	_pic = null
	_boards()

static func _boards() -> void: for n: String in ["bag", "character"]: Ui.fresh(n)

## where: {"bag": place} or {"gear": slot}. at: the piece on the glass, for the moment over it.
static func lay(from: int, where: Dictionary, at: Rect2) -> void:
	if _moment and _moment.t < LONG * 0.6: return      # a hand that clicks twice does not read two
	var scroll := UiBagTools.item(from)
	var it: Dictionary = UiBagTools.item(int(where.bag)) if where.has("bag") else Sheet.gear.get(where.get("gear", ""), {})
	if it.is_empty() or scroll.is_empty(): return
	var said := Items.scroll_said(scroll.id, it)
	var r := Sheet.scroll(from, where)
	if r.why:
		Bus.it.refused.emit(r.why)
		return
	Snd.play("scroll_took" if r.took else "scroll_lost")
	_moment = {"at": at, "took": r.took, "words": said if r.took else "It did not take", "t": 0.0}
	if _over == null or not is_instance_valid(_over):
		_over = Control.new()
		_over.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_over.set_anchors_preset(Control.PRESET_FULL_RECT)
		_over.draw.connect(_draw)
		Ui.it.over_.add_child(_over)
	if UiBagTools.item(place).get("id", "") != _id: away()
	_boards()

static func tick(dt: float) -> void:
	if place >= 0:
		if not "bag" in Ui.shown or UiBagTools.item(place).get("id", "") != _id: away()
		elif is_instance_valid(_pic): _pic.position = Ui.mouse_at + Vector2(16, 18)
	if _moment and is_instance_valid(_over):
		_moment.t += dt
		if _moment.t > LONG * 1.6: _moment = {}
		_over.queue_redraw()

## Light that opens over the piece and its words that rise; or a short grey breath.
static func _draw() -> void:
	if _moment.is_empty(): return
	var r: Rect2 = _moment.at
	var m := r.get_center()
	var k := clampf(_moment.t / LONG, 0.0, 1.0)
	var out := 1.0 - k
	var up := 1.0 - pow(1.0 - k, 3.0)
	if _moment.took:
		var gold := UiLook.hue("coin")
		UiLook.put(_over, "glow", m, r.size.x * (1.6 + 2.2 * up), Color(gold, 0.95 * out))
		for i in 8:
			var a := i * TAU / 8.0 + 0.2
			UiLook.put(_over, "gem", m + Vector2.from_angle(a) * r.size.x * (0.35 + 0.75 * up), 11.0 * out + 2.0, Color(1, 1, 1, out))
		UiBox.nine(_over.get_canvas_item(), "cell_on", r.grow(8.0 * up), Color(gold, out))
	else:
		_over.draw_rect(r.grow(-2.0), Color(0.02, 0.02, 0.08, 0.72 * out))
		for i in 6:
			var a := i * TAU / 6.0 + 0.5
			_over.draw_circle(m + Vector2.from_angle(a) * r.size.x * (0.15 + 0.4 * up) + Vector2(0, -10.0 * up), 5.0 * out, Color(0.55, 0.55, 0.66, 0.55 * out))
	var fade := clampf((LONG * 1.6 - _moment.t) * 3.0, 0.0, 1.0)
	UiLook.write(_over, str(_moment.words), Vector2(m.x, r.position.y - 8.0 - 20.0 * up), 18, Color(UiLook.hue("good" if _moment.took else "dim"), fade), UiLook.strong, 0.5, 3.5)

## Five small stars: gold it took, dark it failed, hollow it is free. s: Items.scrolls(item). Drawn from the left, their middle at at.y.
static func stars(c: CanvasItem, at: Vector2, s: Dictionary, w := 15.0) -> void:
	for i in 5:
		var m := at + Vector2(w * 0.5 + i * (w + 3.0), 0)
		var took: bool = i < s.took.size()
		var lost: bool = not took and i < s.took.size() + int(s.lost)
		var p := _star(m, w * 0.5)
		if took:
			c.draw_colored_polygon(p, UiLook.hue("coin"))
			c.draw_colored_polygon(_star(m + Vector2(-0.4, -0.8), w * 0.27), Color(1, 0.97, 0.80))
		elif lost: c.draw_colored_polygon(p, Color(0.30, 0.29, 0.38))
		c.draw_polyline(p + PackedVector2Array([p[0]]), Color("8a6420") if took else Color(0.05, 0.05, 0.12) if lost else Color(0.72, 0.78, 1.0, 0.85), 1.2, true)
		if lost: c.draw_polyline(PackedVector2Array([m + Vector2(-0.5, -1.0) * w * 0.4, m + Vector2(0.16, -0.25) * w * 0.4, m + Vector2(-0.2, 0.2) * w * 0.4, m + Vector2(0.4, 0.9) * w * 0.4]), Color(0.03, 0.03, 0.09), 1.8, true)      # a crack

static func _star(m: Vector2, r: float) -> PackedVector2Array:
	var p := PackedVector2Array()
	for i in 10: p.append(m + Vector2.from_angle(-PI * 0.5 + i * PI * 0.2) * (r if i % 2 == 0 else r * 0.48))
	return p
