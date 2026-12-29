extends RpgBoard
## The skills (K): his three branches side by side, four in each. A press learns it or makes it stronger; from here a skill is drawn to its key.

func make() -> void:
	heading = "Skills"
	wide = 980.0

func fresh() -> void:
	clear()
	var left := S.skill_points()
	title("%s to give" % ("1 point" if left == 1 else "%d points" % left) if left else "Every point is given")
	begin_row(12)
	for b: String in S.row().branches:
		begin_column()
		begin_page()
		title(b.left(1).to_upper() + b.substr(1))
		var l := []
		for s: Dictionary in S.skills():
			if s.branch != b: continue
			var id: String = s.id
			var r := S.rank(id)
			var no := S.lacks(id)
			var far: bool = S.d.level < int(s.level)
			var q := {"icon": K.powers.look(id).icon, "name": s.name, "words": "Always on" if s.kind == "passive" and r else ("" if r else "At level %d" % s.level if far else s.text), "pips": [r, S.D.skills.ranks], "dim": r == 0 and no != "", "on": r == 0 and no == "", "high": 84.0,
				"card": RpgThings.skill(S, id, K.powers.look(id)).merged({"foot": "" if no else "Press: learn it" if r == 0 else "Press: make it stronger"}, true)}
			if r > 0 and s.kind != "passive": q["drag"] = {"from": "rpg_skill", "id": id, "q": {}}
			l.append([q, _learn.bind(id)])
		tiles(1, l)
		end()
		end()
	end()
	begin_row(14)
	var c := cells(RpgSheet.BELT, RpgSheet.BELT, func(i: int) -> Dictionary: return {"icon": K.powers.look(S.d.belt[i]).icon, "id": S.d.belt[i]} if S.d.belt[i] else {})
	c.labels = range(RpgSheet.BELT).map(func(i: int) -> String: return Ui.key_of("belt_%d" % (i + 1)))
	c.carry = "rpg_skill"
	c.gives = func(i: int) -> Dictionary: return {"id": S.d.belt[i]}
	c.takes = func(_i: int, d: Dictionary) -> bool: return d.from == "rpg_skill"
	c.take = func(i: int, d: Dictionary) -> void:
		S.lay(d.id, i)
		told("", "", "lay")
	var words := note("Draw a skill to its key", "Small")
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	fill()
	if S.d.ranks.size() > 1: button("Give all points anew", func() -> void: Ui.ask("Take every point back and give them anew?", "Take them back", func() -> void:
		S.unlearn_all()
		K.powers.reset()
		told("", "", "page")))
	end()

func _learn(id: String) -> void:
	var no := S.lacks(id)
	if no: return told(no)
	S.learn(id)
	told("", "", "spell_ready")
