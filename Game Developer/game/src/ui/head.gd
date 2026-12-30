class_name UiHead
extends Control
## The heading of a board, with the cross that shuts it. Owner: Glenn.

var of: UiPanel
var _x := Rect2()

func _init(p: UiPanel) -> void:
	of = p
	mouse_filter = Control.MOUSE_FILTER_PASS
	mouse_exited.connect(queue_redraw)

func _get_minimum_size() -> Vector2: return Vector2(0, 34)

var _was := ""
func _process(_dt: float) -> void:
	if is_visible_in_tree() and _was != of.heading:
		_was = of.heading
		queue_redraw()

func _draw() -> void:
	var s := UiLook.size + 9
	UiLook.write_in(self, of.heading, Vector2(size.x * 0.5, size.y * 0.5 + s * 0.30), size.x - 90.0, s, UiLook.hue("head"), UiLook.title, 0.5, 2.0)
	if of.stays: return
	_x = Rect2(size.x - 30.0, size.y * 0.5 - 16.0, 30.0, 30.0)
	var over := _x.has_point(get_local_mouse_position())
	UiLook.lay(self, "chip_over" if over else "chip", _x)
	var p := _x.get_center()
	for k: float in [-1.0, 1.0]: draw_line(p + Vector2(-5, -5 * k), p + Vector2(5, 5 * k), UiLook.hue("head"), 2.2, true)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion: queue_redraw()
	if not (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT) or of.stays or not _x.grow(6.0).has_point(e.position): return
	accept_event()
	Ui.shut(of.name)
