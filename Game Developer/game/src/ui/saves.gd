extends UiPanel
## The games there are. what: "read" one of them is opened, "write" this one is laid in a place, "new" a place for a new game.

func make() -> void: wide = 620.0

func fresh() -> void:
	clear()
	var how: String = what if what else "read"
	heading = {"read": "Open a game", "write": "Save", "new": "New game"}[how]
	var by := {}
	for q: Dictionary in Save.list(): by[q.slot] = q
	if how == "new": note("Choose where it is kept.", "Small")
	for i in range(0 if how == "read" else 1, Save.PLACES + 1):
		var q: Dictionary = by.get(i, {})
		if q.is_empty() and how == "read": continue
		begin_page()
		if Ui.small(): begin_column()
		else: begin_row()
		var c := begin_column()
		c.alignment = BoxContainer.ALIGNMENT_CENTER
		title(("Kept by itself" if i == 0 else "Game %d" % i) if q else "Empty")
		if q: note("%s\n%s, %s of play" % [q.words if q.words else Ui.called(), str(q.when).left(16), _long(q.played)], "InkSoft")
		end()
		begin_row(8)
		if q.get("newer", false): note("From a newer version", "InkSoft")
		else: _by_side(button({"read": "Open", "write": "Save here", "new": "Begin here"}[how], _press.bind(how, i, not q.is_empty()), "Chip"))
		if q and how == "read": _by_side(button("Throw away", func() -> void: Ui.ask("Throw this game away? It cannot be brought back.", "Throw away", func() -> void: Save.remove(i)), "Chip"))
		end()
		end()
		end()
	if body.get_child_count() == 0: note("There is no game yet.")

func _by_side(b: Button) -> void: b.size_flags_vertical = Control.SIZE_SHRINK_CENTER

func _press(how: String, i: int, taken: bool) -> void:
	match how:
		"read": Ui.go_on(i)
		"write":
			if Save.write(i): Ui.say("Saved")
			else: Ui.say("It could not be saved", "bad")
			fresh()
		"new":
			if taken: Ui.ask("There is a game here already. Begin a new one in its place?", "Begin", func() -> void:
				Save.remove(i)
				Ui.play(i))
			else: Ui.play(i)

static func _long(s: int) -> String: return "%d h %d min" % [s / 3600, s / 60 % 60] if s >= 3600 else "%d min" % maxi(1, s / 60)
