class_name UiBox
extends StyleBox
## A box of the theme (game/ui/themes/zite.json, "boxes") laid under a board, a button or a place, layer upon layer:
##   {"shadow": 0.8}                                    its shadow on what is behind
##   {"nine": "board", "c": "metal", "a": 1.0}          a piece of game/ui/art whose corners keep their size;  c: a colour laid into a white one
##   {"tile": "night", "in": 12, "a": 0.8}              a ground laid side by side, so far inside the edge
##   {"flat": "well", "a": 0.6, "r": 8, "line": "metal", "wide": 2}     one plain colour, rounded, with a line round it
## Owner: Glenn.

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
		var k := float(q.get("a", 1.0)) * a
		if q.has("shadow"): nine(to, "shadow", r.grow(24.0), Color(1, 1, 1, float(q.shadow) * a))
		elif q.has("tile"): RenderingServer.canvas_item_add_texture_rect(to, r.grow(-float(q.get("in", 0))), UiLook.pic(q.tile).get_rid(), true, Color(1, 1, 1, k))
		elif q.has("flat"):
			var s: StyleBoxFlat = _flat.get(i)
			if s == null:
				s = StyleBoxFlat.new()
				s.set_corner_radius_all(int(q.get("r", 0)))
				s.anti_aliasing_size = 0.7
				_flat[i] = s
			s.bg_color = Color(UiLook.hue(q.flat), k)
			if q.has("line"):
				s.border_color = Color(UiLook.hue(q.line), a * 0.7)
				s.set_border_width_all(int(q.get("wide", 1)))
			s.draw(to, r)
		elif q.has("nine"): nine(to, q.nine, r, Color(UiLook.hue(q.c), k) if q.has("c") else Color(1, 1, 1, k))

## A piece laid out over a place; when the place is smaller than its corners, they shrink with it.
static func nine(to: RID, n: String, r: Rect2, c := Color.WHITE) -> void:
	var s: Dictionary = UiLook.spec[n]
	var k: Array = s.slice
	var t := UiLook.pic(n).get_rid()
	var need := Vector2(k[0] + k[2], k[1] + k[3])
	var small := minf(1.0, minf(r.size.x / maxf(need.x, 1.0), r.size.y / maxf(need.y, 1.0)))
	if need.x == 0 or r.size.x < 1.0 or r.size.y < 1.0: return RenderingServer.canvas_item_add_texture_rect(to, r, t, false, c)
	if small < 1.0:
		RenderingServer.canvas_item_add_set_transform(to, Transform2D(Vector2(small, 0), Vector2(0, small), r.position))
		RenderingServer.canvas_item_add_nine_patch(to, Rect2(Vector2.ZERO, r.size / small), Rect2(0, 0, s.w, s.h), t, Vector2(k[0], k[1]), Vector2(k[2], k[3]), RenderingServer.NINE_PATCH_STRETCH, RenderingServer.NINE_PATCH_STRETCH, true, c)
		RenderingServer.canvas_item_add_set_transform(to, Transform2D.IDENTITY)
		return
	RenderingServer.canvas_item_add_nine_patch(to, r, Rect2(0, 0, s.w, s.h), t, Vector2(k[0], k[1]), Vector2(k[2], k[3]), RenderingServer.NINE_PATCH_STRETCH, RenderingServer.NINE_PATCH_STRETCH, true, c)
