extends UiPanel
## He has fallen. The waystone calls him by itself after a while (Folk.rises), or at once. Owner: Glenn.

var _btn: Button
var _town: Button      # at a lair: the stone of the town, if he would rather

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
		Folk.rise()
		if Ui.panel == "over": Ui.close(), "Go")
	_town = null
	if Folk.rises().get("near", ""):
		_town = button("Rise in %s" % Folk.rises().name, func() -> void:
			Folk.rise(true)
			if Ui.panel == "over": Ui.close())
	_words()

func _words() -> void:
	var r := Folk.rises()
	if not r: return
	var near := str(r.get("near", ""))
	if near.begins_with("The "): near = "the " + near.substr(4)
	_btn.text = "%s  (%d)" % ["Rise outside " + near if near and _town else "Rise in " + str(r.get("name", "")), ceili(float(r.get("in", 0)))]

func tick(_dt: float) -> void: if _btn and is_instance_valid(_btn): _words()
