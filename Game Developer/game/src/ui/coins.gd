class_name UiCoins
extends Control
## So many coins, with their picture: what he has, or n.

var n := -1

func _init(n_ := -1) -> void:
	n = n_
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(90, 34)

func _process(_dt: float) -> void: if is_visible_in_tree(): queue_redraw()

func _draw() -> void:
	UiLook.draw_icon(self, "coin", Vector2(17, size.y * 0.5), 34.0)
	UiLook.write(self, str(Sheet.coins if n < 0 else n), Vector2(38, size.y * 0.5 + 7.0), UiLook.size + 2, UiLook.hue("text"), UiLook.strong)
