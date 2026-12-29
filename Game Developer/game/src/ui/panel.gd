class_name UiPanel
extends PanelContainer
## A board. One of your own is a script that extends this and says what stands on it:
##
##     extends UiPanel
##     func make() -> void:                     # once
##         heading = "Skills"
##         wide = 640.0                         # units; never wider than the glass
##         side = 1.0                           # 0 at the left, 0.5 in the middle, 1 at the right
##         pauses = false                       # the world goes on
##         note("Points left: 3")
##     func fresh() -> void:                    # each time it opens, and when somebody calls Ui.fresh("skills"): clear() and lay it anew, or change what is there
##
## What there is to lay on it, one under the other in `into`:
##     note(words, kind)  title(words)  button(words, act)  chips(words, [[value, name], ...], chosen, act)  slider(...)  switch(...)  row(words, right, act)  cells(...)
##     begin_page() / end()      a page of paper on the board          begin_row() / end()      side by side          gap(8)
## Kinds of words: Label Head Small on the board, Ink InkSoft InkHead on a page.

var heading := ""
var wide := 560.0
var tall := 0.0                ## at least so high
var side := 0.5
var high := 0.5                ## 0 at the top, 1 at the bottom
var pauses := true
var dark := 0.35               ## how much the world goes dark behind it
var stays := false             ## Esc does not shut it
var beside: Array = []         ## boards that open with it
var sound := "open"
var bare := false              ## no wood under it

var what: Variant = null       ## what it was opened with
var back := ""
var body: VBoxContainer
var into: Container
var _scroll: ScrollContainer
var _head: UiHead
var _stack: Array[Container] = []
var _on_page := 0

func make() -> void: pass
func fresh() -> void: pass
func tick(_dt: float) -> void: pass
func gone() -> void: pass                         ## it was shut
func key(_e: InputEvent) -> bool: return false    ## a key while it is open; true: taken
func keep_from(_old: UiPanel) -> void: pass       ## made anew in another look: what it should remember

func start() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation", 10)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	into = body
	make()
	if bare: add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var all := VBoxContainer.new()
	all.add_theme_constant_override("separation", 12)
	add_child(all)
	_head = UiHead.new(self)
	all.add_child(_head)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.add_child(body)
	all.add_child(_scroll)

## Its size and place on the glass as it is now: as high as what stands on it, and it rolls when that is more than there is room for.
func fit() -> void:
	if _scroll == null: return
	var g := Ui.size()
	var close := Ui.small()
	var edge := 8.0 if close else 26.0
	_head.visible = heading != ""
	var box := get_theme_stylebox("panel")
	var pad := box.get_minimum_size()
	var w := minf(wide, g.x - edge * 2.0)
	var need := body.get_combined_minimum_size().y
	var room := g.y - edge * 2.0 - pad.y - (_head.get_combined_minimum_size().y + 12.0 if _head.visible else 0.0)
	var rolls := need > room + 0.5
	_scroll.custom_minimum_size = Vector2(w - pad.x, clampf(maxf(need, tall), 0.0, room))
	body.custom_minimum_size.x = w - pad.x - (14.0 if rolls else 0.0)
	size = Vector2(w, 0.0)
	var s := get_combined_minimum_size()
	size = Vector2(w, s.y)
	position = Vector2(lerpf(edge, g.x - edge - w, side), lerpf(edge, g.y - edge - s.y, high)).round()

## It opens: up from a little below, in an eighth of a second.
func come() -> void:
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.12)
	_scroll.scroll_vertical = 0

func clear(c: Container = null) -> void:
	if c == null: c = body
	for q in c.get_children():
		c.remove_child(q)
		q.queue_free()
	if c == body:
		into = body
		_stack.clear()
		_on_page = 0

# ---- what can be laid on it ----

func put(c: Control) -> Control:
	into.add_child(c)
	return c

func note(words: String, kind := "") -> Label:
	var l := Label.new()
	l.text = words
	l.theme_type_variation = kind if kind else "Ink" if _on_page else "Label"
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if not into is VBoxContainer: l.autowrap_mode = TextServer.AUTOWRAP_OFF
	put(l)
	return l

func title(words: String) -> Label: return note(words, "InkHead" if _on_page else "Head")

func gap(h: float) -> void:
	var c := Control.new()
	c.custom_minimum_size = Vector2(h, h)
	put(c)

func fill() -> void:      ## takes up what room there is, in a row
	var c := Control.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	put(c)

func button(words: String, act: Callable, kind := "", snd := "tap") -> Button:
	var b := Button.new()
	b.text = words
	b.theme_type_variation = kind
	b.focus_mode = Control.FOCUS_NONE
	b.action_mode = BaseButton.ACTION_MODE_BUTTON_RELEASE
	if kind == "RowInk" or kind == "Row": b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	if Ui.small(): b.custom_minimum_size.y = 46.0
	b.pressed.connect(func() -> void:
		if snd: Snd.play(snd, 0.5)
		act.call())
	put(b)
	return b

## A choice whose every answer is seen: [[value, "words"], ...] or ["words", ...]; the chosen one stands out, a press takes another. act(value)
func chips(words: String, all: Array, chosen: Variant, act: Callable) -> HFlowContainer:
	if words: note(words, "InkSoft" if _on_page else "Small")
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 7)
	f.add_theme_constant_override("v_separation", 7)
	put(f)
	var L := []
	for q: Variant in all:
		var v: Variant = q[0] if q is Array else q
		var b := Button.new()
		b.text = str(q[1]) if q is Array else str(q)
		b.theme_type_variation = "Chip"
		b.toggle_mode = true
		b.button_pressed = typeof(v) == typeof(chosen) and v == chosen or (v is int or v is float) and (chosen is int or chosen is float) and is_equal_approx(v, chosen)
		b.focus_mode = Control.FOCUS_NONE
		if Ui.small(): b.custom_minimum_size.y = 42.0
		f.add_child(b)
		L.append(b)
		b.pressed.connect(func() -> void:
			Snd.play("tap", 0.4)
			for o: Button in L: o.set_pressed_no_signal(o == b)
			act.call(v))
	return f

func switch(words: String, on: bool, act: Callable) -> HFlowContainer: return chips(words, [[true, "On"], [false, "Off"]], on, act)

## show(value) -> what is written at its end.
func slider(words: String, from: float, to: float, value: float, act: Callable, show_ := Callable(), by := 0.01) -> HSlider:
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 14)
	put(r)
	var l := Label.new()
	l.text = words
	l.theme_type_variation = "Ink" if _on_page else "Label"
	l.custom_minimum_size.x = 110.0 if Ui.small() else 170.0
	r.add_child(l)
	var s := HSlider.new()
	s.min_value = from
	s.max_value = to
	s.step = by
	s.value = value
	s.focus_mode = Control.FOCUS_NONE
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	s.custom_minimum_size.y = 34.0
	r.add_child(s)
	var n := Label.new()
	n.theme_type_variation = l.theme_type_variation
	n.custom_minimum_size.x = 52.0
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	if not show_.is_valid(): show_ = func(v: float) -> String: return "%d%%" % roundi(v * 100.0)
	n.text = show_.call(value)
	r.add_child(n)
	s.value_changed.connect(func(v: float) -> void:
		n.text = show_.call(v)
		act.call(v))
	return s

## Places with things in them (cells.gd).
func cells(columns: int, count: int, of: Callable) -> UiCells:
	var c := UiCells.new(columns, count, of)
	put(c)
	return c

func begin_page(kind := "Page") -> PanelContainer:
	var p := PanelContainer.new()
	p.theme_type_variation = kind
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	put(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	p.add_child(v)
	_go(v)
	_on_page += 1
	v.set_meta("page", true)
	return p

func begin_row(sep := 12) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	put(h)
	_go(h)
	return h

func begin_flow(sep := 8) -> HFlowContainer:
	var h := HFlowContainer.new()
	h.add_theme_constant_override("h_separation", sep)
	h.add_theme_constant_override("v_separation", sep)
	put(h)
	_go(h)
	return h

func begin_column(share := 1.0) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.size_flags_stretch_ratio = share
	put(v)
	_go(v)
	return v

func _go(c: Container) -> void:
	_stack.append(into)
	into = c

func end() -> void:
	if into.has_meta("page"): _on_page -= 1
	into = _stack.pop_back()
