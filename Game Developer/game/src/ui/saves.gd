extends UiPanel
## His heroes, one to a place. Owner: Glenn.

func make() -> void:
	heading = "My heroes"
	wide = 640.0
	dark = 0.35

func fresh() -> void:
	clear()
	var L := UiSaveTools.heroes()
	if what is String and what == "full": note("All five places are taken. Let one of them go, and there is room for a new one.", "Strong").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if L.is_empty(): note("There is no hero yet.").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for q: Dictionary in L:
		var C := UiSaveTools.class_of(q.cls)
		begin_page()
		begin_row(14)
		drawn(Vector2(56, 56), func(c: Control) -> void:
			Icons.draw(c, C.get("icon", ""), Rect2(2, 2, 52, 52))
			UiBox.nine(c.get_canvas_item(), "cell_rim", Rect2(0, 0, 56, 56), Color(str(C.get("colour", "ffffff")))))
		var c := begin_column(1.0, 1)
		c.alignment = BoxContainer.ALIGNMENT_CENTER
		title(q.name)
		note("Level %d %s%s" % [q.level, q.cls_name, ", " + q.zone if q.zone else ""])
		note("%s, %s of play" % [str(q.when).left(16), UiSaveTools.long(q.played)], "Small")
		end()
		var b := button("Play", func() -> void: Ui.go_on(q.slot), "Go")
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.custom_minimum_size.x = 110.0
		var d := button("Let go", func() -> void: Ui.ask("Let %s go for ever? This cannot be undone." % q.name, "Let go", func() -> void: Save.remove(q.slot)), "Chip")
		d.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		end()
		end()
	if UiSaveTools.room():
		begin_row().alignment = BoxContainer.ALIGNMENT_CENTER
		if back != "make": button("New hero", func() -> void: Ui.open("make", null, "title"))
		end()
