extends UiPanel
## What can be learnt here: all he may learn now first, then what comes later. what: {"title" or "who", "words", "level": up to which this one teaches}. Owner: Glenn.

func make() -> void:
	wide = 560.0
	tall = 400.0
	place = "left"
	pauses = false
	sound = "book_open"
	shuts = "book_close"

func _can() -> Array: return Sheet.can_learn(int(what.get("level", 60)))

func fresh() -> void:
	var roll := _scroll.scroll_vertical
	clear()
	if not what is Dictionary: return
	heading = str(what.get("title", what.get("who", "Trainer")))
	note(str(what.get("words", "What you can learn here")), "Small").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var L := _can()
	var now := L.filter(func(q: Dictionary) -> bool: return Sheet.level >= int(q.level))
	var later := L.filter(func(q: Dictionary) -> bool: return Sheet.level < int(q.level))
	var m := Mounts.next()      # what else he may look forward to (Dale): when it is not far off any more, before all else
	var soon: bool = m and int(m.level) - Sheet.level <= 10
	if soon: _mount(m)
	if now.is_empty(): note("You know all that can be taught to you now.").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	for q: Dictionary in now: _row(q)
	if later:
		note("Later", "Small")
		for q: Dictionary in later.slice(0, 8): _row(q)
	if m and not soon: _mount(m)
	foot_row()
	for c in foot.get_children(): c.queue_free()
	into = foot
	put(UiCoins.new(-1, 0, "head")).size_flags_vertical = Control.SIZE_SHRINK_CENTER
	fill()
	var sum := 0
	var many := 0
	for q: Dictionary in now:
		if sum + int(q.cost) <= Sheet.coins:
			sum += int(q.cost)
			many += 1
	var b := button("Learn all you can  (%s)" % UiLook.num(sum) if many else "Nothing to learn now", _all_now, "Go", "")
	b.disabled = many == 0
	into = body
	_scroll.set_deferred("scroll_vertical", roll)

func _mount(m: Dictionary) -> void:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0, 58)
	c.draw.connect(func() -> void:
		UiLook.lay(c, "line", Rect2(Vector2.ZERO, c.size))
		UiCells.draw_place(c, Rect2(5, 5, 48, 48), {"icon": m.id})
		UiLook.write_in(c, "%s, level %d" % [m.name, m.level], Vector2(64, 26), c.size.x - 74, 17, UiLook.hue("head"), UiLook.strong, 0.0)
		UiLook.write_in(c, m.words, Vector2(64, 46), c.size.x - 74, 14, UiLook.hue("dim"), UiLook.soft, 0.0))
	put(c)

func _row(q: Dictionary) -> void:
	var a := Rules.ability(q.id)
	var can: bool = Sheet.level >= int(q.level)
	var b := button("", func() -> void: _learn(q), "Row", "")
	b.custom_minimum_size = Vector2(0, 58)
	b.set_meta("words", str(a.get("name", q.id)))
	b.draw.connect(func() -> void:
		var poor := int(q.cost) > Sheet.coins
		UiCells.draw_place(b, Rect2(5, 5, 48, 48), {"icon": q.id, "dim": not can})
		UiLook.write_in(b, str(a.get("name", q.id)), Vector2(64, 26), b.size.x - 200, 17, UiLook.hue("text" if can else "dim"), UiLook.strong, 0.0)
		var w := "New" if int(q.rank) == 1 else "Rank %d" % int(q.rank)
		UiLook.write(b, w if can else w + ", level %d" % int(q.level), Vector2(64, 46), 14, UiLook.hue("good" if can and int(q.rank) == 1 else "dim"), UiLook.soft)
		var s := UiLook.num(int(q.cost))
		UiLook.write(b, s, Vector2(b.size.x - 16, 35), 17, UiLook.hue("dim" if not can else "bad" if poor else "coin"), UiLook.strong, 1.0)
		UiCoins.coin(b, Vector2(b.size.x - 28 - UiLook.wide(s, 17, UiLook.strong), 29), 19.0))
	b.mouse_entered.connect(func() -> void: Ui.it.tip.lay(UiCard.ability(q.id, int(q.rank)), b, self))
	b.mouse_exited.connect(func() -> void: Ui.it.tip.away(b))

func _learn(q: Dictionary) -> void:
	var no := Sheet.learn(q.id, int(q.rank))
	if no: Bus.it.refused.emit(no)
	Ui.fresh("trainer")

## The cheapest first, as long as the coins last; a new rank may open the next.
func _all_now() -> void:
	for i in 80:
		var L := _can().filter(func(q: Dictionary) -> bool: return q.get("ok", false))
		if L.is_empty() or Sheet.learn(L[0].id, int(L[0].rank)): break
	Ui.fresh("trainer")
