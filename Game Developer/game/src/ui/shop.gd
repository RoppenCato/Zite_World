extends UiPanel
## A stall at the left, his bag at the right:  Ui.shop({"title": "Edda's smithy", "sells": [{"it": "sword"}, {"it": "potion_red", "cost": 12, "n": 5}], "buys": 0.4})
## Each is a thing as in the bag (src/bag.gd) with, if it is not the row's price, its "cost", and how many there are ("n"; without it no end). buys: the share of a thing's price he gets for his own; 0: they buy nothing.

func make() -> void:
	heading = "Shop"
	wide = 470.0
	side = 0.0
	pauses = false
	dark = 0.0
	beside = ["bag"]

func fresh() -> void:
	clear()
	if what == null: return
	heading = what.get("title", "Shop")
	if what.has("words"): note(what.words)
	begin_page()
	for i: int in what.sells.size(): put(UiWare.new(i))
	end()
	put(UiCoins.new())

func key(e: InputEvent) -> bool:
	if not e.is_echo() and (e.is_action_pressed("bag") or e.is_action_pressed("use")):
		Ui.shut()
		return true
	return false
