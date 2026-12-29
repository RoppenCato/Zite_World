extends UiPanel
## Somebody speaks:  Ui.talk({"who": "Edda", "words": "Smith", "text": "...", "choices": [["Show me your wares", func(): ...], ["Farewell"]]})
## A choice without an act ends the talk. An act that gives back a Dictionary goes on with that; one that opens another board leaves it to that. Keys 1 to 9 choose, E takes the first.

const FAST := 70.0        ## letters a second
var _said: Label
var _t := 0.0
var _rows: Array = []

func make() -> void:
	wide = 700.0 if Ui.small() else 500.0      # at the left, so that they are both seen; on a phone low, under them
	side = 0.5 if Ui.small() else 0.05
	high = 1.0 if Ui.small() else 0.55
	pauses = false
	dark = 0.0
	sound = "page"

func fresh() -> void:
	clear()
	_rows.clear()
	_said = null
	if what == null: return
	heading = what.get("who", "")
	if what.has("words"): note(what.words, "Small").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	begin_page()
	_said = note(what.get("text", ""))
	_said.custom_minimum_size.y = UiLook.size * 3.2
	_said.visible_characters = 0
	_t = 0.0
	end()
	for c: Array in what.get("choices", [["Farewell"]]):
		var b := button("%d.  %s" % [_rows.size() + 1, c[0]], _take.bind(c), "Row", "page")
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_rows.append(c)

func tick(dt: float) -> void:
	_t += dt
	if _said: _said.visible_characters = mini(int(_t * FAST), _said.get_total_character_count())

func _take(c: Array) -> void:
	if c.size() < 2 or not c[1] is Callable: return Ui.shut()
	var was: Variant = what
	var next: Variant = c[1].call()
	if next is Dictionary: Ui.talk(next)
	elif Ui.panel == "talk" and is_same(what, was): Ui.shut()

func key(e: InputEvent) -> bool:
	if not (e is InputEventKey and e.pressed and not e.echo) or _said == null: return false
	var i: int = 0 if e.is_action("use") else e.physical_keycode - KEY_1
	if i < 0 or i >= _rows.size(): return false
	if _said.visible_characters < _said.get_total_character_count() and e.is_action("use"): _t = 99.0      # the words first
	else:
		Snd.play("page", 0.5)
		_take(_rows[i])
	return true
