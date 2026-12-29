class_name UiCard
extends PanelContainer
## The card of a thing, by the pointer. What it reads (any may be left out):
##     {"name": "Iron sword", "rare": "rare", "level": 4, "sort": "One-handed sword", "sums": {"blow": 12, "armour": 0}, "lines": [["Burns for 4", "good"]], "words": "Found in the old mine.", "price": 24, "foot": "Right button: wear"}
## rare: common fine rare great, the colour of its name. sums: beside each stands how it differs from what he wears (Bag.worn_like). On a phone it stays, with a button for each thing one can do.

const WIDE := 290.0
const SUMS := {"blow": "Blow", "armour": "Armour", "hp": "Health", "breath": "Breath", "mana": "Mana", "heal": "Heals", "run": "Speed"}

static var names := {}               ## more words for a kit's own sums: UiCard.names.strength = "Strength"

var _box: VBoxContainer
var _q := {}
var _pinned := false
var _by := Rect2()

func _init() -> void:
	theme_type_variation = "Tip"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	_box = VBoxContainer.new()
	_box.add_theme_constant_override("separation", 3)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)

func style() -> void: away()

func away() -> void:
	visible = false
	_pinned = false
	_q = {}

func lay(q: Dictionary, acts: Array = [], by := Rect2()) -> void:
	if q == _q and visible and acts.is_empty(): return
	_q = q
	_pinned = by.size.x > 0.0
	_by = by
	for c in _box.get_children():
		_box.remove_child(c)
		c.queue_free()
	_line(str(q.get("name", "")), UiLook.on_page(str(q.get("rare", "common"))) if q.get("rare", "common") != "common" else UiLook.hue("ink"), UiLook.strong, UiLook.size + 2)
	var under := Bag.sort_words(q)
	if q.has("level"): under += ("%slevel %d" % [", " if under else "", int(q.level)])
	if under: _line(under.left(1).to_upper() + under.substr(1), UiLook.hue("ink_soft"), UiLook.soft, UiLook.size - 2)
	var S: Dictionary = q.get("sums", {})
	var W: Dictionary = Bag.worn_like(q).get("sums", {}) if not S.is_empty() else {}
	var all := S.keys()
	for k: String in W: if not k in all: all.append(k)
	for k: String in all:
		var v := float(S.get(k, 0.0))
		var r := HBoxContainer.new()
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_box.add_child(r)
		if v != 0.0 or not W.is_empty(): _line("%s %s" % [names.get(k, SUMS.get(k, k.capitalize())), num(v)], UiLook.hue("ink"), UiLook.text, UiLook.size, r)
		var d := v - float(W.get(k, 0.0))
		if not W.is_empty() and absf(d) > 0.001: _line("(%s%s)" % ["+" if d > 0.0 else "", num(d)], UiLook.on_page("good" if d > 0.0 else "bad"), UiLook.strong, UiLook.size, r)
	for l: Array in q.get("lines", []): _line(str(l[0]), UiLook.on_page(str(l[1]) if l.size() > 1 else "ink"), UiLook.text, UiLook.size)
	if q.has("words"): _line(str(q.words), UiLook.hue("ink_soft"), UiLook.soft, UiLook.size - 1)
	if q.has("price"): _line("Worth %d" % int(q.price), UiLook.hue("ink_soft"), UiLook.strong, UiLook.size - 2)
	if q.has("foot") and not _pinned: _line(str(q.foot), UiLook.hue("accent"), UiLook.soft, UiLook.size - 2)
	if acts:
		var f := HFlowContainer.new()
		f.add_theme_constant_override("h_separation", 6)
		f.add_theme_constant_override("v_separation", 6)
		_box.add_child(f)
		for a: Array in acts:
			var b := Button.new()
			b.text = a[0]
			b.theme_type_variation = "Chip"
			b.focus_mode = Control.FOCUS_NONE
			b.custom_minimum_size.y = 42.0
			f.add_child(b)
			b.pressed.connect(func() -> void:
				away()
				Snd.play("tap", 0.4)
				a[1].call())
	mouse_filter = Control.MOUSE_FILTER_STOP if acts else Control.MOUSE_FILTER_IGNORE
	visible = true
	size = Vector2.ZERO
	tick()

static func num(v: float) -> String: return str(roundi(v)) if absf(v - roundf(v)) < 0.05 else "%.1f" % v

func _line(words: String, colour: Color, f: Font, s: int, to: Container = null) -> void:
	var l := Label.new()
	l.text = words
	l.add_theme_font_override("font", f)
	l.add_theme_font_size_override("font_size", s)
	l.add_theme_color_override("font_color", colour)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if to == null and UiLook.wide(words, s, f) > WIDE:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = WIDE
	(to if to else _box).add_child(l)

## Beside the pointer, or by the place it was pressed on; always whole on the glass.
func tick() -> void:
	if not visible: return
	if Ui.panel == "" and not _pinned: return away()
	size = get_combined_minimum_size()
	var g := Ui.size()
	var p := Ui.mouse_at + Vector2(20, 18)
	if _pinned: p = Vector2(_by.position.x, _by.end.y + 8.0)
	if p.x + size.x > g.x - 6.0: p.x = (g.x - 6.0 - size.x) if _pinned else p.x - size.x - 34.0
	var low := g.y - (6.0 if Ui.small() else 92.0)      # the bars and the belt stay in sight
	if p.y + size.y > low: p.y = (_by.position.y - size.y - 8.0) if _pinned else low - size.y
	position = p.clamp(Vector2(6, 6), (g - size - Vector2(6, 6)).max(Vector2(6, 6))).round()
