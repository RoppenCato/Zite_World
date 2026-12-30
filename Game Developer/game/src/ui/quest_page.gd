class_name UiQuestPage
extends UiPanel
## One quest on parchment: offered (take it or not), under way, or done, with a pick of pieces. what: {"id", "how": "offer" "under_way" "reward", "who", "next": Callable}. Owner: Glenn.

var _pick := -1
var _cells: UiCells
var _yes: Button
var _says: Label                ## the words of whoever gives it

func make() -> void:
	heading = "Quest"
	wide = 540.0      # so wide that every task stands whole on its page over the bars
	place = "left"
	near = true
	pauses = false
	sound = "page"

func fresh() -> void:
	clear()
	if foot: for c in foot.get_children(): c.queue_free()
	if not what is Dictionary: return
	var id: String = what.id
	var c := UiQuestTools.card(id)
	if c.is_empty(): return
	var how: String = what.get("how", "offer")
	heading = what.get("who", "") if what.get("who", "") else "Quest"
	begin_page("Parch")
	_says = lay(self, c, how)
	end()
	_pick = -1
	foot_row().alignment = BoxContainer.ALIGNMENT_CENTER
	into = foot
	match how:
		"offer":
			button("I will do it", func() -> void:
				Quests.take(id)
				_next(), "Go", "")
			button("Not now", _next)
		"reward", "ready":
			_yes = button("Thank you", func() -> void: _finish(id, c), "Go", "")
			_yes.disabled = c.get("pick", []).size() > 1
		_: button("I am on my way", _next)
	into = body

func _finish(id: String, c: Dictionary) -> void:
	var n: int = c.get("pick", []).size()
	Quests.finish(id, _pick if n > 1 else 0 if n == 1 else -1)
	if Quests.state(id) != "ready": _next()

func _next() -> void:
	var f: Variant = what.get("next")
	if f is Callable and f.is_valid(): f.call()
	else: Ui.shut("quest")

## The words, the tasks and what it gives, on whatever page p has begun.
static func lay(p: UiPanel, c: Dictionary, how: String) -> Label:
	p.title(c.name)
	if how != "reward" and how != "ready":
		var over_ := int(c.level) - Sheet.level
		var lv := p.note("Level %d%s" % [int(c.level), ", too hard for you now" if over_ > 4 else ", hard" if over_ > 2 else ""], "InkSoft")
		lv.add_theme_font_override("font", UiLook.strong)
		lv.add_theme_color_override("font_color", UiLook.legible(UiHud.danger(int(c.level)), true))
	var l := p.note(str(c.get("say", "")))
	l.add_theme_constant_override("line_spacing", 4)
	if how != "reward" and how != "ready":
		p.gap(3)
		for t: Dictionary in c.tasks:
			var r := p.begin_row(8)
			if t.get("icon", ""):      # a thing he is to bring: its picture, with the small crystal once he has it
				p.drawn(Vector2(34, 34), func(k: Control) -> void:
					Icons.draw(k, t.icon, Rect2(1, 1, 32, 32))
					UiBox.nine(k.get_canvas_item(), "cell_rim", Rect2(0, 0, 34, 34), UiLook.hue("metal"))
					if t.done: UiLook.put(k, "gem", Vector2(30, 30), 13.0))
			else: p.drawn(Vector2(16, 22), func(k: Control) -> void: UiLook.put(k, "gem", Vector2(8, 12), 11.0, Color.WHITE if t.done else Color(0.55, 0.5, 0.6, 0.75)))
			var w := p.note("%s%s" % [t.words, "" if int(t.n) < 2 and how == "offer" else "   %d / %d" % [t.have, t.n] if how != "offer" else "   %d" % t.n], "InkHead" if false else "Ink")
			w.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			w.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			w.add_theme_font_override("font", UiLook.strong)
			if t.done: w.add_theme_color_override("font_color", UiLook.hue("ink_good"))
			p.end()
			r.alignment = BoxContainer.ALIGNMENT_BEGIN
	p.gap(3)
	var g := p.begin_row(16)
	g.alignment = BoxContainer.ALIGNMENT_BEGIN
	p.note("You will get" if how != "reward" else "Your reward", "InkSoft")
	if int(c.get("xp", 0)): p.note("%s experience" % UiLook.num(int(c.xp)), "Ink").add_theme_font_override("font", UiLook.strong)
	if int(c.get("coins", 0)): p.put(UiCoins.new(int(c.coins), 0, "ink"))
	p.end()
	var gift: Array = c.get("gift", [])
	if gift:
		var k := p.cells(8, gift.size(), func(i: int) -> Dictionary: return UiBagTools.cell_of(gift[i][0], int(gift[i][1])))
		k.card = func(i: int) -> Dictionary: return UiCard.item(gift[i][0], "", 0)
	var pick: Array = c.get("pick", [])
	if pick:
		p.note("Choose one of these" if pick.size() > 1 else "And this", "InkSoft")
		for i in pick.size():
			var b := p.button("", func() -> void: if p is UiQuestPage and how in ["reward", "ready"]: (p as UiQuestPage).choose(i), "RowInk")
			b.custom_minimum_size = Vector2(0, 54)
			b.toggle_mode = false
			b.set_meta("pick", i)
			b.draw.connect(func() -> void:
				if p is UiQuestPage and (p as UiQuestPage)._pick == i: UiLook.lay(b, "ink_on", Rect2(Vector2.ZERO, b.size))
				UiCells.draw_place(b, Rect2(5, 4, 46, 46), UiBagTools.cell_of(pick[i]))
				UiLook.write_in(b, pick[i].name, Vector2(62, 24), b.size.x - 74, 17, UiLook.legible(Items.colour(pick[i]), true), UiLook.strong, 0.0)
				var q := Items.card(pick[i])
				var w := []
				for x: Dictionary in q.get("lines", []): if str(x.get("l", "")).begins_with("+"): w.append(x.l)
				UiLook.write_in(b, ", ".join(w.slice(0, 3)), Vector2(62, 43), b.size.x - 74, 14, UiLook.hue("ink_soft"), UiLook.soft, 0.0))
			b.mouse_entered.connect(func() -> void: Ui.it.tip.lay(UiCard.item(pick[i], "", 0), b, p))
			b.mouse_exited.connect(func() -> void: Ui.it.tip.away(b))
	return l

## What he gets for it stands in sight: a page too long for the glass moves its lines closer.
func fit() -> void:
	super()
	if seen_short() <= 0.5 or not is_instance_valid(_says) or _says.has_theme_constant_override("tight"): return
	_says.add_theme_constant_override("tight", 1)
	_says.add_theme_constant_override("line_spacing", 0)
	(_says.get_parent() as Container).add_theme_constant_override("separation", 6)
	super()

## How much of what he gets lies under the edge of the page (for the tests).
func seen_short() -> float: return maxf(0.0, body.get_combined_minimum_size().y - _scroll.size.y)

func choose(i: int) -> void:
	_pick = i
	_yes.disabled = false
	for b: Button in find_children("*", "Button", true, false): b.queue_redraw()
