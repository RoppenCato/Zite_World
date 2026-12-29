extends UiPanel
## What he carries: Sheet.bag.

func make() -> void:
	heading = "Bags"
	wide = 540.0
	side = 1.0
	pauses = false
	dark = 0.0
	cells(8, Sheet.BAG, func(i: int) -> Dictionary: return {} if i >= Sheet.bag.size() or Sheet.bag[i].is_empty() else Sheet.bag[i].item.merged({"n": Sheet.bag[i].n}))
	put(UiCoins.new())
