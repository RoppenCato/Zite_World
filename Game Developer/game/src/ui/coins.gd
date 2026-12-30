class_name UiCoins
extends Control
## So many coins, with their picture: what he has, or n. Owner: Glenn.

var n := -1
var s := 0
var tint := "text"
var _was := -2

func _init(n_ := -1, s_ := 0, tint_ := "text") -> void:
	n = n_
	s = s_ if s_ else UiLook.size + 1
	tint = tint_
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_process(0.0)

func _process(_dt: float) -> void:
	var v := Sheet.coins if n < 0 else n
	if v == _was: return
	_was = v
	custom_minimum_size = Vector2(UiLook.wide(UiLook.num(v), s, UiLook.strong) + s * 1.7, s * 1.5)
	queue_redraw()

func _draw() -> void:
	var y := size.y * 0.5
	coin(self, Vector2(s * 0.68, y), s * 1.15)
	UiLook.write(self, UiLook.num(_was), Vector2(s * 1.45, y + s * 0.36), s, UiLook.hue(tint), UiLook.strong)

static func coin(c: CanvasItem, at: Vector2, w: float) -> void: Icons.draw_sign(c, "coin", at, w, UiLook.hue("coin"))
