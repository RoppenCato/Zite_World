class_name UiLook
extends RefCounted
## What everything on the glass is made of. **One file decides it: game/ui/themes/zite.json** (its colours by name, its fonts, and of which pieces each box is laid). The pieces are pictures in game/ui/art, made by tools/ui/pieces.py.
## Owner: Glenn.
##
## Sizes are units of the interface: the picture is 900 of them high on a computer, whatever the window (Ui.fit). In code: UiLook.hue("health"), UiLook.write(canvas, "words", at, size), UiLook.lay(canvas, "well", rect), UiLook.draw_icon(canvas, "m_fireball", at, 40).
## Letters laid out by Godot itself take a variation of the theme: Label Head Title Small Good Bad and, on parchment, Ink InkSoft InkHead; Button Go Chip Row RowInk Bare; PanelContainer Low Parch Well Tip.

const DIR := "res://ui/"
const FIRST := "zite"

static var T := {}                       ## the theme's file
static var spec := {}                    ## how large each piece is
static var text: Font
static var strong: Font
static var title: Font
static var soft: Font
static var theme: Theme
static var size := 17
static var _hues := {}
static var _pics := {}
static var _laid := {}
static var _read := {}
static var _keys := StyleBoxFlat.new()

static func start() -> void:
	if spec.is_empty(): spec = JSON.parse_string(FileAccess.get_file_as_string(DIR + "art/pieces.json"))
	T = JSON.parse_string(FileAccess.get_file_as_string(DIR + "themes/%s.json" % FIRST))
	_hues.clear()
	_read.clear()
	_laid.clear()
	size = int(T.size)
	text = _font("text")
	strong = _font("strong")
	title = _font("title")
	soft = _font("soft")
	_make()

static func _font(k: String) -> Font:
	var q: Array = T.fonts[k]
	var v := FontVariation.new()
	v.base_font = load(DIR + "fonts/" + str(q[0]))
	v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): int(q[1])}
	v.opentype_features = {TextServerManager.get_primary_interface().name_to_tag("lnum"): 1}      # figures as high as capitals: numbers are read at a glance
	return v

static func hue(n: String, a := 1.0) -> Color:
	var c: Variant = _hues.get(n)
	if c == null:
		c = Color(str(T.colours[n])) if T.colours.has(n) else Rules.SCHOOLS[n] if Rules.SCHOOLS.has(n) else Color.from_string(n, Color.WHITE)
		_hues[n] = c
	return c if a == 1.0 else Color(c, c.a * a)

## The same colour for writing: on parchment (as dark as it takes to be read there), and on the glass over the world, where letters have a dark rim.
static func on_page(n: String) -> Color:
	var k := "p" + n
	if not _read.has(k): _read[k] = legible(hue(n), true)
	return _read[k]

static func on_glass(n: String, a := 1.0) -> Color:
	var k := "g" + n
	if not _read.has(k): _read[k] = legible(hue(n), false)
	return Color(_read[k], a)

static func legible(c: Color, on_light: bool) -> Color:
	for i in 24:
		var y := c.srgb_to_linear().get_luminance()
		if on_light and y > 0.13: c = Color.from_ok_hsl(c.ok_hsl_h, minf(1.0, c.ok_hsl_s * 1.02), c.ok_hsl_l * 0.95)
		elif not on_light and y < 0.30: c = Color.from_ok_hsl(c.ok_hsl_h, c.ok_hsl_s, minf(1.0, c.ok_hsl_l + 0.025))
		else: break
	return c

# ---- pictures ----

static func pic(n: String) -> Texture2D:
	var t: Variant = _pics.get(n)
	if t == null:
		var s: Dictionary = spec[n]
		t = smooth(DIR + "art/%s.png" % n, Vector2i(int(s.w), int(s.h)))
		_pics[n] = t
	return t

## Read with its smaller sizes, so that it does not crawl when it is drawn small.
static func smooth(f: String, units := Vector2i.ZERO) -> Texture2D:
	var im: Image = (load(f) as Texture2D).get_image()
	if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	im.generate_mipmaps()
	var t := ImageTexture.create_from_image(im)
	if units: t.set_size_override(units)
	return t

static func measure(n: String) -> Vector2: return Vector2(spec[n].w, spec[n].h)

## A piece about its middle; w: how wide. c: a colour laid into a white one.
static func put(c: CanvasItem, n: String, at: Vector2, w: float, colour := Color.WHITE) -> void:
	var s := measure(n) * w / float(spec[n].w)
	c.draw_texture_rect(pic(n), Rect2(at - s * 0.5, s), false, colour)

static func draw_icon(c: CanvasItem, n: String, at: Vector2, w: float, tint := Color.WHITE) -> void: Icons.draw(c, n, Rect2(at - Vector2(w, w) * 0.5, Vector2(w, w)), tint)

static func box(n: String, pad := Vector4(16, 10, 16, 10)) -> UiBox: return UiBox.new(T.boxes[n], pad)

## A box laid down from any _draw.
static func lay(c: CanvasItem, n: String, r: Rect2, a := 1.0) -> void:
	if not _laid.has(n): _laid[n] = box(n)
	(_laid[n] as UiBox).lay(c.get_canvas_item(), r, a)

## A bar: its ground, what fills it (k of 1), and its gold rim. was: how much of it was there a moment ago, pale.
static func bar(c: CanvasItem, r: Rect2, k: float, colour: Color, was := 0.0, rim := true, a := 1.0) -> void:
	var to := c.get_canvas_item()
	UiBox.nine(to, "bar", r, Color(1, 1, 1, a))
	var i := r.grow(-minf(2.6, r.size.y * 0.16)) if rim else r.grow(-1.2)
	for q: Array in [[was, Color(1, 1, 1, 0.55 * a)], [k, Color(colour.r * 1.12, colour.g * 1.12, colour.b * 1.12, colour.a * a)]]:
		if float(q[0]) <= 0.002: continue
		UiBox.nine(to, "fill", Rect2(i.position, Vector2(maxf(3.0, i.size.x * clampf(q[0], 0.0, 1.0)), i.size.y)), q[1])
	if rim: UiBox.nine(to, "bar_rim", r, Color(1, 1, 1, a))

# ---- letters ----

static func wide(s: String, size_: int, f: Font = null) -> float: return (f if f else text).get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x

static var hears := false      ## tests/words.gd listens: every line that is drawn is kept in `heard`, and what had to be cut short in `short`
static var heard := {}
static var short := {}

## One line. align 0 from the point to the right, 0.5 about it, 1 to its left. edge: a dark rim, so that it is read over anything.
static func write(c: CanvasItem, s: String, at: Vector2, size_: int, colour := Color.WHITE, f: Font = null, align := 0.0, edge := 0.0) -> void:
	if hears: heard[s] = true
	if f == null: f = text
	if align > 0.0: at.x -= wide(s, size_, f) * align
	if edge > 0.0: c.draw_string_outline(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, int(edge * 2.0), Color(hue("edge"), 0.88 * colour.a))
	c.draw_string(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, colour)

## The same, made smaller until it fits.
static func write_in(c: CanvasItem, s: String, at: Vector2, room: float, size_: int, colour := Color.WHITE, f: Font = null, align := 0.0, edge := 0.0) -> void:
	while size_ > 11 and wide(s, size_, f) > room: size_ -= 1
	if wide(s, size_, f) > room:
		if hears: short[s] = room
		while s.length() > 3 and wide(s + "...", size_, f) > room: s = s.left(-1)
		s += "..."
	write(c, s, at, size_, colour, f, align, edge)

## A heading in the letters of the title. About the point; gives how wide it is.
static func heading(c: CanvasItem, s: String, at: Vector2, size_: int, colour: Color, edge := 0.0) -> float:
	var w := wide(s, size_, title)
	write(c, s, at, size_, colour, title, 0.5, edge)
	return w

static func broken(s: String, w: float, size_: int, f: Font = null) -> PackedStringArray:
	var o := PackedStringArray()
	for part in s.split("\n"):
		var l := ""
		for q in part.split(" "):
			if l and wide(l + " " + q, size_, f) > w:
				o.append(l)
				l = q
			else: l = l + " " + q if l else q
		o.append(l)
	return o

## 1234567 -> 1,234,567
static func num(v: float) -> String:
	var s := str(roundi(absf(v)))
	var i := s.length() - 3
	while i > 0:
		s = s.insert(i, ",")
		i -= 3
	return ("-" if v <= -0.5 else "") + s

## Seconds as one reads them on a key or under an aura, short: 0.8  12  4m  30m  2h
static func time(s: float) -> String:
	if s < 1.0: return "%.1f" % maxf(0.0, s)
	if s < 90.0: return str(ceili(s) if s < 10.0 else roundi(s))
	return "%dm" % roundi(s / 60.0) if s < 5400.0 else "%dh" % roundi(s / 3600.0)

## The same in a line of words: 12 s  4 min  2 h
static func lasts(s: float) -> String:
	if s < 90.0: return time(s) + " s"
	return "%d min" % roundi(s / 60.0) if s < 5400.0 else "%d h" % roundi(s / 3600.0)

## A key of the keyboard with its middle at the point; gives how wide it is.
static func key(c: CanvasItem, k: String, at: Vector2, a := 1.0, only_measure := false) -> float:
	var w := maxf(26.0, wide(k, 15, strong) + 14.0)
	if not only_measure:
		_keys.bg_color = Color("#fff3d2", a)
		_keys.border_color = Color("#b98f45", a)
		_keys.border_width_bottom = 3
		_keys.set_corner_radius_all(6)
		c.draw_style_box(_keys, Rect2(at.x - w * 0.5, at.y - 13.0, w, 26.0))
		write(c, k, at + Vector2(0, 5.4), 15, Color("#2a2036", a), strong, 0.5)
	return w

# ---- the theme for what Godot lays out itself ----

static func _make() -> void:
	var t := Theme.new()
	theme = t
	t.default_font = text
	t.default_font_size = size
	_label(t, "Label", "text", text, size)
	_label(t, "Head", "head", title, size + 5)
	_label(t, "Title", "head", title, size + 14)
	_label(t, "Small", "dim", soft, size - 2)
	_label(t, "Strong", "text", strong, size)
	_label(t, "Good", "good", strong, size - 1)
	_label(t, "Bad", "bad", strong, size - 1)
	_label(t, "Ink", "ink", text, size)
	_label(t, "InkSoft", "ink_soft", soft, size - 1)
	_label(t, "InkHead", "ink_head", title, size + 5)
	_button(t, "Button", "button", "button_over", "button_down", Vector4(24, 10, 24, 12), "text", strong, size)
	_button(t, "Go", "go", "go_over", "go_down", Vector4(26, 11, 26, 13), "text", strong, size + 2)
	_button(t, "Chip", "chip", "chip_over", "chip_on", Vector4(15, 6, 15, 7), "text", strong, size - 2)
	_button(t, "Row", "", "line_over", "line_on", Vector4(12, 7, 12, 8), "text", text, size)
	_button(t, "RowInk", "", "ink_over", "ink_on", Vector4(8, 5, 8, 6), "ink", strong, size - 1)
	for c: String in ["font_hover_color", "font_pressed_color", "font_hover_pressed_color"]: t.set_color(c, "RowInk", hue("ink_head"))
	_button(t, "Bare", "", "", "", Vector4(0, 0, 0, 0), "text", text, size)
	for k: String in ["Button", "Go"]: t.set_stylebox("disabled", k, box("button_off", Vector4(24, 10, 24, 12)))
	t.set_stylebox("panel", "PanelContainer", box("board", Vector4(30, 26, 30, 28)))
	for q: Array in [["Low", "low", Vector4(24, 20, 24, 22)], ["Parch", "parch", Vector4(26, 20, 26, 22)], ["Well", "well", Vector4(12, 10, 12, 12)], ["Tip", "tip", Vector4(18, 14, 18, 16)], ["Slip", "tip", Vector4(13, 13, 13, 13)]]:
		t.set_type_variation(q[0], "PanelContainer")
		t.set_stylebox("panel", q[0], box(q[1], q[2]))
	t.set_stylebox("normal", "LineEdit", box("field", Vector4(14, 7, 14, 8)))
	t.set_stylebox("focus", "LineEdit", StyleBoxEmpty.new())
	for c: String in ["font_color", "font_selected_color", "caret_color"]: t.set_color(c, "LineEdit", hue("text"))
	t.set_color("font_placeholder_color", "LineEdit", hue("dim", 0.7))
	t.set_color("selection_color", "LineEdit", hue("crystal", 0.35))
	t.set_font("font", "LineEdit", strong)
	t.set_font_size("font_size", "LineEdit", size + 3)
	var groove := StyleBoxFlat.new()
	groove.bg_color = hue("edge")
	groove.set_corner_radius_all(4)
	groove.content_margin_top = 4
	groove.content_margin_bottom = 4
	var full: StyleBoxFlat = groove.duplicate()
	full.bg_color = hue("crystal").darkened(0.25)
	t.set_stylebox("slider", "HSlider", groove)
	for s: String in ["grabber_area", "grabber_area_highlight"]: t.set_stylebox(s, "HSlider", full)
	for s: String in ["grabber", "grabber_highlight", "grabber_disabled"]: t.set_icon(s, "HSlider", pic("knob"))
	var thin := StyleBoxFlat.new()
	thin.bg_color = Color(hue("edge"), 0.5)
	thin.set_corner_radius_all(4)
	thin.content_margin_left = 4
	thin.content_margin_right = 4
	for s: String in ["scroll", "scroll_focus"]: t.set_stylebox(s, "VScrollBar", thin)
	var grip: StyleBoxFlat = thin.duplicate()
	grip.bg_color = hue("metal").darkened(0.2)
	for s: String in ["grabber", "grabber_highlight", "grabber_pressed"]: t.set_stylebox(s, "VScrollBar", grip)
	for s: String in ["panel", "focus"]: t.set_stylebox(s, "ScrollContainer", StyleBoxEmpty.new())

static func _label(t: Theme, kind: String, colour: String, f: Font, s: int) -> void:
	if kind != "Label": t.set_type_variation(kind, "Label")
	t.set_color("font_color", kind, hue(colour))
	t.set_font("font", kind, f)
	t.set_font_size("font_size", kind, s)
	t.set_constant("line_spacing", kind, 1)

static func _button(t: Theme, kind: String, normal: String, over: String, down: String, pad: Vector4, colour: String, f: Font, s: int) -> void:
	if kind != "Button": t.set_type_variation(kind, "Button")
	for q: Array in [["normal", normal], ["hover", over], ["pressed", down], ["hover_pressed", down], ["disabled", normal]]:
		var b: StyleBox = box(q[1], pad) if q[1] else StyleBoxEmpty.new()
		if not q[1]:
			b.content_margin_left = pad.x
			b.content_margin_top = pad.y
			b.content_margin_right = pad.z
			b.content_margin_bottom = pad.w
		t.set_stylebox(q[0], kind, b)
	t.set_stylebox("focus", kind, StyleBoxEmpty.new())
	t.set_font("font", kind, f)
	t.set_font_size("font_size", kind, s)
	for c: String in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]: t.set_color(c, kind, hue(colour))
	t.set_color("font_disabled_color", kind, hue("dim", 0.6))
	t.set_constant("h_separation", kind, 8)
