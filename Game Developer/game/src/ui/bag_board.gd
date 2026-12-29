extends UiPanel
## The bag, at the right; his own page (sheet.gd) stands at the left, and he walks about between them.

func make() -> void:
	heading = "Bag"
	wide = 540.0
	side = 1.0
	pauses = false
	dark = 0.0
	beside = ["sheet"]
	sound = "bag_open"
	note("The belt", "Small")
	_lay(5 if Ui.small() else Bag.BELT, Bag.BELT, 0).labels = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"]
	note("The bag", "Small")
	_lay(6 if Ui.small() else 10, Bag.PLACES - Bag.BELT, Bag.BELT)
	begin_row()
	put(UiCoins.new())
	fill()
	button("Sort", Bag.sort, "Chip", "bag_shut")
	end()

func _lay(cols: int, n: int, from: int) -> UiCells:
	var c := cells(cols, n, func(i: int) -> Dictionary:
		var q := Bag.row(Bag.places[from + i])
		if not q.is_empty(): q.foot = _foot(q)
		return q)
	c.room(minf(wide, Ui.size().x - 16.0) - 62.0, 36.0, 56.0)
	c.carry = "bag"
	c.gives = func(i: int) -> Dictionary: return {"i": from + i}
	c.use = func(i: int) -> void: _use(from + i)
	c.takes = func(_i: int, d: Dictionary) -> bool: return d.from in ["gear", "bag"]
	c.take = func(i: int, d: Dictionary) -> void:
		if d.from == "gear": Bag.strip(d.w, from + i)
		else: Bag.move(int(d.i), from + i)
	c.acts = func(i: int) -> Array: return _acts(from + i)
	return c

func _foot(q: Dictionary) -> String:
	if Ui.panel == "shop": return "Right button: sell for %d" % UiShopTools.gives(q)
	if Bag.where(q): return "Right button: put on"
	return "Right button: use" if Bag.uses.has(q.get("sort", "")) else ""

func _use(i: int) -> void:
	if Ui.panel == "shop": UiShopTools.sell(i)
	else: Bag.use(i)

func _acts(i: int) -> Array:
	var q := Bag.row(Bag.places[i])
	if Ui.panel == "shop": return [["Sell for %d" % UiShopTools.gives(q), func() -> void: UiShopTools.sell(i)]]
	var l := []
	if Bag.where(q): l.append(["Put on", func() -> void: Bag.wear(i)])
	elif Bag.uses.has(q.get("sort", "")): l.append(["Use", func() -> void: Bag.use(i)])
	for b in Bag.BELT:
		if i >= Bag.BELT and Bag.places[b].is_empty():
			l.append(["To the belt", func() -> void: Bag.move(i, b)])
			break
	l.append(["Throw away", func() -> void: Ui.ask("Throw away %s?" % q.name, "Throw away", func() -> void: Bag.drop(i))])
	return l
