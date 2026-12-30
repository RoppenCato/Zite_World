extends UiPanel
## The little dragon's name: asked once it has come to him, and at Emrys' whenever he wants another. What stands in the field stays if he only shuts it. Owner: Dale.
const NAMES := ["Pip", "Saffron", "Ember", "Crumb", "Dapple", "Marigold", "Sunny", "Thistle", "Biscuit", "Comet"]

var _field: LineEdit
var _i := 0

func make() -> void:
	wide = 420.0
	dark = 0.15
	high = 0.62


func fresh() -> void:
	clear()
	# beside it and never over it: she looks at it while she thinks. On the left, unless it is there itself
	var q: Variant = UiHud.on_glass(Dawnling.it.at) if Dawnling.it else null
	place = "right" if q is Vector2 and q.x < Ui.size().x * 0.36 else "left"
	gap(4)
	note("It looks at you as if you were the one who is late.\nWhat will you call it?" if Dawnling.named == "" else "A name is only a coat, says Emrys. What shall it wear today?").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	gap(4)
	_i = absi(hash(Sheet.name)) % NAMES.size()
	_field = LineEdit.new()
	_field.text = Dawnling.named if Dawnling.named else NAMES[_i]
	_field.max_length = 16
	_field.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_field.text_submitted.connect(func(_t: String) -> void: Ui.shut("pet_name"))
	put(_field)
	gap(6)
	begin_row().alignment = BoxContainer.ALIGNMENT_CENTER
	button("Another one", func() -> void:
		_i = (_i + 1) % NAMES.size()
		_field.text = NAMES[_i])
	button("That is its name", func() -> void: Ui.shut("pet_name"), "Go")
	end()
	_field.grab_focus.call_deferred()
	_field.select_all.call_deferred()

## However it is shut: the name that stands there is its own.
func gone() -> void:
	var n := _field.text.strip_edges() if _field else ""
	if n == "": n = Dawnling.named if Dawnling.named else NAMES[_i]
	if n != Dawnling.named: Dawnling.christen(n)
