extends UiPanel
## Every choice seen at once, in five parts. A new one: a line in Save.FRESH, a line here, and whoever reads Save.settings. Owner: Glenn.

const PARTS := ["Picture", "Sound", "Play", "Keys", "Reports"]
var part := "Picture"
var _asks := ""

func make() -> void:
	heading = "Settings"
	wide = 900.0
	tall = 500.0
	dark = 0.4

func gone() -> void:
	_asks = ""
	Save.save_settings()

var _moment: Label
var _drawing := false

## World makes itself anew at once, which takes a second or two: that is said first, and seen, before it begins.
func _drawn(v: String) -> void:
	if _drawing: return
	_drawing = true
	_moment.text = "One moment"
	_moment.visible = true
	for i in 2: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	World.set_picture(v)
	_drawing = false
	if part == "Picture": fresh.call_deferred()

func fresh() -> void:
	clear()
	if what is String and what in PARTS:
		part = what
		what = null
	var S := Save.settings
	chips("", PARTS, part, func(v: String) -> void:
		part = v
		_asks = ""
		fresh.call_deferred()).alignment = FlowContainer.ALIGNMENT_CENTER
	begin_page().size_flags_vertical = Control.SIZE_EXPAND_FILL
	match part:
		"Picture":
			chips("Window", [[true, "The whole screen"], [false, "A window"]], S.full, func(v: bool) -> void:
				S.full = v
				Ui.picture())
			chips("How the world is drawn: grass, trees, shadows", [["low", "Low"], ["middle", "Middle"], ["high", "High"]], S.picture if S.picture in ["low", "middle"] else "high", _drawn)
			_moment = note("", "Small")
			_moment.visible = false
			chips("How finely", [[0, "By itself"], [1, "Finest"], [2, "Coarser"], [3, "Coarsest"]], S.fine, func(v: int) -> void:
				S.fine = v
				Pace.chosen())
			chips("Size of boards and letters", [[0.85, "Small"], [1.0, "Normal"], [1.15, "Large"], [1.3, "Largest"]], S.size, func(v: float) -> void:
				S.size = v
				Ui.it.fit())
			slider("Dark nights", 0.0, 1.0, S.nights, func(v: float) -> void: S.nights = v)
			slider("Lens", 40.0, 80.0, S.lens, func(v: float) -> void: S.lens = v, func(v: float) -> String: return "%d°" % roundi(v), 1.0)
		"Sound":
			for q: Array in [["all", "Everything"], ["effects", "Effects"], ["world", "Places, weather"], ["music", "Music"]]:
				slider(q[1], 0.0, 1.0, float(Snd.levels()[q[0]]), func(v: float) -> void: Snd.volume(q[0], v))
			switch("Silent when the window is left", S.hush, func(v: bool) -> void: S.hush = v)
		"Play":
			slider("The eye's speed", 0.2, 3.0, S.mouse, func(v: float) -> void: S.mouse = v, func(v: float) -> String: return "%.1f" % v, 0.05)
			switch("Up and down turned about", S.invert, func(v: bool) -> void: S.invert = v)
			switch("Numbers over blows", S.numbers, func(v: bool) -> void: S.numbers = v)
			chips("Names and health over all enemies near (%s)" % Ui.key_of("plates"), [[true, "All"], [false, "Those you fight"]], S.plates, func(v: bool) -> void: S.plates = v)
			chips("Move what lies on the bars", [[false, "With Shift held"], [true, "Always"]], S.bar_free, func(v: bool) -> void: S.bar_free = v)
			switch("Saves by itself every few minutes", S.self, func(v: bool) -> void: S.self = v)
		"Keys":
			note("Press one, then the key or button it shall have. Esc leaves it as it was.", "Small")
			begin_flow(8)
			for n: String in Ui.words_for:
				if not InputMap.has_action(n) or n == "menu": continue
				var k: UiKeyRow = put(UiKeyRow.new(n, Ui.words_for[n], n == _asks))
				k.pressed.connect(func() -> void:
					_asks = n
					fresh.call_deferred())
			end()
			begin_row()
			button("As they were", func() -> void:
				Ui.keys_as_they_were()
				fresh.call_deferred(), "Chip")
			end()
		"Reports":
			note("Press %s while you play and say what is wrong; press it again when you are done. It is written out on this computer, with pictures and the place, and goes nowhere else." % Ui.key_of("report"))
			chips("Microphone", Report.microphones(), S.mic, func(v: String) -> void: S.mic = v)
			begin_row()
			button("Those you have told", func() -> void: Ui.open("reports", null, "settings"), "Chip")
			end()
	end()

## A key for the act that was pressed.
func _input(e: InputEvent) -> void:
	if _asks == "" or not is_visible_in_tree(): return
	var code := 0
	if e is InputEventKey and not e.pressed and e.physical_keycode in [KEY_SHIFT, KEY_CTRL, KEY_ALT]: code = e.physical_keycode      # by itself: when it is let go
	elif e is InputEventKey and e.pressed and not e.echo and not e.physical_keycode in [KEY_SHIFT, KEY_CTRL, KEY_ALT]: code = Ui.code_of(e)
	elif e is InputEventMouseButton and e.pressed: code = -e.button_index
	if code == 0: return
	get_viewport().set_input_as_handled()
	if code & KEY_CODE_MASK != KEY_ESCAPE or code < 0: Ui.bind(_asks, code)
	_asks = ""
	fresh.call_deferred()
