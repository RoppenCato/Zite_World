class_name UiLook
extends RefCounted
## What everything on the glass is made of. **One file decides all of it: game/ui/themes/<name>.json** (its colours by name, its fonts, and of which pieces each box is laid). Another look is another such file; the settings show
## every one there is, and data/game.json may name the one the game begins with ("theme"). The pieces themselves are grey pictures (game/ui/art, made by tools/ui/pieces.py) that take the theme's colours.
##
## Sizes are units of the interface: the picture is 900 of them high on a computer, whatever the window (Ui.fit). In code: UiLook.hue("health"), UiLook.write(canvas, "words", at, size), UiLook.box("page"), UiLook.icon("sword").
## Letters laid out by Godot itself take a variation of the theme: Label Head Title Small Ink InkSoft InkHead; Button Chip Row RowInk Bare; PanelContainer Page Well Tip.

const DIR := "res://ui/"
const FIRST := "stone"

static var T := {}                       ## the theme's file
static var spec := {}                    ## how large each piece is
static var text: Font
static var strong: Font
static var title: Font
static var soft: Font
static var theme: Theme
static var size := 18
static var name := ""
static var _hues := {}
static var _pics := {}
static var _icons := {}
static var _laid := {}
static var _keys := StyleBoxFlat.new()

static func names() -> Array:
	var l := []
	for f in ResourceLoader.list_directory(DIR + "themes/"): if f.ends_with(".json"): l.append(f.get_basename())
	if l.is_empty(): for f in DirAccess.get_files_at(DIR + "themes/"): if f.ends_with(".json"): l.append(f.get_basename())
	return l

## What a theme calls itself, for the settings.
static func called(n: String) -> String: return str((JSON.parse_string(FileAccess.get_file_as_string(DIR + "themes/%s.json" % n)) as Dictionary).get("name", n))

static func start(n := "") -> void:
	if spec.is_empty(): spec = JSON.parse_string(FileAccess.get_file_as_string(DIR + "art/pieces.json"))
	if not FileAccess.file_exists(DIR + "themes/%s.json" % n): n = FIRST
	name = n
	T = JSON.parse_string(FileAccess.get_file_as_string(DIR + "themes/%s.json" % n))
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
		c = Color(str(T.colours[n])) if T.colours.has(n) else Color.from_string(n, Color.MAGENTA)
		_hues[n] = c
	return c if a == 1.0 else Color(c, c.a * a)

static var _read := {}
## The same colour for writing: on a page (as dark or as light as it takes to be read there), and on the glass over the world, where letters have a dark rim.
static func on_page(n: String) -> Color:
	var k := "p" + n
	if not _read.has(k): _read[k] = _legible(hue(n), hue("ink").get_luminance() < 0.4)
	return _read[k]

static func on_glass(n: String, a := 1.0) -> Color:
	var k := "g" + n
	if not _read.has(k): _read[k] = _legible(hue(n), false)
	return Color(_read[k], a)

static func _legible(c: Color, light: bool) -> Color:
	for i in 24:
		var y := c.srgb_to_linear().get_luminance()
		if light and y > 0.13: c = Color.from_ok_hsl(c.ok_hsl_h, minf(1.0, c.ok_hsl_s * 1.02), c.ok_hsl_l * 0.95)
		elif not light and y < 0.30: c = Color.from_ok_hsl(c.ok_hsl_h, c.ok_hsl_s, minf(1.0, c.ok_hsl_l + 0.025))
		else: break
	return c

static func hud(k: String, other: Variant = null) -> Variant: return T.get("hud", {}).get(k, other)

# ---- pictures ----

static func pic(n: String) -> Texture2D:
	var t: Variant = _pics.get(n)
	if t == null:
		var s: Dictionary = spec[n.trim_suffix("_t")]
		t = _soft(DIR + "art/%s.png" % n, Vector2i(int(s.w), int(s.h)))
		_pics[n] = t
	return t

## Read with its smaller sizes, so that it does not crawl when it is drawn small.
static func _soft(f: String, units := Vector2i.ZERO) -> Texture2D:
	var im: Image = (load(f) as Texture2D).get_image()
	if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	im.generate_mipmaps()
	var t := ImageTexture.create_from_image(im)
	if units: t.set_size_override(units)
	return t

static func measure(n: String) -> Vector2: return Vector2(spec[n].w, spec[n].h)

## A thing's picture: game/ui/icon/<name>.png.
static func icon(n: String) -> Texture2D:
	if not _icons.has(n):
		var f := DIR + "icon/%s.png" % n
		_icons[n] = _soft(f) if n and ResourceLoader.exists(f) else null
	return _icons[n]

static func draw_icon(c: CanvasItem, n: String, at: Vector2, w: float, tint := Color.WHITE) -> void:
	var t := icon(n)
	if t: c.draw_texture_rect(t, Rect2(at - Vector2(w, w) * 0.5, Vector2(w, w)), false, tint)
	else: write(c, n.left(2).to_upper(), at + Vector2(0, w * 0.14), roundi(w * 0.4), hue("dim"), strong, 0.5)

## A piece about its middle, body and metal; w: how wide.
static func put(c: CanvasItem, n: String, at: Vector2, w: float, body: Color, metal := Color(0, 0, 0, 0)) -> void:
	var s := measure(n) * w / float(spec[n].w)
	c.draw_texture_rect(pic(n), Rect2(at - s * 0.5, s), false, body)
	if metal.a > 0.0 and spec[n].trim: c.draw_texture_rect(pic(n + "_t"), Rect2(at - s * 0.5, s), false, metal)

static func box(n: String, pad := Vector4(16, 10, 16, 10)) -> UiBox: return UiBox.new(T.boxes[n], pad)

## A box laid down from any _draw.
static func lay(c: CanvasItem, n: String, r: Rect2, a := 1.0) -> void:
	if not _laid.has(n): _laid[n] = box(n)
	(_laid[n] as UiBox).lay(c.get_canvas_item(), r, a)

# ---- letters ----

static func wide(s: String, size_: int, f: Font = null) -> float: return (f if f else text).get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_).x

## One line. align 0 from the point to the right, 0.5 about it, 1 to its left. edge: a dark rim, so that it is read over anything.
static func write(c: CanvasItem, s: String, at: Vector2, size_: int, colour := Color.WHITE, f: Font = null, align := 0.0, edge := 0.0) -> void:
	if f == null: f = text
	if align > 0.0: at.x -= wide(s, size_, f) * align
	if edge > 0.0: c.draw_string_outline(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, int(edge * 2.0), Color(hue("edge"), 0.85 * colour.a))
	c.draw_string(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, colour)

## A heading in the theme's own way: in capitals and set apart, or not. About the point; gives how wide it is.
static func heading(c: CanvasItem, s: String, at: Vector2, size_: int, colour: Color, edge := 0.0) -> float:
	if T.title_caps: s = s.to_upper()
	var gap := float(T.title_gap) * size_ / 24.0
	var w := wide(s, size_, title) + gap * (s.length() - 1)
	for p in 2:
		if p == 0 and edge <= 0.0: continue
		var x := at.x - w * 0.5
		for ch in s:
			if p == 0: c.draw_string_outline(title, Vector2(x, at.y), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, int(edge * 2.0), Color(hue("edge"), 0.8 * colour.a))
			else: c.draw_string(title, Vector2(x, at.y), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, size_, colour)
			x += wide(ch, size_, title) + gap
	return w

static func broken(s: String, w: float, size_: int, f: Font = null) -> PackedStringArray:
	var o := PackedStringArray()
	var l := ""
	for q in s.split(" "):
		if l and wide(l + " " + q, size_, f) > w:
			o.append(l)
			l = q
		else: l = l + " " + q if l else q
	o.append(l)
	return o

## A key of the keyboard with its middle at the point; gives how wide it is.
static func key(c: CanvasItem, k: String, at: Vector2, a := 1.0, only_measure := false) -> float:
	var w := maxf(26.0, wide(k, 15, strong) + 14.0)
	if not only_measure:
		_keys.bg_color = Color("#f1ece1", a)
		_keys.border_color = Color("#a79d8b", a)
		_keys.border_width_bottom = 3
		_keys.set_corner_radius_all(5)
		c.draw_style_box(_keys, Rect2(at.x - w * 0.5, at.y - 13.0, w, 26.0))
		write(c, k, at + Vector2(0, 5.4), 15, Color("#1d1a17", a), strong, 0.5)
	return w

# ---- the theme for what Godot lays out itself ----

static func _make() -> void:
	var t := Theme.new()
	theme = t
	t.default_font = text
	t.default_font_size = size
	_label(t, "Label", "text", text, size)
	_label(t, "Head", "head", strong, size + 3)
	_label(t, "Title", "head", title, size + 14)
	_label(t, "Small", "dim", soft, size - 2)
	_label(t, "Ink", "ink", text, size)
	_label(t, "InkSoft", "ink_soft", soft, size - 2)
	_label(t, "InkHead", "accent", strong, size + 3)
	_button(t, "Button", "button", "button_over", "button_down", Vector4(22, 9, 22, 11), "text", strong, size + 1)
	_button(t, "Chip", "chip", "chip_over", "chip_on", Vector4(15, 6, 15, 7), "text", strong, size - 1)
	_button(t, "Row", "", "chip", "chip_on", Vector4(14, 7, 14, 8), "text", text, size)
	for k: String in ["Chip", "Row"]: for c: String in ["font_pressed_color", "font_hover_pressed_color"]: t.set_color(c, k, Color.WHITE)
	_button(t, "RowInk", "", "", "", Vector4(8, 5, 8, 6), "ink", strong, size)
	for c: String in ["font_hover_color", "font_pressed_color", "font_hover_pressed_color"]: t.set_color(c, "RowInk", hue("accent"))
	_button(t, "Bare", "", "", "", Vector4(0, 0, 0, 0), "text", text, size)
	t.set_stylebox("panel", "PanelContainer", box("board", Vector4(30, 26, 30, 28)))
	for q: Array in [["Page", "page", Vector4(20, 16, 20, 16)], ["Well", "well", Vector4(12, 12, 12, 12)], ["Tip", "tip", Vector4(16, 12, 16, 14)]]:
		t.set_type_variation(q[0], "PanelContainer")
		t.set_stylebox("panel", q[0], box(q[1], q[2]))
	t.set_stylebox("normal", "LineEdit", box("field", Vector4(12, 7, 12, 8)))
	t.set_stylebox("focus", "LineEdit", StyleBoxEmpty.new())
	for c: String in ["font_color", "font_selected_color", "caret_color"]: t.set_color(c, "LineEdit", hue("ink"))
	t.set_color("selection_color", "LineEdit", hue("metal", 0.4))
	t.set_font("font", "LineEdit", strong)
	t.set_font_size("font_size", "LineEdit", size + 4)
	var light := hue("board").get_luminance() > 0.6
	var groove := StyleBoxFlat.new()
	groove.bg_color = hue("frame") if light else hue("well").darkened(0.35)
	groove.set_corner_radius_all(4)
	groove.content_margin_top = 4
	groove.content_margin_bottom = 4
	var full: StyleBoxFlat = groove.duplicate()
	full.bg_color = hue("metal")
	t.set_stylebox("slider", "HSlider", groove)
	for s: String in ["grabber_area", "grabber_area_highlight"]: t.set_stylebox(s, "HSlider", full)
	var knob := _knob()
	for s: String in ["grabber", "grabber_highlight", "grabber_disabled"]: t.set_icon(s, "HSlider", knob)
	var thin: StyleBoxFlat = groove.duplicate()
	thin.content_margin_left = 5
	thin.content_margin_right = 5
	for s: String in ["scroll", "scroll_focus"]: t.set_stylebox(s, "VScrollBar", thin)
	var grip: StyleBoxFlat = thin.duplicate()
	grip.bg_color = hue("dim") if light else hue("frame").darkened(0.12)
	for s: String in ["grabber", "grabber_highlight", "grabber_pressed"]: t.set_stylebox(s, "VScrollBar", grip)
	for s: String in ["panel", "focus"]: t.set_stylebox(s, "ScrollContainer", StyleBoxEmpty.new())

static func _knob() -> Texture2D:
	var im: Image = (load(DIR + "art/knob.png") as Texture2D).get_image()
	if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8)
	var c := hue("metal").lightened(0.25)
	for y in im.get_height():
		for x in im.get_width():
			var p := im.get_pixel(x, y)
			im.set_pixel(x, y, Color(p.r * c.r, p.g * c.g, p.b * c.b, p.a))
	im.generate_mipmaps()
	var t := ImageTexture.create_from_image(im)
	t.set_size_override(Vector2i(26, 26))
	return t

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
	t.set_color("font_disabled_color", kind, hue("dim", 0.55))
