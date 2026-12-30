extends UiPanel
## One question, two answers: Ui.ask(words, yes, act). What stood open before stands open again after it. Owner: Glenn.

func make() -> void:
	wide = 460.0
	dark = 0.3
	high = 0.42

func fresh() -> void:
	clear()
	if what == null: return
	gap(4)
	note(what.words).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	gap(6)
	begin_row().alignment = BoxContainer.ALIGNMENT_CENTER
	button(what.yes, func() -> void:
		var act: Callable = what.act
		_away()
		act.call()
		Ui.fresh(), "Go").custom_minimum_size.x = 150.0
	button(what.get("no", "No"), _away).custom_minimum_size.x = 150.0
	end()

func _away() -> void:
	Ui.shut("ask")
	for n: String in what.was: if n != "ask" and not n in Ui.shown: Ui.open(n, Ui.get_panel(n).what, Ui.get_panel(n).back)

func key(e: InputEvent) -> bool:
	if e is InputEventKey and e.pressed and e.keycode in [KEY_ENTER, KEY_KP_ENTER]:
		(find_children("*", "Button", true, false)[0] as Button).pressed.emit()
		return true
	return false
