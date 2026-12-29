class_name UiTitleWords
extends Control
## The name of the game and its one line, over the world.

var _wide := 400.0

func _init(w: float) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_wide = w - 14.0      # always the same, whether it rolls or not, or the two would take turns
	custom_minimum_size.y = _lay(false)

func _name() -> String: return Ui.called().to_upper() if UiLook.T.title_caps else Ui.called()

func _size(w: float) -> int:
	var long := ""
	for q in _name().split(" "): if q.length() > long.length(): long = q
	var s := 74 if Ui.size().y > 640.0 else 44
	while s > 26 and (UiLook.broken(_name(), w / 1.1, s, UiLook.title).size() > 2 or UiLook.wide(long, s, UiLook.title) * 1.12 > w): s -= 2
	return s

func _process(_dt: float) -> void: custom_minimum_size.y = _lay(false)

func _draw() -> void: _lay(true)

func _lay(draws: bool) -> float:
	var w := _wide
	var s := _size(w)
	var y := s * 0.9
	for l in UiLook.broken(_name(), w / 1.1, s, UiLook.title):
		if draws: UiLook.heading(self, l, Vector2(size.x * 0.5, y), s, UiLook.hue("hud") if UiLook.hud("flat", false) else UiLook.hue("head"), 5.0)
		y += s * 1.0
	y -= s * 0.35
	var line := str(Ui.idea.get("line", ""))
	if line:
		for l in UiLook.broken(line, w, UiLook.size + 1, UiLook.soft):
			if draws: UiLook.write(self, l, Vector2(size.x * 0.5, y), UiLook.size + 1, UiLook.hue("hud"), UiLook.soft, 0.5, 3.0)
			y += UiLook.size * 1.35
	return y
