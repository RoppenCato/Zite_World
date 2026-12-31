extends UiPanel
## The smith, the tailor and the scribe: at the left what they make for him, one row for each place he wears it, his own level's first; at the right the piece on himself, what it needs, and Make. what: {"who": "smith" | "tailor" | "scribe", "npc": id}. Owner: Glenn. The rules are Craft's (Norm).

const EYE := {"head": [3.0, 1.55], "shoulders": [2.6, 1.34], "chest": [3.0, 1.14], "hands": [3.2, 0.96], "legs": [3.0, 0.70], "feet": [2.6, 0.34]}      ## how near the eye stands, and how high it looks
const SHOWS := 1.35            ## so long the hammer, the needle, the pen goes before the piece shows: Melvin, SD's sounds go by it
const ORDER := ["weapon", "offhand", "head", "shoulders", "chest", "hands", "legs", "feet"]

var _asked := {}               ## who it is, kept while the Book of Beasts lies open over it
var _list: Array = []
var _tiers: Array = []
var _tier := -1
var _bags := false
var _id := ""
var _hero: UiHero
var _light: Control
var _left: VBoxContainer
var _right: VBoxContainer
var _shown := ""
var _glow := 0.0               ## the moment after it was made
var _made := ""                ## what was just made and lies in his bag: he can put it on here
var _work := -1.0              ## since when they are at it; -1: nobody is

func make() -> void:
	wide = 900.0
	place = "mid"
	pauses = false
	sound = "open"
	begin_row(22)
	_left = begin_column(1.0, 5)
	_left.custom_minimum_size.x = 370.0
	end()
	var page := begin_page()
	page.size_flags_stretch_ratio = 1.25
	var c := into as VBoxContainer
	_hero = UiHero.new(Sheet.cls, Sheet.look)
	_hero.custom_minimum_size = Vector2(400, 262)
	_light = Control.new()
	_light.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_light.show_behind_parent = true
	_light.draw.connect(func() -> void:
		var m := _hero.size * Vector2(0.5, 0.5)
		UiLook.put(_light, "glow", m, 420.0, Color(0.42, 0.62, 1.0, 0.75))
		if _work >= 0.0: UiLook.put(_light, "glow", m, 120.0 + 200.0 * _work / SHOWS, Color(UiLook.hue("coin"), 0.75 * _work / SHOWS))
		if _glow > 0.0: UiLook.put(_light, "glow", m, 300.0 + 320.0 * (1.0 - _glow), Color(UiLook.hue("coin"), _glow))
		if _bags: UiLook.draw_icon(_light, UiBagTools.icon(_one().get("item", {})), m, 150.0))
	_hero.add_child(_light)
	c.add_child(_hero)
	_right = begin_column(1.0, 4)
	end()
	end()
	end()

func _one() -> Dictionary:
	for q: Dictionary in _list: if q.id == _id: return q
	return {}

func fresh() -> void:
	var anew := false
	if what is Dictionary and what.has("who"):
		if not is_same(what, _asked):      # he has come to them anew: what lay open the last time is no longer what he can best have
			_tier = -1
			_bags = false
			_id = ""
			_made = ""
			anew = true
		_asked = what
	if _asked.is_empty(): return
	heading = {"smith": "The smith", "tailor": "The tailor", "scribe": "The scribe"}.get(_asked.who, "")
	if _asked.get("npc", ""): heading = str(Folk.who(str(_asked.npc)).get("name", _asked.npc))
	_list = Craft.list(_asked.who, Sheet.cls)
	_tiers.clear()
	for q: Dictionary in _list: if not UiBagTools.is_bag(q.item) and not int(q.item.tier) in _tiers: _tiers.append(int(q.item.tier))
	_tiers.sort()
	if _tiers.is_empty() and _list: _bags = true      # a warrior finds only bags at the tailor's
	if _tier < 0 and _tiers:      # his own level's, or the lowest there is
		_tier = _tiers[0]
		for t: int in _tiers: if Items.tier_level(t) <= Sheet.level: _tier = t
	if anew: _quest()
	_rows()
	_page()

## An open quest wants something made here: it opens at that.
func _quest() -> void:
	for e: Dictionary in Quests.log:
		var T: Array = Quests.row(e.id).get("tasks", [])
		for i in T.size():
			if T[i].kind != "do" or T[i].of != "craft" or not T[i].has("what") or int(e.counts[i]) >= int(T[i].n): continue
			for q: Dictionary in _list:
				if q.id != Quests.mine(T[i].what): continue
				_id = q.id
				_bags = UiBagTools.is_bag(q.item)
				if not _bags: _tier = int(q.item.tier)
				return

func _lies() -> int:
	for i in Sheet.bag.size(): if _made and UiBagTools.item(i).get("id", "") == _made: return i
	return -1

func _rows() -> void:
	clear(_left)
	into = _left
	if _tiers and _list.any(func(q: Dictionary) -> bool: return UiBagTools.is_bag(q.item)):
		chips("", [[false, "Clothes"], [true, "Bags"]], _bags, func(on: bool) -> void:
			_bags = on
			_id = ""
			Ui.fresh("craft")).alignment = FlowContainer.ALIGNMENT_CENTER
	if not _bags and _tiers.size() > 1:
		var r := begin_row(12)
		r.alignment = BoxContainer.ALIGNMENT_CENTER
		_step("<", -1)
		var l := note("Level %d" % Items.tier_level(_tier), "Strong")
		l.custom_minimum_size.x = 96.0
		l.autowrap_mode = TextServer.AUTOWRAP_OFF
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_step(">", 1)
		end()
	var L := _list.filter(func(q: Dictionary) -> bool: return UiBagTools.is_bag(q.item) == _bags and (_bags or int(q.item.tier) == _tier))
	if not _bags: L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return ORDER.find(a.item.slot) < ORDER.find(b.item.slot))
	if L and not L.any(func(q: Dictionary) -> bool: return q.id == _id): _id = _best(L) if _bags else str(L[0].id)
	for q: Dictionary in L: _row(q)
	into = body

## The bags lie by level: the best that he can have made now, else the best of his level, else the first.
func _best(L: Array) -> String:
	var can := L.filter(func(q: Dictionary) -> bool: return q.why == "")
	if can.is_empty(): can = L.filter(func(q: Dictionary) -> bool: return Craft.at_level(q.id) <= Sheet.level)
	return str((can if can else [L[0]])[-1].id)

func _step(w: String, by: int) -> void:
	var i := _tiers.find(_tier) + by
	var b := button(w, func() -> void:
		var slot: String = _one().get("item", {}).get("slot", "")
		_tier = _tiers[i]
		_made = ""
		for q: Dictionary in _list: if int(q.item.tier) == _tier and q.item.slot == slot: _id = q.id
		Ui.fresh("craft"), "Chip", "tab")
	b.custom_minimum_size.x = 40.0
	b.disabled = i < 0 or i >= _tiers.size()
	b.modulate.a = 0.35 if b.disabled else 1.0

func _row(q: Dictionary) -> void:
	var b := button("", func() -> void:
		_id = q.id
		_made = ""
		Ui.fresh("craft"), "Row", "click")
	b.custom_minimum_size = Vector2(0, 54)
	b.toggle_mode = true
	b.button_pressed = q.id == _id
	b.set_meta("words", str(q.item.name))
	b.draw.connect(func() -> void:
		var o := UiBagTools.cell_of(q.item)
		o.dim = Sheet.level < Craft.at_level(q.id)
		UiCells.draw_place(b, Rect2(5, 4, 46, 46), o)
		UiLook.write_in(b, str(q.item.name), Vector2(62, 24), b.size.x - 96, 16, UiLook.legible(Items.colour(q.item), false), UiLook.strong, 0.0)
		UiLook.write(b, _place(q.item), Vector2(62, 43), 14, UiLook.hue("dim"), UiLook.soft)
		if q.why == "": UiLook.put(b, "gem", Vector2(b.size.x - 18, 27), 14.0))
	b.mouse_entered.connect(func() -> void: Ui.it.tip.lay(UiCard.item(q.item, "", 0), b, self))
	b.mouse_exited.connect(func() -> void: Ui.it.tip.away(b))

func _place(i: Dictionary) -> String:
	if UiBagTools.is_bag(i): return "%d places" % int(i.get("places", 0))
	if i.slot == "weapon": return "Two-handed" if int(i.get("hands", 1)) == 2 else "One-handed"
	return str(Items.SLOTS.get(i.slot, ""))

func _page() -> void:
	var q := _one()
	clear(_right)
	into = _right
	if q.is_empty():
		_dress({})
		_right.custom_minimum_size.y = 246.0
		note("The %s makes nothing for a %s." % [_asked.who, Sheet.cls], "Strong").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		into = body
		return
	_right.custom_minimum_size.y = 0.0
	_dress(q.item)
	var n := note(q.item.name, "Head")
	n.add_theme_color_override("font_color", UiLook.legible(Items.colour(q.item), false))
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var box := begin_column(1.0, 4)
	box.custom_minimum_size.y = 146.0      # room for three, so that Make stays where it is
	var lies := _lies() >= 0      # it is made: what a second one needs is not asked for before he chooses again
	if not lies: for w: Dictionary in q.needs: _need(w)
	end()
	var r := begin_row(12)
	r.custom_minimum_size.y = 52.0
	var c := UiCoins.new(int(q.coins), 0, "bad" if Sheet.coins < int(q.coins) else "head")
	c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.modulate.a = 0.0 if lies else 1.0
	put(c)
	fill()
	if not lies and str(q.why).begins_with("Needs"):      # what he lacks stands there in red already
		var no := note(q.why, "Bad")
		no.autowrap_mode = TextServer.AUTOWRAP_OFF      # else it is measured with no width, and the board grows
		no.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if lies: button("Hang it on" if _bags else "Wear it", _wear, "Go", "")
	else:
		var b := button("Make", _make, "Go", "")
		b.disabled = q.why != "" or _work >= 0.0
	end()
	into = body

## One thing it needs. It can be pressed: the Book of Beasts opens at who drops it; what he lacks has the book beside it.
func _need(w: Dictionary) -> void:
	var it := Items.make(w.id)
	var ok: bool = int(w.have) >= int(w.n)
	var book: bool = Ui.it.boards.has("beasts")
	var b := button("", func() -> void: if book: Ui.open("beasts", {"item": w.id}, "craft"), "Row", "page" if book else "")
	b.custom_minimum_size = Vector2(0, 46)
	b.set_meta("words", str(it.name))
	b.draw.connect(func() -> void:
		UiCells.draw_place(b, Rect2(5, 3, 40, 40), UiBagTools.cell_of(it))
		UiLook.write_in(b, str(it.name), Vector2(56, 29), b.size.x - 170, 16, UiLook.hue("text"), UiLook.strong, 0.0)
		UiLook.write(b, "%d / %d" % [int(w.have), int(w.n)], Vector2(b.size.x - 40, 29), 17, UiLook.hue("good" if ok else "bad"), UiLook.strong, 1.0)
		if ok: UiLook.put(b, "gem", Vector2(b.size.x - 18, 23), 12.0)
		elif book: Icons.draw_sign(b, "book", Vector2(b.size.x - 18, 23), 22.0, UiLook.hue("accent")))
	b.mouse_entered.connect(func() -> void: Ui.it.tip.lay(UiCard.item(it, "Click: who drops it" if book else "", 0), b, self))
	b.mouse_exited.connect(func() -> void: Ui.it.tip.away(b))

## Himself in what he wears, with this piece on.
func _dress(it: Dictionary) -> void:
	var key := "%s %s" % [it.get("id", ""), Sheet.stamp]
	if _shown == key: return
	if _work >= 0.0 and not _shown.begins_with(str(it.get("id", "")) + " "): _stop()      # he looks at another: this one is broken off, and nothing is paid
	_shown = key
	_light.show_behind_parent = not _bags
	_light.queue_redraw()
	var G := Sheet.gear.duplicate()
	if it.get("slot", ""):
		G[it.slot] = it
		if it.slot == "offhand" and UiBagTools.great(G.get("weapon", {})): G.erase("weapon")
		if UiBagTools.great(it):      # with Warcrime there may be a second one beside it
			var n := UiBagTools.after(it)
			G.weapon = n[0]
			G.offhand = n[1]
			if n[1].is_empty(): G.erase("offhand")
	_hero.show_look(Sheet.cls, Sheet.look, Sheet.SLOTS.filter(func(s: String) -> bool: return G.has(s)).map(func(s: String) -> Dictionary: return G[s]))      # the main hand before the other
	_hero.shows(not _bags)
	var e: Array = EYE.get(it.get("slot", ""), [4.7, 1.05])
	_hero.far = e[0]
	_hero.mid = e[1]
	_hero.turn = 0.35

func _make() -> void:
	if _work >= 0.0: return
	var no := Craft.why_not(_id)
	if no:
		Bus.it.refused.emit(no)
		return
	_work = 0.0
	Ui.sound("craft_" + str(_asked.who))
	Ui.fresh("craft")

func _wear() -> void:
	var i := _lies()
	_made = ""
	if i >= 0:
		if _bags: UiBagTools.hang(i)
		else: UiBagTools.wear(i)
	Ui.fresh("craft")

func _stop() -> void:
	_work = -1.0
	_hero.modulate = Color.WHITE

## It lies in his bag and shows: only now is it paid.
func _done() -> void:
	_stop()
	var no := Craft.make(_id)
	if no: Bus.it.refused.emit(no)
	else:
		_glow = 1.0
		_made = _id
	Ui.fresh("craft")

func gone() -> void: _stop()

func tick(dt: float) -> void:
	if _work >= 0.0:      # in half the light while they are at it
		_work += dt
		_hero.modulate = Color.WHITE.lerp(Color(0.34, 0.40, 0.62), minf(1.0, _work * 5.0))
		_light.queue_redraw()
		if _work >= SHOWS: _done()
	elif _glow > 0.0:
		_glow = maxf(0.0, _glow - dt / 0.9)
		_light.queue_redraw()
