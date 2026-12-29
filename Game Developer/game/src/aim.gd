class_name Aim
extends CanvasLayer
## The mark in the middle of the picture while the bow is up: four strokes that close in as the string comes back, as wide apart as the arrow may stray now (Arrows.spread). It reads Fight.draw and
## the hands, and nobody has to call it but Main once a frame.

const BRIGHT := Color("fff3d6")
const DARK := Color(0.1, 0.06, 0.04)

var _c := Control.new()
var _k := 0.0            ## 0 to 1: how much of it is seen
var _was := -1.0

func _init() -> void:
	layer = 0
	_c.set_anchors_preset(Control.PRESET_FULL_RECT)
	_c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_c.draw.connect(_draw_it)
	add_child(_c)

func tick(real: float) -> void:
	_k = move_toward(_k, 1.0 if Main.it.hands.aim and Ui.is_open() == "" else 0.0, real / 0.12)
	var now := _k + Fight.draw * 10.0 + Hero.it.speed * 100.0
	if now == _was: return
	_was = now
	_c.queue_redraw()

func _draw_it() -> void:
	if _k <= 0.0: return
	var m := _c.size / 2.0
	var px := _c.size.y / 900.0
	var r := 6.0 * px + tan(Arrows.spread(Fight.draw)) / tan(deg_to_rad(View.cam.fov) / 2.0) * m.y
	for q: Array in [[4.0, Color(DARK, 0.55 * _k)], [1.8, Color(BRIGHT, 0.95 * _k)]]:
		for i in 4:
			var d := Vector2.from_angle(i * PI / 2.0 + PI / 4.0)
			_c.draw_line(m + d * r, m + d * (r + 8.0 * px), q[1], q[0] * px, true)
	_c.draw_circle(m, 2.6 * px, Color(DARK, 0.6 * _k))
	_c.draw_circle(m, 1.5 * px, Color(BRIGHT, _k))
