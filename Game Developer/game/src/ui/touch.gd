class_name UiTouch
extends Control
## Fingers: a stick where the left thumb comes down, a drag at the right turns the eye, and round buttons. Seen only on a touch screen (or always, or never: the settings). It presses the same acts as the keys
## (Input.action_press, Hands.press), so the rest of the game knows nothing of it. On a computer `touch=1 dp=1` on the command line shows it at a phone's size.

const STICK := 62.0          ## units from the middle to the rim
const TURN := 0.0055         ## radians a unit of the drag

## act -> [x, y from the lower right corner, how wide, picture]. A game with other acts changes this table.
static var buttons := {"strike": [92, 178, 104, "sword"], "guard": [196, 132, 70, "shield"], "dodge": [186, 224, 64, "boots"], "jump": [92, 280, 70, "^"], "use": [284, 176, 70, "gloves"]}

var _on := false
var _base := Vector2.ZERO
var _knob := Vector2.ZERO
var _finger := {}            ## finger -> "stick", "eye", "belt", "top" or an act
var _down := {}              ## act -> how pressed it looks

func seen() -> bool:
	match str(Save.settings.touch):
		"on": return true
		"off": return false
	return Main.args.has("touch") or DisplayServer.is_touchscreen_available() and (Ui.touching or OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios"))

func upright() -> bool: return size.x < size.y

func _place(act: String) -> Array:
	var B: Array = buttons[act]
	if act == "use" and upright(): return [size - Vector2(178.0, 356.0), float(B[2])]      # beside the jump: at the side of the shield is the stick
	return [size - Vector2(B[0], B[1]) - Vector2(0, 46.0 if upright() else 0.0), float(B[2])]

## The boards, in a row under his bars: [name, picture, where].
func _tops() -> Array:
	var l := []
	var x := 32.0
	var y := 78.0 + 18.0 * (UiHud.rows().size() - 2) + (11.0 if Ui.bars.has("xp") else 0.0)
	for q: Array in [["menu", "="], ["bag", "sack"], ["map", "scroll"], ["report", "o"]]:
		l.append([q[0], q[1], Vector2(x, y)])
		x += 48.0
	for n: String in Ui.it.boards:
		var b: Dictionary = Ui.it.boards[n]
		if b.key == "" or n in ["bag", "map"]: continue
		if x > size.x - 130.0 and l[-1][2].y == y:      # a second row
			x = 32.0
			y += 48.0
		l.append([n, str(b.words).trim_prefix("The ").left(1).to_upper(), Vector2(x, y)])
		x += 48.0
	return l

func tick(dt: float) -> void:
	var on := seen() and not Ui.pauses() and (Save.began or Main.args.has("quiet"))
	if not on and _on: _let_go()
	_on = on
	for k: String in _down: _down[k] = move_toward(_down[k], 1.0 if k in _finger.values() else 0.0, dt * 9.0)
	queue_redraw()

func _let_go() -> void:
	for f: int in _finger.keys(): _up(f)
	_walk(Vector2.ZERO)

func _walk(v: Vector2) -> void:
	for q: Array in [["left", -v.x], ["right", v.x], ["forward", -v.y], ["back", v.y]]:
		if q[1] > 0.02: Input.action_press(q[0], minf(q[1], 1.0))
		elif Input.is_action_pressed(q[0]): Input.action_release(q[0])

func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch or e is InputEventScreenDrag: Ui.touching = true
	if not _on: return
	if e is InputEventScreenTouch:
		if e.pressed:
			if _begin(e.index, e.position): get_viewport().set_input_as_handled()
		elif _finger.has(e.index):
			_up(e.index)
			get_viewport().set_input_as_handled()
	elif e is InputEventScreenDrag and _finger.has(e.index):
		_drag(e.index, e.position, e.relative)
		get_viewport().set_input_as_handled()

func _begin(f: int, p: Vector2) -> bool:
	if Ui.panel:      # a finger on a board is the board's
		for n: String in Ui.shown: if Ui.get_panel(n).get_global_rect().has_point(p): return false
		if Ui.it.tip.visible and Ui.it.tip.get_global_rect().has_point(p): return false
	for q: Array in _tops():
		if q[2].distance_to(p) > 25.0: continue
		_finger[f] = "top"
		if q[0] == "report": Report.toggle()
		else: Ui.toggle(q[0])
		return true
	var i := Ui.it.hud.belt_under(p)
	if i >= 0:
		_finger[f] = "belt"
		Ui.use_belt(i)
		return true
	for act: String in buttons:
		var B := _place(act)
		if B[0].distance_to(p) > B[1] * 0.56 or act == "use" and Ui.it.hud.ask == "": continue
		_finger[f] = act
		_down[act] = 1.0
		var I: Hands = Main.it.hands
		if act in ["strike", "guard", "use"]: I.press(act)
		else: I.set(act, true)
		return true
	if p.x < size.x * 0.45 and p.y > size.y * 0.3 and not "stick" in _finger.values():
		_finger[f] = "stick"
		_base = p
		_knob = Vector2.ZERO
		return true
	_finger[f] = "eye"
	return true

func _up(f: int) -> void:
	var act: String = _finger.get(f, "")
	_finger.erase(f)
	if act in ["strike", "guard", "use"]: Main.it.hands.release(act)
	elif act == "stick":
		_knob = Vector2.ZERO
		_walk(Vector2.ZERO)
		Input.action_release("sprint")

func _drag(f: int, p: Vector2, by: Vector2) -> void:
	match str(_finger[f]):
		"stick":
			var v := (p - _base) / STICK
			if v.length() > 1.45: _base = p - v.normalized() * STICK * 1.45      # the stick comes along
			_knob = v.limit_length(1.0)
			_walk(_knob)
			if v.length() > 1.3 and v.y < -0.4: Input.action_press("sprint")      # pushed past its rim: he sprints
			elif v.length() < 0.95: Input.action_release("sprint")
		"eye", "strike", "guard": Main.it.hands.turn += by * TURN * float(Save.settings.mouse) * Vector2(1.0, -1.0 if Save.settings.invert else 1.0)      # the thumb that strikes can turn as well

func _draw() -> void:
	if not _on: return
	var held := "stick" in _finger.values()
	var at := _base if held else Vector2(108.0, size.y - (196.0 if upright() else 150.0))
	var a := 0.8 if held else 0.45
	draw_circle(at, STICK, UiLook.hue("edge", 0.35 * a), true, -1.0, true)
	draw_arc(at, STICK, 0.0, TAU, 64, UiLook.hue("hud", a), 3.0, true)
	draw_circle(at + _knob * STICK, 25.0, UiLook.hue("hud", a), true, -1.0, true)
	for act: String in buttons:
		if act == "use" and Ui.it.hud.ask == "": continue
		var B := _place(act)
		var p: float = _down.get(act, 0.0)
		_button(B[0], B[1] * (1.0 - 0.08 * p), buttons[act][3], 0.78 + 0.22 * p)
	for q: Array in _tops(): _button(q[2], 44.0, q[1], 0.9)

func _button(p: Vector2, w: float, pic: String, a: float) -> void:
	if UiLook.hud("flat", false):
		draw_circle(p, w * 0.5, UiLook.hue("edge", 0.5 * a), true, -1.0, true)
		draw_arc(p, w * 0.5, 0.0, TAU, 48, UiLook.hue("hud", 0.85 * a), 2.0, true)
	else: UiLook.put(self, "round", p, w, UiLook.hue(str(UiLook.hud("round", "button")), a), UiLook.hue("metal", a))
	var c := UiLook.hue("hud", a)
	match pic:
		"=": for i in 3: draw_line(p + Vector2(-w * 0.2, (i - 1) * w * 0.15), p + Vector2(w * 0.2, (i - 1) * w * 0.15), c, 3.0, true)
		"o": draw_circle(p, w * 0.17, UiLook.hue("bad", 1.0 if Report.now else a), true, -1.0, true)
		"^": for i in 2: draw_polyline(PackedVector2Array([p + Vector2(-0.2, 0.02 + i * 0.17) * w, p + Vector2(0, -0.18 + i * 0.17) * w, p + Vector2(0.2, 0.02 + i * 0.17) * w]), c, 5.0, true)
		_:
			if pic.length() == 1: UiLook.write(self, pic, p + Vector2(0, w * 0.18), roundi(w * 0.5), c, UiLook.strong, 0.5, 2.0)
			else: UiLook.draw_icon(self, pic, p, w * 0.62, Color(1, 1, 1, a))
