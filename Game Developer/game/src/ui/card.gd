class_name UiCard
extends PanelContainer
## The card beside the pointer: a thing, an ability, a talent, an aura. Owner: Glenn.
##     {"title", "colour", "icon", "sub", "right" (beside the sub), "lines": [{"l", "r", "colour"}], "text", "compare": [{"stat", "by"}], "next": {"title", "text"}, "worth", "foot"}      any may be left out
## A card of a thing one wears knows its item ("item"): while Shift is held what he wears in that place lies beside it, each piece on a card of its own (Robin, 2026-12-30).
## Made by:  UiCard.item(item, foot)   UiCard.ability(id, rank, foot)   UiCard.talent(row, colour)   UiCard.aura(a)   UiCard.words(title, text)

const WIDE := 280.0

var _box: VBoxContainer
var _by: Object = null           ## whose card it is
var _q := {}                     ## what it shows
var _worn: Array[UiCard] = []    ## what he wears there, beside it
var _out: Control = null         ## a board it stands beside and never over: there is a button one has to press next

func _init() -> void:
	theme_type_variation = "Tip"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	_box = VBoxContainer.new()
	_box.add_theme_constant_override("separation", 2)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)

## by: only he who laid it takes it away; nobody named: whoever.
func away(by: Object = null) -> void:
	if by and _by and by != _by: return
	visible = false
	_by = null
	_out = null
	_unworn()

func lay(q: Dictionary, by: Object = null, out: Control = null) -> void:
	if q.is_empty(): return away()
	_by = by
	_out = out
	_q = q
	_unworn()
	_fill(q)
	visible = true
	size = Vector2.ZERO
	tick()

func _fill(q: Dictionary) -> void:
	for c in _box.get_children():
		_box.remove_child(c)
		c.queue_free()
	var colour: Color = q.get("colour", UiLook.hue("head"))
	if q.get("over", ""): _line(str(q.over), UiLook.hue("accent"), UiLook.strong, UiLook.size - 3)
	_line(str(q.get("title", "")), colour, UiLook.title, UiLook.size + 5)
	if q.get("sub", "") or q.get("right", ""): _pair(str(q.get("sub", "")), str(q.get("right", "")), UiLook.hue("dim"), UiLook.size - 2)
	for l: Variant in q.get("lines", []):
		if not l is Dictionary: continue
		var c := UiLook.hue("text")
		if l.get("colour") is Color: c = l.colour
		elif l.get("colour"): c = UiLook.hue(str(l.colour))
		_pair(str(l.get("l", "")), str(l.get("r", "")), c, UiLook.size - 1)
	if q.get("scrolls"):      # its five places, and what each scroll on it gave
		_gap(3)
		var st := Control.new()
		st.custom_minimum_size = Vector2(90, 20)
		st.mouse_filter = Control.MOUSE_FILTER_IGNORE
		st.draw.connect(func() -> void: UiScrolls.sockets(st, Vector2(0, 9), q.scrolls))
		_box.add_child(st)
	for l: String in q.get("gave", []): _line(l, UiLook.hue("coin"), UiLook.soft, UiLook.size - 2)
	if q.get("text", ""):
		_gap(3)
		_line(str(q.text), UiLook.hue("swing"), UiLook.text, UiLook.size - 1)
	if q.get("next"):
		_gap(5)
		_line(str(q.next.get("title", "Next rank")), UiLook.hue("accent"), UiLook.strong, UiLook.size - 2)
		_line(str(q.next.text), UiLook.hue("dim"), UiLook.text, UiLook.size - 1)
	if q.get("compare", []):
		_gap(5)
		_line(str(q.get("beside", "If you wear it")), UiLook.hue("dim"), UiLook.soft, UiLook.size - 3)
		for l: Dictionary in q.compare:
			var v := float(l.by)
			if absf(v) > 0.04: _line("%s%s %s" % ["+" if v > 0.0 else "", num(v), l.stat], UiLook.hue("good" if v > 0.0 else "bad"), UiLook.strong, UiLook.size - 2)
	if int(q.get("worth", 0)) > 0:
		_gap(3)
		var c := UiCoins.new(int(q.worth), UiLook.size - 2)
		_box.add_child(c)
	if q.get("foot", ""):
		_gap(3)
		_line(str(q.foot), UiLook.hue("accent"), UiLook.soft, UiLook.size - 3)

static func num(v: float) -> String: return UiLook.num(v) if absf(v - roundf(v)) < 0.05 else "%.1f" % v

func _gap(h: float) -> void:
	var c := Control.new()
	c.custom_minimum_size.y = h
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.add_child(c)

func _line(words: String, colour: Color, f: Font, s: int) -> void:
	if words == "": return
	words = words.replace(" %", "\u00a0%")      # a number and its % stay on one line
	var l := _label(words, colour, f, s)
	if UiLook.wide(words, s, f) > WIDE or "\n" in words:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = WIDE
	_box.add_child(l)

func _pair(a: String, b: String, colour: Color, s: int) -> void:
	if b == "": return _line(a, colour, UiLook.text, s)
	var r := HBoxContainer.new()
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.add_theme_constant_override("separation", 18)
	_box.add_child(r)
	var l := _label(a, colour, UiLook.text, s)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.add_child(l)
	r.add_child(_label(b, colour, UiLook.text, s))

func _label(words: String, colour: Color, f: Font, s: int) -> Label:
	var l := Label.new()
	l.text = words
	l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", s)
	l.add_theme_color_override("font_color", colour)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

## Beside the pointer, or beside the board it was laid for; always whole on the glass.
func tick() -> void:
	if not visible: return
	if _by and (not is_instance_valid(_by) or _by is Control and not (_by as Control).is_visible_in_tree()): return away()
	size = get_combined_minimum_size()
	var g := Ui.size()
	var p := Ui.mouse_at + Vector2(22, 18)
	if p.x + size.x > g.x - 6.0: p.x -= size.x + 38.0
	if p.y + size.y > g.y - 8.0: p.y = maxf(6.0, minf(Ui.mouse_at.y - size.y - 14.0, g.y - 8.0 - size.y))
	if _out and is_instance_valid(_out) and _by is Control:
		var r := _out.get_global_rect()
		p = Vector2(r.end.x + 8.0 if r.end.x + size.x + 14.0 < g.x else r.position.x - size.x - 8.0, (_by as Control).get_global_rect().position.y - 12.0)
	position = p.clamp(Vector2(6, 6), (g - size - Vector2(6, 6)).max(Vector2(6, 6))).round()
	if Input.is_key_pressed(KEY_SHIFT) and _q.get("item"): _beside(g)
	else: _unworn()

func _unworn() -> void:
	for c in _worn: c.queue_free()
	_worn.clear()

## On that side of it where there is room, never over the thing he points at; a row that is too long pushes all of it along.
func _beside(g: Vector2) -> void:
	if _worn.is_empty():
		for q in worn(_q.item):
			var c := UiCard.new()
			get_parent().add_child(c)
			c._fill(q)
			c.visible = true
			_worn.append(c)
	var w := 0.0
	for c in _worn:
		c.size = c.get_combined_minimum_size()
		w += c.size.x + 6.0
	var right := position.x > Ui.mouse_at.x
	var x := position.x + size.x + 6.0
	if not right: x = position.x - w
	elif x + w > g.x and _out == null and Ui.mouse_at.x - 16.0 - w > 6.0: x = Ui.mouse_at.x - 16.0 - w
	elif x + w > g.x:
		position.x = maxf(6.0, g.x - 6.0 - w - size.x)
		x = position.x + size.x + 6.0
	if x < 6.0:
		x = 6.0
		position.x = x + w
	for c in _worn:
		c.position = Vector2(x, clampf(position.y, 6.0, maxf(6.0, g.y - 6.0 - c.size.y))).round()
		x += c.size.x + 6.0

## The cards of what he would take off for it: both trinkets, both hands for a weapon that needs them. None for what he wears already or another class wears.
static func worn(i: Dictionary) -> Array[Dictionary]:
	var L: Array[Dictionary] = []
	if i.get("slot", "") == "" or i.cls and i.cls != Sheet.cls: return L
	var S: Array = [i.slot]
	if i.slot == "trinket": S = ["trinket1", "trinket2"]
	elif UiBagTools.great(i) or i.slot == "weapon" and UiBagTools.pair(): S = ["weapon", "offhand"]
	elif i.slot == "offhand" and UiBagTools.great(Sheet.gear.get("weapon", {})): S = ["weapon", "offhand"]
	for s: String in S:
		var o: Dictionary = Sheet.gear.get(s, {})
		if is_same(o, i): return []
		if o.is_empty(): continue
		var q := price(item(o), o, 0)
		q.over = "You wear"
		q.foot = ""
		if UiBagTools.pair() and s in ["weapon", "offhand"]: q.over = "In your main hand" if s == "weapon" else "In your off hand"
		q.compare = against(i, o) if i.slot == "trinket" or UiBagTools.great(i) and UiBagTools.pair() else []      # else it stands on the card beside it
		q.beside = "If the new one takes its place"
		L.append(q)
	if L.is_empty(): L.append({"over": "You wear", "title": "Nothing there", "colour": UiLook.hue("dim")})
	return L

static func against(i: Dictionary, o: Dictionary) -> Array:
	var L := []
	var a := Items._sums(i)
	var b := Items._sums(o)
	var K := ["Weapon damage", "Damage a second"]
	for k: String in a.keys() + b.keys(): if not k in K: K.append(k)
	for k: String in K:
		var by := snappedf(float(a.get(k, 0.0)) - float(b.get(k, 0.0)), 0.1)
		if absf(by) >= 0.05: L.append({"stat": Items.NAMES.get(k, k), "by": by})
	return L

# ---------------------------------------------------------------- whose card

static func words(title: String, text := "", foot := "") -> Dictionary: return {"title": title, "text": text, "foot": foot}

static func item(i: Dictionary, foot := "", worth := -1) -> Dictionary:
	if i.is_empty(): return {}
	var q := Items.card(i).duplicate()
	if not q.get("colour") is Color: q.colour = Items.colour(i)
	q.colour = UiLook.legible(q.colour, false)
	q.foot = foot
	var gave := {}      # what each scroll gave
	for t: String in q.get("scrolls", {}).get("took", []):
		var s := Items.scroll_said("scroll_" + t, i)
		gave[s] = int(gave.get(s, 0)) + 1
	q.gave = gave.keys().map(func(s: String) -> String: return s if gave[s] == 1 else "%s  x%d" % [s, gave[s]])
	if UiScrolls.place >= 0 and i.get("slot", ""):      # a scroll hangs on the pointer: what it would give this piece
		var no := Sheet.scroll_fits(UiScrolls.in_hand(), i)
		q.foot = no if no else "Click: " + Items.scroll_said(UiScrolls.in_hand().id, i)
		q.compare = []
	var first: Dictionary = q.lines[0].duplicate() if q.get("lines") else {}      # beside what it is: how often a scroll takes, and who can use a thing
	if i.get("kind", "") == "scroll":
		first.r = _chance(str(i.id))
		for w: String in [" It takes", " It always"]: if w in str(q.text): q.text = str(q.text).get_slice(w, 0) + (" If it fails, the place is used up." if w == " It takes" else "")      # how often stands above already
	elif i.get("kind", "") == "material": first.merge(_wanted(str(i.id)), true)
	if first:
		q.lines = q.lines.duplicate()
		q.lines[0] = first
	q.worth = maxi(0, worth)      # Items.card says itself what it sells for
	if i.get("slot", ""): q.item = i
	if i.get("slot", "") == "offhand" and i.cls in ["", Sheet.cls] and UiBagTools.great(Sheet.gear.get("weapon", {})) and UiScrolls.place < 0 and not UiBagTools.worn_now(i): q.compare = against(i, Sheet.gear.weapon)      # what takes both hands goes for it
	if UiBagTools.great(i) and Sheet.two_great() and UiBagTools.great(Sheet.gear.get("weapon", {})):      # with Warcrime: against the weaker of the two, or a free hand
		if UiBagTools.worn_now(i): q.compare = []
		elif UiScrolls.place < 0: q.compare = against(i, UiBagTools.gives_way(i))
		q.beside = "Instead of %s" % UiBagTools.gives_way(i).name if UiBagTools.pair() else "In your free hand"
	return q

## What a material is good for: who makes something of it that his class can use, a quest, or nothing but coins.
static func _wanted(id: String) -> Dictionary:
	var who := " and ".join(UiBagTools.makers(id).map(func(w: String) -> String: return "the " + w))
	var ask: String = ["", "For a quest to come", "For a quest"][UiBagTools.for_quest(id)]
	if who: return {"l": "For " + who, "r": ask}
	return {"l": ask if ask else "Only to sell", "r": ""}

## One price on a card: what the whole heap brings (n), or none where the stall has its own beside it (0).
static func price(q: Dictionary, i: Dictionary, n: int) -> Dictionary:
	q.lines = q.get("lines", []).filter(func(l: Dictionary) -> bool: return l.l != "Sells for" or n > 0).map(func(l: Dictionary) -> Dictionary:
		if l.l != "Sells for": return l
		var o := l.duplicate()
		o.r = UiLook.num(int(i.get("worth", 0)) * n)
		return o)
	return q

static func _chance(id: String) -> String:
	var S: Dictionary = Data.table("items").gear.scrolls.strengths
	for k: String in S: if "_%s_" % k in id and float(S[k].takes) < 1.0: return "Takes %d %%" % roundi(float(S[k].takes) * 100.0)
	return "Always takes"

## What an elixir does, without how long: that runs beside it.
static func _brew(id: String) -> String:
	var t := str(Items.card(Items.make(id)).get("text", ""))
	var r := RegEx.create_from_string(",? for \\d+ minutes")
	return r.sub(t, "").replace(" One strong elixir at a time.", "").replace(" Sip it.", "")

## rank 0: the one he has, or the first.
static func ability(id: String, rank := 0, foot := "") -> Dictionary:
	var a := Rules.ability(id)
	if a.is_empty(): return {}
	var has := int(Sheet.known.get(id, 0))
	if rank <= 0: rank = maxi(1, has)
	var n := Rules.numbers(id, rank)
	var ranks: Array = a.get("ranks", [])
	var q := {"title": a.get("name", id), "colour": UiLook.legible(UiLook.hue(str(a.get("school", "physical"))), false), "right": "Rank %d" % rank if ranks.size() > 1 else "", "text": Rules.words(id, rank), "foot": foot, "sub": school(a), "lines": []}
	if q.text == "": q.text = a.get("text", "")
	if foot == "" and a.get("kind", "") == "swing" and Sheet.level < 6: q.foot = "Right click a foe to begin; %s chooses the next" % Ui.key_of("next")
	var l: Array = q.lines
	var kind := str(a.get("kind", ""))
	if kind == "passive": l.append({"l": "Always at work", "r": "Wait %s" % _wait(float(n.get("cd", 0))) if float(n.get("cd", 0)) > 0.0 else "", "colour": "dim"})
	else:
		var cost := float(n.get("cost", 0))
		var how := "Goes on by itself" if kind == "swing" else "At once"
		if kind == "channel": how = "Held for %s s" % num(float(n.get("cast", 0)) if float(n.get("cast", 0)) > 0.0 else float((a.get("goes", {}) as Dictionary).get("of", 0)))
		elif float(n.get("cast", 0)) > 0.0: how = "%.1f s to cast" % float(n.cast)
		var far := float(n.get("range", 0))
		l.append({"l": how, "r": "%s %s" % [num(cost), n.get("power", "")] if cost > 0.0 else "", "colour": "dim"})
		if far > 5.0 or float(n.get("cd", 0)) > 0.0: l.append({"l": "Reach %s m" % num(far) if far > 5.0 else "In reach of a blow" if a.get("aim") == "foe" else "Round you" if a.get("aim") == "round" else "", "r": "Wait %s" % _wait(float(n.get("cd", 0))) if float(n.get("cd", 0)) > 0.0 else "", "colour": "dim"})
	if has == 0 and ranks:
		var may := "good" if Sheet.level >= int(ranks[0].get("level", 1)) else "bad"
		l.append({"l": "Given by a talent" if a.has("talent") else "From level %d%s" % [int(ranks[0].get("level", 1)), "" if a.has("quest") else ", at a trainer"], "colour": may})
		if a.has("quest"): l.append({"l": "From a quest: %s" % UiQuestTools.giver_of(id), "colour": may})      # as the spellbook says it
	var left := back(id)
	if left > 0.0: l.append({"l": "Ready in %s" % UiLook.lasts(left), "colour": "bad"})
	if has and has < ranks.size() and rank == has: l.append({"l": "Next rank at level %d" % int(ranks[has].get("level", 1)), "colour": "accent" if Sheet.level >= int(ranks[has].get("level", 1)) else "dim"})
	return q

## How long until it is there again, where he cannot see it on a key: what is always at work, and waits of minutes. Else 0.
static func back(id: String) -> float:
	if not Sheet.known.has(id) or Combat.hero == null: return 0.0
	var left := float(Combat.ready(id).left)
	return left if left >= 90.0 or Rules.ability(id).get("kind", "") == "passive" else 0.0

static func _wait(s: float) -> String: return "%s s" % num(s) if s < 120.0 and s != 60.0 else "%s min" % num(s / 60.0)
static func school(a: Dictionary) -> String: return {"physical": "Steel", "holy": "Light" if a.get("cls") == "warrior" else "Arcane"}.get(a.get("school"), str(a.get("school", "")).capitalize())

static func aura(a: Dictionary) -> Dictionary:
	var left := float(a.get("left", 0))
	var name_ := str(a.get("name", ""))
	if name_ == "": name_ = str(Rules.ability(str(a.get("id", ""))).get("name", str(a.get("id", "")).capitalize()))
	return {"title": name_, "colour": UiLook.hue("bad" if a.get("bad", false) else "head"), "text": _brew(a.good) if a.get("good", "") else a.get("text", ""), "foot": "Right click: be rid of it" if a.get("good", "") else "", "sub": "%s left" % UiLook.lasts(left) if float(a.get("of", 0)) > 0.0 else "", "right": "x%d" % int(a.stacks) if int(a.get("stacks", 1)) > 1 else ""}

## A talent with what it gives now and at the next point. t: its row in data/talents.json, tree: the tree's.
static func talent(t: Dictionary, tree: Dictionary, missing := []) -> Dictionary:
	var has := Sheet.talent(t.id)
	var most := int(t.get("max", 1))
	var q := {"title": t.get("name", ""), "colour": UiLook.legible(Color(str(tree.get("colour", "ffffff"))), false), "sub": "%d of %d" % [has, most], "text": Talents.words(t.id, maxi(1, has)), "lines": [], "foot": "Left puts a point in, right takes one back" if has or missing.is_empty() else ""}
	if has and has < most: q.next = {"title": "Next point", "text": Talents.words(t.id, has + 1)}
	for l: String in missing: q.lines.append({"l": l, "colour": "bad"})
	return q
