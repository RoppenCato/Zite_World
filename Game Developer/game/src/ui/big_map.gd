class_name UiBigMap
extends Control
## The whole map on its board: the wheel goes nearer, a held button moves it.

var near := 1.0
var off := Vector2.ZERO
var _held := false
var _mouse := Vector2.ZERO

func _init() -> void:
	clip_contents = true
	size_flags_horizontal = Control.SIZE_EXPAND_FILL

func _process(_dt: float) -> void: if is_visible_in_tree(): queue_redraw()

func _side() -> float: return minf(size.x, size.y) * near

func _draw() -> void:
	var m := Ui.it.map
	draw_rect(Rect2(Vector2.ZERO, size), m.rim if m.tex else UiLook.hue("map_water"))
	if m.tex == null: return
	var w := _side()
	var c := size * 0.5 + off
	draw_texture_rect(m.tex, Rect2(c - Vector2(w, w) * 0.5, Vector2(w, w)), false)
	var on := func(x: float, z: float) -> Vector2: return c + (m.uv(x, z) - Vector2(0.5, 0.5)) * w
	var s := clampf(sqrt(near), 1.0, 1.6)
	for z in World.zones: _name(on.call(z.x, z.z), str(z.get("say", "")), z.get("level", []), s)
	for z in Ui.zones: _name(on.call(z.at.x, z.at.z), z.name, [], s)
	for q in UiMap.marks():
		var p: Vector2 = on.call(q.at.x, q.at.z)
		UiMap.draw_sign(self, q.kind, p)
		if q.words and (near > 1.6 or p.distance_to(_mouse) < 16.0): UiLook.write(self, q.words, p + Vector2(0, 26), 15, UiLook.hue("hud"), UiLook.strong, 0.5, 2.5)
	var h := Main.it.hero
	UiMap.draw_him(self, on.call(h.at.x, h.at.z), PI - h.yaw, 1.25)
	UiLook.write(self, "N", Vector2(24, 32), 20, UiLook.hue("hud"), UiLook.strong, 0.5, 3.0)
	draw_rect(Rect2(Vector2.ZERO, size), UiLook.hue("edge", 0.7), false, 3.0)

func _name(p: Vector2, words: String, level: Array, s: float) -> void:
	if words == "": return
	UiLook.write(self, words, p, roundi(19 * s), UiLook.hue("hud"), UiLook.title, 0.5, 3.5)
	if Ui.level and level.size() == 2 and int(level[1]) > 0: UiLook.write(self, "%d to %d" % [level[0], level[1]], p + Vector2(0, 19 * s), roundi(14 * s), UiHud.danger(int(level[0])) if Ui.level else UiLook.hue("hud"), UiLook.strong, 0.5, 3.0)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT: _held = e.pressed
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP: zoom(1.25, e.position)
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN: zoom(0.8, e.position)
		accept_event()
	elif e is InputEventMouseMotion:
		_mouse = e.position
		if _held:
			off += e.relative
			_keep()
	elif e is InputEventMagnifyGesture: zoom(e.factor, e.position)

func zoom(by: float, at: Vector2) -> void:
	var was := near
	near = clampf(near * by, 1.0, 6.0)
	off = (off + size * 0.5 - at) * (near / was) - size * 0.5 + at
	_keep()

func _keep() -> void:
	var m := maxf(0.0, _side() * 0.5 - minf(size.x, size.y) * 0.3)
	off = off.clamp(-Vector2(m, m), Vector2(m, m))
