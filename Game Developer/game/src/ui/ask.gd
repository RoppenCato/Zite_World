extends UiPanel
## One question, two answers: Ui.ask(words, yes, act)

func make() -> void: wide = 440.0

func fresh() -> void:
	clear()
	if what == null: return
	note(what.words).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	gap(6)
	begin_row().alignment = BoxContainer.ALIGNMENT_CENTER
	button(what.yes, func() -> void:
		what.act.call()
		if Ui.panel == "ask": Ui.shut())
	button("No", Ui.shut)
	end()
