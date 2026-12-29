extends UiPanel
## He has fallen, or the game is won or lost. A kit with rules of its own for falling lays its own board here: Ui.it.boards.over.script = preload(...)

func make() -> void:
	wide = 480.0
	stays = true
	dark = 0.55
	sound = ""

func fresh() -> void:
	clear()
	var w: Dictionary = what if what else {}
	var fell: bool = w.get("fell", false)
	heading = "You fell" if fell else "You won" if w.get("won", false) else "You lost"
	note(w.get("words", "Nothing of what you carry is lost." if fell else "")).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	gap(6)
	if fell: button("Rise again", func() -> void:
		Ui.close()
		Main.it.hero.rise())
	else:
		button("Play again", func() -> void: Ui.play(0))
		if w.get("won", false): button("Stay a while", Ui.close)
	button("To the start screen", Ui.to_title)
