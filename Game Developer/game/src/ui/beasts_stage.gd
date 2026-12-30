class_name UiBeastStage
extends Control
## The ground every page of the Book of Beasts stands on: the land itself in the mist, a few lights that drift, the name over it; and the one creature that is opened, alive. Draw it to turn it, a click and it answers. Owner: Vera.

var land := ""
var hue := Color("a9c4ff")
var page := "land"
var title := ""
var words := ""
var thing := ""
var fold := 0.0
var one := ""
var fill := 0.0                    ## of the one that is opened: 0 the night, 1 its colours
var _waits := -1.0
var _fig: UiBeastFigure
var _still: Control
var _alive: Control
var _live := 0.0
var _asked := false
var _held := false
var _drawn := 0.0
var _rest := 0.0                   ## so long it does not turn by itself
var _t := 0.0
var _motes: Control
var _view: Texture2D
var _was := ""
var _came := 1.0
var _low: Control                  ## the count and the ribbons, over the creature

func _init() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_motes = _part(_mote)
	_still = _part(_draw_still)
	_alive = _part(_draw_alive)
	_low = _part(_draw_low)
	for c in [_still, _alive]:
		var m := ShaderMaterial.new()
		m.shader = load("res://ui/beasts/night.gdshader")
		m.set_shader_parameter("pre", 1.0 if c == _alive else 0.0)
		c.material = m
		c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS if c == _still else CanvasItem.TEXTURE_FILTER_LINEAR
	resized.connect(func() -> void:
		_motes.size = size
		_low.size = size)

func _part(act: Callable) -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(c)
	c.draw.connect(func() -> void: act.call(c))
	return c

## Who is opened; "": nobody.
func show_one(id: String) -> void:
	if id == one: return
	one = id
	_live = 0.0
	_asked = false
	_waits = -1.0
	_held = false
	if id == "" and _fig:      # its small world is made anew when it is wanted: it holds a large picture
		_fig.queue_free()
		_fig = null
	elif _fig: _fig.take("")
	for c in [_still, _alive, _low]: c.visible = id != ""
	if id == "": return
	_place()
	fill = 1.0 if UiBeastLore.known(id) else 0.0
	if fill > 0.5 and not UiBeastLore.seen.has(id):
		fill = 0.0
		_waits = 0.5
	_rest = 1.4
	_tell()

func tick(dt: float) -> void:
	_t += dt
	_motes.queue_redraw()
	if _was != land:
		var v := UiBeastLore.view(land)
		if v or not ResourceLoader.exists("res://ui/beasts/land_%s.webp" % land):
			_view = v
			_was = land
			_came = 0.0
		queue_redraw()
	if _came < 1.0:
		_came = minf(1.0, _came + dt * 6.0)
		queue_redraw()
	if one == "": return
	_place()
	if not _asked:
		UiBeastFigure.ahead(one)
		if UiBeastFigure.ready_(one):
			_asked = true
			if _fig == null:
				_fig = UiBeastFigure.new()
				add_child(_fig)
			_fig.take(one)
	else:
		if not _held:
			_rest -= dt
			if _rest < 0.0: _fig.turn += dt * 0.38 * minf(1.0, -_rest)
		_fig.tick(dt)
		if _fig.there(): _live = minf(1.0, _live + dt * 7.0)
	if _waits >= 0.0:
		_waits -= dt
		if _waits < 0.0:
			UiBeastLore.see(one)
			fill = 0.001
			Ui.sound("ready", 0.7)
	elif fill > 0.0 and fill < 1.0:
		fill = minf(1.0, fill + dt / UiBeastTile.FILL)
		_low.queue_redraw()
	_tell()
	_still.queue_redraw()
	_alive.queue_redraw()

func _tell() -> void:
	for c in [_still, _alive]:
		var m: ShaderMaterial = c.material
		m.set_shader_parameter("fill", smoothstep(0.0, 1.0, fill) if fill < 1.0 else 1.0)
		m.set_shader_parameter("light", hue)
		m.set_shader_parameter("much", c.size)
	_low.queue_redraw()

## A square as high as the page, over the left half; the still picture lies in it just where the living one stands.
func _place() -> void:
	var f := UiBeastFigure.frame(one)
	var high := clampf((float(f.cut[3]) - float(f.cut[1])) * float(f.half) / float(f.r) * 1.08, 0.60, 1.0) if f else 1.0
	var s := minf((size.y - 58.0) / high, fold - 56.0)      # room for its name above and the count below; who is long and low may be as wide as the page
	var r := Rect2(fold * 0.5 - s * 0.5, size.y * 0.5 - s * 0.5 + 6.0, s, s)
	_alive.position = r.position
	_alive.size = r.size
	if f.is_empty(): return
	var k := float(f.half) / float(f.r) * s
	var c: Array = f.cut
	_still.position = r.get_center() - Vector2(k, k) * 0.5 + Vector2(c[0], c[1]) * k
	_still.size = Vector2(float(c[2]) - float(c[0]), float(c[3]) - float(c[1])) * k

func _draw_still(c: Control) -> void:
	var t := UiBeastLore.pic(one) if one else null
	if t and _live < 1.0: c.draw_texture_rect(t, Rect2(Vector2.ZERO, c.size), false)

func _draw_alive(c: Control) -> void:
	if _fig and _live > 0.0: c.draw_texture_rect(_fig.get_texture(), Rect2(Vector2.ZERO, c.size), false, Color(1, 1, 1, _live))

func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	var ground := Color(hue.r * 0.30, hue.g * 0.32, hue.b * 0.42)
	draw_rect(r, ground)
	if _view:
		var s := _view.get_size()
		var k := maxf(size.x / s.x, size.y / s.y)
		var w := size / k
		draw_texture_rect_region(_view, r, Rect2((s - w) * 0.5, w), Color(1, 1, 1, _came))
	if page == "one": _under_it()
	if page == "find": draw_rect(r, Color(0.03, 0.045, 0.16, 0.42))
	if page == "land":
		for q: Array in [[Color(0.03, 0.03, 0.12, 0.55), 5.0], [Color(UiLook.hue("metal"), 0.75), 1.6]]:
			draw_line(Vector2(fold, HEAD_ + 26.0), Vector2(fold, size.y * 0.5 - 22.0), q[0], q[1], true)
			draw_line(Vector2(fold, size.y * 0.5 + 22.0), Vector2(fold, size.y - 34.0), q[0], q[1], true)
		UiLook.put(self, "glow", Vector2(fold, size.y * 0.5), 60.0, Color(UiLook.hue("crystal"), 0.5))
		UiLook.put(self, "gem", Vector2(fold, size.y * 0.5), 17.0)
	if title:
		var w2 := UiLook.wide(title, 30, UiLook.title)
		var x := size.x * 0.5
		draw_texture_rect(UiLook.pic("strip"), Rect2(x - w2 * 0.5 - 150.0, 2.0, w2 + 300.0, 62.0), false, Color(1, 1, 1, 0.75))
		if thing: UiCells.draw_place(self, Rect2(x - w2 * 0.5 - 52.0, 9.0, 40.0, 40.0), {"icon": UiBeastLore.thing(thing).icon, "rarity": UiBeastLore.thing(thing).get("rarity", "")})
		UiLook.write(self, title, Vector2(x, 34.0), 30, UiLook.hue("head"), UiLook.title, 0.5, 3.0)
		UiLook.write(self, words, Vector2(x, 53.0), 15, UiLook.hue("hud"), UiLook.strong, 0.5, 2.4)
	UiBox.nine(get_canvas_item(), "bar_rim", r)

const HEAD_ := 62.0

## The light it stands in: slow rays behind it, a pool under its feet.
func _under_it() -> void:
	var m := _alive.position + _alive.size * 0.5
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.045, 0.16, 0.20))
	UiLook.put(self, "glow", m, size.y * 1.35, Color(hue.lightened(0.3), 0.42))
	var f := UiBeastFigure.frame(one)
	if f.is_empty(): return
	var foot := m + Vector2(0.0, float(f.mid[1]) / float(f.r) * _alive.size.y * 0.5)
	foot.y = minf(foot.y, size.y - 40.0)
	var w := _still.size.x * 1.15
	draw_set_transform(foot, 0.0, Vector2(1.0, 0.26))
	UiLook.put(self, "glow", Vector2.ZERO, w * 1.7, Color(hue.lightened(0.4), 0.55))
	UiLook.put(self, "glow", Vector2.ZERO, w, Color(0.01, 0.015, 0.07, 0.8))
	draw_set_transform(Vector2.ZERO)

## The name, high at the left; how many, low in the middle.
func _draw_low(c: Control) -> void:
	if one == "": return
	var on := smoothstep(0.60, 0.95, fill)
	var off := 1.0 - smoothstep(0.15, 0.50, fill)
	var n := UiBeastLore.named(one)
	var x := 26.0
	c.draw_texture_rect(UiLook.pic("glow"), Rect2(-190.0, -110.0, 760.0, 290.0), false, Color(0.02, 0.03, 0.13, 0.62))      # or a grey level would be lost on the bright land
	if off > 0.0: UiLook.write(c, "???", Vector2(x, 48.0), 40, Color(UiLook.hue("text"), off), UiLook.title, 0.0, 3.5)
	if on > 0.0: UiLook.write_in(c, n[0], Vector2(x, 48.0), fold - 40.0, 40, Color(UiLook.hue("head"), on), UiLook.title, 0.0, 3.5)
	var l := UiBeastLore.level_words(one)
	if n[1] and on > 0.5:
		UiLook.write(c, n[1], Vector2(x + 2.0, 72.0), 19, UiLook.hue("head"), UiLook.title, 0.0, 2.6)
	var y := 96.0 if n[1] and on > 0.5 else 74.0
	UiLook.write(c, l, Vector2(x + 2.0, y), 17, UiHud.danger(int(UiBeastLore.levels(one)[0])), UiLook.strong, 0.0, 2.6)
	var kind := UiBeastLore.race(one) + (", rare" if UiBeastLore.is_rare(one) else ", boss" if UiBeastLore.is_boss(one) else "")
	UiLook.write(c, kind, Vector2(x + 14.0 + UiLook.wide(l, 17, UiLook.strong), y), 17, UiLook.hue("hud"), UiLook.strong, 0.0, 2.6)
	var many := UiBeastLore.felled(one)
	if many == 0: return
	var mid := fold * 0.5 + 40.0
	var w := UiLook.num(many)
	var long := UiLook.wide(w, 30, UiLook.strong) + 8.0 + UiLook.wide("felled", 18, UiLook.strong) + 16.0 + 4.0 * 21.0
	var a := mid - long * 0.5
	c.draw_texture_rect(UiLook.pic("strip"), Rect2(a - 60.0, size.y - 52.0, long + 120.0, 44.0), false, Color(1, 1, 1, 0.8))
	UiLook.write(c, w, Vector2(a, size.y - 19.0), 30, UiLook.hue("hud"), UiLook.strong, 0.0, 3.0)
	a += UiLook.wide(w, 30, UiLook.strong) + 8.0
	UiLook.write(c, "felled", Vector2(a, size.y - 20.0), 18, UiLook.hue("hud"), UiLook.strong, 0.0, 2.4)
	a += UiLook.wide("felled", 18, UiLook.strong) + 16.0
	for i in 4: UiBeastTile.ribbon(c, Vector2(a + 8.0 + i * 21.0, size.y - 46.0), 15.0, 29.0, UiLook.hue(UiBeastLore.CLOTH[i]), 1.0, many < int(UiBeastLore.RIBBONS[i]))

## Small lights that drift through the mist.
func _mote(c: Control) -> void:
	for i in 16:
		var k := fposmod(_t * (0.012 + 0.010 * fposmod(i * 0.37, 1.0)) + i * 0.173, 1.0)
		var p := Vector2(fposmod(i * 0.381, 1.0) * size.x + sin(_t * 0.21 + i * 2.4) * 46.0, size.y * (1.05 - 1.1 * k))
		UiLook.put(c, "glow", p, 8.0 + 9.0 * fposmod(i * 0.61, 1.0), Color(hue.lightened(0.55), sin(k * PI) * (0.34 + 0.22 * sin(_t * 1.1 + i * 1.7))))

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		if _held:
			_drawn += absf(e.relative.x)
			_fig.turn += e.relative.x * 0.011
			_rest = 3.0
		mouse_default_cursor_shape = Control.CURSOR_MOVE if _on_it(e.position) else Control.CURSOR_ARROW
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		get_viewport().gui_release_focus()
		if e.pressed:
			_held = _on_it(e.position)
			_drawn = 0.0
		else:
			if _held and _drawn < 5.0: _answers()
			_held = false

func _on_it(p: Vector2) -> bool: return one != "" and _live > 0.5 and Rect2(_alive.position, _alive.size).has_point(p) and p.x < fold

## A click: it calls out and shows what it does with whoever clicks on it.
func _answers() -> void:
	if _fig == null or _fig.fig == null or not _fig.fig._one.is_empty(): return
	Snd.play(one + "_call", 0.5)
	_fig.fig.one("attack", _fig.fig.long("attack"))
	_rest = maxf(_rest, 1.5)
