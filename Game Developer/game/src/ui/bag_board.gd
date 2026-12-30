extends UiPanel
## His bags: 48 places. A right click wears, uses, or sells at an open stall; things are drawn to other places, onto the bars, or onto the hero. Owner: Glenn.

var _cells: UiCells
var _sold: Button

func make() -> void:
	heading = "Bags"
	wide = 476.0
	place = "right"
	pauses = false
	sound = "bag_open"
	_cells = cells(8, Sheet.BAG, UiBagTools.cell)
	_cells.carry = "bag"
	_cells.gives = func(i: int) -> Dictionary: return {"item": UiBagTools.item(i), "icon": UiBagTools.icon(UiBagTools.item(i)), "n": int(UiBagTools.at(i).get("n", 1))}
	_cells.takes = func(_i: int, d: Dictionary) -> bool: return d.from in ["bag", "gear"]
	_cells.take = func(i: int, d: Dictionary) -> void:
		if d.from == "bag": UiBagTools.move(int(d.i), i)
		else: UiBagTools.unwear(d.slot)
	_cells.use = UiBagTools.act
	_cells.card = _card
	_cells.draw.connect(_ups)
	var r := begin_row(10)
	r.custom_minimum_size.y = 40.0
	put(UiCoins.new(-1, 0, "head")).size_flags_vertical = Control.SIZE_SHRINK_CENTER
	fill()
	_sold = button("Sell the junk", func() -> void:
		Ui.get_panel("shop").call("sell_junk"), "Chip", "coins")
	button("Sort", UiBagTools.sort, "Chip", "lay")
	end()

func gone() -> void: Ui.sound("bag_shut", 0.4)

func fresh() -> void:
	_cells.fresh()
	_sold.visible = "shop" in Ui.shown
	heading = "Bags" if UiBagTools.room() else "Bags (full)"

func tick(_dt: float) -> void: if _sold.visible != ("shop" in Ui.shown): fresh()

func _card(i: int) -> Dictionary:
	var it := UiBagTools.item(i)
	var n := int(UiBagTools.at(i).get("n", 1))
	var foot_ := ""
	if "shop" in Ui.shown: foot_ = "Right click sells it" if int(it.get("worth", 0)) > 0 else "Nobody buys that"
	elif it.get("slot", ""): foot_ = "Right click wears it"
	elif UiBagTools.bar_id(it): foot_ = "Right click uses it; draw it to a bar"
	return UiCard.item(it, foot_, int(it.get("worth", 0)) * n if n > 1 else 0)

## A small green arrow on what is better than what he wears.
func _ups() -> void:
	for i in _cells.count:
		if not UiBagTools.cell(i).get("up", false): continue
		var p := _cells.rect(i).position + Vector2(10, 11)
		for k: Array in [[7.5, Color(0.02, 0.08, 0.04, 0.95)], [5.5, Color("7dff7a")]]:
			var s: float = k[0]
			_cells.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s), p + Vector2(s, s * 0.7), p + Vector2(-s, s * 0.7)]), k[1])
