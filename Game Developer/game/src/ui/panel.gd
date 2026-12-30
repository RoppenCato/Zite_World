class_name UiPanel
extends PanelContainer
## A board. One of your own is a script that extends this and says what stands on it:
##
##     extends UiPanel
##     func make() -> void:                     # once
##         heading = "Skills"
##         wide = 640.0                         # units; never wider than the glass
##         place = "left"                       # left, right, mid; a left one and a right one stand together
##         pauses = false                       # the world goes on
##         note("Points left: 3")
##     func fresh() -> void:                    # each time it opens, and when somebody calls Ui.fresh("skills"): clear() and lay it anew, or change what is there
##
## What there is to lay on it, one under the other in `into`:
##     note(words, kind)  title(words)  button(words, act, kind)  chips(words, [[value, name], ...], chosen, act)  slider(...)  switch(...)  cells(...)  drawn(size, func(c): ...)
##     begin_page() / end()      a parchment or a well on the board          begin_row() / end()      side by side          begin_column()  begin_flow()  gap(8)  fill()
## Kinds of words: Label Strong Head Title Small Good Bad on the glass, Ink InkSoft InkHead on parchment. Owner: Glenn.

const TOP := 112.0             ## under his frames
const LOW := 142.0             ## over his bars
const BY_HIM := 40.0           ## so far left of the middle ends a board that stands near it
const MIDDLE := 170.0          ## so far to either side of the middle boards that open together leave free: there he runs

var heading := ""
var wide := 560.0
var tall := 0.0                ## at least so high
var place := "mid"
var pauses := true
var dark := 0.0                ## how much the world goes dark behind it
var stays := false             ## Esc does not shut it
var beside: Array = []         ## boards that open with it
var sound := "open"            ## when it opens, and when it is shut: ui_<name>
var shuts := "close"
var bare := false              ## no glass under it
var crest := true              ## the crystal over it
var high := -1.0               ## a mid one: where its middle stands, as a share of the glass; under nought: a little over the middle
var near := false              ## a left one: not at the edge of the glass but beside the middle, where he and whoever he speaks with stand
var deep := false              ## it may reach down to the foot of the glass where it stands beside the bars and not over them
var foot: Control              ## what stands under all that rolls: put there with into = foot_row()

var what: Variant = null       ## what it was opened with
var back := ""
var body: VBoxContainer
var into: Container
var _all: VBoxContainer
var _scroll: ScrollContainer
var _head: UiHead
var _stack: Array[Container] = []
var _on_page := 0

func make() -> void: pass
func fresh() -> void: pass
func tick(_dt: float) -> void: pass
func covers(p: Vector2) -> bool: return get_global_rect().has_point(p)      ## what is pressed there is meant for the board, not for the world
func gone() -> void: pass                         ## it was shut
func key(_e: InputEvent) -> bool: return false    ## a key while it is open; true: taken

func start() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation", 10)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	into = body
	_all = VBoxContainer.new()
	_all.add_theme_constant_override("separation", 10)
	add_child(_all)
	_head = UiHead.new(self)
	_all.add_child(_head)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.add_child(body)
	_all.add_child(_scroll)
	make()
	if bare: add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	elif crest:
		var c := Control.new()
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(c)
		c.draw.connect(func() -> void: UiLook.put(c, "crest", Vector2(c.size.x * 0.5, -19.0), 150.0))

func _pad() -> Vector2: return get_theme_stylebox("panel").get_minimum_size()

## A row under the part that rolls, always in sight.
func foot_row() -> HBoxContainer:
	if foot == null:
		foot = HBoxContainer.new()
		foot.add_theme_constant_override("separation", 12)
		_all.add_child(foot)
	return foot

## Its size and place on the glass as it is now: as high as what stands on it, and it rolls when that is more than there is room for.
func fit() -> void:
	if _scroll == null: return
	var g := Ui.stage()
	var edge := 14.0
	_head.visible = heading != ""
	var pad := _pad()
	var w := minf(wide, g.size.x - edge * 2.0)
	var need := body.get_combined_minimum_size().y
	var top := 34.0 if pauses or place == "mid" else TOP
	var low := 20.0 if pauses else LOW
	if place == "right" and not pauses: top = UiMini.LOW + 12.0      # under the small map
	if near: top = 60.0
	if g.size.y < 800.0 and not pauses: top = 34.0
	if deep and (place == "left" and not near and g.position.x + edge + w + 6.0 < Ui.it.hud.bars.rect(12).position.x or place == "right" and g.end.x - edge - w - 6.0 > Ui.it.hud.bars.areas()[1].end.x): low = 20.0
	var room := g.size.y - top - low - pad.y - (_head.get_combined_minimum_size().y + 10.0 if _head.visible else 0.0) - (foot.get_combined_minimum_size().y + 10.0 if foot and foot.visible else 0.0)
	var rolls := need > room + 0.5
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO if rolls else ScrollContainer.SCROLL_MODE_DISABLED      # a bar that comes by itself makes the words narrower, so longer, and stays for ever
	_scroll.custom_minimum_size = Vector2(w - pad.x, clampf(maxf(need, tall), 0.0, room))
	body.custom_minimum_size.x = w - pad.x - (16.0 if rolls else 0.0)
	var s := get_combined_minimum_size()
	s.x = maxf(w, s.x)
	if size != s: size = s
	var x := lerpf(g.position.x + edge, g.end.x - edge - s.x, {"left": 0.0, "mid": 0.5, "right": 1.0}[place])
	var y := top if place != "mid" else top + maxf(0.0, (g.size.y - top - low - s.y) * 0.45)
	if near:
		x = maxf(g.position.x + edge, g.get_center().x - BY_HIM - s.x)
		y += maxf(0.0, (g.size.y - top - low - s.y) * 0.4)
	if high >= 0.0: y = clampf(g.size.y * high - s.y * 0.5, 14.0, maxf(14.0, g.size.y - s.y - 14.0))
	position = Vector2(x, y).round()

## It opens at once, in a tenth of a second.
func come() -> void:
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.09)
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
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if into is VBoxContainer else TextServer.AUTOWRAP_OFF
	put(l)
	if l.autowrap_mode != TextServer.AUTOWRAP_OFF: l.size.x = into.size.x if into.size.x > 60.0 else maxf(200.0, wide - 80.0)      # until it is laid out: measured with no width it would break at every letter, and the board jump for a frame
	return l

func title(words: String) -> Label: return note(words, "InkHead" if _on_page else "Head")

func gap(h: float) -> void:
	var c := Control.new()
	c.custom_minimum_size = Vector2(h, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	put(c)

func fill() -> void:      ## takes up what room there is, in a row
	var c := Control.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	put(c)

## A gold line with the crystal in it.
func rule(w := 300.0) -> void:
	var c := drawn(Vector2(0, 20), func(k: Control) -> void: UiLook.put(k, "rule", k.size * 0.5, minf(w, k.size.x)))
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL

## Something drawn by hand.
func drawn(min_size: Vector2, act: Callable) -> Control:
	var c := Control.new()
	c.custom_minimum_size = min_size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func() -> void: act.call(c))
	put(c)
	return c

func button(words: String, act: Callable, kind := "", snd := "click") -> Button:
	var b := Button.new()
	b.text = words
	b.theme_type_variation = kind
	b.focus_mode = Control.FOCUS_NONE
	b.action_mode = BaseButton.ACTION_MODE_BUTTON_RELEASE
	if kind == "RowInk" or kind == "Row": b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.mouse_entered.connect(func() -> void: Ui.sound("hover", 0.3))
	b.pressed.connect(func() -> void:
		Ui.sound(snd)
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
		f.add_child(b)
		L.append(b)
		b.pressed.connect(func() -> void:
			Ui.sound("tab" if words == "" else "click")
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
	l.custom_minimum_size.x = 190.0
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
	n.custom_minimum_size.x = 56.0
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

## Parch: parchment, for quests and what is read in peace; Well: darker glass, for rows of things.
func begin_page(kind := "Well") -> PanelContainer:
	var p := PanelContainer.new()
	p.theme_type_variation = kind
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	put(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 7)
	p.add_child(v)
	_go(v)
	if kind == "Parch":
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

func begin_column(share := 1.0, sep := 8) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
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
