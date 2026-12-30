extends UiPanel
## The start screen: the game's name over the living world, which the eye goes slowly round. Owner: Glenn.

var _t := 0.0
var _song := ""

func make() -> void:
	bare = true
	stays = true
	crest = false
	sound = ""
	high = 0.70
	wide = 330.0
	body.add_theme_constant_override("separation", 9)
	var c := Control.new()
	c.top_level = true
	c.show_behind_parent = true
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func() -> void: _paint(c))
	add_child(c)
	set_meta("paint", c)

func fresh() -> void:
	clear()
	var L := UiSaveTools.heroes()
	if L:
		button("Continue", func() -> void: Ui.go_on(L[0].slot), "Go")
		note("%s, level %d %s" % [L[0].name, L[0].level, L[0].cls_name] + ("\n%s" % L[0].zone if L[0].zone else ""), "Small").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button("New hero", func() -> void: Ui.open("make", null, "title"), "" if L else "Go")
	if L.size() > 1 or L.size() == 1: button("My heroes", func() -> void: Ui.open("saves", "read", "title"))
	button("Settings", func() -> void: Ui.open("settings", null, "title"))
	button("Leave the game", Ui.leave)

func come() -> void:
	super()
	if Snd.here() and Snd.it.wish != "title": _song = Snd.it.wish
	Snd.music("title")

func gone() -> void: if not "make" in Ui.shown and Snd.here() and Snd.it.wish == "title": Snd.music(_song)

func tick(dt: float) -> void:
	_t += dt
	eye(dt, _t)
	var c: Control = get_meta("paint")
	c.position = Vector2.ZERO
	c.size = Ui.size()
	c.queue_redraw()

## The eye goes round the place where the story begins, high enough to see the valley; the world lives though the game stands still.
static func eye(dt: float, t: float) -> void:
	var s := World.spot("start")
	var a := 0.6 + sin(t * 0.021) * 0.55
	var at := s + Vector3(sin(a) * 34.0, 0, cos(a) * 34.0)
	at.y = maxf(maxf(World.height(at.x, at.z), World.water(at.x, at.z)) + 5.5, s.y + 9.0) + sin(t * 0.11) * 0.8
	View.cam.look_at_from_position(at, s + Vector3(0, 7.5, 0))
	Fig.look_from(View.cam.global_transform)
	World.step(minf(dt, 0.05), at)

func _paint(c: Control) -> void:
	var g := c.size
	var mid := g.x * 0.5
	var night := Color(0.02, 0.03, 0.12)
	_shade(c, Rect2(0, 0, g.x, g.y * 0.46), Color(night, 0.62), Color(night, 0.0))
	_shade(c, Rect2(0, g.y * 0.42, g.x, g.y * 0.58), Color(night, 0.0), Color(night, 0.78))
	logo(c, Vector2(mid, g.y * 0.235), minf(660.0, g.x * 0.62), _t)
	UiLook.write(c, "Chapter 1", Vector2(g.x - 18.0, g.y - 16.0), 14, UiLook.hue("hud", 0.6), UiLook.soft, 1.0, 1.5)

static func _shade(c: Control, r: Rect2, a: Color, b: Color) -> void:
	c.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([a, a, b, b]))

## The name of the game, made in tools/ui/logo.py; it breathes a little light.
static func logo(c: Control, at: Vector2, w: float, t: float) -> void:
	UiLook.put(c, "glow", at, w * 1.25, Color(0.25, 0.75, 0.95, 0.30 + 0.06 * sin(t * 0.9)))
	var p := UiLook.pic("logo")
	if p == null: return UiLook.write(c, Ui.called(), at + Vector2(0, 30), 96, UiLook.hue("head"), UiLook.title, 0.5, 6.0)
	c.draw_texture_rect(p, Rect2(at - Vector2(w, w * p.get_height() / p.get_width()) * 0.5, Vector2(w, w * p.get_height() / p.get_width())), false)
