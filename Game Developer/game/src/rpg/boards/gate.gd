extends RpgBoard
## Where the gate sends him: every place he has stood in himself, side by side.

func make() -> void:
	heading = "The gate"
	wide = 720.0

func fresh() -> void:
	clear()
	begin_page()
	var l := []
	var cost := RpgTrade.gate_price(S)
	for z: Dictionary in S.D.zones.zones:
		if not z.id in S.d.gates or z.id == K.zone or K.herds.land_of(z.id) == "": continue
		l.append([{"icon": "chest" if false else ("key" if z.kind == "town" else "scroll"), "name": z.name, "words": "A town" if z.kind == "town" else "Beasts of level %d to %d" % z.levels, "right": n(cost), "coin": true, "right_hue": "ink" if cost <= S.d.gold else "bad", "high": 66.0}, func() -> void:
			if told("" if RpgTrade.pay(S, cost) else RpgTrade.short(S, cost)):
				Ui.close()
				K.go(z.id)])
	if l.is_empty(): note("Hale can send you wherever you have already stood.")
	else: tiles(2, l)
	end()
	purse()
