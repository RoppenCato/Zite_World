class_name RpgTile
extends Control
## One choice as a tile: its picture, its name, a few words, and what it costs or how far it is at the right. All there is to choose on a board stands side by side as these; one press chooses.
##   RpgTile.new({"icon", "name", "words", "right", "coin": true, "hue", "dim", "on", "bar": [n, of], "pips": [n, of], "n", "card": the row of the thing's card, "drag": what is carried away with it}, func(): pressed, func(): right button)

var q := {}
var act := Callable()
var other := Callable()
var _over := false
var _down := 0.0

func _init(q_: Dictionary, act_ := Callable(), other_ := Callable()) -> void:
	q = q_
	act = act_
	other = other_
	custom_minimum_size = Vector2(q.get("wide", 210.0), q.get("high", 66.0))
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mouse_exited.connect(func() -> void:
		_over = false
		if not Ui.touching: Ui.it.tip.away()
		queue_redraw())

func _process(dt: float) -> void:
	if _down > 0.0:
		_down -= dt
		queue_redraw()

func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	var dim: bool = q.get("dim", false)
	UiLook.lay(self, "page", r)
	if q.get("on", false):
		draw_rect(r.grow(-2), UiLook.hue("metal", 0.12))
		draw_rect(r.grow(-1), UiLook.hue("metal"), false, 2.0)
	if (_over or _down > 0.0) and act.is_valid(): draw_rect(r.grow(-3), UiLook.hue("metal", 0.34 if _down > 0.0 else 0.18))
	var p := size.y
	var x := 14.0
	if q.get("icon", "") != "":
		var s := minf(p - 14.0, 58.0)
		UiCells.draw_place(self, Rect2(8, (p - s) * 0.5, s, s), {"icon": q.icon, "rare": q.get("rare", "common"), "dim": dim}.merged({"n": q.n} if q.has("n") else {}))
		x = s + 20.0
	var lines := q.has("bar") or q.has("pips")
	var full := size.x - x - 12.0
	var tag := str(q.get("right", ""))
	var side := (UiLook.wide(tag, UiLook.size, UiLook.strong) + (26.0 if q.get("coin", false) else 0.0) + 12.0) if tag else 0.0
	var name_ := str(q.name)
	var big := UiLook.size
	var long := UiLook.wide(name_, big, UiLook.strong)
	var low := tag != "" and long > full - side      # a long name has its line for itself, and the price goes under it
	while big > 12 and UiLook.wide(name_, big, UiLook.strong) > full - (0.0 if low else side): big -= 1
	var room := full - side
	var words: PackedStringArray = UiLook.broken(str(q.get("words", "")), room, UiLook.size - 3, UiLook.soft) if q.get("words", "") else PackedStringArray()
	var most := maxi(1, int((p - 26.0 - (14.0 if lines else 0.0)) / UiLook.size))
	if words.size() > most: words = words.slice(0, most)
	var under := maxi(words.size(), 1 if low else 0)
	var high := UiLook.size + under * (UiLook.size - 1.0) + (14.0 if lines else 0.0)
	var y := (p - high) * 0.5 + UiLook.size - 2.0
	if tag:
		var ry := y + UiLook.size if low else p * 0.5 + 6.0
		if q.get("coin", false): UiLook.draw_icon(self, "coin", Vector2(size.x - 21, ry - 5.0), 24.0)
		UiLook.write(self, tag, Vector2(size.x - (37.0 if q.get("coin", false) else 13.0), ry), UiLook.size, UiLook.hue(str(q.get("right_hue", "ink"))), UiLook.strong, 1.0)
	var kind := str(q.get("hue", q.get("rare", "common")))
	UiLook.write(self, name_, Vector2(x, y), big, UiLook.hue("ink_soft") if dim else UiLook.hue("ink" if kind == "common" else kind), UiLook.strong)
	for w in words:
		y += UiLook.size - 1.0
		UiLook.write(self, w, Vector2(x, y), UiLook.size - 3, UiLook.hue("ink_soft"), UiLook.soft)
	if words.is_empty() and low: y += UiLook.size - 1.0
	if q.has("bar"):
		var b := Rect2(x, y + 7.0, maxf(40.0, full if low else room), 7.0)
		draw_rect(b, UiLook.hue("edge", 0.25))
		draw_rect(Rect2(b.position, Vector2(b.size.x * clampf(float(q.bar[0]) / maxf(1.0, float(q.bar[1])), 0.0, 1.0), b.size.y)), UiLook.hue(str(q.get("bar_hue", "good"))))
	if q.has("pips"): for i in int(q.pips[1]): draw_circle(Vector2(x + 5.0 + i * 11.0, y + 12.0), 3.8, UiLook.hue("accent") if i < int(q.pips[0]) else UiLook.hue("ink_soft", 0.28))

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and not Ui.touching and not _over:
		_over = true
		if q.has("card"): Ui.card(q.card)
		queue_redraw()
	elif e is InputEventMouseButton and not e.pressed:
		if e.button_index == MOUSE_BUTTON_LEFT: _go(act)
		elif e.button_index == MOUSE_BUTTON_RIGHT: _go(other if other.is_valid() else act)

func _go(c: Callable) -> void:
	accept_event()
	if not c.is_valid(): return
	_down = 0.12
	Snd.play("tap", 0.4)
	c.call()

func _get_drag_data(_p: Vector2) -> Variant:
	if not q.has("drag"): return null
	var pic := Control.new()
	pic.draw.connect(func() -> void: UiLook.draw_icon(pic, q.icon, Vector2.ZERO, 54.0, Color(1, 1, 1, 0.92)))
	set_drag_preview(pic)
	return q.drag
