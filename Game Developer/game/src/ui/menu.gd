extends UiPanel
## Esc: the world stands still.

func make() -> void:
	heading = "Paused"
	wide = 360.0

func fresh() -> void:
	clear()
	button("Go on", Ui.shut)
	for n: String in Ui.it.boards:
		var w: String = Ui.it.boards[n].words
		if w: button(w, func() -> void: Ui.open(n))
	button("Save", func() -> void: Ui.open("saves", "write", "menu"))
	if Save.list(): button("Open a game", func() -> void: Ui.open("saves", "read", "menu"))
	button("Settings", func() -> void: Ui.open("settings", null, "menu"))
	button("To the start screen", Ui.to_title)
	if not OS.has_feature("web") and not OS.has_feature("mobile"): button("Quit", Ui.leave)
