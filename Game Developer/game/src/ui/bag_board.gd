extends UiPanel
## His bags: the main one, and at its left a window for each bag he has hung on a peg (the pegs are on the character board), with no name on it, its rows in line with the main one's.
## A right click wears, uses, hangs on, or sells at an open stall; things are drawn between all of them, onto the bars, or onto the hero. Owner: Glenn.

const PX := 48.0
const SEP := 4.0
const GAP := 6.0
const HIGH_ := 4                 ## a hung bag's window is so many places high at the most
const LEFT_END := 582.0          ## so far reaches the widest board at the left: the windows keep out of its way, also while it is shut, so that they never jump

var _cells: UiCells
var _side: Control               ## the windows stand in it
var _wins: Array[PanelContainer] = []
var _laid := []

func make() -> void:
	heading = "Bags"
	wide = 476.0
	place = "right"
	pauses = false
	sound = "bag_open"
	shuts = "bag_close"
	_cells = _places(8, Sheet.BAG, 0)
	put(_cells)
	var r := begin_row(10)
	r.custom_minimum_size.y = 40.0
	put(UiCoins.new(-1, 0, "head")).size_flags_vertical = Control.SIZE_SHRINK_CENTER
	fill()
	button("Sort", UiBagTools.sort, "Chip", "drop")
	end()
	_side = Control.new()
	_side.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_side)

## So many places, the first of them the from-th of Sheet.bag.
func _places(columns: int, n: int, from: int) -> UiCells:
	var c := UiCells.new(columns, n, func(i: int) -> Dictionary: return UiBagTools.cell(from + i))
	c.px = PX
	c.sep = SEP
	c.carry = "bag"
	c.gives = func(i: int) -> Dictionary: return {"i": from + i, "item": UiBagTools.item(from + i), "icon": UiBagTools.icon(UiBagTools.item(from + i)), "n": int(UiBagTools.at(from + i).get("n", 1))}
	c.takes = func(_i: int, d: Dictionary) -> bool: return d.from in ["bag", "gear", "peg"]
	c.take = func(i: int, d: Dictionary) -> void:
		if d.from == "bag" and UiScrolls.is_scroll(d.get("item", {})) and Items.takes_scrolls(UiBagTools.item(from + i)): UiScrolls.lay(int(d.i), {"bag": from + i}, c.glass_rect(i))
		elif d.from == "bag": UiBagTools.move(int(d.i), from + i)
		elif d.from == "peg": UiBagTools.unhang(int(d.peg))
		else: UiBagTools.unwear(d.slot)
	c.use = func(i: int) -> void: UiBagTools.act(from + i)
	c.card = func(i: int) -> Dictionary: return _card(from + i)
	c.draw.connect(_ups.bind(c, from))
	return c

func fresh() -> void:
	_build()
	_cells.fresh()
	for w in _wins: (w.get_child(0) as UiCells).fresh()
	heading = "Bags" if UiBagTools.room() else "Bags (full)"

func tick(_dt: float) -> void: _lay_out()

func come() -> void:
	super()
	_lay_out()

## The windows, one for each hung bag; made anew only when a bag was hung on, taken off or changed.
func _build() -> void:
	var L := Sheet.windows()
	if L == _laid: return
	_laid = L
	_cells.count = int(L[0].n)
	_cells.update_minimum_size()
	for w in _wins:
		_side.remove_child(w)
		w.queue_free()
	_wins.clear()
	for q: Dictionary in L.slice(1):
		var n := int(q.n)
		var w := PanelContainer.new()
		w.theme_type_variation = "Slip"
		w.mouse_filter = Control.MOUSE_FILTER_STOP
		w.add_child(_places(ceili(n / float(HIGH_)), n, int(q.from)))
		_side.add_child(w)
		_wins.append(w)
	_lay_out()

## The first peg's stands nearest, in line with the lower rows of the main one; what has no room beside it stands over it. On a small glass they are drawn smaller, and at last they reach over the board at the left.
func _lay_out() -> void:
	if _wins.is_empty() or not is_inside_tree(): return
	var g := Ui.stage()
	for far: float in [g.position.x + LEFT_END, g.position.x + 14.0]:
		for i in 8:
			if _stand(1.0 - i * 0.055, far): return

func _stand(k: float, far: float) -> bool:
	var end := get_global_rect().position.x - GAP
	var low := _cells.get_global_rect().end.y
	var x := end
	var top := low
	var at_ := []
	for w in _wins:
		var c: UiCells = w.get_child(0)
		if c.px != roundf(PX * k): c.px = roundf(PX * k)
		var pad := w.get_theme_stylebox("panel").get_minimum_size()
		var s := c._get_minimum_size() + pad
		if x - s.x < far:
			if x == end: return false
			x = end
			low = top - GAP - pad.y * 0.5
		var y := low + pad.y * 0.5 - s.y
		if y < 104.0: return false
		at_.append(Rect2(Vector2(x - s.x, y), s))
		top = minf(top, y)
		x -= s.x + GAP
	for i in _wins.size():
		_wins[i].size = at_[i].size
		_wins[i].global_position = (at_[i].position as Vector2).round()
	return true

func covers(p: Vector2) -> bool: return super(p) or _wins.any(func(w: Control) -> bool: return w.get_global_rect().has_point(p))

func _card(i: int) -> Dictionary:
	var it := UiBagTools.item(i)
	var n := int(UiBagTools.at(i).get("n", 1))
	var foot_ := ""
	if "shop" in Ui.shown: foot_ = "Right click sells it" if int(it.get("worth", 0)) > 0 else "Nobody buys that"
	elif UiBagTools.is_bag(it): foot_ = "Right click hangs it on"
	elif UiScrolls.is_scroll(it): foot_ = "Right click, then the piece; or draw it there"
	elif it.get("slot", ""): foot_ = "Right click wears it"
	elif UiBagTools.bar_id(it): foot_ = "Right click uses it; draw it to a bar"
	var q := UiCard.item(it, foot_)
	if n > 1 and "shop" in Ui.shown and int(it.get("worth", 0)) > 0:      # at a stall: what the whole heap brings
		q.lines = q.lines + [{"l": "All %d" % n, "r": UiLook.num(int(it.worth) * n), "colour": "dim"}]
	return q

## A small green arrow on what is better than what he wears.
func _ups(c: UiCells, from: int) -> void:
	for i in c.count:
		if not UiBagTools.cell(from + i).get("up", false): continue
		var p := c.rect(i).position + Vector2(10, 11)
		for k: Array in [[7.5, Color(0.02, 0.08, 0.04, 0.95)], [5.5, Color("7dff7a")]]:
			var s: float = k[0]
			c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s), p + Vector2(s, s * 0.7), p + Vector2(-s, s * 0.7)]), k[1])
