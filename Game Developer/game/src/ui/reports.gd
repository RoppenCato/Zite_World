extends UiPanel
## What he has told with N, the newest first, and what was answered.

func make() -> void:
	heading = "Reports"
	wide = 760.0

func fresh() -> void:
	clear()
	var L := Report.all()
	if L.is_empty(): note("Nothing yet. Press %s while you play and say what is wrong." % Ui.key_of("report"))
	for r: Dictionary in L:
		var st := str(r.get("state", "new"))
		begin_page()
		title("%s   %s" % [{"new": "Not read yet", "read": "Read", "mended": "Mended", "good": "Good now", "again": "Still wrong"}.get(st, st), str(r.get("when", "")).left(16)])
		note(r.words if r.get("words") else r.typed if r.get("typed") else "It is being written out ..." if st == "new" else "(nothing was heard)")
		if r.get("answer"): note(r.answer, "InkSoft")
		if st == "mended":
			begin_row()
			for q: Array in [["It is good", "good"], ["Still wrong", "again"]]:
				button(q[0], func() -> void:
					Report.mark(r.id, q[1])
					fresh.call_deferred(), "Chip")
			end()
		end()
