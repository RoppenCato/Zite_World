class_name RpgBoard
extends UiPanel
## What all boards of the kit have in common: his sheet, and choices laid out as tiles side by side.

var K: RpgKit:
	get: return RpgKit.it
var S: RpgSheet:
	get: return RpgKit.it.sheet

## Tiles side by side, so many in a row: [[what the tile shows, func(): pressed, func(): right button], ...]
func tiles(across: int, all: Array) -> void:
	var g := GridContainer.new()
	g.columns = 1 if Ui.small() else across
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	put(g)
	for t: Array in all: g.add_child(RpgTile.new(t[0], t[1] if t.size() > 1 else Callable(), t[2] if t.size() > 2 else Callable()))

## His gold, and what else is of use here: [["ore", 12], ...]
func purse(more: Array = []) -> void: put(RpgPurse.new(more))

## It was done (""), or why not: told, and heard.
func told(why: String, done := "", snd := "coins") -> bool:
	if why:
		Ui.say(why.left(1).to_upper() + why.substr(1), "bad")
		Snd.play("thud", 0.4, 1.3)
		return false
	if done: Ui.say(done, "good")
	Snd.play(snd, 0.7)
	K.changed()
	K.dirty()
	return true

static func n(v: float) -> String:      ## 12 480
	var s := str(roundi(v))
	var o := ""
	for i in s.length(): o += (" " if i and (s.length() - i) % 3 == 0 else "") + s[i]
	return o

func key(e: InputEvent) -> bool:
	if beside.size() and not e.is_echo() and (e.is_action_pressed("bag") or e.is_action_pressed("use")):
		Ui.shut()
		return true
	return false

class RpgPurse extends Control:
	var more: Array
	func _init(more_: Array) -> void:
		more = more_
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(120, 32)
		size_flags_horizontal = Control.SIZE_EXPAND_FILL
	func _process(_dt: float) -> void: if is_visible_in_tree(): queue_redraw()
	func _draw() -> void:
		var x := 0.0
		for q: Array in [["coin", RpgKit.it.sheet.d.gold]] + more:
			UiLook.draw_icon(self, q[0], Vector2(x + 15, size.y * 0.5), 30.0)
			var s := RpgBoard.n(q[1].call() if q[1] is Callable else q[1])
			UiLook.write(self, s, Vector2(x + 34, size.y * 0.5 + 6.0), UiLook.size + 1, UiLook.hue("text"), UiLook.strong)
			x += 34.0 + UiLook.wide(s, UiLook.size + 1, UiLook.strong) + 22.0
