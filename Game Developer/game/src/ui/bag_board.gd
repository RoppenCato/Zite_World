extends UiPanel
## His bags: the main one (B), and with all of them (Shift+B, at a stall) a window at its left for each bag he has hung on a peg (the pegs are on the character board), with no name on it.
## All of it keeps to the right of the free middle, so that he sees where he runs. what: "main": the main one alone.
## A right click wears, uses, hangs on, or sells at an open stall; things are drawn between all of them, onto the bars, or onto the hero. Owner: Glenn.

const PX := 42.0
const SEP := 4.0
const GAP := 6.0
const COLUMNS := 6               ## of the main one: high and narrow, there is little room beside the middle
const LEAST := 30.0              ## the windows' places are never smaller than this

var _cells: UiCells
var _side: Control               ## the windows stand in it
var _wins: Array[PanelContainer] = []
var _laid := []

func make() -> void:
	heading = "Bags"
	wide = 336.0
	place = "right"
	deep = true
	pauses = false
	sound = "bag_open"
	shuts = "bag_close"
	_cells = _places(COLUMNS, Sheet.BAG, 0)
	put(_cells)
	var r := begin_row(10)
	r.custom_minimum_size.y = 34.0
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
	return c

func fresh() -> void:
	_build()
	_cells.fresh()
	for w in _wins: (w.get_child(0) as UiCells).fresh()
	heading = "Bags" if UiBagTools.room() else "Bags (full)"

## All that hang on him are shown too.
func whole() -> bool: return not (what is String and what == "main") or "shop" in Ui.shown or Sheet.windows().size() < 2

func tick(_dt: float) -> void:
	if _side.visible != whole(): _build()
	_lay_out()

func come() -> void:
	super()
	_lay_out()

## The windows, one for each hung bag; made anew only when a bag was hung on, taken off or changed.
func _build() -> void:
	_side.visible = whole()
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
		var w := PanelContainer.new()
		w.theme_type_variation = "Slip"
		w.mouse_filter = Control.MOUSE_FILTER_STOP
		w.add_child(_places(4, int(q.n), int(q.from)))
		_side.add_child(w)
		_wins.append(w)
	_lay_out()

## One under the other at the left of the main one, the first peg's on top, all of them as wide as each other and their places as large as the room beside the middle lets them be.
func _lay_out() -> void:
	if _wins.is_empty() or not _side.visible or not is_inside_tree(): return
	var main_ := get_global_rect()
	var g := Ui.stage()
	var end := main_.position.x - GAP
	var from := g.get_center().x + MIDDLE
	var pad := _wins[0].get_theme_stylebox("panel").get_minimum_size()
	if end - from < 4.0 * (LEAST + SEP) + pad.x: from = end - 4.0 * (LEAST + SEP) - pad.x - 8.0      # a small glass: then over the edge of the middle
	var top := 34.0
	var low := g.size.y - LOW
	var px := PX
	var columns := 4
	while px > LEAST:
		columns = clampi(floori((end - from - pad.x + SEP) / (px + SEP)), 2, 8)
		if _high(columns, px, pad.y) <= low - top: break
		px -= 1.0
	var y := clampf(main_.position.y, top, maxf(top, low - _high(columns, px, pad.y)))
	for w in _wins:
		var c: UiCells = w.get_child(0)
		if c.columns != columns:
			c.columns = columns
			c.update_minimum_size()
		if c.px != px: c.px = px
		w.size = c._get_minimum_size() + pad
		w.global_position = Vector2(end - w.size.x, y).round()
		y += w.size.y + GAP

func _high(columns: int, px: float, pad: float) -> float:
	var h := -GAP
	for w in _wins: h += ceilf((w.get_child(0) as UiCells).count / float(columns)) * (px + SEP) - SEP + pad + GAP
	return h

func covers(p: Vector2) -> bool: return super(p) or _side.visible and _wins.any(func(w: Control) -> bool: return w.get_global_rect().has_point(p))

func _card(i: int) -> Dictionary:
	var it := UiBagTools.item(i)
	var n := int(UiBagTools.at(i).get("n", 1))
	var foot_ := ""
	if "shop" in Ui.shown: foot_ = "Right click sells it" if int(it.get("worth", 0)) > 0 else "Nobody buys that"
	elif UiBagTools.is_bag(it): foot_ = "Right click hangs it on"
	elif UiScrolls.is_scroll(it): foot_ = "Right click, then the piece; or draw it there"
	elif UiBagTools.great(it) and Sheet.two_great() and UiBagTools.great(Sheet.gear.get("weapon", {})): foot_ = "Right click wears it, with Shift in the off hand"
	elif it.get("slot", ""): foot_ = "Right click wears it"
	elif UiBagTools.bar_id(it): foot_ = "Right click uses it; draw it to a bar"
	return UiCard.price(UiCard.item(it, foot_), it, n)
