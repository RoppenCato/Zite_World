class_name UiCard
extends PanelContainer
## The card beside the pointer: a thing, an ability, a talent, an aura. Owner: Glenn.
##     {"title", "colour", "icon", "sub", "right" (beside the sub), "lines": [{"l", "r", "colour"}], "text", "compare": [{"stat", "by"}], "next": {"title", "text"}, "worth", "foot"}      any may be left out
## Made by:  UiCard.item(item, foot)   UiCard.ability(id, rank, foot)   UiCard.talent(row, colour)   UiCard.aura(a)   UiCard.words(title, text)

const WIDE := 280.0

var _box: VBoxContainer
var _by: Object = null           ## whose card it is
var _t := 0.0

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

func lay(q: Dictionary, by: Object = null) -> void:
	if q.is_empty(): return away()
	_by = by
	for c in _box.get_children():
		_box.remove_child(c)
		c.queue_free()
	var colour: Color = q.get("colour", UiLook.hue("head"))
	_line(str(q.get("title", "")), colour, UiLook.title, UiLook.size + 5)
	if q.get("sub", "") or q.get("right", ""): _pair(str(q.get("sub", "")), str(q.get("right", "")), UiLook.hue("dim"), UiLook.size - 2)
	for l: Variant in q.get("lines", []):
		if not l is Dictionary: continue
		var c := UiLook.hue("text")
		if l.get("colour") is Color: c = l.colour
		elif l.get("colour"): c = UiLook.hue(str(l.colour))
		_pair(str(l.get("l", "")), str(l.get("r", "")), c, UiLook.size - 1)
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
	visible = true
	size = Vector2.ZERO
	tick()

static func num(v: float) -> String: return UiLook.num(v) if absf(v - roundf(v)) < 0.05 else "%.1f" % v

func _gap(h: float) -> void:
	var c := Control.new()
	c.custom_minimum_size.y = h
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.add_child(c)

func _line(words: String, colour: Color, f: Font, s: int) -> void:
	if words == "": return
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

## Beside the pointer, always whole on the glass.
func tick() -> void:
	if not visible: return
	if _by and (not is_instance_valid(_by) or _by is Control and not (_by as Control).is_visible_in_tree()): return away()
	size = get_combined_minimum_size()
	var g := Ui.size()
	var p := Ui.mouse_at + Vector2(22, 18)
	if p.x + size.x > g.x - 6.0: p.x -= size.x + 38.0
	if p.y + size.y > g.y - 8.0: p.y = maxf(6.0, minf(Ui.mouse_at.y - size.y - 14.0, g.y - 8.0 - size.y))
	position = p.clamp(Vector2(6, 6), (g - size - Vector2(6, 6)).max(Vector2(6, 6))).round()

# ---------------------------------------------------------------- whose card

static func words(title: String, text := "", foot := "") -> Dictionary: return {"title": title, "text": text, "foot": foot}

static func item(i: Dictionary, foot := "", worth := -1) -> Dictionary:
	if i.is_empty(): return {}
	var q := Items.card(i).duplicate()
	if q.is_empty(): q = _plain(i)
	if not q.get("colour") is Color: q.colour = Items.colour(i)
	q.colour = UiLook.legible(q.colour, false)
	q.foot = foot
	q.worth = int(i.get("worth", 0)) if worth < 0 else worth
	return q

const STATS := {"strength": "Strength", "intellect": "Intellect", "stamina": "Stamina", "crit": "Critical", "haste": "Haste", "armour": "Armour"}

## Until Items gives a card of its own.
static func _plain(i: Dictionary) -> Dictionary:
	var l := []
	if i.has("dmg"): l.append({"l": "%d to %d harm" % [i.dmg[0], i.dmg[1]], "r": "Speed %.1f" % float(i.get("speed", 0))})
	for k: String in i.get("stats", {}): l.append({"l": "+%s %s" % [num(float(i.stats[k])), STATS.get(k, k.capitalize())], "colour": "good"})
	if int(i.get("level", 0)) > 1: l.append({"l": "Needs level %d" % int(i.level), "colour": "text" if Sheet.level >= int(i.level) else "bad"})
	return {"title": i.get("name", ""), "sub": str(i.get("slot", "")).capitalize(), "right": str(i.get("kind", "")).capitalize(), "lines": l, "text": i.get("text", "")}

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
	var l: Array = q.lines
	var kind := str(a.get("kind", ""))
	if kind == "passive": l.append({"l": "Always at work", "colour": "dim"})
	else:
		var cost := float(n.get("cost", 0))
		var how := "By itself" if kind == "swing" else "At once"
		if kind == "channel": how = "Held for %s s" % num(float(n.get("cast", 0)) if float(n.get("cast", 0)) > 0.0 else float((a.get("goes", {}) as Dictionary).get("of", 0)))
		elif float(n.get("cast", 0)) > 0.0: how = "%.1f s to cast" % float(n.cast)
		var far := float(n.get("range", 0))
		l.append({"l": how, "r": "%s %s" % [num(cost), n.get("power", "")] if cost > 0.0 else "", "colour": "dim"})
		if far > 5.0 or float(n.get("cd", 0)) > 0.0: l.append({"l": "Reach %s m" % num(far) if far > 5.0 else "In reach of a blow" if a.get("aim") == "foe" else "Round you" if a.get("aim") == "round" else "", "r": "Wait %s" % _wait(float(n.get("cd", 0))) if float(n.get("cd", 0)) > 0.0 else "", "colour": "dim"})
	if has == 0 and ranks: l.append({"l": "From level %d, at a trainer" % int(ranks[0].get("level", 1)) if not a.has("talent") else "Given by a talent", "colour": "good" if Sheet.level >= int(ranks[0].get("level", 1)) else "bad"})
	elif has and has < ranks.size() and rank == has: l.append({"l": "Next rank at level %d" % int(ranks[has].get("level", 1)), "colour": "accent" if Sheet.level >= int(ranks[has].get("level", 1)) else "dim"})
	return q

static func _wait(s: float) -> String: return "%s s" % num(s) if s < 120.0 else "%s min" % num(s / 60.0)
static func school(a: Dictionary) -> String: return {"physical": "Steel", "holy": "Light" if a.get("cls") == "warrior" else "Arcane"}.get(a.get("school"), str(a.get("school", "")).capitalize())

static func aura(a: Dictionary) -> Dictionary:
	var left := float(a.get("left", 0))
	var name_ := str(a.get("name", ""))
	if name_ == "": name_ = str(Rules.ability(str(a.get("id", ""))).get("name", str(a.get("id", "")).capitalize()))
	return {"title": name_, "colour": UiLook.hue("bad" if a.get("bad", false) else "head"), "text": a.get("text", ""), "sub": "%s left" % UiLook.time(left) + (" s" if left < 90.0 else "") if float(a.get("of", 0)) > 0.0 else "", "right": "x%d" % int(a.stacks) if int(a.get("stacks", 1)) > 1 else ""}

## A talent with what it gives now and at the next point. t: its row in data/talents.json, tree: the tree's.
static func talent(t: Dictionary, tree: Dictionary, why := "") -> Dictionary:
	var has := Sheet.talent(t.id)
	var most := int(t.get("max", 1))
	var q := {"title": t.get("name", ""), "colour": UiLook.legible(Color(str(tree.get("colour", "ffffff"))), false), "sub": "%d of %d" % [has, most], "text": talent_words(t, maxi(1, has)), "lines": [], "foot": "Left puts a point in, right takes one back" if has or why == "" else ""}
	if has and has < most: q.next = {"title": "Next point", "text": talent_words(t, has + 1)}
	if why and has < most: q.lines.append({"l": why, "colour": "bad"})
	return q

static func talent_words(t: Dictionary, points: int) -> String:
	var w: Variant = Ui.maybe(Talents, "words", [t.id, points])
	if w: return str(w)
	var each: Array = t.get("each", [])
	var v: Variant = each[clampi(points - 1, 0, each.size() - 1)] if each else ""
	return str(t.get("text", "")).replace("{v}", num(float(v)) if v is float or v is int else str(v))
