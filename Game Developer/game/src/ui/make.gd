extends UiPanel
## The making of a hero: at the left his class and its three ways of fighting, in the middle himself (draw him to turn him, the wheel goes nearer), at the right his looks and his name. Owner: Glenn.

const WAYS := {"warrior": [["Warlord", "Heavy blows with two hands, wounds that bleed, and the finish.", "d8593a", "greatsword"], ["Berserker", "Quick hands, critical blows, and no reason to stop.", "e8a13a", "greataxe"], ["Guardian", "A shield, a wall, and thorns on the wall.", "5a8fd8", "shield"]],
	"magician": [["Pyromancer", "Fires that grow, leap and never quite go out.", "ff7a2e", "flame"], ["Cryomancer", "Many at once, all of them slow, and then the ice breaks.", "5fc8ff", "snow"], ["Stormweaver", "Gather it, hold it, let it go.", "a98bff", "bolt"]]}
const SIDE := 348.0

var cls := "warrior"
var look := {}
var name_ := ""
var _t := 0.0
var _hero: UiHero
var _field: LineEdit
var _slot := 0
var _why := ""                 ## what still keeps him from stepping into the world: it stands under his name
var _miss: Label
var _left: PanelContainer
var _right: PanelContainer
var _low: Control

func make() -> void:
	bare = true
	crest = false
	sound = "book_open"
	look = UiLooks.fresh()
	mouse_filter = Control.MOUSE_FILTER_STOP

## It has the whole glass for itself, and is laid by hand.
func fit() -> void:
	var g := Ui.size()
	position = Vector2.ZERO
	size = g
	_scroll.visible = false
	_head.visible = false
	if _left == null: return
	var s := Ui.stage()
	var h := g.y - 150.0
	for p: Array in [[_left, s.position.x + maxf(20.0, s.size.x * 0.5 - 740.0)], [_right, s.end.x - SIDE - maxf(20.0, s.size.x * 0.5 - 740.0)]]:
		var c: PanelContainer = p[0]
		c.size = Vector2(SIDE, minf(c.get_combined_minimum_size().y, h))
		c.position = Vector2(p[1], 96.0 + maxf(0.0, (h - c.size.y) * 0.3)).round()
	var w := minf(620.0, s.size.x - SIDE * 2.0 - 60.0)
	_hero.position = Vector2(g.x * 0.5 - w * 0.5, 84.0)
	_hero.size = Vector2(w, g.y - 84.0 - 130.0)
	_low.position = Vector2(g.x * 0.5 - _low.size.x * 0.5, g.y - 78.0)

func fresh() -> void:
	for c in get_children(): if c != _all and c.has_meta("own"): c.queue_free()
	_slot = UiSaveTools.room()
	var back_ := Control.new()
	back_.mouse_filter = Control.MOUSE_FILTER_IGNORE
	back_.draw.connect(func() -> void: _paint(back_))
	_own(back_)
	set_meta("paint", back_)
	_hero = UiHero.new(cls, look)
	_hero.turn = 0.25
	_own(_hero)
	_left = _side()
	_right = _side()
	_class_side()
	_look_side()
	_low = HBoxContainer.new()
	_low.add_theme_constant_override("separation", 14)
	_own(_low)
	into = _low
	button("Back", Ui.shut)
	var b := button("Step into the world", _begin, "Go")
	b.custom_minimum_size.x = 280.0
	into = body
	_field.grab_focus.call_deferred()

func _own(c: Control) -> void:
	c.set_meta("own", true)
	c.top_level = true
	add_child(c)

func _side() -> PanelContainer:
	var p := PanelContainer.new()
	_own(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 9)
	p.add_child(v)
	return p

func _class_side() -> void:
	var v: VBoxContainer = _left.get_child(0)
	for c in v.get_children(): c.queue_free()
	into = v
	title("Class").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var r := begin_row(10)
	r.alignment = BoxContainer.ALIGNMENT_CENTER
	for id: String in ["warrior", "magician"]:
		var C := UiSaveTools.class_of(id)
		var b := Button.new()
		b.theme_type_variation = "Chip"
		b.toggle_mode = true
		b.button_pressed = id == cls
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(140, 112)
		b.draw.connect(func() -> void:
			Icons.draw(b, C.get("icon", "cls_" + id), Rect2(b.size.x * 0.5 - 30.0, 12.0, 60.0, 60.0), Color.WHITE if id == cls else Color(0.72, 0.75, 0.9))
			UiBox.nine(b.get_canvas_item(), "cell_rim", Rect2(b.size.x * 0.5 - 32.0, 10.0, 64.0, 64.0), Color(str(C.colour)))
			UiLook.write(b, C.name, Vector2(b.size.x * 0.5, 98.0), 18, UiLook.hue("head" if id == cls else "text"), UiLook.strong, 0.5, 1.5))
		b.pressed.connect(func() -> void:
			Ui.sound("click")
			cls = id
			_hero.show_look(cls, look)
			_class_side.call_deferred())
		r.add_child(b)
	end()
	note(str(UiSaveTools.class_of(cls).get("text", "")))
	gap(2)
	note("Three ways of fighting, free to change", "Small")
	for w: Array in WAYS[cls]:
		var h := begin_row(11)
		drawn(Vector2(40, 40), func(c: Control) -> void:
			c.draw_style_box(UiLook.box("cell"), Rect2(0, 0, 40, 40))
			Icons.draw_sign(c, w[3], Vector2(20, 20), 29.0, Color(w[2])))
		h.get_child(-1).size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		begin_column(1.0, 0)
		var l := note(w[0], "Strong")
		l.add_theme_color_override("font_color", Color(w[2]).lightened(0.2))
		note(w[1], "Small")
		end()
		end()
	into = body

func _look_side() -> void:
	var v: VBoxContainer = _right.get_child(0)
	for c in v.get_children(): c.queue_free()
	into = v
	title("Name").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_field = LineEdit.new()
	_field.text = name_
	_field.placeholder_text = "What are you called?"
	_field.max_length = 16
	_field.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_field.text_changed.connect(func(t: String) -> void:
		name_ = t
		_lacks(""))
	_field.text_submitted.connect(func(_t2: String) -> void: _begin())
	put(_field)
	_miss = note("", "Bad")
	_miss.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_lacks(_why)
	gap(2)
	chips("", [["m", "Man"], ["f", "Woman"]], look.sex, func(s: String) -> void:
		look.sex = s
		_hero.show_look(cls, look)
		_look_side.call_deferred())
	_swatch("Skin", "skin", UiLooks.shown("SKIN"))
	_step("Face", "face", UiLooks.FACES)
	_step("Hair", "hair", UiLooks.HAIRS)
	_swatch("Colour of hair", "hair_colour", UiLooks.shown("HAIR"))
	if look.sex == "m": _step("Beard", "beard", UiLooks.BEARDS)
	_swatch("Eyes", "eyes", UiLooks.shown("EYES"))
	begin_row().alignment = BoxContainer.ALIGNMENT_CENTER
	button("As chance will have it", func() -> void:
		var s: String = look.sex
		look = UiLooks.any()
		look.sex = s
		_hero.show_look(cls, look)
		_look_side.call_deferred(), "Chip")
	end()
	into = body

func _step(words: String, k: String, n: int) -> void:
	var r := begin_row(6)
	var l := note(words)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for by: int in [-1, 1]:
		var b := button("<" if by < 0 else ">", func() -> void:
			look[k] = posmod(int(look[k]) + by, n)
			(r.get_child(2) as Label).text = str(int(look[k]) + 1)
			_hero.show_look(cls, look), "Chip")
		b.custom_minimum_size.x = 40.0
		if by < 0:
			var m := note(str(int(look[k]) + 1), "Strong")
			m.custom_minimum_size.x = 34.0
			m.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	end()

func _swatch(words: String, k: String, all: Array) -> void:
	note(words, "Small")
	var c := Control.new()
	var D := 30.0
	var per := 9
	c.custom_minimum_size = Vector2(per * (D + 4.0), ceilf(all.size() / float(per)) * (D + 4.0))
	c.draw.connect(func() -> void:
		for i in all.size():
			var p := Vector2((i % per) * (D + 4.0) + D * 0.5, (i / per) * (D + 4.0) + D * 0.5)
			var on: bool = int(look[k]) == i
			c.draw_circle(p, D * 0.47, UiLook.hue("head") if on else Color(0.55, 0.62, 0.95, 0.55), true, -1.0, true)
			c.draw_circle(p, D * (0.37 if on else 0.42), Color(0.05, 0.07, 0.2), true, -1.0, true)
			c.draw_circle(p, D * (0.33 if on else 0.40), all[i], true, -1.0, true))
	c.gui_input.connect(func(e: InputEvent) -> void:
		if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT): return
		var i := int(e.position.y / (D + 4.0)) * per + int(e.position.x / (D + 4.0))
		if i < 0 or i >= all.size() or e.position.x > per * (D + 4.0): return
		look[k] = i
		Ui.sound("click")
		c.queue_redraw()
		_hero.show_look(cls, look))
	put(c)

func tick(dt: float) -> void:
	_t += dt
	var c: Control = get_meta("paint")
	c.position = Vector2.ZERO
	c.size = Ui.size()
	c.queue_redraw()

## A night of its own: stars, slow rays, and the ring of light he stands on.
func _paint(c: Control) -> void:
	var g := c.size
	var m := Vector2(g.x * 0.5, g.y * 0.44)
	c.draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(g.x, 0), g, Vector2(0, g.y)]), PackedColorArray([Color("0a1033"), Color("0a1033"), Color("2b2f78"), Color("2b2f78")]))
	c.draw_texture_rect(UiLook.pic("night"), Rect2(Vector2.ZERO, g), true, Color(1, 1, 1, 0.9))
	var hue := Color(str(UiSaveTools.class_of(cls).colour))
	UiLook.put(c, "glow", m, g.y * 1.5, Color(hue.lerp(Color("57b8ff"), 0.45), 0.42))
	for q: Array in [[0.018, 1.15, 0.13], [-0.013, 1.5, 0.09]]:
		c.draw_set_transform(m, _t * float(q[0]), Vector2.ONE)
		var w := g.y * float(q[1])
		c.draw_texture_rect(UiLook.pic("rays"), Rect2(-w * 0.5, -w * 0.5, w, w), false, Color(1, 0.92, 0.75, q[2]))
	c.draw_set_transform(Vector2.ZERO)
	var foot_ := Vector2(g.x * 0.5, g.y - 176.0)
	c.draw_set_transform(foot_, 0.0, Vector2(1.0, 0.24))
	UiLook.put(c, "glow", Vector2.ZERO, 700.0, Color(0.35, 0.95, 0.95, 0.55 + 0.06 * sin(_t * 1.3)))
	c.draw_circle(Vector2.ZERO, 218.0, Color("16205a"), true, -1.0, true)
	c.draw_arc(Vector2.ZERO, 214.0, 0.0, TAU, 96, UiLook.hue("metal"), 7.0, true)
	c.draw_arc(Vector2.ZERO, 196.0, 0.0, TAU, 96, Color(UiLook.hue("crystal"), 0.8), 3.0, true)
	c.draw_set_transform(Vector2.ZERO)
	for i in 26:      # sparks that rise
		var k := fposmod(_t * (0.035 + 0.02 * fposmod(i * 0.37, 1.0)) + i * 0.173, 1.0)
		var x := g.x * 0.5 + sin(i * 2.4 + _t * 0.25) * (90.0 + 11.0 * i)
		UiLook.put(c, "glow", Vector2(x, foot_.y - k * g.y * 0.72), 9.0 + 7.0 * fposmod(i * 0.61, 1.0), Color(0.7, 1.0, 0.95, sin(k * PI) * 0.8))
	UiLook.heading(c, "A new hero", Vector2(g.x * 0.5, 60.0), 40, UiLook.hue("head"))

func _begin() -> void:
	var n := name_.strip_edges()
	if n == "":
		_lacks("A hero needs a name")
		Ui.sound("error")
		_field.grab_focus()
		return
	if _slot == 0:
		_lacks("All five places are taken")
		Ui.open("saves", "full", "make")
		return
	var l := look.duplicate()
	if l.sex == "f": l.beard = 0
	name_ = ""
	Ui.begin(_slot, n, cls, l)

## Said where he looks: right under the name, and the field itself glows red.
func _lacks(why: String) -> void:
	_why = why
	_miss.text = why
	_miss.visible = why != ""
	_field.self_modulate = Color(1.0, 0.50, 0.46) if why else Color.WHITE

func key(_e: InputEvent) -> bool: return true
