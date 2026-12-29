class_name UiHead
extends Control
## The heading of a board with the cross that shuts it; when boards stand side by side and there is room for one only, the names of the others beside it.

var of: UiPanel
var _x := Rect2()
var _others := []       ## [name, where]

func _init(p: UiPanel) -> void:
	of = p
	mouse_filter = Control.MOUSE_FILTER_STOP

func _get_minimum_size() -> Vector2: return Vector2(0, (UiLook.size + 14) * 1.25)

func _process(_dt: float) -> void: if is_visible_in_tree(): queue_redraw()

func _draw() -> void:
	var s := UiLook.size + 12
	var y := size.y * 0.5 + s * 0.34
	var cx := size.x * 0.5
	_others.clear()
	var group := _group() if Ui.narrow() else []
	if group:
		var x := 0.0
		for n: String in group:
			var words := Ui.get_panel(n).heading
			var w := UiLook.wide(words, UiLook.size, UiLook.strong) + 24.0
			var r := Rect2(x, size.y * 0.5 - 18.0, w, 36.0)
			UiLook.lay(self, "chip_on" if n == of.name else "chip", r)
			UiLook.write(self, words, r.get_center() + Vector2(0, UiLook.size * 0.34), UiLook.size, Color.WHITE if n == of.name else UiLook.hue("text"), UiLook.strong, 0.5)
			_others.append([n, r])
			x += w + 6.0
	else:
		var w := UiLook.heading(self, of.heading, Vector2(cx, y), s, UiLook.hue("head"), 1.5 if not UiLook.hud("flat", false) else 0.0)
		var c := UiLook.hue("metal", 0.75)
		var m := size.y * 0.5 + 1.0
		var left := cx - w * 0.5 - 16.0
		var right := size.x - (38.0 if not of.stays else 0.0)
		if left > 30.0 and not UiLook.hud("flat", false):
			for k: float in [-1.0, 1.0]:
				var a := cx + k * (w * 0.5 + 14.0)
				var b := maxf(0.0, left - minf(left * 0.45, 120.0)) if k < 0.0 else minf(right, a + minf(left * 0.45, 120.0))
				draw_line(Vector2(a, m), Vector2(b, m), Color(c, c.a * 0.6), 1.5, true)
				draw_colored_polygon(PackedVector2Array([Vector2(a, m - 4), Vector2(a + 4 * k, m), Vector2(a, m + 4), Vector2(a - 4 * k, m)]), c)
	if of.stays: return
	_x = Rect2(size.x - 32.0, size.y * 0.5 - 16.0, 32.0, 32.0)
	var over := _x.has_point(get_local_mouse_position())
	UiLook.lay(self, "chip_over" if over else "chip", _x)
	var p := _x.get_center()
	for k: float in [-1.0, 1.0]: draw_line(p + Vector2(-6, -6 * k), p + Vector2(6, 6 * k), UiLook.hue("text"), 2.4, true)

## The boards that were opened together, this one among them.
func _group() -> Array:
	if Ui.panel == "": return []
	var l := [Ui.panel] + Ui.get_panel(Ui.panel).beside
	return l if str(of.name) in l and l.size() > 1 else []

func _gui_input(e: InputEvent) -> void:
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT): return
	accept_event()
	if not of.stays and _x.grow(8.0).has_point(e.position): return Ui.shut()
	for q: Array in _others:
		if q[1].has_point(e.position) and q[0] != of.name:
			Ui.turn_to(q[0])
			return
