class_name UiScrolls
extends RefCounted
## A scroll laid on a piece: drawn there from the bag, or a right click on it and then a click on the piece (the pointer carries it). While one is in his hand the pieces it fits shine and all else goes dim. Owner: Glenn. The rules are Sheet's (Norm).
## It stays on the pointer as long as there is another of the same; a right click or Esc puts it away.

const READ := 0.8               ## so long it is read before it is told whether it took: Melvin, SD's sounds go by it
const LONG := 0.85              ## the answer over the piece, in seconds

static var place := -1          ## where in the bag the scroll lies that hangs on the pointer; -1: none
static var _id := ""
static var _pic: Control = null
static var _moment := {}        ## {"at": Rect2, "from", "where", "id", "light", "piece", "t", "told", "took", "words"}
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
	if not "character" in Ui.shown and not Ui.narrow(): Ui.open("character")      # there lie the pieces it is for
	Ui.sound("drag")
	_boards()
	tick(0.0)

static func away() -> void:
	if place < 0: return
	place = -1
	if is_instance_valid(_pic): _pic.queue_free()
	_pic = null
	_boards()

static func _boards() -> void: for n: String in ["bag", "character"]: Ui.fresh(n)

static func _piece(where: Dictionary) -> Dictionary: return UiBagTools.item(int(where.bag)) if where.has("bag") else Sheet.gear.get(where.get("gear", ""), {})

## where: {"bag": place} or {"gear": slot}. at: the piece on the glass, for the moment over it. It is read first; the dice fall when that is over (_tell), and until then nothing is used up.
static func lay(from: int, where: Dictionary, at: Rect2) -> void:
	if _moment and _moment.t < READ + LONG * 0.6: return      # a hand that clicks twice does not read two
	var scroll := UiBagTools.item(from)
	var it := _piece(where)
	if it.is_empty() or scroll.is_empty(): return
	var no := Sheet.scroll_fits(scroll, it)
	if no:
		Bus.it.refused.emit(no)
		return
	Snd.play("scroll_read")
	var light := FxBoard.play("scroll_read", Ui.it.over_, at, {"secs": READ})
	_moment = {"light": light, "at": at, "from": from, "where": where, "id": scroll.id, "piece": it, "t": 0.0, "told": false, "took": false, "words": ""}
	if _over == null or not is_instance_valid(_over):
		_over = Control.new()
		_over.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_over.set_anchors_preset(Control.PRESET_FULL_RECT)
		_over.draw.connect(_draw)
		Ui.it.over_.add_child(_over)
	_over.move_to_front()      # its words over the light
	_boards()

static func _tell() -> void:
	var m := _moment
	var it := _piece(m.where)
	if UiBagTools.item(m.from).get("id", "") != m.id or it != m.piece or not ["bag", "character"].any(func(n: String) -> bool: return n in Ui.shown):      # he has moved one of them, or shut the board: it is broken off
		if is_instance_valid(m.light): m.light.queue_free()
		_moment = {}
		if is_instance_valid(_over): _over.queue_redraw()
		return
	var said := Items.scroll_said(m.id, it)
	var r := Sheet.scroll(m.from, m.where)
	if r.why:
		_moment = {}
		Bus.it.refused.emit(r.why)
		return
	m.told = true
	m.took = r.took
	m.words = said if r.took else "It did not take"
	Snd.play("scroll_took" if r.took else "scroll_lost")
	FxBoard.play("scroll_took" if r.took else "scroll_lost", Ui.it.over_, m.at, {"strong": maxi(0, ["sure", "bold", "mad"].find(str(m.id).get_slice("_", 2)))})
	_over.move_to_front()
	if place >= 0 and UiBagTools.item(place).get("id", "") != _id: away()
	_boards()

static func tick(dt: float) -> void:
	if place >= 0:
		if not "bag" in Ui.shown or UiBagTools.item(place).get("id", "") != _id: away()
		elif is_instance_valid(_pic): _pic.position = Ui.mouse_at + Vector2(16, 18)
	if _moment and is_instance_valid(_over):
		_moment.t += dt
		if not _moment.told and _moment.t >= READ: _tell()
		elif _moment.t > READ + LONG * 1.6: _moment = {}
		_over.queue_redraw()

## What it gave, rising over the piece. The light on the piece is Stan's (FxBoard).
static func _draw() -> void:
	if _moment.is_empty() or not _moment.told: return
	var r: Rect2 = _moment.at
	var m := r.get_center()
	var k := clampf((_moment.t - READ) / LONG, 0.0, 1.0)
	var up := 1.0 - pow(1.0 - k, 3.0)
	var fade := clampf((READ + LONG * 1.6 - _moment.t) * 3.0, 0.0, 1.0)
	UiLook.write(_over, str(_moment.words), Vector2(m.x, r.position.y - 8.0 - 20.0 * up), 18, Color(UiLook.hue("good" if _moment.took else "dim"), fade), UiLook.strong, 0.5, 3.5)

## Five small round sockets: a golden stone where one took, a grey one with a crack where one failed, open where there is room. s: Items.scrolls(item). Drawn from the left, their middle at at.y.
static func sockets(c: CanvasItem, at: Vector2, s: Dictionary, w := 15.0) -> void:
	for i in 5:
		var m := at + Vector2(w * 0.5 + i * (w + 4.0), 0)
		var r := w * 0.5
		var took: bool = i < s.took.size()
		c.draw_circle(m, r, Color("7a86c8") if not took else Color("8a6420"), true, -1.0, true)
		c.draw_circle(m, r - 1.6, Color(0.03, 0.04, 0.13), true, -1.0, true)
		if took:
			c.draw_circle(m, r - 2.0, UiLook.hue("coin").darkened(0.12), true, -1.0, true)
			c.draw_circle(m + Vector2(-0.3, -0.7), r - 3.4, UiLook.hue("coin").lightened(0.25), true, -1.0, true)
			c.draw_circle(m + Vector2(-1.6, -2.0), 1.5, Color(1, 1, 0.94), true, -1.0, true)
		elif i < s.took.size() + int(s.lost):
			c.draw_circle(m, r - 2.0, Color("8b8a99"), true, -1.0, true)
			c.draw_circle(m + Vector2(-0.5, -0.8), r - 3.8, Color("a6a5b2"), true, -1.0, true)
			c.draw_polyline(PackedVector2Array([m + Vector2(-0.5, -5.4), m + Vector2(1.2, -1.8), m + Vector2(-1.6, 0.8), m + Vector2(1.4, 5.4)]), Color(0.04, 0.03, 0.10), 2.0, true)
			c.draw_line(m + Vector2(-1.6, 0.8), m + Vector2(-4.6, 2.4), Color(0.04, 0.03, 0.10), 1.6, true)
