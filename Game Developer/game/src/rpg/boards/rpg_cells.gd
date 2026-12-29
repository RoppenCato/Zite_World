class_name RpgCells
extends UiCells
## Places for pieces, with a small arrow where one is better or worse than what he wears ("up": 1 or -1), so that a full bag is read at a glance.

func _draw() -> void:
	super()
	for i in count:
		var q: Dictionary = of.call(i)
		var up: int = q.get("up", 0)
		if up == 0 or i == _held: continue
		var r := rect(i)
		var c := Vector2(r.end.x - 11.0, r.position.y + 11.0)
		var d := -5.5 if up > 0 else 5.5
		var p := PackedVector2Array([c + Vector2(-6.0, -d * 0.7), c + Vector2(6.0, -d * 0.7), c + Vector2(0, d)])
		draw_colored_polygon(PackedVector2Array([p[0] + Vector2(-2.4, -signf(d) * 1.6), p[1] + Vector2(2.4, -signf(d) * 1.6), p[2] + Vector2(0, signf(d) * 3.0)]), Color(0, 0, 0, 0.75))
		draw_colored_polygon(p, UiLook.hue("good") if up > 0 else UiLook.hue("bad"))
