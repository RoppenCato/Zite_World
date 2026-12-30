extends UiPanel
## The start screen: the game's name over the living world, which the eye goes slowly round. Owner: Glenn.

var _t := 0.0
var _song := ""
var _hour := 9.0                ## what it was before the title
static var _logo: Texture2D
static var _stood := false      ## the city has stood there once
var _veil := 1.0                ## the night before it, while the world is still being read
var _waits := 0.0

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
	c.z_index = -1      # under the buttons
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func() -> void: _paint(c))
	add_child(c)
	set_meta("paint", c)

func fresh() -> void:
	clear()
	var L := UiSaveTools.heroes()
	if Main.args.has("try"): button("Try a hero", func() -> void: Ui.open("try"), "Go")
	if L:
		button("Continue", func() -> void: Ui.go_on(L[0].slot), "Go")
		note("%s, level %d %s" % [L[0].name, L[0].level, L[0].cls_name] + ("\n%s" % L[0].zone if L[0].zone else ""), "Small").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button("New hero", func() -> void: Ui.open("make", null, "title"), "" if L else "Go")
	if L.size() > 1 or L.size() == 1: button("My heroes", func() -> void: Ui.open("saves", "read", "title"))
	button("Settings", func() -> void: Ui.open("settings", null, "title"))
	button("Leave the game", Ui.leave)

func come() -> void:
	super()
	_veil = 0.0 if _stood else 1.0
	_waits = 0.0
	_hour = World.clock
	if Snd.here() and Snd.it.wish != "title": _song = Snd.it.wish
	Snd.music("title")

func gone() -> void:
	if not Save.began: World.clock = _hour      # a game that was opened has brought its own
	if not "make" in Ui.shown and Snd.here() and Snd.it.wish == "title": Snd.music(_song)

func tick(dt: float) -> void:
	_t += dt
	eye(dt, _t)
	if not _stood:
		_waits += dt
		_stood = _waits > 0.4 and _stands() or _waits > 12.0
	elif _veil > 0.0: _veil = maxf(0.0, _veil - dt / 0.8)
	var c: Control = get_meta("paint")
	c.position = Vector2.ZERO
	c.size = Ui.size()
	c.queue_redraw()

## Whether all that is to be seen of the city from here is there. What is still being read says null (Places, Chuck).
static func _stands() -> bool:
	var at: Vector3 = View.cam.global_position
	for l: Places.Lot in Places.lots:
		if l.node == null and at.distance_to(l.mid) - l.r < l.far and not (Places._meshes.get(l.m) is Array): return false
	return true

const HOUR := 16.8              ## the golden hour, and it stands still
const FAR := 455.0              ## metres from the city's middle: over the south road, on this side of the lake
const HIGH := 74.0              ## and over the city's ground: well above every crown
const ASIDE := 0.50             ## radians it looks past the city to the left: the citadel in the sky stands free beside the name
const SWING := 0.24             ## radians to either side
const PACE := 0.0087            ## radians a second at the most: half a degree

## Where the eye is after t seconds, and what it looks at: the Crown City over its lake, seen from the south, swinging very slowly.
static func view(t: float) -> Array:
	var c := World.spot("aurenhal")
	var a := 0.10 + sin(t * PACE / SWING) * SWING
	var at := Vector3(c.x + sin(a) * FAR, 0.0, c.z + cos(a) * FAR)
	at.y = maxf(c.y, World.height(at.x, at.z)) + HIGH
	return [at, at + (c + Vector3(0, 52.0, 0) - at).rotated(Vector3.UP, ASIDE)]

static func eye(dt: float, t: float) -> void:
	World.clock = HOUR
	var v := view(t)
	View.cam.look_at_from_position(v[0], v[1])
	Fig.look_from(View.cam.global_transform)
	World.step(minf(dt, 0.05), v[0])

func _paint(c: Control) -> void:
	var g := c.size
	var mid := g.x * 0.5
	var night := Color(0.02, 0.03, 0.12)
	_shade(c, Rect2(0, 0, g.x, g.y * 0.46), Color(night, 0.40), Color(night, 0.0))
	_shade(c, Rect2(0, g.y * 0.42, g.x, g.y * 0.58), Color(night, 0.0), Color(night, 0.50))
	if _veil > 0.0:
		c.draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(g.x, 0), g, Vector2(0, g.y)]), PackedColorArray([Color(Color("0a1033"), _veil), Color(Color("0a1033"), _veil), Color(Color("2b2f78"), _veil), Color(Color("2b2f78"), _veil)]))
		c.draw_texture_rect(UiLook.pic("night"), Rect2(Vector2.ZERO, g), true, Color(1, 1, 1, 0.9 * _veil))
	logo(c, Vector2(mid, g.y * 0.235), minf(660.0, g.x * 0.62), _t)
	UiLook.write(c, "Chapter 1", Vector2(g.x - 18.0, g.y - 16.0), 14, UiLook.hue("hud", 0.6), UiLook.soft, 1.0, 1.5)

static func _shade(c: Control, r: Rect2, a: Color, b: Color) -> void:
	c.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([a, a, b, b]))

## The name of the game, made in tools/ui/logo.py; it breathes a little light.
static func logo(c: Control, at: Vector2, w: float, t: float) -> void:
	UiLook.put(c, "glow", at, w * 1.25, Color(0.25, 0.75, 0.95, 0.30 + 0.06 * sin(t * 0.9)))
	if _logo == null: _logo = UiLook.smooth(UiLook.DIR + "art/logo.png")
	var p := _logo
	c.draw_texture_rect(p, Rect2(at - Vector2(w, w * p.get_height() / p.get_width()) * 0.5, Vector2(w, w * p.get_height() / p.get_width())), false)
