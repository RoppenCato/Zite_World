extends UiPanel
## He has fallen. The waystone calls him by itself after a while (Folk.rises), or at once. Owner: Glenn.

var _btn: Button

func make() -> void:
	wide = 440.0
	stays = true
	pauses = false
	dark = 0.42
	sound = ""
	high = 0.36

func fresh() -> void:
	clear()
	var w: Dictionary = what if what else {}
	heading = "You have fallen"
	if w.has("won"): heading = "You won" if w.won else "You lost"
	note(str(w.get("words", "Nothing of what you carry is lost.")) if w.get("words", "") else "Nothing of what you carry is lost.").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	gap(4)
	_btn = button("Rise again", func() -> void:
		if Ui.can(Folk, "rise"): Ui.maybe(Folk, "rise")
		else: Main.it.hero.rise()
		if Ui.panel == "over": Ui.close(), "Go")
	_words()

func _words() -> void:
	var r: Dictionary = Ui.maybe(Folk, "rises", [], {})
	if r: _btn.text = "Rise in %s  (%d)" % [r.get("name", ""), ceili(float(r.get("in", 0)))]

func tick(_dt: float) -> void: if _btn and is_instance_valid(_btn): _words()
