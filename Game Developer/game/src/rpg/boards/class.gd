extends RpgBoard
## Who he is: the first thing of a new game. Six, seen at once; one press begins.

func make() -> void:
	heading = "Who are you?"
	wide = 860.0
	stays = true
	dark = 0.55

func fresh() -> void:
	clear()
	begin_page()
	var l := []
	for c: Dictionary in S.D.classes.classes:
		var s: Dictionary = S.D.skills.skills.filter(func(q: Dictionary) -> bool: return q["class"] == c.id)[0]
		l.append([{"icon": RpgThings.ICON[c.weapon], "name": c.name, "words": c.feel, "high": 104.0, "on": c.id == S.d.cls, "card": {"name": c.name, "sort": "%s, %s" % [c.weapon, c.main], "words": c.feel, "lines": [["Begins with " + s.name, "good"], [s.text, "ink"]]}}, _take.bind(c.id)])
	tiles(2, l)
	end()

func _take(id: String) -> void:
	Ui.close()
	K.begin(id)
