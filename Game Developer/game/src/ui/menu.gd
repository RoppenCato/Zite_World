extends UiPanel
## Esc: the world stands still. Owner: Glenn.

func make() -> void:
	heading = "Zite World"
	wide = 330.0
	dark = 0.45

func fresh() -> void:
	clear()
	button("Go on", Ui.shut, "Go")
	button("Settings", func() -> void: Ui.open("settings", null, "menu"))
	button("Keys", func() -> void: Ui.open("settings", "Keys", "menu"))
	button("My reports", func() -> void: Ui.open("reports", null, "menu"))
	gap(4)
	button("Save", func() -> void:
		if Save.write(maxi(1, Save.place)): Ui.say("Saved", "good")
		else: Ui.say("It could not be saved", "bad")
		Ui.shut())
	button("To the start screen", Ui.to_title)
	button("Leave the game", Ui.leave)
	note("He is saved by himself every few minutes, and when you leave.", "Small").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
