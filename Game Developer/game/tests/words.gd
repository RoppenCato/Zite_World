extends Bot
## ALL the words on the glass: "damage", never "harm" (Robin, 2026-12-31), in every sentence of the code, in every text of the data, on every card and on every board as it is drawn. Glenn.
## only=code,data,cards,boards. Names in the code (Combat.harm, what: "harm") stay as they are: only what has a blank in it or a capital is a word for him.

var bad := RegEx.create_from_string("(?i)\\bharm(s|ed|ful|ing)?\\b")

var holes := RegEx.create_from_string("\\{[^}]*\\}")      ## {harm} in a text is filled with a number

func play() -> void:
	Ui.close()
	Camps.on = false
	for n in Main.args.get("only", "code,data,cards,boards").split(",", false): await call("_" + n)

func _none(l: Array, where: String, n: int) -> void:
	want(l.is_empty(), "no \"harm\" %s (%d looked at)%s" % [where, n, "" if l.is_empty() else ", but %d:\n      %s" % [l.size(), "\n      ".join(l.slice(0, 60))]])

func _files(dir: String, end_: String) -> Array:
	var l := []
	for f in DirAccess.get_files_at(dir): if f.ends_with(end_): l.append(dir + "/" + f)
	for d in DirAccess.get_directories_at(dir): l.append_array(_files(dir + "/" + d, end_))
	return l

## Every sentence that stands in quotes in a script.
func _code() -> void:
	var l := []
	var n := 0
	var quotes := RegEx.create_from_string("\"((?:[^\"\\\\]|\\\\.)*)\"|(#).*$")
	for f: String in _files("res://src", ".gd"):
		var k := 0
		for line in FileAccess.get_file_as_string(f).split("\n"):
			k += 1
			for m in quotes.search_all(line):
				if m.get_string(2): break
				var s := m.get_string(1)
				if s == "" or not " " in s and s[0] == s[0].to_lower(): continue
				n += 1
				if bad.search(s): l.append("%s:%d  %s" % [f.trim_prefix("res://src/"), k, s.left(150)])
	_none(l, "in the sentences of the code", n)

func _data() -> void:
	var l := []
	var n := [0]
	for f: String in _files("res://data", ".json"): _walk(JSON.parse_string(FileAccess.get_file_as_string(f)), f.get_file().get_basename(), l, n)
	_none(l, "in the data", n[0])

func _walk(v: Variant, at: String, l: Array, n: Array) -> void:
	if v is Dictionary: for k: String in v: if not k.begins_with("_"): _walk(v[k], at + "/" + k, l, n)
	if v is Array: for i in v.size(): _walk(v[i], "%s/%d" % [at, i], l, n)
	if v is String and " " in v:
		n[0] += 1
		if bad.search(holes.sub(v, "", true)): l.append("%s  %s" % [at, v.left(150)])

## Every skill at every rank, every talent at every point, every thing there is, with every scroll on it, and what the cards add of their own.
func _cards() -> void:
	for c: String in ["warrior", "magician"]:
		Sheet.make("Reader", c, {})
		Sheet.set_level(60)
		Sheet.learn_all()
		Sheet.outfit(55, "rare")
		var Q := {}
		for a in Rules.abilities(c): for r in range(1, Rules.ability(a).ranks.size() + 1): Q["%s %d" % [a, r]] = UiCard.ability(a, r)
		for t in Talents.ids(c): for q: Dictionary in Data.table("talents")[t].talents:
			for p in range(1, int(q.max) + 1): Q["%s %d" % [q.id, p]] = {"text": Talents.words(q.id, p)}
			Q[q.id] = UiCard.talent(q, Data.table("talents")[t], ["Needs"])
		for g: String in Data.table("goods"): if not g.begins_with("_"): Q[g] = UiCard.item(Items.make(g))
		for g: String in Data.table("trinkets"): if not g.begins_with("_"): for r: String in Items.RARITY: Q[g + " " + r] = UiCard.item(Items.make(g, r))
		var dice := RandomNumberGenerator.new()
		for k: String in ["sword", "axe", "mace", "greatsword", "greataxe", "greatmace", "shield", "staff", "wand", "orb", c + "_chest", c + "_head"]:
			for e: String in ["", "flaming", "frozen", "thundering"]:
				dice.seed = hash(k + e)
				var it := Items.make(k + "_09", "epic", dice, e if not k.begins_with(c) and not k in ["shield", "orb"] else "")
				if it.is_empty(): continue
				Q[k + e] = UiCard.item(it)
				Q[k + e + " beside"] = {"lines": UiCard.worn(it), "compare": UiCard.against(it, Sheet.gear.get("weapon", {}))}
				for s: String in Data.table("goods"): if s.begins_with("scroll_"): Q[k + e + s] = {"text": Items.scroll_said(s, it)}
		var l := []
		for q: String in Q: for s: String in _in(Q[q]): if bad.search(s): l.append("%s  %s" % [q, s.left(150)])
		_none(l, "on the cards of the %s" % c, Q.size())

func _in(v: Variant) -> Array:
	var l := []
	if v is Dictionary: for k: Variant in v: if not k in ["item", "scrolls"]: l.append_array(_in(v[k]))
	if v is Array: for q: Variant in v: l.append_array(_in(q))
	if v is String: l.append(v)
	return l

## The boards themselves: what is drawn by hand and what stands on labels and buttons, and the card of every row of his numbers. Nothing on them is cut short.
func _boards() -> void:
	for c: String in ["warrior", "magician"]:
		Sheet.make("Reader", c, {})
		Sheet.set_level(60)
		Sheet.learn_all()
		Sheet.outfit(55, "rare")
		Sheet.give(Items.make("greatsword_11" if c == "warrior" else "staff_11"))
		UiLook.heard.clear()
		UiLook.short.clear()
		UiLook.hears = true
		for n: String in ["character", "book", "talents", "quests", "bag", "craft", "beasts", "settings", "menu", "map"]:
			if n == "craft": Ui.open(n, {"who": "smith" if c == "warrior" else "tailor", "npc": "Edda"})
			else: Ui.open(n)
			var P := Ui.get_panel(n)
			for t: String in (P.TABS[c].map(func(q: Array) -> String: return q[0]) if n == "book" else [""]):
				if t:
					P.tab = t
					P.fresh()
				for i in 4:
					await step()
					await get_tree().process_frame
				_hear(P)
				if n == "character": for r: Control in P._nums.find_children("*", "Control", true, false): if r is UiPanel or not "words" in r: continue
				else:
					r.mouse_entered.emit()
					_hear(Ui.it.tip)
			Ui.close()
		UiLook.hears = false
		_none(UiLook.heard.keys().filter(func(s: String) -> bool: return bad.search(s) != null), "on the boards of the %s" % c, UiLook.heard.size())
		say("%d lines were cut short to fit: %s" % [UiLook.short.size(), UiLook.short.keys().slice(0, 20)])

func _hear(of: Node) -> void:
	for l: Node in of.find_children("*", "", true, false): if l is Label or l is Button: UiLook.heard[str(l.text)] = true
