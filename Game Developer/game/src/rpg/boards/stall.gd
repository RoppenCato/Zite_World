extends RpgBoard
## A shop's stall at the left, his bag at the right: {"shop": "smith"}. Six pieces of his own kind, seen at once with what each would change; new ones after a while. The herb woman always has everything.

func make() -> void:
	heading = "Stall"
	wide = 560.0
	side = 0.0
	pauses = false
	dark = 0.0
	beside = ["bag"]

func fresh() -> void:
	clear()
	if what == null: return
	var id: String = what.shop
	var shop: Dictionary = S.D.by.shops[id]
	heading = shop.name
	begin_page()
	if "health" in shop.get("sells", []): _flasks()
	else: _pieces(id)
	end()
	var back: Array = S.d.back
	if back.size() and not "health" in shop.get("sells", []):
		note("Sold last: a press brings it back", "Small")
		var c := cells(RpgSheet.BACK, RpgSheet.BACK, func(i: int) -> Dictionary: return RpgThings.piece(S, back[i], {"price": roundi(RpgTrade.worth(S, back[i]))}) if i < back.size() else {})
		c.press = func(i: int) -> void: if i < back.size(): told(RpgTrade.buy_back(S, i))
		c.use = c.press
	purse()

func _pieces(id: String) -> void:
	var l := []
	var all := RpgTrade.stall(S, id)
	for i in all.size():
		var q: Variant = all[i]
		if q == null:
			l.append([{"name": "Sold", "dim": true, "words": "", "high": 74.0}])
			continue
		var row: Dictionary = RpgThings.piece(S, q.piece) if q.has("piece") else RpgThings.gem(S, q.gem, q.step)
		var words := ""
		if q.has("piece"):
			var b := S.better(q.piece)
			var no := S.unfit(q.piece)
			words = "Yours " + no if no.begins_with("at level") else no if no else "%d %% better than yours" % roundi(b * 100.0) if b > 0.005 else "%d %% worse than yours" % roundi(-b * 100.0) if b < -0.005 else "As good as yours"
			if not S.d.gear.has(q.piece.slot) and no == "": words = "You have none"
		else: words = row.lines[0][0]
		l.append([{"icon": row.icon, "name": row.name, "rare": row.rare, "words": words, "right": n(q.price), "coin": true, "right_hue": "ink" if q.price <= S.d.gold else "bad", "card": row.merged({"foot": "Press: buy it for %s" % n(q.price)}), "high": 74.0}, func() -> void:
			var name_: String = row.name
			told(RpgTrade.buy(S, id, i), "%s is yours" % name_)])
	tiles(1, l)

func _flasks() -> void:
	var l := []
	for of: String in ["health", "mana", "recall"]:
		var F := RpgThings.flask(S, of, 1)
		for many: int in ([1, 10] if of != "recall" else [1, 3]):
			var cost := RpgTrade.flask_price(S, of) * many
			l.append([{"icon": F.icon, "name": F.name if many == 1 else "Ten" if many == 10 else "Three", "words": "You carry %d" % S.d.flasks[of] if many == 1 else "of them", "right": n(cost), "coin": true, "right_hue": "ink" if cost <= S.d.gold else "bad", "card": F.merged({"n": many}, true), "high": 70.0}, func() -> void: told(RpgTrade.buy_flask(S, of, many))])
	tiles(2, l)
