extends UiPanel
## A stall: what it has and what each thing costs; his bags stand beside it, a right click there sells, and a button all that is of no use to him (UiBagTools.no_use). What he sold can be had back for the same until he leaves the town. Owner: Glenn. Dale's Trade does the exchange when the stall is his; for any other
## (Ui.shop({"title", "sells": [{"item" or "id", "cost", "n"}]})) it is done here.

var _back := false
var _mine: Array = []           ## sold at a stall that is not Trade's: [{"item", "n", "cost"}]
var _many: Button               ## "Sell 12 things of no use: 340"

func make() -> void:
	wide = 640.0
	tall = 400.0
	place = "left"
	pauses = false
	beside = ["bag"]
	sound = "open"
	into = foot_row()
	fill()
	_many = button("", _sell_no_use, "", "")
	fill()
	into = body

func _trade() -> Variant: return Trade if what is Dictionary and what.has("npc") and what.get("npc") is String else null
func _sold() -> Array: return what.get("back", _mine) if what is Dictionary else _mine

func gone() -> void:
	_back = false
	Ui.fresh("bag")      # the small signs on his things go with the stall

func fresh() -> void:
	var roll := _scroll.scroll_vertical
	clear()
	var U := UiBagTools.all_no_use()
	var sum := 0
	for i: int in U: sum += _each(UiBagTools.item(i)) * int(UiBagTools.at(i).n)
	_many.text = "Sell %d thing%s of no use: %s" % [U.size(), "" if U.size() == 1 else "s", UiLook.num(sum)]
	foot.visible = not U.is_empty()
	if not what is Dictionary: return
	heading = str(what.get("title", "Shop"))
	if _sold() or _back: chips("", [[false, "For sale"], [true, "Sold by you  (%d)" % _sold().size()]], _back, func(v: bool) -> void:
		_back = v
		fresh.call_deferred()).alignment = FlowContainer.ALIGNMENT_CENTER
	var L: Array = _sold() if _back else what.get("sells", [])
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 6)
	put(g)
	into = g
	for i in L.size():
		var w: Dictionary = L[i]
		if not w.has("item"): w.item = Items.make(str(w.get("id", "")))
		if not w.has("cost"): w.cost = maxi(1, int(w.item.get("worth", 1)) * 4)
		_row(i, w)
	into = body
	if L.is_empty(): note("Nothing lies here." if _back else str(what.get("words", ""))).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER      # a tailor who has nothing for a warrior says that he buys
	_scroll.set_deferred("scroll_vertical", roll)

func _row(i: int, w: Dictionary) -> void:
	var n := int(w.get("n", 1))
	var why := str(w.get("why", ""))
	if why == "": why = UiBagTools.why_not(w.item)
	if why.begins_with("Only a"): why = "Not for you"
	var b := button("", _buy.bind(i), "Row", "")
	b.custom_minimum_size = Vector2(238, 58)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.set_meta("words", str(w.item.get("name", "")))
	b.draw.connect(func() -> void:
		var poor := int(w.cost) > Sheet.coins
		var q := UiBagTools.cell_of(w.item, n)
		if why: q.tint = Color(1.0, 0.42, 0.38)
		UiCells.draw_place(b, Rect2(5, 5, 48, 48), q)
		UiLook.write_in(b, str(w.item.get("name", "")), Vector2(62, 25), b.size.x - 70, 15, UiLook.legible(Items.colour(w.item), false), UiLook.strong, 0.0)
		UiCoins.coin(b, Vector2(71, 41), 17.0)
		UiLook.write(b, UiLook.num(int(w.cost)), Vector2(83, 46), 15, UiLook.hue("bad" if poor else "coin"), UiLook.strong)
		if why: UiLook.write_in(b, why, Vector2(b.size.x - 10, 46), b.size.x - 160, 13, UiLook.hue("bad"), UiLook.soft, 1.0))
	b.mouse_entered.connect(func() -> void: Ui.it.tip.lay(UiCard.price(UiCard.item(w.item, "Click: have it back" if _back else "Click: buy one   Shift: five" if int(w.item.get("stack", 1)) > 1 else "Click: buy it"), w.item, 0), b, self))
	b.mouse_exited.connect(func() -> void: Ui.it.tip.away(b))

func _buy(i: int) -> void:
	var L: Array = _sold() if _back else what.get("sells", [])
	if i >= L.size(): return
	var w: Dictionary = L[i]
	var n := int(w.get("n", 1)) if _back else 5 if Input.is_key_pressed(KEY_SHIFT) and int(w.item.get("stack", 1)) > 1 else 1
	var T: Variant = _trade()
	var no := ""
	if T: no = T.call("buy_back", i) if _back else T.call("buy", i, n)
	elif Sheet.coins < int(w.cost) * (1 if _back else n): no = "Not enough coins"
	elif not Sheet.give(w.item.duplicate(true), n): no = "Your bags are full"
	else:
		Sheet.gain_coins(-int(w.cost) * (1 if _back else n))
		if _back: L.remove_at(i)
		elif w.has("n"):
			w.n = int(w.n) - 1
			if w.n <= 0: L.remove_at(i)
	if no and not T: Bus.it.refused.emit(no)
	elif no == "" and not T: Ui.sound("buy")
	Ui.fresh("shop")

## What he pays for one.
func _each(it: Dictionary) -> int: return int(it.get("worth", 0) * (1.0 if _trade() or not what is Dictionary else float(what.get("buys", 1.0))))

func _sell_no_use() -> void:
	var L := UiBagTools.all_no_use()
	if _trade(): Trade.sell_all(L)
	else: for i: int in L: sell(i)
	Ui.fresh("shop")
	Ui.fresh("bag")

## A place of the bag goes over the counter.
func sell(i: int, n := -1) -> void:
	var T: Variant = _trade()
	if T: T.call("sell", i, n)
	else:
		var p := UiBagTools.at(i)
		var each := _each(p.get("item", {}))
		if each <= 0:
			Bus.it.refused.emit("Nobody buys that")
			return
		var m := int(p.n) if n < 0 else mini(n, int(p.n))
		_mine.push_front({"item": p.item, "n": m, "cost": each * m})
		p.n = int(p.n) - m
		if int(p.n) <= 0: Sheet.bag[i] = {}
		Bus.it.lost.emit(_mine[0].item, m)
		Sheet.gain_coins(each * m)
		Ui.sound("sell")
	Ui.fresh("shop")
	Ui.fresh("bag")
