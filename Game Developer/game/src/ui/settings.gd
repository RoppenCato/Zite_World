extends UiPanel
## Every choice seen at once, in sections. A new one: a line in Save.FRESH, a line here, and whoever reads Save.settings.

const PARTS := ["Picture", "Sound", "Play", "Keys", "Reports"]
var part := "Picture"
var _asks := ""

func make() -> void:
	heading = "Settings"
	wide = 860.0
	tall = 470.0

func keep_from(old: UiPanel) -> void: part = old.part

func gone() -> void:
	_asks = ""
	Save.save_settings()

func fresh() -> void:
	clear()
	var S := Save.settings
	var all := PARTS.duplicate()
	if Ui.touching: all.erase("Keys")      # a phone has none
	chips("", all, part, func(v: String) -> void:
		part = v
		_asks = ""
		fresh.call_deferred())
	begin_page().size_flags_vertical = Control.SIZE_EXPAND_FILL
	match part:
		"Picture":
			chips("Look", UiLook.names().map(func(n: String) -> Array: return [n, UiLook.called(n)]), UiLook.name, func(v: String) -> void:
				S.theme = v
				Ui.restyle.call_deferred())
			if not OS.has_feature("mobile") and not OS.has_feature("web") and not Ui.touching: chips("Window", [[true, "The whole screen"], [false, "A window"]], S.full, func(v: bool) -> void:
				S.full = v
				Ui.picture())
			chips("How finely the world is drawn", [[0, "By itself"], [1, "Finest"], [2, "Coarser"], [3, "Coarsest"]], S.fine, func(v: int) -> void:
				S.fine = v
				Pace.chosen())
			chips("Grass, trees and shadows (from the next start)", [["", "Full"], ["low", "Few, for a weak computer"]], S.picture, func(v: String) -> void: S.picture = v)
			slider("Dark nights", 0.0, 1.0, S.nights, func(v: float) -> void: S.nights = v)
			chips("Size of boards and letters", [[0.85, "Small"], [1.0, "Normal"], [1.15, "Large"], [1.3, "Largest"]], S.size, func(v: float) -> void:
				S.size = v
				Ui.it.fit())
			slider("Lens", 40.0, 80.0, S.lens, func(v: float) -> void: S.lens = v, func(v: float) -> String: return "%d°" % roundi(v), 1.0)
		"Sound":
			for q: Array in [["all", "Everything"], ["effects", "Effects"], ["world", "Places, weather"], ["music", "Music"]]:
				slider(q[1], 0.0, 1.0, float(Snd.levels()[q[0]]), func(v: float) -> void: Snd.volume(q[0], v))
			switch("Silent when the window is left", S.hush, func(v: bool) -> void: S.hush = v)
		"Play":
			slider("The eye's speed", 0.2, 3.0, S.mouse, func(v: float) -> void: S.mouse = v, func(v: float) -> String: return "%.1f" % v, 0.05)
			switch("Up and down turned about", S.invert, func(v: bool) -> void: S.invert = v)
			chips("How he is moved", [[false, "Keys and mouse"], [true, "A click on the ground"]], S.click_move, func(v: bool) -> void: S.click_move = v)
			chips("Stick and buttons on the glass", [["auto", "On a touch screen"], ["on", "Always"], ["off", "Never"]], S.touch, func(v: String) -> void: S.touch = v)
			switch("Numbers over blows", S.numbers, func(v: bool) -> void: S.numbers = v)
			chips("The small map", [[false, "North is up"], [true, "Turns with the eye"]], S.turning_map, func(v: bool) -> void: S.turning_map = v)
			switch("Saves by itself every few minutes", S.self, func(v: bool) -> void: S.self = v)
		"Keys":
			note("Press one, then the key or button it shall have. Esc leaves it as it was.", "InkSoft")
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
	if e is InputEventKey and e.pressed and not e.echo: code = e.physical_keycode
	elif e is InputEventMouseButton and e.pressed: code = -e.button_index
	if code == 0: return
	get_viewport().set_input_as_handled()
	if code != KEY_ESCAPE: Ui.bind(_asks, code)
	_asks = ""
	fresh.call_deferred()
