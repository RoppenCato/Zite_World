class_name Hands
extends RefCounted
## What the player wants this frame, whoever asks for it: keys and mouse, a gamepad, a finger on glass (class Touch), or a test. The hero, the fight and the eye read these fields and nothing else.
##
## **A new key:** a row in KEYS, a field here, and whoever does something with it. Anything may set a field by itself: `Main.it.hands.jump = true`.
## A deed done once (jump, dodge, use) stays true until it was read; what is held (strike, guard, sprint) is true as long as it is held, and at least one whole frame.

## name: [keys, mouse button, gamepad button, gamepad axis (as [axis, way])]
const KEYS := {
	"forward": [[KEY_W, KEY_UP], 0, -1, [JOY_AXIS_LEFT_Y, -1.0]], "back": [[KEY_S, KEY_DOWN], 0, -1, [JOY_AXIS_LEFT_Y, 1.0]],
	"left": [[KEY_A, KEY_LEFT], 0, -1, [JOY_AXIS_LEFT_X, -1.0]], "right": [[KEY_D, KEY_RIGHT], 0, -1, [JOY_AXIS_LEFT_X, 1.0]],
	"look_left": [[], 0, -1, [JOY_AXIS_RIGHT_X, -1.0]], "look_right": [[], 0, -1, [JOY_AXIS_RIGHT_X, 1.0]],
	"look_up": [[], 0, -1, [JOY_AXIS_RIGHT_Y, -1.0]], "look_down": [[], 0, -1, [JOY_AXIS_RIGHT_Y, 1.0]],
	"sprint": [[KEY_SHIFT], 0, JOY_BUTTON_LEFT_STICK, null], "jump": [[KEY_SPACE], 0, JOY_BUTTON_A, null], "dodge": [[KEY_Q], 0, JOY_BUTTON_B, null],
	"strike": [[], MOUSE_BUTTON_LEFT, JOY_BUTTON_X, [JOY_AXIS_TRIGGER_RIGHT, 1.0]], "guard": [[], MOUSE_BUTTON_RIGHT, JOY_BUTTON_LEFT_SHOULDER, [JOY_AXIS_TRIGGER_LEFT, 1.0]],
	"use": [[KEY_E], 0, JOY_BUTTON_Y, null], "sneak": [[KEY_C], 0, JOY_BUTTON_RIGHT_STICK, null], "walk": [[KEY_X], 0, -1, null], "away": [[KEY_R], 0, JOY_BUTTON_DPAD_DOWN, null],
	"nearer": [[], MOUSE_BUTTON_WHEEL_UP, -1, null], "farther": [[], MOUSE_BUTTON_WHEEL_DOWN, -1, null]}
const STICK := 3.4           ## radians a second the right stick turns the eye, pushed all the way

var run := Vector2.ZERO      ## the way he wants to go: x to the right, y forward, no longer than 1; less than half: he walks
var turn := Vector2.ZERO     ## how far the eye is turned this frame, in radians: x to the right, y down
var sprint := false
var strike := false          ## held
var guard := false           ## held
var jump := false            ## these four: once, until read
var dodge := false
var use := false
var away := false            ## the weapon put away or taken out
var sneak := false           ## on and off
var walk := false            ## on and off
var using := false           ## the use key is held

# ---- set by the fight and the hero, for others to read
var aim := false             ## the bow is up
var wind := true             ## he has breath to run
var pad := false             ## the last thing touched was a gamepad: say its buttons and not the keys

var may := {}                ## what the idea leaves out ("can" in data/game.json): {name: false}. Its key does nothing

var click: Click             ## the other way to play: a click on the ground sends him there (src/click.gd), when the settings say so

var _new := {}               ## pressed since the last frame, so that a press shorter than a frame is not lost
var _let := {}
var _stick_sprint := false

func _init() -> void:
	click = Click.new(self)
	for n: String in KEYS:
		if InputMap.has_action(n): continue
		InputMap.add_action(n, 0.18 if n.begins_with("look") else 0.24)
		var K: Array = KEYS[n]
		for c: int in K[0]:
			var e := InputEventKey.new()
			e.physical_keycode = c
			InputMap.action_add_event(n, e)
		if K[1]:
			var e := InputEventMouseButton.new()
			e.button_index = K[1]
			InputMap.action_add_event(n, e)
		if K[2] >= 0:
			var e := InputEventJoypadButton.new()
			e.button_index = K[2]
			InputMap.action_add_event(n, e)
		if K[3] != null:
			var e := InputEventJoypadMotion.new()
			e.axis = K[3][0]
			e.axis_value = K[3][1]
			InputMap.action_add_event(n, e)

## What is held, read once a frame from the real keys. A test never calls this, and sets the fields itself.
func read(dt: float) -> void:
	if Ui.pauses():
		drop()
		return
	run = Input.get_vector("left", "right", "back", "forward")
	if run.length() > 0.98: run = run.normalized()
	if pad:
		if Input.is_action_just_pressed("sprint"): _stick_sprint = not _stick_sprint      # the stick pressed in once: he sprints until he stops
		if run.length() < 0.5: _stick_sprint = false
	else: _stick_sprint = false
	sprint = (_stick_sprint or not pad and Input.is_action_pressed("sprint")) and may.get("sprint", true)
	var s := Input.get_vector("look_left", "look_right", "look_up", "look_down")
	turn += s * s.length() * STICK * dt * Vector2(1.0, 0.7)
	click.read(dt)

func event(e: InputEvent) -> void:
	if e is InputEventJoypadButton or e is InputEventJoypadMotion and absf(e.axis_value) > 0.4: pad = true
	elif e is InputEventKey or e is InputEventMouse: pad = false
	if click.event(e): return
	if e is InputEventMouseMotion:
		turn += Ui.aimed(e.screen_relative)
		return
	if e.is_echo(): return
	for n: String in ["strike", "guard", "use"]:
		if not e.is_action(n): continue
		if e.is_pressed(): press(n)
		else: release(n)
	for n: String in ["jump", "dodge", "away"]: if e.is_action_pressed(n) and may.get(n, true): set(n, true)
	for n: String in ["sneak", "walk"]: if e.is_action_pressed(n) and may.get(n, true): set(n, not get(n))
	if e.is_action_pressed("nearer"): Main.it.view.zoom(0.88)
	if e.is_action_pressed("farther"): Main.it.view.zoom(1.13)

## A button goes down, or up again. Pressed and let go between two frames, it still counts as pressed in one.
func press(n: String) -> void:
	if not may.get(n, true): return
	if n == "use":
		use = true
		using = true
		return
	set(n, true)
	_new[n] = true
	_let.erase(n)

func release(n: String) -> void:
	if n == "use": using = false
	elif _new.has(n): _let[n] = true
	else: set(n, false)

## The frame is over: what was turned is turned.
func done() -> void:
	turn = Vector2.ZERO
	use = false
	_new.clear()
	for n: String in _let: set(n, false)
	_let.clear()

## Everything let go: a board is opened, he falls.
func drop() -> void:
	run = Vector2.ZERO
	turn = Vector2.ZERO
	for n: String in ["sprint", "strike", "guard", "jump", "dodge", "use", "using", "aim", "away"]: set(n, false)
	click.drop()

func free_mouse() -> bool: return click.on()
