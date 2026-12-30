class_name FxBoard
extends RefCounted
## Effects on a board, over a piece in its place. Owner: Stan.
##   FxBoard.play("scroll_read", over, rect, {"secs": 0.8})                            while it is read: a line of light writes on the piece from top to bottom, small lights are drawn in. It gives the card back: queue_free() if it is broken off
##   FxBoard.play("scroll_took", over, rect, {"strong": 0 sure, 1 bold, 2 mad})       it took: the piece answers in gold at once, 0.6 s and a breath to die away
##   FxBoard.play("scroll_lost", over, rect)                                          it did not: the writing goes out, the piece cracks and sheds ash for a moment. It is not hurt, only the place is gone
## over: the control it is drawn above (Ui.it.over_); rect: the piece there, in that control's own measure. It goes away by itself. It takes no clicks.

const SECS := {"scroll_read": 0.8, "scroll_took": 0.75, "scroll_lost": 0.75}
const KINDS := {"scroll_took": 0.0, "scroll_lost": 1.0, "scroll_read": 2.0}
const REACH := 2.4                ## so many times the piece it reaches out, on every side from its middle (board.gdshader)
static var list: Array[Dictionary] = []

static func play(id: String, over: Control, rect: Rect2, o := {}) -> ColorRect:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/fx/board.gdshader")
	m.set_shader_parameter("noise", load("res://world/fx/noise.png"))
	m.set_shader_parameter("kind", float(KINDS.get(id, 0.0)))
	m.set_shader_parameter("strong", float(o.get("strong", 0)))
	m.set_shader_parameter("own", randf())
	m.set_shader_parameter("u", 0.0)
	var c := ColorRect.new()
	c.material = m
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var w := rect.size * REACH
	c.size = w
	c.position = rect.get_center() - w * 0.5
	over.add_child(c)
	list.append({"c": c, "m": m, "t": 0.0, "of": float(o.get("secs", SECS.get(id, 0.8)))})
	return c

## Called each frame by Fx.
static func tick(dt: float) -> void:
	for i in range(list.size() - 1, -1, -1):
		var q := list[i]
		q.t += dt
		if q.t >= q.of or not is_instance_valid(q.c):
			if is_instance_valid(q.c): q.c.queue_free()
			list.remove_at(i)
		else: (q.m as ShaderMaterial).set_shader_parameter("u", q.t / q.of)
