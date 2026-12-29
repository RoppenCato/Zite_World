extends RpgBoard
## The notice board of a town ({"board": town}) and, anywhere, his log (L). A quest is one tile: what it asks, how far it is, what it brings. A press takes it, tells it, or sets it at the side of the glass; nothing is ever there that he did not set there.
## The log's other page is the book of beasts: every kind he has felled, and how many are still wanted for its next line.

var page := "quests"
var pick := ""                     ## the boss's quest whose reward he is choosing

func make() -> void:
	heading = "Log"
	wide = 860.0
	sound = "page"

func gone() -> void: pick = ""

func fresh() -> void:
	clear()
	var board: bool = what is Dictionary and what.has("board")
	heading = "Notice board" if board else "Log"
	if pick: return _choose()
	if not board:
		chips("", [["quests", "Quests"], ["book", "Book of beasts"]], page, func(v: String) -> void:
			page = v
			fresh()
			fit())
		if page == "book": return _book()
	begin_page()
	var l := []
	var rows: Array = RpgQuests.of_town(S.D, what.board) if board else S.D.zones.quests
	var order := {"ready": 0, "new": 1, "taken": 2}
	var seen := []
	for q: Dictionary in rows:
		var s := RpgQuests.state(S, q.id)
		var taken: bool = RpgQuests.at(S, q.id).get("taken", false)
		if s == "done" or not board and not taken or board and not taken and q.level > S.d.level + 3: continue
		seen.append([order[s] * 1000 + q.level, q, s, taken])
	seen.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for e: Array in seen.slice(0, 8): l.append(_tile(e[1], e[2], e[3], board))
	if l.is_empty(): note("Nothing just now. Go and see the world." if board else "Nothing yet. The board in the town pays for beasts.")
	else: tiles(2, l)
	end()
	begin_page()
	title("Today")
	var small := RpgQuests.small(S, World.day)
	l = []
	for i in small.size():
		var q: Dictionary = small[i]
		var g := RpgQuests.gives(S, q)
		var done: bool = S.d.small.done[i]
		var ready: bool = S.d.small.n[i] >= q.count and not done
		l.append([{"icon": "scroll", "name": RpgQuests.words(S.D, q), "words": "Done" if done else "Told here, it pays" if ready and board else "Ready to be told" if ready else "", "right": "" if done else "%s xp" % n(g.xp), "right_hue": "xp", "bar": [S.d.small.n[i], q.count], "bar_hue": "good" if ready or done else "metal", "dim": done, "on": ready, "high": 84.0,
			"card": {"name": RpgQuests.words(S.D, q), "sort": "One of three each day", "lines": [["%d of %d" % [S.d.small.n[i], q.count], "ink"], ["%s experience, %s gold, a forging stone" % [n(g.xp), n(g.gold)], "good"]]}}, (func() -> void: _paid(RpgQuests.tell_small(S, i, World.day))) if ready and board else Callable()])
	tiles(3, l)
	end()

func _tile(q: Dictionary, s: String, taken: bool, board: bool) -> Array:
	var g := RpgQuests.gives(S, q)
	var at := RpgQuests.at(S, q.id)
	var words := {"ready": "Tell it: the board pays" if board else "Done: the board in the town pays", "new": S.D.by.zones[q.zone].name, "taken": S.D.by.zones[q.zone].name}
	var on: bool = q.id in S.d.track
	var foot := "Press: take it" if not taken else "Press: tell it" if s == "ready" and board else "Press: leave it out of sight" if on else "Press: keep it at the side"
	var b: Dictionary = S.D.by.beasts[q.of]
	return [{"icon": {"boss": "tooth", "bring": "sack"}.get(q.kind, "scroll"), "name": RpgQuests.words(S.D, q), "words": words[s] + (", at the side" if on else ""), "right": "%s xp" % n(g.xp), "right_hue": "xp", "bar": [minf(at.n, q.count), q.count], "bar_hue": "good" if s == "ready" else "metal", "on": s == "ready", "dim": not taken and s == "new" and q.level > S.d.level, "high": 84.0,
		"card": {"name": RpgQuests.words(S.D, q), "level": int(q.level), "sort": "%s, %s" % [S.D.by.zones[q.zone].name, "%s of level %d" % [b.name, b.level]], "lines": [["%d of %d" % [minf(at.n, q.count), q.count], "ink"], ["%s experience, %s gold" % [n(g.xp), n(g.gold)], "good"], ["And " + g.words if g.words else "", "good"]], "foot": foot}}, _press.bind(q, s, taken, board)]

func _press(q: Dictionary, s: String, taken: bool, board: bool) -> void:
	if not taken:
		RpgQuests.accept(S, q.id)
		return told("", "", "quest_new")
	if s == "ready" and board:
		if RpgQuests.choice(S, q.id).size():
			pick = q.id
			fresh()
			return fit()
		return _paid(RpgQuests.tell(S, q.id))
	K.track("" if q.id in S.d.track else q.id)
	told("", "", "lay")

## A boss's quest: one of two pieces that bear a name.
func _choose() -> void:
	begin_page()
	title("One of them is yours")
	var l := []
	var all := RpgQuests.choice(S, pick)
	for i in all.size():
		var row := RpgThings.piece(S, all[i])
		l.append([{"icon": row.icon, "name": row.name, "rare": row.rare, "words": ", ".join(PackedStringArray(RpgSheet.say(all[i].gives))), "card": row, "high": 96.0}, func() -> void:
			var id := pick
			pick = ""
			_paid(RpgQuests.tell(S, id, i))])
	tiles(2, l)
	end()
	button("Not yet", func() -> void:
		pick = ""
		fresh()
		fit())

func _paid(g: Dictionary) -> void:
	if g.is_empty(): return
	K.paid(g)
	fresh()
	fit()

func _book() -> void:
	begin_page()
	var l := []
	var steps: Array = S.D.beasts.book.steps
	for b: Dictionary in S.D.beasts.beasts:
		var many := int(S.d.book.get(b.id, 0))
		if many == 0: continue
		var next: float = steps[-1]
		for s: float in steps:
			if many < s:
				next = s
				break
		var lines := [["%d felled" % many, "ink"]]
		if many >= steps[0]: lines.append(["Level %d, %s" % [b.level, S.D.beasts.ways[b.way].get("says", b.way) if S.D.beasts.ways.has(b.way) else b.way], "ink_soft"])
		if many >= steps[1]: lines.append(["You strike its kind 5 % harder", "good"])
		if many >= steps[2]: lines.append(["You know it wholly", "good"])
		else: lines.append(["%d more to the next line" % (next - many), "ink_soft"])
		l.append([{"icon": "tooth", "name": b.name, "words": "", "right": str(many), "bar": [minf(many, next), next], "bar_hue": "good" if many >= steps[-1] else "metal", "high": 62.0, "card": {"name": b.name, "lines": lines}}])
	if l.is_empty(): note("Every kind you fell gets a line here.")
	else: tiles(3, l)
	end()
