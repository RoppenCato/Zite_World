class_name UiKeyRow
extends Button
## An act and the key it lies on, in the settings.

var act := ""
var words := ""
var asks := false

func _init(act_: String, words_: String, asks_: bool) -> void:
	act = act_
	words = words_
	asks = asks_
	theme_type_variation = "Bare"
	focus_mode = Control.FOCUS_NONE
	custom_minimum_size = Vector2(minf(240.0, Ui.size().x - 90.0), 42.0 if Ui.small() else 34.0)

func _draw() -> void:
	if asks or is_hovered(): draw_rect(Rect2(Vector2.ZERO, size), UiLook.hue("metal", 0.18))
	UiLook.write(self, words, Vector2(10, size.y * 0.5 + UiLook.size * 0.34), UiLook.size, UiLook.hue("accent" if asks else "ink"))
	var k := "..." if asks else Ui.key_of(act)
	if k: UiLook.key(self, k, Vector2(size.x - 10.0 - UiLook.key(self, k, Vector2.ZERO, 1.0, true) * 0.5, size.y * 0.5))
	draw_line(Vector2(6, size.y - 1), Vector2(size.x - 6, size.y - 1), UiLook.hue("ink", 0.12), 1.0)
