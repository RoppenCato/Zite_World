extends UiPanel
## Somebody speaks, and he may answer. what: {"who", "words", "text", "choices": [[words, deed, kind], ...]}; 1 to 9 choose as well. Owner: Glenn.

const SIGN := {"train": "book", "sell": "coin", "inn": "home", "stable": "mount", "bounty": "scroll", "travel": "crystal", "bye": "", "": ""}

var _all_: Array = []

func make() -> void:
	wide = 520.0
	place = "left"
	near = true
	pauses = false
	sound = "talk"

func fresh() -> void:
	clear()
	if not what is Dictionary: return
	var t: Dictionary = what
	heading = t.get("who", "")
	if t.get("words", ""): note(t.words, "Small").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	begin_page("Parch")
	var l := note(t.get("text", ""))
	l.add_theme_constant_override("line_spacing", 5)
	l.custom_minimum_size.y = 70.0
	end()
	_all_ = t.get("choices", [])
	for i in _all_.size():
		var c: Array = _all_[i]
		var kind := str(c[2]) if c.size() > 2 else ""
		var sign_: String = SIGN.get(kind, kind)
		var b := button("", _choose.bind(i), "Row")
		b.text = ""
		b.set_meta("words", str(c[0]))
		b.custom_minimum_size = Vector2(0, 38)
		b.draw.connect(func() -> void:
			var h := b.size.y
			if kind.begins_with("quest"): b.draw_texture_rect(UiPlates.mark_pic({"quest_open": "!", "quest_ready": "?"}.get(kind, "?-"), true), Rect2(9, h * 0.5 - 14, 28, 28), false)
			elif sign_: Icons.draw_sign(b, sign_, Vector2(23, h * 0.5), 23.0, UiLook.hue("crystal"))
			else: UiLook.put(b, "gem", Vector2(23, h * 0.5), 9.0, Color(0.7, 0.75, 1.0, 0.8))
			UiLook.write_in(b, str(c[0]), Vector2(44, h * 0.5 + 6), b.size.x - 74, 17, UiLook.hue("text"), UiLook.text, 0.0)
			if i < 9: UiLook.write(b, str(i + 1), Vector2(b.size.x - 14, h * 0.5 + 5), 13, UiLook.hue("dim", 0.7), UiLook.soft, 0.5))

func _choose(i: int) -> void:
	if i >= _all_.size(): return
	var c: Array = _all_[i]
	var before: Variant = what
	var next: Variant = c[1].call() if c.size() > 1 and c[1] is Callable else null
	if next is Dictionary: Ui.talk(next)
	elif Ui.panel == "talk" and is_same(what, before): Ui.shut("talk")

func key(e: InputEvent) -> bool:
	if not (e is InputEventKey and e.pressed and not e.echo) or not e.physical_keycode in range(KEY_1, KEY_9 + 1): return false
	_choose(e.physical_keycode - KEY_1)
	return true
