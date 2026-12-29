class_name UiBox
extends StyleBox
## A box of the theme (game/ui/themes/<name>.json, "boxes") laid under a board, a button or a place, layer upon layer:
##   {"shadow": 0.8}                                    its shadow on what is behind
##   {"tile": "wood", "c": "board", "in": 5}            a ground laid side by side, so far inside the edge
##   {"nine": "carved", "c": "frame", "t": "metal"}     a piece of game/ui/art whose corners keep their size; c: the colour of its body, t: of its metal; "ta": how much of the metal shows; "more": brighter
##   {"flat": "page", "a": 0.6, "r": 8, "line": "frame", "wide": 2}     one plain colour, rounded, with a line round it

var layers: Array = []
var _flat := {}

func _init(of: Array = [], pad := Vector4(16, 10, 16, 10)) -> void:
	layers = of
	content_margin_left = pad.x
	content_margin_top = pad.y
	content_margin_right = pad.z
	content_margin_bottom = pad.w

func _draw(to: RID, r: Rect2) -> void: lay(to, r)

func lay(to: RID, r: Rect2, a := 1.0) -> void:
	for i in layers.size():
		var q: Dictionary = layers[i]
		if q.has("shadow"): _nine(to, "shadow", r.grow(24.0), Color(1, 1, 1, float(q.shadow) * a))
		elif q.has("tile"):
			var c := UiLook.hue(q.c)
			RenderingServer.canvas_item_add_texture_rect(to, r.grow(-float(q.get("in", 0))), UiLook.pic(q.tile).get_rid(), true, Color(c, c.a * a))
		elif q.has("flat"):
			var s: StyleBoxFlat = _flat.get(i)
			if s == null:
				s = StyleBoxFlat.new()
				s.set_corner_radius_all(int(q.get("r", 0)))
				s.anti_aliasing_size = 0.7
				_flat[i] = s
			s.bg_color = Color(UiLook.hue(q.flat), float(q.get("a", 1.0)) * a)
			if q.has("line"):
				s.border_color = Color(UiLook.hue(q.line), a)
				s.set_border_width_all(int(q.get("wide", 1)))
			s.draw(to, r)
		elif q.has("nine"):
			var m := float(q.get("more", 1.0))
			var c := UiLook.hue(q.c)
			_nine(to, q.nine, r, Color(c.r * m, c.g * m, c.b * m, a))
			if q.has("t") and UiLook.spec[q.nine].trim: _nine(to, q.nine + "_t", r, Color(UiLook.hue(q.t), float(q.get("ta", 1.0)) * a))

func _nine(to: RID, n: String, r: Rect2, c: Color) -> void:
	var s: Dictionary = UiLook.spec[n.trim_suffix("_t")]
	var k: Array = s.slice
	var small := minf(1.0, minf(r.size.x / float(k[0] + k[2]), r.size.y / float(k[1] + k[3])) if k[0] else 1.0)      # a box smaller than its corners: they shrink
	if small < 1.0:
		RenderingServer.canvas_item_add_texture_rect(to, r, UiLook.pic(n).get_rid(), false, c)
		return
	var way := RenderingServer.NINE_PATCH_TILE_FIT if n.begins_with("carved") else RenderingServer.NINE_PATCH_STRETCH      # the rope is not drawn out, it goes on
	RenderingServer.canvas_item_add_nine_patch(to, r, Rect2(0, 0, s.w, s.h), UiLook.pic(n).get_rid(), Vector2(k[0], k[1]), Vector2(k[2], k[3]), way, way, true, c)
